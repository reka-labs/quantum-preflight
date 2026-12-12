"""Re-review of Phase 06 remediation, findings R10 (IG) and R12 (M4), in the assembler.

R10: metadata may not add a scan or probe record (no invented or restated tool result),
but test, verification, rollback and review records may cite the run that produced
their evidence, as the frozen example combined-assessment.json does. The cited run must
be one of the report's runs and the record cannot predate it. Change, revision and
approval consistency stays with the contract check on the assembled report.

R12: a tiered finding needs a disposition that fits its tier; an external owner always
has disposition external, and only an external owner may have it. The assembler and the
independent oracle in test_m4_remediation must agree on every combination of rule,
tier, disposition, owner and context confirmation. Prepared with AI assistance.
"""
import copy
import glob
import itertools
import json
import os
import unittest

import _support as S  # noqa: F401
import test_ig_integration as ig
import test_ig_remediation as igr
import test_m4_remediation as t4

qp_report, qp_contract = ig.qp_report, ig.qp_contract
EXAMPLES = os.path.join(ig.SCHEMAS, "examples")


def combined_example():
    with open(os.path.join(EXAMPLES, "valid", "combined-assessment.json"), encoding="utf-8") as fh:
        return json.load(fh)


class R10EvidenceRelationships(igr.Base):
    def scan_run(self):
        return self.scan["runs"][0]

    def evidence(self, kind, **kw):
        run = self.scan_run()
        extra = {}
        if kind == "review":
            extra = {"independence": "qualified_human", "level": "E2",
                     "verifier": {"role": "reviewer", "person": "Named reviewer"}}
        if kind == "verification":
            extra = {"independence": "separate_session", "level": "E2",
                     "verifier": {"role": "verifier", "session": "s2"}}
        r = self.record(record_id="rec-" + kind, kind=kind, run_id=run["run_id"], time=run["time"],
                        check="%s citing the scanner run" % kind, artefact="evidence/%s.log" % kind, **extra)
        r.update(kw)
        return r

    def assembled(self, records):
        m = self.meta()
        m["records"] = records
        report = qp_report.assemble(m, self.scan, [self.probe])
        self.assertEqual(qp_contract.full_check(report)[1], [])
        return report

    def rejected(self, records, why):
        m = self.meta()
        m["records"] = records
        with self.assertRaises(ValueError, msg=why) as cm:
            qp_report.assemble(m, self.scan, [self.probe])
        return str(cm.exception)

    def test_each_evidence_kind_may_cite_the_scanner_run(self):
        for kind in ("test", "verification", "rollback", "review"):
            with self.subTest(kind=kind):
                report = self.assembled([self.evidence(kind)])
                rec = [r for r in report["records"] if r["record_id"] == "rec-" + kind][0]
                self.assertEqual(rec["run_id"], self.scan_run()["run_id"])

    def test_evidence_may_cite_the_probe_run(self):
        self.assembled([self.evidence("verification", run_id=self.rid, time=self.probe["run"]["time"])])

    def test_frozen_example_evidence_records_assemble(self):
        """The reviewer's case: the test, verification, rollback and review records of
        combined-assessment.json, bound to a real scanner run, with their changes and approvals."""
        ex = combined_example()
        m = self.meta()
        recs = [copy.deepcopy(r) for r in ex["records"] if r["kind"] not in ("scan", "probe")]
        self.assertEqual({r["kind"] for r in recs}, {"test", "verification", "rollback", "review"})
        for r in recs:
            r["run_id"], r["time"] = self.scan_run()["run_id"], self.scan_run()["time"]
        m["records"] = recs
        m["changes"] = copy.deepcopy(ex["changes"])
        m["approvals"] += [copy.deepcopy(a) for a in ex["approvals"] if a["class"] != "probe"]
        report = qp_report.assemble(m, self.scan, [self.probe])
        self.assertEqual(qp_contract.full_check(report)[1], [])

    def test_nonexistent_run_is_rejected(self):
        msg = self.rejected([self.evidence("test", run_id="no-such-run")], "unknown run")
        self.assertIn("not one of this report's runs", msg)

    def test_tool_results_cannot_be_added_or_restated(self):
        run = self.scan_run()
        for rec in (self.record(record_id="rec-s", kind="scan", run_id=run["run_id"], time=run["time"]),
                    self.record(record_id="rec-s2", kind="scan"),
                    self.record(record_id="rec-p", kind="probe", run_id=self.rid, time=self.probe["run"]["time"])):
            with self.subTest(record=rec["record_id"]):
                self.assertIn("come only from the scanner and probe documents", self.rejected([rec], "tool result"))

    def test_other_kind_cannot_cite_a_run(self):
        self.assertIn("only test, verification, rollback, review",
                      self.rejected([self.evidence("other")], "other kind"))

    def test_record_cannot_predate_its_run(self):
        self.assertIn("predates", self.rejected([self.evidence("test", time="2000-01-01T00:00:00Z")], "predates"))

    def test_change_and_revision_rules_still_apply(self):
        """A record bound to a change must carry that change's post revision (SR-V9, contract)."""
        ex = combined_example()
        m = self.meta()
        recs = [copy.deepcopy(r) for r in ex["records"] if r["kind"] not in ("scan", "probe")]
        for r in recs:
            r["run_id"], r["time"] = self.scan_run()["run_id"], self.scan_run()["time"]
        recs[0]["evidence_revision"] = "0000000"
        m["records"], m["changes"] = recs, copy.deepcopy(ex["changes"])
        m["approvals"] += [copy.deepcopy(a) for a in ex["approvals"] if a["class"] != "probe"]
        report = qp_report.assemble(m, self.scan, [self.probe])
        self.assertTrue(qp_contract.full_check(report)[1])

    def test_frozen_examples_keep_their_verdicts(self):
        valid = sorted(glob.glob(os.path.join(EXAMPLES, "valid", "*.json")))
        invalid = sorted(p for p in glob.glob(os.path.join(EXAMPLES, "invalid", "*.json"))
                         if os.path.basename(p) != "EXPECTED.json")  # the expectations index, not an example
        self.assertEqual((len(valid), len(invalid)), (16, 76))
        for p in valid:
            with open(p, encoding="utf-8") as fh:
                self.assertEqual(qp_contract.full_check(json.load(fh))[1], [], os.path.basename(p))
        for p in invalid:
            with open(p, encoding="utf-8") as fh:
                self.assertTrue(qp_contract.full_check(json.load(fh))[1], os.path.basename(p))


