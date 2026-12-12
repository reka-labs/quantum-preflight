"""Regression tests for review findings R11 to R14 (PR #7 review 6294782830).

R11 skill workflow and change-class gates; R12 golden classification against an oracle
written here from QALIS section 6, independent of the golden builder; R13 licence and
attribution in every standalone distribution route; R14 policy-backed recommendations.
These are static and fixture tests. Whether a host assistant follows the skill is host
behaviour: that part is pending (H-09, P). Prepared with AI assistance.
"""
import copy
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
import zipfile

import _support as S
import test_ig_integration as ig

sys.path.insert(0, S.TOOLS)
import build_golden_report as bgr  # noqa: E402
import package_skill  # noqa: E402

qp_report, qp_contract = ig.qp_report, ig.qp_contract
SKILL_DIR = os.path.join(S.REPO, "skills", "quantum-preflight")


def read(*p):
    with open(os.path.join(*p), encoding="utf-8") as fh:
        return fh.read()


SKILL = read(SKILL_DIR, "SKILL.md")
REGISTRY = json.loads(read(SKILL_DIR, "references", "policy-registry.json"))


class R11Workflow(unittest.TestCase):
    def test_selected_mode_controls_workflow(self):
        self.assertIn("you never infer a mode from what a folder contains", SKILL)
        self.assertIn("it never selects a mode", SKILL)
        self.assertNotRegex(SKILL, r"(?i)application code, it is an \*existing app\*: migrate")
        self.assertRegex(SKILL, r"\| \*learn\* \| none: explain and give a checklist \| none; no capability checks, no inspection \|")
        self.assertIn("*learn* stops here: no preflight", SKILL)
        for mode in ("assess", "plan", "verify", "maintain"):
            row = re.search(r"\| \*%s\* \|[^\n]*\|([^\n]*)\|" % mode, SKILL).group(1)
            self.assertRegex(row, r"none", mode)

    def test_quick_is_learn_and_assess_only(self):
        self.assertIn("*quick* offers only *learn* and *assess* and makes no changes", SKILL)

    def test_no_conditional_permission_for_human_only_actions(self):
        texts = [("SKILL.md", SKILL)] + [(n, read(SKILL_DIR, "references", n)) for n in
                                         ("infrastructure.md", "agents-rules.md", "testing.md", "data-at-rest.md")]
        for name, t in texts:
            for m in re.finditer(r"(?i)unless the user (?:explicitly )?asked", t):
                window = t[max(0, m.start() - 200):m.end()]
                self.assertNotRegex(window, r"(?i)deploy|merge|cloud|production|kubectl|terraform|push", name)
        self.assertIn("are human-only, even if asked", SKILL)

    def test_unknown_actions_classified_not_just_approved(self):
        self.assertIn("Classify an action before doing it; if it fits none of them, it is denied", SKILL)
        self.assertIn("an approval for one class never covers another", SKILL)

    def test_each_action_has_its_approval(self):
        self.assertIn("ask for a Command approval naming that exact command and directory", SKILL)
        self.assertIn("needs a Scratch grant naming `<scratch>`", SKILL)
        self.assertNotIn("> /tmp/qp-scan.json", SKILL)
        self.assertIn("with a Change set approval naming the file, write `QUANTUM_SAFE.md`", SKILL)
        self.assertIn("It needs a Change set approval naming the file", SKILL.replace("This is a change set: it needs",
                                                                                     "It needs"))
        self.assertIn("a TLS probe needs a Probe approval per target", SKILL)

    def test_change_class_gates(self):
        table = SKILL[SKILL.index("**Change classes.**"):SKILL.index("A fixture-tested rollback is not proof")]
        rows = {m.group(1): m.group(0) for m in re.finditer(r"\| (C[1-4]) \|[^\n]*", table)}
        self.assertEqual(set(rows), {"C1", "C2", "C3", "C4"})
        for c in ("C3", "C4"):
            self.assertIn("qualified human review", rows[c], c)
        self.assertIn("rollback tested on disposable data", rows["C3"])
        self.assertIn("Prepared only", rows["C4"])
        self.assertIn("you never complete a C4 change", rows["C4"])
        self.assertIn("no assistant check replaces qualified human review of C3 or C4", table)
        self.assertIn("without one the change stays incomplete", table)
        self.assertIn("The maker records tests; a different role verifies", table)
        rules = read(SKILL_DIR, "references", "agents-rules.md")
        self.assertIn("C4 changes are prepared only: a person executes them", rules)
        self.assertIn("## Cryptography (quantum-safe)", rules)


