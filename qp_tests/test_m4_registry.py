"""M4 policy registry and reference tests (WP4.1, QP-IF-POLICY, QP-PAR-U33).

- The registry validates against its schema (when jsonschema is installed) and the
  stdlib semantic rules SR-P1 to SR-P3.
- Every `[id]` cited in SKILL.md and the references exists in the registry.
- Every line in the references that names a tracked policy source also cites a registry
  entry, so no policy statement is uncited.
- The NIST IR 8547 error found in the upstream audit ("112-bit" deprecation) is gone.
- The registry is not past its review date: when it is, this test fails until a person
  reviews the sources (no recommendation without a current entry).
Prepared with AI assistance.
"""
import datetime
import glob
import json
import os
import re
import unittest

import _support as S
import qp_contract

SKILL = os.path.join(S.REPO, "skills", "quantum-preflight")
REGISTRY = os.path.join(SKILL, "references", "policy-registry.json")
TRACKED = re.compile(r"FIPS 20[3-6]|NIST IR 8547|SP 800-227|RFC 10024|RFC 9964|CNSA 2\.0|PP-26-4956|EU coordinated roadmap")


def docs():
    paths = [os.path.join(SKILL, "SKILL.md")] + glob.glob(os.path.join(SKILL, "references", "**", "*.md"), recursive=True)
    for p in paths:
        with open(p, encoding="utf-8") as fh:
            yield os.path.relpath(p, SKILL).replace(os.sep, "/"), fh.read()


class Registry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reg = qp_contract.load_json(REGISTRY)
        cls.ids = {e["id"] for e in cls.reg["entries"]}

    def test_contract(self):
        self.assertEqual(qp_contract.check(self.reg)[1], [])
        try:
            self.assertEqual(qp_contract.schema_errors(os.path.join(S.REPO, "docs", "spec", "schemas"), self.reg,
                                                       "policy-registry"), [])
        except ImportError:
            pass

    def test_primary_sources_only(self):
        hosts = ("csrc.nist.gov", "www.rfc-editor.org", "media.defense.gov", "www.nsa.gov", "www.whitehouse.gov",
                 "digital-strategy.ec.europa.eu", "openssl-library.org", "cirg.org", "arxiv.org")
        for e in self.reg["entries"]:
            self.assertTrue(e["url"].startswith("https://"), e["id"])
            self.assertIn(e["url"].split("/")[2], hosts, e["id"])

    def test_every_citation_resolves(self):
        cited = set()
        for name, text in docs():
            for cid in re.findall(r"`\[([a-z0-9-]+)\]`", text):
                self.assertIn(cid, self.ids, "%s cites unknown registry entry %s" % (name, cid))
                cited.add(cid)
        self.assertTrue(cited)

    def test_policy_statements_cite_the_registry(self):
        """Policy claims live in three places: the 'Standards and deadlines' section, the
        inventory ranking rule and the report template's References. Each line there that
        names a tracked source must cite a registry entry. Size and identifier tables that
        merely name a standard are descriptive and are not checked."""
        texts = dict(docs())

        def section(text, start):
            lines = text.splitlines()
            i = next(n for n, l in enumerate(lines) if l.startswith(start))
            out = []
            for l in lines[i + 1:]:
                if l.startswith("## ") or l.startswith("```"):
                    break
                out.append(l)
            return out
        scoped = section(texts["references/algorithms.md"], "## Standards and deadlines")
        scoped += [l for l in texts["references/inventory.md"].splitlines() if "NIST IR 8547" in l]
        scoped += section(texts["references/report-template.md"], "## References")
        checked = 0
        for line in scoped:
            if TRACKED.search(line):
                checked += 1
                self.assertRegex(line, r"`\[[a-z0-9-]+\]`", "policy statement without a registry citation: " + line[:120])
        self.assertGreaterEqual(checked, 8)

    def test_upstream_ir_8547_error_corrected(self):
        for name, text in docs():
            self.assertNotRegex(text, r"112-bit[^.]*(deprecat|after 2030)[^.]*public-key|deprecates? 112-bit-strength", name)

    def test_registry_not_past_review(self):
        today = datetime.date.today()
        stale = [e["id"] for e in self.reg["entries"] if datetime.date.fromisoformat(e["review_by"]) < today]
        self.assertEqual(stale, [], "registry entries past review_by; a person must re-check the sources")


if __name__ == "__main__":
    unittest.main()