RULES = ("weak-hash-md5", "rsa-keys-signatures", "pq-present")
TIERS = (None, "Q0", "Q1", "Q2", "Q3", "Q4")
DISPOSITIONS = (None, "migrate", "hybrid", "agile-wait", "leave", "external")
OWNERS = (None, "self", "external")
CONFIRM = [{"record_id": "rec-c", "kind": "review"}]


def finding(rule="rsa-keys-signatures", tier=None, disp=None, owner=None):
    f = {"id": "f", "rule": rule, "source": "observed"}
    if tier:
        f["tier"] = tier
    if disp:
        f["disposition"] = disp
    if owner:
        f["owner"] = {"kind": owner, "party": "CDN"} if owner == "external" else {"kind": owner}
    return f


def assembler_rejects(f, confirmed=False):
    try:
        qp_report.check_tiers([f], {"f": "rec-c"} if confirmed else {}, CONFIRM)
    except ValueError:
        return True
    return False


class R12TierDisposition(unittest.TestCase):
    def test_required_negative_cases(self):
        cases = {"tier without disposition": finding(tier="Q1"),
                 "external owner without disposition": finding(tier="Q1", owner="external"),
                 "external owner, no tier, no disposition": finding(owner="external"),
                 "external owner with a tier disposition": finding(tier="Q1", disp="hybrid", owner="external"),
                 "external disposition without an external owner": finding(tier="Q1", disp="external", owner="self")}
        for name, f in cases.items():
            with self.subTest(case=name):
                self.assertTrue(assembler_rejects(f))
                self.assertTrue(t4.oracle_problems(f))

    def test_disposition_needs_a_tier(self):
        """Maintainer decision D-R12b: a disposition is chosen by tier (QALIS section 6), so a
        disposition without a tier is rejected, including the external one (an external owner
        keeps its real tier)."""
        cases = {"internal decision without a tier": finding(disp="migrate", owner="self"),
                 "decision with no owner and no tier": finding(disp="agile-wait"),
                 "external classification without a tier": finding(disp="external", owner="external")}
        for name, f in cases.items():
            with self.subTest(case=name):
                self.assertTrue(assembler_rejects(f))
                self.assertTrue(t4.oracle_problems(f))

    def test_required_positive_cases(self):
        cases = {"valid external": finding(tier="Q1", disp="external", owner="external"),
                 "valid internal": finding(tier="Q1", disp="hybrid", owner="self"),
                 "no tier where the contract permits it": finding(),
                 "owner recorded, not yet classified": finding(owner="self")}
        for name, f in cases.items():
            with self.subTest(case=name):
                self.assertFalse(assembler_rejects(f))
                self.assertEqual(t4.oracle_problems(f), [])

    def test_assembler_and_oracle_agree_on_every_combination(self):
        disagreements = []
        for rule, tier, disp, owner, conf in itertools.product(RULES, TIERS, DISPOSITIONS, OWNERS, (False, True)):
            f = finding(rule, tier, disp, owner)
            if assembler_rejects(f, conf) != bool(t4.oracle_problems(f, confirmed={"f"} if conf else ())):
                disagreements.append((rule, tier, disp, owner, conf))
        self.assertEqual(disagreements, [])

    def test_existing_reports_still_assemble(self):
        report = json.loads(t4.read(S.HERE, "golden", "quantum-preflight-report.json"))
        tiered = [f for f in report["findings"] if f.get("tier")]
        self.assertTrue(tiered)
        qp_report.check_tiers(report["findings"], {}, report["records"])
        with open(os.path.join(EXAMPLES, "valid", "combined-assessment.json"), encoding="utf-8") as fh:
            ex = json.load(fh)
        qp_report.check_tiers(ex["findings"], {}, ex["records"])

    def test_end_to_end_rejection_through_assemble(self):
        scan = t4.bgr.scan()
        meta = t4.bgr.meta(scan, t4.REGISTRY)
        fid = next(iter(meta["annotations"]))
        for bad in ({"disposition": None}, {"owner": {"kind": "external", "party": "x"}, "disposition": None}):
            m = copy.deepcopy(meta)
            ann = m["annotations"][fid]
            ann.update(bad)
            if ann.get("disposition") is None:
                ann.pop("disposition")
            with self.subTest(change=bad), self.assertRaises(ValueError):
                qp_report.assemble(m, scan, [], t4.REGISTRY, "2026-12-11")


if __name__ == "__main__":
    unittest.main()