# QALIS section 6 written out independently of the golden builder.
TIER_DISPOSITIONS = {"Q0": {"migrate"}, "Q1": {"hybrid", "migrate"}, "Q2": {"migrate", "agile-wait"},
                     "Q3": {"agile-wait"}, "Q4": {"leave"}}
BROKEN_NOW_RULES = {"weak-hash-md5", "weak-hash-sha1", "weak-cipher-des", "weak-cipher-rc4", "ecb-mode",
                    "legacy-tls"}
APPLICABLE_POLICY = {"aes-128": {"nsa-cnsa-2-faq"},
                     "pq-present:tls": {"ietf-rfc-10024", "nist-fips-203"},
                     "pq-present:signature": {"nist-fips-204"}}


def oracle_problems(f, confirmed=()):
    """Problems with a finding's classification under QALIS section 6."""
    out = []
    tier, disp, owner = f.get("tier"), f.get("disposition"), (f.get("owner") or {}).get("kind")
    if disp and not tier:  # dispositions are given per tier (section 6 table); maintainer decision D-R12b
        out.append("disposition %s needs a tier" % disp)
    if owner == "external":
        if disp != "external":
            out.append("external owner needs disposition external")
    elif disp == "external":  # "recorded with owner external and disposition external"
        out.append("disposition external needs an external owner")
    elif tier and disp not in TIER_DISPOSITIONS[tier]:
        out.append("disposition %s does not fit %s" % (disp, tier))
    if tier == "Q0" and f["rule"] not in BROKEN_NOW_RULES:
        out.append("Q0 means broken now; %s is not" % f["rule"])
    if (tier == "Q4" or disp == "leave") and f["id"] not in confirmed:  # "leave ... only after context confirms it"
        out.append("Q4/leave needs a recorded context confirmation")
    if f["rule"] == "pq-present" and tier in ("Q0", "Q4"):
        out.append("an algorithm reference is not verified readiness")
    return out


