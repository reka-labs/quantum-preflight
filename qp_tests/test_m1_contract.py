"""Shared contract (WP1.6): semantic layer always; JSON Schema layer when the
development-only jsonschema package is installed. The required CI job
`contract` installs it, so the schema layer is never silently absent there.
Prepared with AI assistance.
"""
import csv
import glob
import io
import json
import os
import unittest

import _support as S
import contract_check as cc

EX = os.path.join(S.REPO, "docs", "spec", "schemas", "examples")
SCHEMAS = os.path.join(S.REPO, "docs", "spec", "schemas")
try:
    import jsonschema  # noqa: F401
    HAVE_JSONSCHEMA = True
except ImportError:
    HAVE_JSONSCHEMA = False


class Semantic(unittest.TestCase):
    def test_valid_examples_pass_semantic_rules(self):
        for p in glob.glob(os.path.join(EX, "valid", "*.json")):
            self.assertEqual(cc.check(json.load(open(p, encoding="utf-8")))[1], [], p)

    def test_semantic_invalid_examples_fail_for_their_rule(self):
        expected = json.load(open(os.path.join(EX, "invalid", "EXPECTED.json"), encoding="utf-8"))
        n = 0
        for name, rules in expected.items():
            rules = rules if isinstance(rules, list) else [rules]
            if rules[0] == "SCHEMA":
                continue
            errs = cc.check(json.load(open(os.path.join(EX, "invalid", name), encoding="utf-8")))[1]
            got = {e.split(":", 1)[0].split()[-1] for e in errs}
            self.assertIn(rules[0], got, name)
            self.assertTrue(got <= set(rules), (name, got))
            n += 1
        self.assertEqual(n, 36)

    def test_truth_table_matches_published_csv(self):
        buf = io.StringIO()
        cc.truth_table(buf)
        with open(os.path.join(S.REPO, "docs", "spec", "appendix", "B5-tls-truth-table.csv"), encoding="utf-8", newline="") as fh:
            self.assertEqual(buf.getvalue(), fh.read().replace("\r\n", "\n"))

    def test_truth_table_size(self):
        rows = list(csv.DictReader(io.StringIO(open(os.path.join(S.REPO, "docs", "spec", "appendix", "B5-tls-truth-table.csv"), encoding="utf-8").read())))
        self.assertEqual(len(rows), 990)


@unittest.skipUnless(HAVE_JSONSCHEMA, "jsonschema not installed; the required contract CI job runs this layer")
class Schemas(unittest.TestCase):
    def test_all_examples(self):
        import check_contract_examples
        self.assertEqual(check_contract_examples.main(), 0)


if __name__ == "__main__":
    unittest.main()
