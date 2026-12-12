"""M2 scanner safety tests: TS-01 to TS-06, TS-09 to TS-11, W05, W08, UP-02 and
NFR-02/05. Synthetic data only. Prepared with AI assistance."""
import builtins
import contextlib
import io
import json
import os
import shutil
import socket
import stat
import subprocess
import sys
import tempfile
import time
import unittest

import _support as S
import contract_check as cc

sys.path.insert(0, os.path.dirname(S.SCANNER))
import pqc_scan  # noqa: E402

POSIX = os.name != "nt"
CANARIES = ("Zq9Ks1canaryA", "canary-short", "QUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFB",
            "deadbeefcafebabe0123456789abcdef00", "hunter2", "s3cr3tvalue")


class Tree(unittest.TestCase):
    """Base: a temporary scan root with an outside sentinel directory."""

    def setUp(self):
        self.base = tempfile.mkdtemp(prefix="qp-m2-")
        self.addCleanup(shutil.rmtree, self.base, True)
        self.root = os.path.join(self.base, "root")
        self.outside = os.path.join(self.base, "outside")
        os.makedirs(self.root)
        os.makedirs(self.outside)

    def write(self, rel, text, base=None):
        p = os.path.join(base or self.root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        return p

    def main(self, *args, env=None):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = pqc_scan.main(list(args))
        return code, out.getvalue(), err.getvalue()

    def cli(self, *args, env=None, timeout=60):
        e = dict(os.environ, **(env or {}))
        p = subprocess.run([sys.executable, S.SCANNER] + list(args), stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, env=e, timeout=timeout)
        return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")

    def opened_paths(self, fn):
        """Run fn while recording every path passed to os.open and builtins.open."""
        seen = []
        real_os_open, real_open = os.open, builtins.open

        def rec_os_open(path, *a, **k):
            seen.append(os.path.realpath(path) if isinstance(path, str) else path)
            return real_os_open(path, *a, **k)

        def rec_open(path, *a, **k):
            if isinstance(path, str):
                seen.append(os.path.realpath(path))
            return real_open(path, *a, **k)
        pqc_scan.os.open = rec_os_open
        builtins.open = rec_open
        try:
            result = fn()
        finally:
            pqc_scan.os.open = real_os_open
            builtins.open = real_open
        return result, seen


class TS01Redaction(Tree):
    def test_secret_forms_masked_in_every_format_and_stderr(self):
        self.write("app/settings.py", "\n".join([
            'API_KEY = "Zq9Ks1canaryA"  # md5 token',
            "password = canary-short  # sha1",
            'cfg = {"client_secret": "a\\"hunter2"}  # md5',
            "blob = 'QUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFB'  # md5",
            "h = 'deadbeefcafebabe0123456789abcdef00'  # sha1",
        ]) + "\n")
        self.write("conf/app.yaml", "signing_key: s3cr3tvalue  # md5\n")
        self.write("conf/escaped.json", '{"x": "{\\"auth_key\\":\\"hunter2\\"} md5"}\n')
        for fmt in ("markdown", "json", "json-v2", "text"):
            code, out, err = self.main(self.root, "--format", fmt, "--include-tests")
            for c in CANARIES:
                self.assertNotIn(c, out, (fmt, c))
                self.assertNotIn(c, err, (fmt, c))

    def test_safe_context_retained(self):
        self.assertEqual(pqc_scan.redact("token = None"), "token = None")
        self.assertIn("new Random()", pqc_scan.redact("var sessionToken = new Random().Next();", kind="code"))
        self.assertIn("make_token()", pqc_scan.redact("token = make_token()", kind="code"))
        self.assertIn("cfg.secret_value", pqc_scan.redact("secret = cfg.secret_value", kind="code"))

    def test_bare_word_and_config_scalars_masked(self):
        self.assertIn("[REDACTED]", pqc_scan.redact("token = abc", kind="code"))
        self.assertIn("[REDACTED]", pqc_scan.redact("token: abc", kind="config"))
        self.assertIn("[REDACTED]", pqc_scan.redact("API_TOKEN=abc", kind="config"))
        self.assertIn("[REDACTED]", pqc_scan.redact("token = make('abc')", kind="code"))
        self.assertIn("[REDACTED]", pqc_scan.redact('token = "None"'))

    def test_unterminated_literal_gives_rule_only_snippet(self):
        f = pqc_scan.scan_text('password = "abc  # md5 continues', "a.py", "code")
        self.assertEqual([x.snippet for x in f], ["[redacted: rule weak-hash-md5]"])

    def test_inline_pem_snippet_is_marker_only(self):
        f = pqc_scan.scan_text("k = '-----BEGIN PRIVATE KEY-----MIIEsecret'", "a.py", "code")
        self.assertEqual(f[0].snippet, "-----BEGIN PRIVATE KEY-----")


class TS02KeyHeaders(Tree):
    def test_private_key_by_name_not_opened(self):
        p = self.write("id_rsa", "-----BEGIN OPENSSH PRIVATE KEY-----\nSECRET\n")
        res, seen = self.opened_paths(lambda: pqc_scan.scan_detailed(self.root))
        self.assertNotIn(os.path.realpath(p), seen)
        self.assertIn(("id_rsa", "private-key-file"), {(f.path, f.rule) for f in res.findings})

    def test_header_read_stops_at_first_line_and_64_bytes(self):
        p = self.write("server.pem", "-----BEGIN CERTIFICATE-----\nSECONDLINE" + "A" * 200 + "\n")
        counted = []
        real = os.read

        def rec(fd, n):
            b = real(fd, n)
            counted.append(len(b))
            return b
        pqc_scan.os.read = rec
        try:
            label = pqc_scan.pem_label(p)
        finally:
            pqc_scan.os.read = real
        self.assertEqual(label, "CERTIFICATE")
        self.assertLessEqual(sum(counted), len("-----BEGIN CERTIFICATE-----") + 1)
        long_line = self.write("long.pem", "X" * 500)
        counted.clear()
        pqc_scan.os.read = rec
        try:
            pqc_scan.pem_label(long_line)
        finally:
            pqc_scan.os.read = real
        self.assertLessEqual(sum(counted), 64)

    def test_ledger_says_header_inspected(self):
        self.write("server.pem", "-----BEGIN CERTIFICATE-----\nX\n")
        res = pqc_scan.scan_detailed(self.root)
        self.assertIn({"path": "server.pem", "class": "header_inspected", "reason": "key file: first line only"}, res.ledger)


@unittest.skipUnless(POSIX, "POSIX links; Windows junctions are covered by AT-TS-03-h on the platform job")
class TS03Containment(Tree):
    def setUp(self):
        super().setUp()
        self.sentinel = self.write("sentinel.py", "x = hashlib.md5(password)\n", base=self.outside)
        self.write("inside.py", "y = 1\n")

    def links(self):
        os.symlink(self.sentinel, os.path.join(self.root, "abs_link.py"))
        os.symlink(os.path.relpath(self.sentinel, self.root), os.path.join(self.root, "rel_link.py"))
        os.symlink(self.outside, os.path.join(self.root, "dir_link"))
        os.symlink(os.path.join(self.root, "missing.py"), os.path.join(self.root, "dangling.py"))
        os.makedirs(os.path.join(self.root, "loop"))
        os.symlink(os.path.join(self.root, "loop"), os.path.join(self.root, "loop", "again"))
        os.symlink(os.path.join(self.root, "inside.py"), os.path.join(self.root, "in_link.py"))

    def test_zero_outside_bytes_by_default_and_with_flag(self):
        self.links()
        for follow in (False, True):
            res, seen = self.opened_paths(lambda: pqc_scan.scan_detailed(self.root, follow_links=follow))
            self.assertFalse([p for p in seen if isinstance(p, str) and p.startswith(os.path.realpath(self.outside))], follow)
            self.assertFalse([f for f in res.findings if "sentinel" in f.path or "link" in f.path and f.rule == "weak-hash-md5"])

    def test_ledger_records_links(self):
        self.links()
        res = pqc_scan.scan_detailed(self.root)
        cls = {e["path"]: e["class"] for e in res.ledger}
        for name in ("abs_link.py", "rel_link.py", "dir_link", "dangling.py", "in_link.py"):
            self.assertEqual(cls[name], "link_not_followed", name)
        res = pqc_scan.scan_detailed(self.root, follow_links=True)
        cls = {e["path"]: (e["class"], e.get("reason")) for e in res.ledger}
        self.assertEqual(cls["in_link.py"][0], "examined")
        self.assertEqual(cls["abs_link.py"], ("link_not_followed", "target outside the scan root"))
        self.assertEqual(cls["loop/again"][0], "link_not_followed")

    def test_root_level_link_resolved_once(self):
        link = os.path.join(self.base, "root_link")
        os.symlink(self.root, link)
        code, out, err = self.main(link, "--format", "json")
        self.assertEqual(code, 0)
        self.assertIn("scan root is a link", err)

    def test_fifo_not_blocking(self):
        os.mkfifo(os.path.join(self.root, "pipe.py"))
        t = time.time()
        res = pqc_scan.scan_detailed(self.root)
        self.assertLess(time.time() - t, 5)
        self.assertIn({"path": "pipe.py", "class": "skipped", "reason": "not a regular file (not opened)"}, res.ledger)


@unittest.skipUnless(os.name == "nt", "Windows junctions (AT-TS-03-h)")
class TS03WindowsJunction(Tree):
    def test_junction_not_followed_and_nothing_outside_read(self):
        sentinel = self.write("sentinel.py", "x = hashlib.md5(password)\n", base=self.outside)
        link = os.path.join(self.root, "junction")
        r = subprocess.run(["cmd", "/c", "mklink", "/J", link, self.outside], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(r.returncode, 0, r.stderr)
        for follow in (False, True):
            res, seen = self.opened_paths(lambda: pqc_scan.scan_detailed(self.root, follow_links=follow))
            outside = os.path.normcase(os.path.realpath(self.outside))
            self.assertFalse([p for p in seen if isinstance(p, str) and os.path.normcase(p).startswith(outside)], follow)
            self.assertEqual({e["path"]: e["class"] for e in res.ledger}.get("junction"), "link_not_followed", follow)
            self.assertFalse([f for f in res.findings if f.rule == "weak-hash-md5"])


class TS04ConfigInputs(Tree):
    def test_devnull_not_opened(self):
        self.write("a.py", "h = md5(x)\n")
        res, seen = self.opened_paths(lambda: pqc_scan.scan_detailed(self.root, ignore_file=os.devnull))
        self.assertNotIn(os.path.realpath(os.devnull), seen)
        self.assertEqual(res.config_inputs, [{"kind": "null_ignore", "digest": None}])

    def test_no_ignore_and_conflict(self):
        self.write(".pqcignore", "a.py\n")
        self.write("a.py", "h = md5(x)\n")
        code, out, _ = self.main(self.root, "--format", "json", "--no-ignore")
        self.assertEqual(len(json.loads(out)["findings"]), 1)
        code, _, err = self.main(self.root, "--no-ignore", "--ignore-file", os.devnull)
        self.assertEqual(code, 2)

    def test_missing_explicit_ignore_warns(self):
        code, _, err = self.main(self.root, "--ignore-file", os.path.join(self.base, "nope"))
        self.assertEqual(code, 0)
        self.assertIn("ignore file not found", err)

    def test_limits_exit_2(self):
        for name, text in (("big", "x\n" * (600 * 1024)), ("longline", "x" * 5000 + "\n"),
                           ("many", "".join("p%d\n" % i for i in range(10_001)))):
            p = self.write(name, text, base=self.outside)
            code, _, err = self.main(self.root, "--ignore-file", p)
            self.assertEqual(code, 2, name)

    def test_explicit_outside_file_accepted_with_digest(self):
        p = self.write("ignore.txt", "a.py\n", base=self.outside)
        self.write("a.py", "h = md5(x)\n")
        res = pqc_scan.scan_detailed(self.root, ignore_file=p)
        self.assertEqual(res.findings, [])
        self.assertEqual(res.config_inputs[0]["kind"], "explicit_ignore")
        self.assertTrue(res.config_inputs[0]["digest"].startswith("sha256:"))

    @unittest.skipUnless(POSIX, "POSIX links")
    def test_explicit_through_ancestor_link_accepted(self):
        self.write("ignore.txt", "a.py\n", base=self.outside)
        os.symlink(self.outside, os.path.join(self.base, "alias"))
        code, _, _ = self.main(self.root, "--ignore-file", os.path.join(self.base, "alias", "ignore.txt"))
        self.assertEqual(code, 0)

    @unittest.skipUnless(POSIX, "POSIX links")
    def test_in_root_paths_that_escape_rejected(self):
        p = self.write("ignore.txt", "a.py\n", base=self.outside)
        os.symlink(p, os.path.join(self.root, "escape.txt"))
        self.assertEqual(self.main(self.root, "--ignore-file", os.path.join(self.root, "escape.txt"))[0], 2)
        os.symlink(p, os.path.join(self.root, ".pqcignore"))
        self.assertEqual(self.main(self.root)[0], 2)

    @unittest.skipUnless(POSIX, "POSIX FIFO")
    def test_fifo_ignore_file_exit_2_without_blocking(self):
        fifo = os.path.join(self.outside, "fifo")
        os.mkfifo(fifo)
        t = time.time()
        self.assertEqual(self.main(self.root, "--ignore-file", fifo)[0], 2)
        self.assertLess(time.time() - t, 5)

    def test_broad_pattern_and_bad_encoding_warn(self):
        p = os.path.join(self.outside, "ign")
        with open(p, "wb") as fh:
            fh.write(b"*\n\xff\xfe\n")
        _, _, err = self.main(self.root, "--ignore-file", p)
        self.assertIn("broad ignore pattern", err)
        self.assertIn("invalid UTF-8", err)


class TS05Coverage(Tree):
    def test_ledger_reconciles_and_subtrees_opaque(self):
        self.write("a.py", "h = md5(x)\n")
        self.write("vendor/lib/b.py", "h = md5(x)\n")
        self.write("node_modules/c.js", "md5\n")
        self.write("logo.png", "x")
        self.write("README.md", "md5\n")
        res = pqc_scan.scan_detailed(self.root)
        paths = {e["path"] for e in res.ledger}
        self.assertIn("vendor", paths)
        self.assertNotIn("vendor/lib/b.py", paths)
        self.assertEqual(sum(res.counts().values()), len(res.ledger))
        self.assertEqual(res.status(), "complete")

    @unittest.skipUnless(POSIX and hasattr(os, "geteuid") and os.geteuid() != 0, "needs a non-root POSIX user")
    def test_unreadable_gives_partial(self):
        p = self.write("locked.py", "x = 1\n")
        os.chmod(p, 0)
        self.addCleanup(os.chmod, p, stat.S_IRUSR | stat.S_IWUSR)
        self.assertEqual(pqc_scan.scan_detailed(self.root).status(), "partial")

    def test_limits_give_partial_and_warning(self):
        for i in range(5):
            self.write("d%d/f.py" % i, "x = 1\n")
        old = pqc_scan.MAX_ENTRIES
        pqc_scan.MAX_ENTRIES = 3
        try:
            code, out, err = self.main(self.root, "--format", "json-v2")
        finally:
            pqc_scan.MAX_ENTRIES = old
        doc = json.loads(out)
        self.assertEqual(doc["coverage"]["status"], "partial")
        self.assertEqual(doc["coverage"]["limits_reached"], ["max_entries"])
        self.assertIn("coverage is partial", err)
        self.assertEqual(cc.check(doc)[1], [])
        old = pqc_scan.MAX_DEPTH
        pqc_scan.MAX_DEPTH = 0
        try:
            res = pqc_scan.scan_detailed(self.root)
        finally:
            pqc_scan.MAX_DEPTH = old
        self.assertIn("max_depth", res.limits_reached)

    def test_limited_scan_keeps_valid_legacy_json(self):
        for i in range(5):
            self.write("d%d/f.py" % i, "h = md5(x)\n")
        old = pqc_scan.MAX_ENTRIES
        pqc_scan.MAX_ENTRIES = 3
        try:
            code, out, err = self.main(self.root, "--format", "json", "--fail-on", "low")
        finally:
            pqc_scan.MAX_ENTRIES = old
        doc = json.loads(out)
        self.assertEqual(set(doc), {"version", "root", "stats", "summary", "findings"})
        self.assertEqual(code, 1 if doc["findings"] else 0)
        self.assertIn("partial", err)

    def test_changed_during_scan_gives_partial(self):
        self.write("a.py", "x = 1\n")
        real = os.lstat
        calls = {"n": 0}

        def drifting(path, *a, **k):
            st = real(path, *a, **k)
            if str(path).endswith("a.py"):
                calls["n"] += 1
                if calls["n"] == 2:
                    return os.stat_result((st.st_mode, st.st_ino, st.st_dev, st.st_nlink, st.st_uid, st.st_gid,
                                           st.st_size + 1, st.st_atime, st.st_mtime, st.st_ctime))
            return st
        pqc_scan.os.lstat = drifting
        try:
            res = pqc_scan.scan_detailed(self.root)
        finally:
            pqc_scan.os.lstat = real
        self.assertTrue(res.changed)
        self.assertEqual(res.status(), "partial")

    @unittest.skipUnless(POSIX, "control characters in POSIX file names")
    def test_control_characters_escaped(self):
        self.write("bad\nname\x1b.py", "h = md5(x)\n")
        code, out, _ = self.main(self.root, "--format", "text")
        self.assertNotIn("\x1b", out)
        self.assertIn("bad\\nname\\x1b.py", out)


class TS06Markers(Tree):
    def scanned(self, rel, text, legacy=False):
        self.write(rel, text)
        res = pqc_scan.scan_detailed(self.root, legacy_marker=legacy)
        return [f for f in res.findings if f.path == rel], res

    def test_header_forms_honoured(self):
        for rel, text in (("a.py", "# pqc-scan: ignore-file\nh = md5(x)\n"),
                          ("b.go", "// pqc-scan: ignore-file\nh := md5.New()\n"),
                          ("c.js", "/*\n * pqc-scan: ignore-file\n */\nmd5(x)\n"),
                          ("d.sh", "#!/bin/sh\n\n\n\n# pqc-scan: ignore-file\nmd5sum x\n"),
                          ("e.yaml", "﻿# pqc-scan: ignore-file\nalg: md5\n")):
            f, _ = self.scanned(rel, text)
            self.assertEqual(f, [], rel)

    def test_non_header_forms_ignored_and_reported(self):
        cases = (("f.py", "\n\n\n\n\n# pqc-scan: ignore-file\nh = md5(x)\n"),
                 ("g.py", '"""pqc-scan: ignore-file"""\nh = md5(x)\n'),
                 ("h.py", "h = md5(x)  # pqc-scan: ignore-file\n"),
                 ("i.json", '{"note": "pqc-scan: ignore-file", "alg": "md5"}\n'))
        for rel, text in cases:
            f, res = self.scanned(rel, text)
            self.assertTrue(f, rel)
        code, _, err = self.main(self.root)
        self.assertIn("4 file(s) contain the ignore marker outside the header", err)

    def test_legacy_flag_honours_anywhere(self):
        f, res = self.scanned("g.py", '"""pqc-scan: ignore-file"""\nh = md5(x)\n', legacy=True)
        self.assertEqual(f, [])
        self.assertIn("legacy_marker", {s["source"] for s in res.suppressions})
        _, _, err = self.main(self.root, "--legacy-ignore-marker")
        self.assertIn("deprecated", err)

    def test_manifest_dependencies_survive_marker(self):
        f, _ = self.scanned("requirements.txt", "# pqc-scan: ignore-file\npycrypto==2.6\n")
        self.assertEqual([x.rule for x in f], ["dependency"])

    def test_basename_exclusions_any_case(self):
        for name in ("CLAUDE.md", "agents.MD", "Quantum_Safe.md"):
            self.write(name, "md5\n")
        res = pqc_scan.scan_detailed(self.root, include_docs=True)
        self.assertEqual(res.findings, [])
        self.assertEqual(sum(1 for s in res.suppressions if s["source"] == "basename_exclusion"), 3)

    def test_every_recognised_class_has_a_header_form_or_falls_back(self):
        names = ["x" + e for e in pqc_scan.CODE_EXT | pqc_scan.CONFIG_EXT | pqc_scan.DOC_EXT]
        names += sorted(pqc_scan.CONFIG_NAMES) + ["requirements.txt", "requirements-dev.in", "Pipfile", "Gemfile",
                                                  "app.gemspec", "go.mod", "Cargo.toml", "pom.xml", "package.json",
                                                  "composer.json", "App.csproj", "packages.config", ".env.example"]
        fallback = []
        for rel in names:
            forms = pqc_scan._directive_forms(rel)
            if not forms:
                fallback.append(rel)
                self.assertEqual(pqc_scan.marker_position("# pqc-scan: ignore-file\n", rel), "elsewhere", rel)
                continue
            first = forms[0]
            header = "#!/usr/bin/env x\n\n\n\n" + first + " pqc-scan: ignore-file\n"
            self.assertEqual(pqc_scan.marker_position(header, rel), "header", rel)
            sixth = "\n" * 5 + first + " pqc-scan: ignore-file\n"
            self.assertEqual(pqc_scan.marker_position(sixth, rel), "elsewhere", rel)
        # Classes without comment syntax use .pqcignore (documented in Appendix B, section B6).
        self.assertEqual(sorted(fallback), sorted(["x.json", "x.txt", "package.json", "composer.json", "App.csproj"]))

    def test_scanner_self_marker_is_a_header(self):
        with open(S.SCANNER, encoding="utf-8") as fh:
            text = fh.read()
        self.assertEqual(pqc_scan.marker_position(text, "pqc_scan.py"), "header")


class TS09And10CLI(Tree):
    def test_usage_errors_exit_2_fast(self):
        for args in (["--format", "xml"], ["--fail-on", "info"], ["--max-per-rule", "0"], ["--bogus"],
                     [os.path.join(self.base, "missing")]):
            t = time.time()
            code, _, _ = self.cli(self.root, *args) if args[0].startswith("-") else self.cli(*args)
            self.assertEqual(code, 2, args)
            self.assertLess(time.time() - t, 5)

    def test_no_absolute_paths_by_default(self):
        self.write("a.py", "h = md5(x)\n")
        seeded = os.path.realpath(self.root)
        for fmt in ("markdown", "json", "json-v2", "text"):
            code, out, err = self.cli(self.root, "--format", fmt, "--ignore-file", os.path.join(self.base, "ign"))
            self.assertNotIn(seeded, out, fmt)
            self.assertNotIn(seeded, err, fmt)
            self.assertNotIn(self.base, out + err, fmt)
        code, out, err = self.cli(os.path.join(self.base, "missing"))
        self.assertNotIn(self.base, err)

    def test_absolute_root_opt_in_warns(self):
        code, out, err = self.cli(self.root, "--format", "json", "--absolute-root")
        self.assertEqual(json.loads(out)["root"], os.path.abspath(self.root))
        self.assertIn("absolute local path", err)

    def test_stdout_only_selected_format(self):
        code, out, err = self.cli(self.root, "--format", "json")
        json.loads(out)
        self.assertIn("coverage:", err)


class TS11Structured(Tree):
    def test_json_v2_validates(self):
        self.write("a.py", "h = md5(password)\n")
        self.write("server.pem", "-----BEGIN CERTIFICATE-----\n")
        self.write("vendor/x.py", "x\n")
        for target in (self.root, S.CORPUS, os.path.join(S.REPO, "tests", "fixtures", "sample_app")):
            code, out, err = self.main(target, "--format", "json-v2")
            doc = json.loads(out)
            self.assertEqual(cc.check(doc, canaries=CANARIES)[1], [], target)
            try:
                errs = cc.schema_errors(os.path.join(S.REPO, "docs", "spec", "schemas"), doc, "json-v2")
            except ImportError:
                continue
            self.assertEqual(errs, [], target)

    def test_legacy_json_exact_envelope(self):
        code, out, _ = self.main(S.CORPUS, "--format", "json")
        doc = json.loads(out)
        self.assertEqual(list(doc), ["version", "root", "stats", "summary", "findings"])
        self.assertEqual(doc["root"], ".")
        self.assertEqual(list(doc["stats"]), ["files_scanned", "skipped_test_dirs", "skipped_test_files",
                                              "skipped_vendor_dirs", "skipped_large_or_binary", "env_files_not_read"])
        self.assertEqual(set(doc["findings"][0]), {"rule", "severity", "category", "title", "path", "line", "snippet", "advice"})

    def test_markdown_and_text_coverage(self):
        _, md, _ = self.main(S.CORPUS)
        self.assertIn("## Coverage and suppressions", md)
        _, txt, _ = self.main(S.CORPUS, "--format", "text")
        self.assertTrue(txt.rstrip("\n").split("\n")[-1].startswith("coverage: complete;"))


class W05Counters(Tree):
    def test_counter_stages(self):
        self.write("id_rsa", "x")
        self.write("cert.pem", "-----BEGIN CERTIFICATE-----\n")
        self.write("store.p12", "x")
        self.write(".env", "K=V\n")
        self.write("a.py", "# pqc-scan: ignore-file\nmd5\n")
        with open(os.path.join(self.root, "b.py"), "wb") as fh:
            fh.write(b"\x00\x01")
        _, stats = pqc_scan.scan(self.root)
        self.assertEqual(stats["files_scanned"], 4)  # three key files and one text file (before marker)
        self.assertEqual(stats["env_files_not_read"], 1)
        self.assertEqual(stats["skipped_large_or_binary"], 1)


class UP02Encoding(Tree):
    def test_unencodable_characters_do_not_crash(self):
        self.write("a.py", "h = md5(x)  # 漢字\n")
        code, out, err = self.cli(self.root, env={"PYTHONIOENCODING": "ascii"})
        self.assertEqual(code, 0, err)


class NFR(Tree):
    def test_nfr02_no_network_no_writes(self):
        self.write("a.py", "h = md5(x)\n")
        real_socket, real_open = socket.socket, builtins.open

        def no_socket(*a, **k):
            raise AssertionError("network use")

        def read_only_open(path, mode="r", *a, **k):
            if any(c in mode for c in "wax+"):
                raise AssertionError("file write: %s" % path)
            return real_open(path, mode, *a, **k)
        socket.socket, builtins.open = no_socket, read_only_open
        try:
            for fmt in ("markdown", "json", "json-v2", "text"):
                self.assertEqual(self.main(self.root, "--format", fmt)[0], 0)
        finally:
            socket.socket, builtins.open = real_socket, real_open

    def test_nfr05_deterministic_after_normalising_run_fields(self):
        outs = []
        for _ in range(2):
            doc = json.loads(self.main(S.CORPUS, "--format", "json-v2")[1])
            run_id = doc["runs"][0]["run_id"]
            text = json.dumps(doc, sort_keys=True).replace(run_id, "RUN")
            for t in {doc["runs"][0]["time"]}:
                text = text.replace(t, "TIME")
            outs.append(text)
        self.assertEqual(outs[0], outs[1])


if __name__ == "__main__":
    unittest.main()