class R12Golden(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads(read(S.HERE, "golden", "quantum-preflight-report.json"))
        cls.md = read(S.HERE, "golden", "QUANTUM_SAFE.md")

    def test_classifications_fit_qalis(self):
        for f in self.report["findings"]:
            self.assertEqual(oracle_problems(f), [], f["id"])

    def test_expected_values(self):
        for f in self.report["findings"]:
            self.assertEqual(f["owner"], {"kind": "self"}, f["id"])
            if f["rule"] == "aes-128":
                self.assertEqual((f["tier"], f["disposition"]), ("Q3", "agile-wait"), f["id"])
                self.assertEqual(set(f["policy_refs"]), APPLICABLE_POLICY["aes-128"])
            elif f["rule"] == "pq-present":
                key = "pq-present:tls" if "tls" in f["path"] else "pq-present:signature"
                self.assertEqual((f["tier"], f["disposition"]), ("Q3", "agile-wait"), f["id"])
                self.assertEqual(set(f["policy_refs"]), APPLICABLE_POLICY[key], f["id"])
                if key == "pq-present:tls":
                    self.assertNotIn("nist-fips-204", f["policy_refs"])

    def test_unknown_context_recorded(self):
        inv = self.md[self.md.index("## Inventory"):self.md.index("## What changed")]
        self.assertIn("unknown", inv)
        self.assertIn("Not run", self.md)
        self.assertNotRegex(inv, r"\| Q0 \||\| Q4 \|")

    def test_oracle_scenarios(self):
        base = {"id": "f", "rule": "rsa-keys-signatures", "owner": {"kind": "self"}}
        ok = [dict(base, rule="weak-hash-md5", tier="Q0", disposition="migrate"),
              dict(base, tier="Q1", disposition="hybrid"), dict(base, tier="Q2", disposition="agile-wait"),
              dict(base, tier="Q3", disposition="agile-wait"),
              dict(base, tier="Q1", disposition="external", owner={"kind": "external", "party": "CDN"})]
        bad = [dict(base, tier="Q0", disposition="migrate"), dict(base, rule="weak-hash-md5", tier="Q0", disposition="leave"),
               dict(base, tier="Q4", disposition="leave"), dict(base, rule="pq-present", tier="Q0", disposition="migrate"),
               dict(base, tier="Q1", disposition="leave"), dict(base, tier="Q1", disposition="hybrid", owner={"kind": "external"})]
        for f in ok:
            self.assertEqual(oracle_problems(f), [], f)
        for f in bad:
            self.assertTrue(oracle_problems(f), f)
        self.assertEqual(oracle_problems(dict(base, tier="Q4", disposition="leave"), confirmed={"f"}), [])

    def test_assembler_enforces_tier_rules(self):
        scan = bgr.scan()
        meta = bgr.meta(scan, REGISTRY)
        fid = next(iter(meta["annotations"]))
        for bad in ({"tier": "Q0", "disposition": "leave"}, {"tier": "Q4", "disposition": "leave"},
                    {"tier": "Q1", "disposition": "hybrid", "owner": {"kind": "external", "party": "x"}}):
            m = copy.deepcopy(meta)
            m["annotations"][fid].update(bad)
            with self.assertRaises(ValueError, msg=bad):
                qp_report.assemble(m, scan, [], REGISTRY, "2026-12-11")


class R13Licence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = tempfile.mkdtemp(prefix="qp-lic-")
        cls.zip, _ = package_skill.build(os.path.join(cls.d, "dist"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d, True)

    def check_tree(self, root):
        lic = read(root, "LICENSE")
        self.assertIn("Copyright (c) 2026 dr_cintas", lic)
        self.assertIn("Permission is hereby granted, free of charge", lic)
        self.assertIn('THE SOFTWARE IS PROVIDED "AS IS"', lic)
        self.assertEqual(lic.replace("\r\n", "\n"), read(S.REPO, "LICENSE").replace("\r\n", "\n"))
        notice = read(root, "NOTICE.md")
        self.assertIn("DrCintas/quantum-safe", notice)
        self.assertIn("bd93c57fecb2bd0a4181de4b7aac7b51099eb0bc", notice)

    def test_archive_contains_licence_and_attribution(self):
        names = zipfile.ZipFile(self.zip).namelist()
        self.assertIn("quantum-preflight/LICENSE", names)
        self.assertIn("quantum-preflight/NOTICE.md", names)
        out = os.path.join(self.d, "x")
        zipfile.ZipFile(self.zip).extractall(out)
        self.check_tree(os.path.join(out, "quantum-preflight"))

    def test_manual_copy_contains_licence_and_attribution(self):
        dst = os.path.join(self.d, "home", ".claude", "skills", "quantum-preflight")
        shutil.copytree(SKILL_DIR, dst)
        self.check_tree(dst)

    def test_plugin_route_keeps_root_licence(self):
        self.assertIn("dr_cintas", read(S.REPO, "LICENSE"))


class R14Policy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scan = bgr.scan()
        cls.meta = bgr.meta(cls.scan, REGISTRY)

    def assemble(self, meta):
        warnings = []
        report = qp_report.assemble(copy.deepcopy(meta), copy.deepcopy(self.scan), [], REGISTRY, "2026-12-11", warnings)
        return report, warnings

    def labels(self, report):
        return [x for x in report["assessment"]["limitations"] if "not supported by current policy" in x]

    def test_decision_without_reference_is_labelled(self):
        m = copy.deepcopy(self.meta)
        fid = next(iter(m["annotations"]))
        m["annotations"][fid]["policy_refs"] = []
        report, warnings = self.assemble(m)
        self.assertTrue([x for x in self.labels(report) if fid in x])
        m["annotations"][fid].pop("policy_refs")
        report, warnings = self.assemble(m)
        self.assertTrue([x for x in self.labels(report) if fid in x])

    def test_raw_scanner_findings_need_no_reference(self):
        m = copy.deepcopy(self.meta)
        m["annotations"] = {}
        report, warnings = self.assemble(m)
        self.assertEqual(self.labels(report), [])

    def test_classification_without_decision_needs_no_reference(self):
        # Re-review R12: a tier without a disposition is now rejected, so the classification
        # without a migration decision is the QALIS external one (tier kept, disposition external).
        m = copy.deepcopy(self.meta)
        fid = next(iter(m["annotations"]))
        m["annotations"] = {fid: {"tier": "Q3", "owner": {"kind": "external", "party": "CDN"}, "disposition": "external"}}
        report, warnings = self.assemble(m)
        self.assertEqual(self.labels(report), [])

    def test_snapshot_must_match_registry(self):
        m = copy.deepcopy(self.meta)
        m["assessment"]["policy_snapshot"] = {"registry_version": "2025.01", "reviewed": "2025-01-01"}
        with self.assertRaises(ValueError):
            self.assemble(m)

    def test_inapplicable_reference_is_labelled(self):
        m = copy.deepcopy(self.meta)
        fid = [k for k, v in m["annotations"].items() if v.get("policy_refs")][0]
        m["annotations"][fid]["policy_refs"] = ["nist-fips-206-status"]
        report, warnings = self.assemble(m)
        self.assertTrue([x for x in self.labels(report) if fid in x])


class R16Scenarios(unittest.TestCase):
    """Instruction-level checks for acceptance conditions the review found unmapped (R16).
    They show the skill states each rule; host adherence is pending (P, H)."""

    def test_u29_rules_file_selection(self):
        rules = read(SKILL_DIR, "references", "agents-rules.md")
        head = rules[:rules.index("```markdown")]
        self.assertIn("(or `AGENTS.md`, whichever the repo uses; if both exist, add it to the one the other imports or to both)", head)
        self.assertIn("create one if neither exists", SKILL)
        self.assertIn("Don't duplicate it if a previous run already added it; update it instead", head)

    def test_qa09_security_objections_close_only_by_a_person(self):
        human = [ln for ln in SKILL.splitlines() if ln.startswith("- *Human-only*")][0]
        self.assertIn("close a security objection", human)
        self.assertIn("accept a risk", human)

    def test_qa14_lowering_only_by_a_person(self):
        human = [ln for ln in SKILL.splitlines() if ln.startswith("- *Human-only*")][0]
        self.assertIn("lower a tier, change class or intensity", human)
        self.assertIn("a class can be raised, never lowered without the user", SKILL)
        self.assertIn("Intensity is raised freely but lowered only by a recorded decision of the user", SKILL)

    def test_u04_preflight_conditions(self):
        pre = SKILL[SKILL.index("### 0. Preflight"):SKILL.index("### 1. Inventory")]
        for phrase in ("If no mode was selected, ask", "*existing app*", "*new app*",
                       "If there are uncommitted changes that aren't yours, tell the user and ask before proceeding",
                       "If there are no tests, say so", "Record pass/fail counts"):
            self.assertIn(phrase, pre)


class R16Crosswalk(unittest.TestCase):
    def test_crosswalk_current_and_consistent(self):
        import build_crosswalk as bc
        self.assertEqual(bc.main(["--check"]), 0, "run tools/build_crosswalk.py")
        text = read(S.REPO, "docs", "evidence", "crosswalk", "CROSSWALK.md")
        rows = [ln for ln in text.splitlines() if ln.startswith("| QP-")]
        self.assertEqual(len(rows), 89)
        for ln in rows:
            cells = [c.strip() for c in ln.strip("|").split("|")]
            if cells[-1] == "**Pass**":
                self.assertEqual(cells[6], "none", cells[0] + ": a Pass row cannot have pending items")
                self.assertNotIn("H", [t.strip() for t in cells[3].split(",")], cells[0] + ": H evidence cannot be Pass yet")


if __name__ == "__main__":
    unittest.main()
