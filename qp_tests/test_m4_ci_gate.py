"""AT-PAR-U30: optional CI scanner gate.

Covers the automated part of QP-PAR-U30 on a disposable synthetic repository:
the documented CI step runs from a standalone copy of the scanner with no skill
install and no network module; findings at the configured threshold fail the gate
in every output format, including the legacy default; accepted exceptions in
.pqcignore are honoured; and without opt-in the scanner leaves every file,
CI files included, byte-for-byte unchanged. The skill text must class a CI edit
as a change set that needs approval naming the workflow file.

Not covered here: a host assistant actually asking before it edits CI, and the
gate running inside a real user repository's CI service (P, pending).
Prepared with AI assistance.
"""
import ast
import hashlib
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

import _support as S

SKILL_DIR = os.path.join(S.REPO, "skills", "quantum-preflight")
SCANNER = os.path.join(SKILL_DIR, "scripts", "pqc_scan.py")
TESTING_MD = os.path.join(SKILL_DIR, "references", "testing.md")

# One synthetic line per severity, confirmed against the rule table.
FIXTURES = {
    "critical": ("src/legacy_cipher.py", "from Crypto.Cipher import DES\nc = DES.new(key, DES.MODE_ECB)\n"),
    "high": ("src/exchange.py",
             "from cryptography.hazmat.primitives.asymmetric import ec\n"
             "shared = ec.generate_private_key(ec.SECP256R1()).exchange(ec.ECDH(), peer)\n"),
    "medium": ("src/signing.py",
               "from cryptography.hazmat.primitives.asymmetric import rsa\n"
               "key = rsa.generate_private_key(public_exponent=65537, key_size=2048)\n"),
    "low": ("src/digest.py", "import hashlib\nd = hashlib.md5(b'x').hexdigest()\n"),
}
WORKFLOW = "name: ci\non: [push]\njobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n      - run: echo test\n"
NETWORK_MODULES = {"socket", "ssl", "http", "urllib", "ftplib", "smtplib", "asyncio", "requests", "selectors"}


def documented_step():
    """Return the `run:` command of the CI example in references/testing.md."""
    with open(TESTING_MD, encoding="utf-8") as fh:
        text = fh.read()
    section = text.split("## CI scan", 1)[1]
    block = re.search(r"```yaml\n(.*?)```", section, re.S).group(1)
    return re.search(r"^\s*run:\s*(.+)$", block, re.M).group(1).strip()


def text(*streams):
    """Decode process output for messages. On Windows the scanner writes text formats in
    the console code page, so decoding is lenient; the gate itself is judged by exit code."""
    return b"".join(streams).decode("utf-8", "replace")


def tree_digest(root):
    out = {}
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for n in files:
            p = os.path.join(base, n)
            with open(p, "rb") as fh:
                out[os.path.relpath(p, root)] = hashlib.sha256(fh.read()).hexdigest()
    return out


