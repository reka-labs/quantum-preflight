"""Phase 07 acceptance register: every item present, statuses from the fixed vocabulary, and no
human or independent review shown as done.

Prepared with AI assistance.
"""
import os
import re
import unittest

import _support as S

DOCS = os.path.join(S.REPO, "docs", "acceptance")
STATUSES = ("Not started", "Ready to start", "Blocked", "Recorded")
HUMAN = ("R1", "R2", "R3", "R5", "R6")


def register_rows():
    with open(os.path.join(DOCS, "REGISTER.md"), encoding="utf-8") as fh:
        text = fh.read()
    section = text[text.index("## 1. Register"):text.index("## 2.")]
    rows = {}
    for line in section.splitlines():
        m = re.match(r"^\| (R\d) \|", line)
        if m:
            rows[m.group(1)] = [c.strip() for c in line.strip().strip("|").split(" | ")]
    return text, rows


class Register(unittest.TestCase):
    def test_all_items_with_seven_fields(self):
        _, rows = register_rows()
        self.assertEqual(sorted(rows), ["R%d" % n for n in range(1, 9)])
        for rid, cells in rows.items():
            self.assertEqual(len(cells), 7, rid)
            self.assertTrue(all(cells), rid)

    def test_statuses_use_the_vocabulary(self):
        _, rows = register_rows()
        for rid, cells in rows.items():
            used = re.findall(r"\*\*(%s)[.*]" % "|".join(STATUSES), cells[5])
            self.assertTrue(used, "%s: %s" % (rid, cells[5]))

    def test_no_human_or_independent_review_shown_as_done(self):
        _, rows = register_rows()
        for rid in HUMAN:
            self.assertNotIn("**Recorded", rows[rid][5], rid)
        self.assertNotIn("**Recorded", rows["R7"][5])
        # R8: #4 to #6 may be recorded as merged (with their merge commits); #7 must stay blocked.
        r8 = rows["R8"][5]
        if "**Recorded" in r8:
            self.assertRegex(r8, r"^#4 to #6: \*\*Recorded\.\*\*")
            for sha in ("168ba83", "b2a8bd0", "d9935ea"):
                self.assertIn(sha, r8)
        self.assertIn("#7: **Blocked**", r8)

    def test_no_release_claims(self):
        for name in ("REGISTER.md", "PHASE07-READINESS.md"):
            with open(os.path.join(DOCS, name), encoding="utf-8") as fh:
                text = fh.read()
            self.assertIn("Prepared with AI assistance", text)
            self.assertNotIn("\u2014", text)
            for claim in (r"\bis quantum-safe\b", r"\bis certified\b", r"\bhas been independently"):
                for m in re.finditer(claim, text):
                    before = text[max(0, m.start() - 40):m.start()]
                    self.assertRegex(before, r"\bnot\b|\bno\b", "%s: %s" % (name, text[m.start() - 40:m.end()]))


if __name__ == "__main__":
    unittest.main()
