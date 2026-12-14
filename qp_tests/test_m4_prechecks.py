"""Implementer pre-checks for H-04 and H-08: current, complete, and never presented as the reviews.

Prepared with AI assistance.
"""
import json
import os
import re
import sys
import unittest

import _support as S

sys.path.insert(0, S.TOOLS)
import build_h04_precheck as pre  # noqa: E402
import build_h04_handoff as handoff  # noqa: E402

DOCS = os.path.join(S.REPO, "docs", "acceptance")


def read(name):
    with open(os.path.join(DOCS, name), encoding="utf-8") as fh:
        return fh.read()


class H04Precheck(unittest.TestCase):
    def test_current(self):
        self.assertEqual(pre.main(["--check"]), 0, "regenerate with tools/build_h04_precheck.py")

    def test_all_items_in_handoff_order(self):
        rows = re.findall(r"^\| (U\d\d-[0-9a-f]{8})", read("H04-PRECHECK.md").split("## Item by item")[1], re.M)
        ids = re.findall(r"^\| (U\d\d-[0-9a-f]{8})", read("H04-HANDOFF.md").split("## 7.")[1], re.M)
        self.assertEqual(len(rows), 233)
        self.assertEqual(rows, ids)

    def test_six_u37_flags(self):
        text = read("H04-PRECHECK.md").split("## Item by item")[1]
        for iid in handoff.CHANGED:
            self.assertIn("| %s **CHANGED (D-JDK21)** |" % iid, text)

    def test_not_the_review_and_handoff_untouched(self):
        text = read("H04-PRECHECK.md")
        self.assertIn("**This is not the H-04 review.**", text)
        self.assertNotRegex(text, r"\| (confirmed|corrected in|not verifiable) \|")
        self.assertEqual(handoff.main(["--check"]), 0)

    def test_discrepancies_and_partials_explain_themselves(self):
        with open(pre.DATA, encoding="utf-8") as fh:
            items = json.load(fh)["items"]
        for iid, e in items.items():
            if e["result"] in ("D", "P"):
                self.assertGreater(len(e["note"]), 20, iid)
                self.assertTrue(e["sources"], iid)


class H08Precheck(unittest.TestCase):
    def test_every_registry_entry_listed(self):
        with open(os.path.join(S.REPO, "skills", "quantum-preflight", "references", "policy-registry.json"),
                  encoding="utf-8") as fh:
            reg = json.load(fh)
        entries = reg.get("entries") or next(v for v in reg.values() if isinstance(v, list))
        text = read("H08-PRECHECK.md")
        table = text.split("## Entry by entry")[1]
        for e in entries:
            self.assertIn("| `%s` |" % e["id"], table)
        self.assertEqual(len(re.findall(r"^\| `", table, re.M)), len(entries))

    def test_not_the_review(self):
        text = read("H08-PRECHECK.md")
        self.assertIn("**This is not the H-08 review.**", text)
        self.assertIn("Prepared with AI assistance", text)
        self.assertNotIn("\\u2014".encode().decode("unicode_escape"), text)


class ReleaseNotesDraft(unittest.TestCase):
    def test_draft_states_what_has_not_happened(self):
        with open(os.path.join(S.REPO, "docs", "release", "RELEASE-NOTES-DRAFT.md"), encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("**Draft: nothing has been released.**", text)
        self.assertIn("has **not** had an independent qualified security review", text)
        for item in ("H-04", "H-08", "H-09", "NFR-04", "Independent qualified security review"):
            self.assertIn(item, text)
        self.assertNotRegex(text, r"(?<!not claim that Quantum Preflight, or any system it is used on, )is quantum-safe")
        self.assertIn("Prepared with AI assistance", text)


if __name__ == "__main__":
    unittest.main()
