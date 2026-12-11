"""Regression tests for review findings R02 to R05 (PR #7 review 6294782830).

Each test asserts the absence of the synthetic canary itself, not only the presence of a
redaction marker. Synthetic data only. Prepared with AI assistance.
"""
import json
import os
import stat
import unittest

import _support as S  # noqa: F401  (path setup)
import contract_check as cc
import test_m2_scanner as m2

pqc_scan = m2.pqc_scan
POSIX = m2.POSIX
CANARY = "QP_CANARY_7f3a"
PATH_CANARY = "/tmp/QP_SYNTHETIC_PATH_9c1"
FORMATS = ("markdown", "json", "json-v2", "text")


class R02Redaction(m2.Tree):
    """TS-01: recognised secret values never survive, including embedded literals,
    concatenation, multiline literals and YAML continuations."""

    CASES = {
        "app/expr.py": "token = make('%s')  # md5\n" % CANARY,
        "app/concat.py": 'api_key = "pre" + "%s"  # md5\n' % CANARY,
        "app/fstr.py": 'secret = f"{x}%s"  # sha1\n' % CANARY,
        "app/after_safe.py": "password = os.environ.get(X) or %s  # md5\n" % CANARY,
        "app/triple.py": 'password = """\n%s md5\n"""\n' % CANARY,
        "app/template.js": "const apiKey = `\n%s md5\n`;\n" % CANARY,
        "app/backslash.py": 'password = "abc\\\n%s" # md5\n' % CANARY,
        "app/bracket.py": "token = (\n    '%s'  # md5\n)\n" % CANARY,
        "conf/block.yaml": "password: |\n  %s md5\nother: 1\n" % CANARY,
        "conf/folded.yaml": "client_secret: >-\n  %s sha1\n" % CANARY,
        "conf/plain.yaml": "password: first\n  %s md5\n" % CANARY,
    }

    def test_canary_absent_in_every_format(self):
        for rel, text in self.CASES.items():
            self.write(rel, text)
        for fmt in FORMATS:
            code, out, err = self.main(self.root, "--format", fmt)
            self.assertNotIn(CANARY, out, fmt)
            self.assertNotIn(CANARY, err, fmt)
        res = pqc_scan.scan_detailed(self.root)
        flagged = {f.path for f in res.findings}
        for rel in self.CASES:
            self.assertIn(rel, flagged, "fixture must actually trigger a finding: " + rel)

    def test_config_literals_masked(self):
        self.assertNotIn("true", pqc_scan.redact("password: true", kind="config"))
        self.assertNotIn("null", pqc_scan.redact("token: null", kind="config"))
        self.assertEqual(pqc_scan.redact("token = None"), "token = None")  # upstream fixture kept

    def test_safe_code_kept(self):
        self.assertIn("make_token()", pqc_scan.redact("token = make_token()", kind="code"))
        self.assertIn("new Random()", pqc_scan.redact("var sessionToken = new Random().Next();", kind="code"))
        self.assertIn("cfg.secret_value", pqc_scan.redact("secret = cfg.secret_value", kind="code"))
        self.assertEqual(pqc_scan.redact('api_key = "abc",', kind="code"), 'api_key = "[REDACTED]",')


