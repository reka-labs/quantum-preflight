"""M4 packaging and distribution-route tests (WP4.6, WP4.7, QP-IF-DIST, QP-PAR-U01 to U03, U43).

Covers the final-name package: deterministic archive, layout, manifest alignment, the
manual-copy route working from an extracted copy (no repository needed), and the plugin
marketplace layout. The native Claude Code install and load smoke test is a separate
CI step (claude plugin validate / install / details) recorded in the M4 evidence.
Prepared with AI assistance.
"""
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

import _support as S

sys.path.insert(0, S.TOOLS)
import package_skill  # noqa: E402


class Package(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = tempfile.mkdtemp(prefix="qp-pkg-")
        cls.path, cls.digest = package_skill.build(os.path.join(cls.d, "a"))
        cls.path2, cls.digest2 = package_skill.build(os.path.join(cls.d, "b"))
        cls.names = zipfile.ZipFile(cls.path).namelist()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d, True)

    def test_deterministic(self):
        self.assertEqual(self.digest, self.digest2)
        with open(os.path.join(os.path.dirname(self.path), "SHA256SUMS")) as fh:
            self.assertEqual(fh.read().split()[0], self.digest)

    def test_layout(self):
        self.assertTrue(all(n.startswith("quantum-preflight/") for n in self.names))
        for required in ("SKILL.md", "references/policy-registry.json", "scripts/pqc_scan.py", "scripts/check_tls.sh",
                         "scripts/qp_report.py", "scripts/qp_contract.py"):
            self.assertIn("quantum-preflight/" + required, self.names)
        self.assertFalse([n for n in self.names if "__pycache__" in n or n.endswith(".pyc")])

    def test_executable_bits(self):
        z = zipfile.ZipFile(self.path)
        for n in ("scripts/pqc_scan.py", "scripts/check_tls.sh", "scripts/qp_report.py", "scripts/qp_contract.py"):
            self.assertTrue((z.getinfo("quantum-preflight/" + n).external_attr >> 16) & 0o111, n)

    def test_frontmatter_and_manifests_agree(self):
        text = zipfile.ZipFile(self.path).read("quantum-preflight/SKILL.md").decode()
        self.assertIn("\nname: quantum-preflight\n", text.split("---")[1] + "\n")
        plugin = json.load(open(os.path.join(S.REPO, ".claude-plugin", "plugin.json"), encoding="utf-8"))
        market = json.load(open(os.path.join(S.REPO, ".claude-plugin", "marketplace.json"), encoding="utf-8"))
        self.assertEqual(plugin["name"], "quantum-preflight")
        self.assertEqual(market["plugins"][0]["name"], plugin["name"])
        self.assertEqual(market["plugins"][0]["version"], plugin["version"])
        self.assertEqual(market["plugins"][0]["source"], "./")
        self.assertTrue(os.path.isfile(os.path.join(S.REPO, "skills", "quantum-preflight", "SKILL.md")))

    def test_manual_copy_route_works_standalone(self):
        """Extract as ~/.claude/skills/quantum-preflight and run the tools from there only."""
        home = os.path.join(self.d, "home", ".claude", "skills")
        os.makedirs(home)
        zipfile.ZipFile(self.path).extractall(home)
        scripts = os.path.join(home, "quantum-preflight", "scripts")
        if os.name != "nt":
            for n in os.listdir(scripts):
                os.chmod(os.path.join(scripts, n), 0o755)
        env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
        scan = subprocess.run([sys.executable, os.path.join(scripts, "pqc_scan.py"), S.CORPUS, "--format", "json-v2"],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=self.d, env=env)
        self.assertEqual(scan.returncode, 0, scan.stderr)
        scan_path = os.path.join(self.d, "scan.json")
        with open(scan_path, "wb") as fh:
            fh.write(scan.stdout)
        check = subprocess.run([sys.executable, os.path.join(scripts, "qp_contract.py"), scan_path],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=self.d, env=env)
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
        rep = subprocess.run([sys.executable, os.path.join(scripts, "qp_report.py"), "--help"],
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=self.d, env=env)
        self.assertEqual(rep.returncode, 0, rep.stderr)


if __name__ == "__main__":
    unittest.main()
