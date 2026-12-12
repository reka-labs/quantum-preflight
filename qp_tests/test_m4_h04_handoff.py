"""H-04 reviewer handoff: complete, current and free of pre-filled verdicts.

Prepared with AI assistance.
"""
import json
import os
import re
import sys
import unittest

import _support as S

sys.path.insert(0, S.TOOLS)
import build_guidance_checklist as bgc  # noqa: E402
import build_h04_handoff as handoff  # noqa: E402

ROW = re.compile(r"^\| (U\d\d-[0-9a-f]{8})( \*\*CHANGED \(D-JDK21\)\*\*)? \| (topic|fact|command) \| (.*)$")


def item_rows():
    with open(handoff.OUT, encoding="utf-8") as fh:
        text = fh.read()
    body = text[text.index("## 7. Item-by-item review"):]
    rows = []
    for line in body.splitlines():
        m = ROW.match(line)
        if m:
            cells = re.split(r"(?<!\\)\|", line)[1:-1]
            rows.append((m.group(1), bool(m.group(2)), [c.strip() for c in cells]))
    return text, rows


class Handoff(unittest.TestCase):
    def test_handoff_is_current(self):
        self.assertEqual(handoff.main(["--check"]), 0, "regenerate with tools/build_h04_handoff.py")

    def test_checklist_is_current(self):
        self.assertEqual(bgc.main(["--check"]), 0, "regenerate with tools/build_guidance_checklist.py")

    def test_all_233_items_in_checklist_order(self):
        _, rows = item_rows()
        with open(bgc.OUT, encoding="utf-8") as fh:
            ids = re.findall(r"^\| (U\d\d-[0-9a-f]{8}) \|", fh.read(), re.M)
        self.assertEqual(len(ids), 233)
        self.assertEqual([r[0] for r in rows], ids)

    def test_six_changed_u37_items_flagged(self):
        text, rows = item_rows()
        flagged = sorted(r[0] for r in rows if r[1])
        self.assertEqual(flagged, sorted(handoff.CHANGED))
        self.assertEqual(len(flagged), 6)
        for new, (old, _) in handoff.CHANGED.items():
            self.assertIn("| %s | %s |" % (new, old), text)
            self.assertNotIn("| %s |" % old, text.split("## 7.")[1])

    def test_no_verdict_is_prefilled(self):
        text, rows = item_rows()
        for iid, _, cells in rows:
            self.assertEqual(len(cells), 8, iid)
            self.assertEqual(cells[4:], ["", "", "", ""], iid)
        record = text[text.index("## 2. Reviewer record"):text.index("## 3.")]
        for line in record.splitlines():
            if line.startswith("| ") and not line.startswith("| Field") and not line.startswith("| ---"):
                self.assertTrue(line.endswith("| |"), line)
        sources = text[text.index("## 3. Sources consulted"):text.index("## 4.")]
        for line in sources.splitlines():
            if re.match(r"^\| \d+ \|", line):
                self.assertRegex(line, r"^\| \d+ \| \| \| \| \| \|$")
        self.assertNotRegex(text, r"\| (confirmed|corrected in|not verifiable)\b")

    def test_coverage_entries_are_valid_and_shown(self):
        with open(handoff.COVERAGE, encoding="utf-8") as fh:
            coverage = {k: v for k, v in json.load(fh).items() if not k.startswith("_")}
        _, rows = item_rows()
        by_id = {r[0]: r[2][3] for r in rows}
        for iid, entry in coverage.items():
            self.assertIn(iid, by_id)
            self.assertIn(entry["level"], ("automated", "partial"))
            self.assertTrue(by_id[iid].startswith(handoff.LEVELS[entry["level"]] + ":"), iid)
            if entry["level"] == "partial":
                self.assertTrue(entry.get("not_covered"), iid)
        for iid, cell in by_id.items():
            if iid not in coverage:
                self.assertEqual(cell, "Source-only", iid)

    def test_jsse_hybrid_never_marked_covered_for_lts(self):
        with open(handoff.COVERAGE, encoding="utf-8") as fh:
            coverage = json.load(fh)
        self.assertNotIn("U37-05d35ece", coverage)
        self.assertIn("JSSE hybrid TLS on JDK 17 or 21", coverage["U37-0aabb68b"]["not_covered"])

    def test_djdk21_sources_and_status(self):
        text, _ = item_rows()
        for needle in ("21-0-13-relnotes", "17-0-21-relnotes", "release-notes-21.0.13.txt",
                       "post-quantum-cryptography-in-long-term-support-jdk-releases", "openjdk.org/jeps/496",
                       "openjdk.org/jeps/497", "48992850854", "48993706129", "**Not concluded.**",
                       "**Status: H-04 is pending.**", "Prepared with AI assistance"):
            self.assertIn(needle, text)
        self.assertNotIn("\u2014", text)


if __name__ == "__main__":
    unittest.main()