class R03Markers(m2.Tree):
    """DEV-05: only a genuine header comment is a marker."""

    MARK = pqc_scan.IGNORE_FILE_MARKER
    NEGATIVE = {
        "neg/docstring.py": '"""\n# {m}\n"""\nh = md5(x)\n',
        "neg/single_quote_doc.py": "'''\n# {m}\n'''\nh = md5(x)\n",
        "neg/template.js": "const s = `\n// {m}\n`;\nconst h = md5(x);\n",
        "neg/block_then_code.js": '/* lic */ const s = "{m}";\nconst h = md5(x);\n',
        "neg/trailing.js": "const h = md5(x); // {m}\n",
        "neg/heredoc.sh": "cat <<EOF\n# {m}\nEOF\nopenssl dgst -md5 f\n",
        "neg/yaml_block.yaml": "note: |\n  # {m}\nalg: md5\n",
        "neg/string.py": 's = "# {m}"\nh = md5(x)\n',
    }
    POSITIVE = {
        "pos/a.py": "#!/usr/bin/env python3\n# {m}\nh = md5(x)\n",
        "pos/b.js": "// {m}\nconst h = md5(x);\n",
        "pos/c.js": "/*\n * {m}\n */\nconst h = md5(x);\n",
        "pos/d.py": '"""doc"""\n# {m}\nh = md5(x)\n',
        "pos/e.sh": "#!/bin/sh\n# {m}\nopenssl dgst -md5 f\n",
    }

    def test_negatives_do_not_suppress(self):
        for rel, t in self.NEGATIVE.items():
            self.assertNotEqual(pqc_scan.marker_position(t.format(m=self.MARK), rel), "header", rel)

    def test_positives_suppress(self):
        for rel, t in self.POSITIVE.items():
            self.assertEqual(pqc_scan.marker_position(t.format(m=self.MARK), rel), "header", rel)

    def test_scanner_reports_negatives(self):
        for rel, t in self.NEGATIVE.items():
            self.write(rel, t.format(m=self.MARK))
        res = pqc_scan.scan_detailed(self.root)
        flagged = {f.path for f in res.findings}
        for rel in self.NEGATIVE:
            self.assertIn(rel, flagged, rel)

    def test_self_markers_kept(self):
        for p in (S.SCANNER,):
            with open(p, encoding="utf-8") as fh:
                self.assertEqual(pqc_scan.marker_position(fh.read(), os.path.basename(p)), "header")


class R04Coverage(m2.Tree):
    """TS-05 and SPEC 7.5: bounded enumeration and honest ledger accounting."""

    def test_wide_directory_enumeration_is_bounded(self):
        for i in range(50):
            self.write("wide/f%02d.py" % i, "x = 1\n")
        consumed = {"n": 0}
        real = pqc_scan.os.scandir

        class Counting:
            def __init__(self, it):
                self.it = it

            def __enter__(self):
                self.it.__enter__()
                return self

            def __exit__(self, *a):
                return self.it.__exit__(*a)

            def __iter__(self):
                for e in self.it:
                    consumed["n"] += 1
                    yield e
        pqc_scan.os.scandir = lambda p: Counting(real(p))
        old = pqc_scan.MAX_ENTRIES
        pqc_scan.MAX_ENTRIES = 10
        try:
            res = pqc_scan.scan_detailed(self.root)
        finally:
            pqc_scan.MAX_ENTRIES = old
            pqc_scan.os.scandir = real
        self.assertLessEqual(consumed["n"], 12, "enumeration must stop near the cap")
        self.assertIn("max_entries", res.limits_reached)
        self.assertEqual(res.status(), "partial")
        self.assertEqual(sum(res.counts().values()), len(res.ledger))
        reasons = [e.get("reason", "") for e in res.ledger]
        self.assertTrue(any("entry limit" in r for r in reasons), "the first excess entry is classified")

    def test_large_file_records_max_bytes(self):
        self.write("big.py", "h = md5(x)\n")
        old = pqc_scan.MAX_FILE_BYTES
        pqc_scan.MAX_FILE_BYTES = 4
        try:
            code, out, err = self.main(self.root, "--format", "json-v2")
            res = pqc_scan.scan_detailed(self.root)
        finally:
            pqc_scan.MAX_FILE_BYTES = old
        doc = json.loads(out)
        self.assertIn("max_bytes", doc["coverage"]["limits_reached"])
        self.assertEqual(doc["coverage"]["status"], "partial")
        self.assertEqual(res.stats["skipped_large_or_binary"], 1)  # legacy counter unchanged
        self.assertEqual(cc.check(doc)[1], [])

    def test_growing_file_gives_partial(self):
        self.write("a.py", "x = 1\n")
        real = pqc_scan._read_regular

        def grows(path, limit):
            return real(path, limit) + b"# appended during scan\n"
        pqc_scan._read_regular = grows
        try:
            res = pqc_scan.scan_detailed(self.root)
        finally:
            pqc_scan._read_regular = real
        self.assertTrue(res.changed)
        self.assertEqual(res.status(), "partial")

    def test_failed_header_read_is_not_inspected(self):
        self.write("certs/server.crt", "-----BEGIN CERTIFICATE-----\n")
        real = pqc_scan._read_first_line

        def denied(path, limit):
            raise PermissionError(13, "denied")
        pqc_scan._read_first_line = denied
        try:
            res = pqc_scan.scan_detailed(self.root)
        finally:
            pqc_scan._read_first_line = real
        entry = [e for e in res.ledger if e["path"] == "certs/server.crt"][0]
        self.assertEqual(entry["class"], "unreadable")
        self.assertEqual(res.status(), "partial")

    def test_excluded_subtree_descendants_not_enumerated(self):
        for i in range(20):
            self.write("node_modules/p%d/x.js" % i, "md5\n")
        opened = []
        real = pqc_scan.os.scandir

        def rec(p):
            opened.append(p)
            return real(p)
        pqc_scan.os.scandir = rec
        try:
            pqc_scan.scan_detailed(self.root)
        finally:
            pqc_scan.os.scandir = real
        self.assertFalse([p for p in opened if "node_modules" in str(p)])


