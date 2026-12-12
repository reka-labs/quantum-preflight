"""Re-review of Phase 06 remediation, finding R03 (M2): multiline block-comment state.

A block comment that opens after code on one line and continues onto the next must not
make an ignore marker on the continuation line a header directive. Only a comment that
starts its own line within the first five lines is a directive (DEV-05). Each case is
checked at the lexer (marker_position) and end to end (the finding is still reported).
Prepared with AI assistance.
"""
import os
import unittest

import _support as S  # noqa: F401  (sets sys.path for the scanner)
import test_m2_scanner as m2

pqc_scan = m2.pqc_scan
MARK = pqc_scan.IGNORE_FILE_MARKER

# path -> (template, expected marker_position)
CASES = {
    # A block comment opens after code and continues; the marker is inside the continuation.
    "r03/after_code_continued.js": ("const a = 1; /* note\n   {m}\n*/\nconst h = md5(x);\n", "elsewhere"),
    # The same, continuing over several lines before the marker.
    "r03/after_code_long.c": ("int a = 1; /* start\n * more\n * {m}\n */\nh = md5(x);\n", "elsewhere"),
    # The same, where the continuation line also closes the comment.
    "r03/after_code_closes.ts": ("let a = 1 /* x\n {m} */\nconst h = md5(x);\n", "elsewhere"),
    # A string before the comment counts as code too.
    "r03/after_string.go": ('var s = "x" /* begin\n{m}\n*/\nh := md5.Sum(b)\n', "elsewhere"),
    # A marker inside a multiline string or template literal.
    "r03/template.ts": ("const t = `start\n// {m}\nend`;\nconst h = md5(x);\n", "elsewhere"),
    "r03/triple.py": ('s = """start\n# {m}\n"""\nh = md5(x)\n', "elsewhere"),
    # A marker after the five-line header region.
    "r03/late.js": ("const a = 1;\nconst b = 2;\nconst c = 3;\nconst d = 4;\nconst e = 5;\n// {m}\nconst h = md5(x);\n",
                    "elsewhere"),
    "r03/late_block.js": ("const a = 1;\nconst b = 2;\nconst c = 3;\nconst d = 4;\n/* lic\n {m} */\nconst h = md5(x);\n",
                          "elsewhere"),
    # Genuine directives: a standalone line comment, and a block comment that starts its line.
    "r03/standalone.js": ("// {m}\nconst h = md5(x);\n", "header"),
    "r03/standalone_after_code_line.js": ("const a = 1;\n// {m}\nconst h = md5(x);\n", "header"),
    "r03/block_own_line.js": ("/* licence\n * {m}\n */\nconst h = md5(x);\n", "header"),
    "r03/block_own_line_after_code.c": ("int a = 1;\n/*\n * {m}\n */\nh = md5(x);\n", "header"),
    "r03/hash.py": ("#!/usr/bin/env python3\n# {m}\nh = md5(x)\n", "header"),
}


class R03MultilineBlockState(m2.Tree):
    def test_lexer_decisions(self):
        for rel, (tpl, want) in CASES.items():
            with self.subTest(rel=rel):
                self.assertEqual(pqc_scan.marker_position(tpl.format(m=MARK), rel), want)

    def test_invalid_markers_never_suppress_findings(self):
        bad = {rel for rel, (_, want) in CASES.items() if want != "header"}
        for rel in CASES:
            self.write(rel, CASES[rel][0].format(m=MARK))
        res = pqc_scan.scan_detailed(self.root)
        flagged = {f.path for f in res.findings}
        suppressed = {s["scope"] for s in res.suppressions}
        for rel in sorted(bad):
            with self.subTest(rel=rel):
                self.assertIn(rel, flagged)
                self.assertNotIn(rel, suppressed)

    def test_valid_markers_still_suppress(self):
        good = {rel for rel, (_, want) in CASES.items() if want == "header"}
        for rel in good:
            self.write(rel, CASES[rel][0].format(m=MARK))
        res = pqc_scan.scan_detailed(self.root)
        flagged = {f.path for f in res.findings}
        suppressed = {s["scope"] for s in res.suppressions}
        for rel in sorted(good):
            with self.subTest(rel=rel):
                self.assertNotIn(rel, flagged)
                self.assertIn(rel, suppressed)

    def test_block_after_code_on_every_slash_language(self):
        for ext in sorted({e for e, f in pqc_scan._DIRECTIVE_BY_EXT.items() if f == pqc_scan._SLASH}):
            rel = "lang/f" + ext
            text = "x = 1; /* open\n{}\n*/\n".format(MARK)
            with self.subTest(ext=ext):
                self.assertEqual(pqc_scan.marker_position(text, rel), "elsewhere")


if __name__ == "__main__":
    unittest.main()