class CIGate(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="qp-u30-")
        self.repo = os.path.join(self.d, "repo")
        os.makedirs(os.path.join(self.repo, ".github", "workflows"))
        with open(os.path.join(self.repo, ".github", "workflows", "ci.yml"), "w", encoding="utf-8") as fh:
            fh.write(WORKFLOW)
        self.env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONHOME")}

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def add(self, *severities):
        for sev in severities:
            rel, body = FIXTURES[sev]
            path = os.path.join(self.repo, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(body)

    def install_standalone_copy(self):
        os.makedirs(os.path.join(self.repo, "tools"), exist_ok=True)
        shutil.copy2(SCANNER, os.path.join(self.repo, "tools", "pqc_scan.py"))

    def run_gate(self, *args, cmd=None):
        argv = shlex.split(cmd) if cmd else ["python3", "tools/pqc_scan.py", "."] + list(args)
        if argv[0] in ("python", "python3"):
            argv = [sys.executable, "-I"] + argv[1:]
        return subprocess.run(argv, cwd=self.repo, env=self.env, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, timeout=120)

    # Opt-in: the documented step

    def test_documented_step_uses_a_standalone_copy_and_high_threshold(self):
        step = documented_step()
        self.assertIn("tools/pqc_scan.py", step)
        self.assertIn("--fail-on high", step)

    def test_documented_step_fails_on_high_and_passes_below_it(self):
        self.install_standalone_copy()
        self.add("medium", "low")
        below = self.run_gate(cmd=documented_step())
        self.assertEqual(below.returncode, 0, text(below.stderr))
        self.add("high")
        at = self.run_gate(cmd=documented_step())
        self.assertEqual(at.returncode, 1, text(at.stderr))
        self.assertIn("ecdh-dh", text(at.stdout))

    def test_threshold_matrix(self):
        self.install_standalone_copy()
        order = ["low", "medium", "high", "critical"]
        for top in order:
            with self.subTest(highest_finding=top):
                shutil.rmtree(os.path.join(self.repo, "src"), ignore_errors=True)
                self.add(*order[: order.index(top) + 1])
                for threshold in order:
                    expect = 1 if order.index(threshold) <= order.index(top) else 0
                    r = self.run_gate("--fail-on", threshold)
                    self.assertEqual(r.returncode, expect, "fail-on {} with highest {}".format(threshold, top))
                self.assertEqual(self.run_gate("--fail-on", "never").returncode, 0)

    def test_legacy_default_format_gates_like_the_other_formats(self):
        self.install_standalone_copy()
        self.add("high")
        codes = {fmt: self.run_gate("--fail-on", "high", *(["--format", fmt] if fmt else [])).returncode
                 for fmt in (None, "json", "json-v2", "markdown")}
        self.assertEqual(set(codes.values()), {1}, codes)

    def test_accepted_exception_in_pqcignore_clears_the_gate(self):
        self.install_standalone_copy()
        self.add("high", "low")
        with open(os.path.join(self.repo, ".pqcignore"), "w", encoding="utf-8") as fh:
            fh.write("{}  # reason: synthetic fixture, accepted for this test\n".format(FIXTURES["high"][0]))
        r = self.run_gate("--fail-on", "high")
        self.assertEqual(r.returncode, 0, text(r.stdout, r.stderr))

    def test_standalone_copy_needs_no_network_module(self):
        with open(SCANNER, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported |= {a.name.split(".")[0] for a in node.names}
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".")[0])
        self.assertFalse(imported & NETWORK_MODULES, sorted(imported & NETWORK_MODULES))
        stdlib = getattr(sys, "stdlib_module_names", None)
        if stdlib:
            self.assertFalse(imported - set(stdlib), sorted(imported - set(stdlib)))

    # Without opt-in

    def test_scan_without_opt_in_changes_no_file_and_never_fails(self):
        self.add("critical", "high", "medium", "low")
        before = tree_digest(self.repo)
        r = subprocess.run([sys.executable, "-I", SCANNER, self.repo], cwd=self.d, env=self.env,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
        self.assertEqual(r.returncode, 0, text(r.stderr))
        self.assertEqual(tree_digest(self.repo), before)
        with open(os.path.join(self.repo, ".github", "workflows", "ci.yml"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), WORKFLOW)

    def test_skill_classes_a_ci_edit_as_a_change_set(self):
        with open(os.path.join(SKILL_DIR, "SKILL.md"), encoding="utf-8") as fh:
            skill = fh.read()
        line = next(l for l in skill.splitlines() if "--fail-on high" in l)
        self.assertIn("change set", line)
        self.assertIn("Change set approval naming the workflow file", line)
        self.assertIn("leave every CI file unchanged", line)
        with open(TESTING_MD, encoding="utf-8") as fh:
            self.assertIn("Opt-in only.", fh.read().split("## CI scan", 1)[1])


if __name__ == "__main__":
    unittest.main()