class R05Privacy(m2.Tree):
    """TS-04 and TS-10: no seeded absolute path or argument value leaks."""

    def test_absolute_path_in_snippet_masked(self):
        self.write("app/h.py", 'h = md5("%s")\n' % PATH_CANARY)
        self.write("app/w.py", 'h = md5(r"C:\\Users\\QP_WIN_CANARY\\x")\n')
        for fmt in FORMATS:
            code, out, err = self.main(self.root, "--format", fmt)
            self.assertNotIn("QP_SYNTHETIC_PATH", out + err, fmt)
            self.assertNotIn("QP_WIN_CANARY", out + err, fmt)

    def test_url_and_relative_kept(self):
        self.assertIn("https://example.test/a/b", pqc_scan.redact('u = "https://example.test/a/b" # md5', kind="code"))
        self.assertIn("AES/GCM/NoPadding", pqc_scan.redact('Cipher.getInstance("AES/GCM/NoPadding")', kind="code"))

    def test_absolute_ignore_pattern_opaque_in_json_v2(self):
        self.write("a.py", "h = md5(x)\n")
        self.write(".pqcignore", "%s/secret_dir/*\nsafe/*.py\n" % PATH_CANARY)
        code, out, err = self.main(self.root, "--format", "json-v2")
        self.assertEqual(code, 0, err)
        self.assertNotIn("QP_SYNTHETIC_PATH", out + err)
        scopes = [s["scope"] for s in json.loads(out)["suppressions"]]
        self.assertIn("safe/*.py", scopes)
        self.assertEqual(cc.check(json.loads(out))[1], [])

    def test_rejected_argument_values_not_echoed(self):
        for args in (["--max-per-rule", PATH_CANARY], ["--format", PATH_CANARY], [PATH_CANARY + "-x", "extra-" + CANARY]):
            code, out, err = self.cli(*args)
            self.assertEqual(code, 2)
            self.assertNotIn("QP_SYNTHETIC_PATH", out + err)
            self.assertNotIn(CANARY, out + err)

    @unittest.skipUnless(POSIX and hasattr(os, "geteuid") and os.geteuid() != 0, "needs a non-root POSIX user")
    def test_inaccessible_implicit_ignore_exits_2(self):
        self.write("a.py", "h = md5(x)\n")
        d = os.path.join(self.root, "sub")
        os.makedirs(d)
        self.write("sub/.pqcignore", "*\n")
        os.chmod(d, 0)
        self.addCleanup(os.chmod, d, stat.S_IRWXU)
        code, out, err = self.main(d)
        self.assertEqual(code, 2)
        self.assertNotIn(self.base, err)

    def test_missing_implicit_ignore_is_no_entries(self):
        self.write("a.py", "h = md5(x)\n")
        code, out, err = self.main(self.root, "--format", "json-v2")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["suppressions"], [])
        self.assertNotIn("error", err)

    def test_implicit_ignore_directory_exits_2(self):
        self.write("a.py", "h = md5(x)\n")
        os.makedirs(os.path.join(self.root, ".pqcignore"))
        code, out, err = self.main(self.root)
        self.assertEqual(code, 2)

    @unittest.skipUnless(POSIX, "symlink creation")
    def test_implicit_ignore_link_outside_root_exits_2(self):
        self.write("a.py", "h = md5(x)\n")
        target = self.write("outside.ignore", "*\n", base=self.outside)
        os.symlink(target, os.path.join(self.root, ".pqcignore"))
        code, out, err = self.main(self.root)
        self.assertEqual(code, 2)
        self.assertNotIn(self.base, err)


if __name__ == "__main__":
    unittest.main()
