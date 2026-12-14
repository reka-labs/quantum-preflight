"""Regression tests for review findings R09 and R10 (PR #7 review 6294782830).

R09: the report CLI validates structure (standard library, the frozen schemas) and
semantics before writing or rendering, and never creates or replaces the output on error.
R10: metadata cannot invent, restate or contradict tool-derived evidence, and approvals
must match the action and scope they are used for. Synthetic data only.
Prepared with AI assistance.
"""
import copy
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import _support as S
import test_ig_integration as ig

qp_contract, qp_report = ig.qp_contract, ig.qp_report
SCRIPT = os.path.join(os.path.dirname(S.SCANNER), "qp_report.py")
T = ig.T


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ig.Gate.setUpClass.__func__(cls)
        cls.rid = cls.probe["run"]["run_id"]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d, True)

    def meta(self):
        return ig.meta([self.rid])

    def write(self, name, obj):
        p = os.path.join(self.d, name)
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(obj, fh)
        return p

    def cli_assemble(self, meta, out):
        args = [sys.executable, SCRIPT, "assemble", "--meta", self.write("meta.json", meta),
                "--scan", self.write("scan.json", self.scan), "--probe", self.write("probe.json", self.probe),
                "--out", out]
        p = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return p.returncode, p.stderr.decode("utf-8", "replace")

    def record(self, **kw):
        r = {"record_id": "rec-extra", "kind": "test", "check": "unit tests", "level": "E1", "proves": "component",
             "maker": {"role": "builder", "session": "s1"}, "independence": "none", "result": "Pass",
             "artefact": "tests/report.txt"}
        r.update(kw)
        return r


class R09Structure(Base):
    def assert_rejected_without_output(self, meta, why):
        out = os.path.join(self.d, "out.json")
        if os.path.exists(out):
            os.remove(out)
        code, err = self.cli_assemble(meta, out)
        self.assertEqual(code, 1, why + ": " + err)
        self.assertFalse(os.path.exists(out), why + ": output must not be created")
        with open(out, "w") as fh:
            fh.write("previous report\n")
        code, err = self.cli_assemble(meta, out)
        self.assertEqual(code, 1, why)
        with open(out) as fh:
            self.assertEqual(fh.read(), "previous report\n", why + ": output must not be replaced")
        os.remove(out)

    def test_valid_meta_still_assembles(self):
        out = os.path.join(self.d, "ok.json")
        code, err = self.cli_assemble(self.meta(), out)
        self.assertEqual(code, 0, err)
        self.assertTrue(os.path.exists(out))

    def test_pass_at_E0(self):
        m = self.meta()
        m["records"] = [self.record(level="E0")]
        self.assert_rejected_without_output(m, "Pass at E0")

    def test_pass_without_artefact(self):
        m = self.meta()
        r = self.record()
        del r["artefact"]
        m["records"] = [r]
        self.assert_rejected_without_output(m, "Pass without artefact")

    def test_separate_session_without_verifier_session(self):
        m = self.meta()
        m["records"] = [self.record(result="Fail", reason="checked", independence="separate_session", verifier={"role": "verifier"})]
        self.assert_rejected_without_output(m, "separate_session without a verifier session")

    def test_invalid_enum_and_missing_field(self):
        m = self.meta()
        m["records"] = [self.record(result="Probably")]
        self.assert_rejected_without_output(m, "invalid result enum")
        m = self.meta()
        del m["assessment"]["intensity"]
        self.assert_rejected_without_output(m, "missing intensity")

    def test_missing_evidence_association(self):
        m = self.meta()
        m["records"] = [self.record(run_id="no-such-run")]
        self.assert_rejected_without_output(m, "record names an unknown run")

    def test_structure_catches_what_semantics_assumed(self):
        """The reviewer's counterexample: a Pass record on an existing run at E0 with no
        artefact. The semantic layer alone does not reject it; the full check does."""
        report = qp_report.assemble(self.meta(), self.scan, [self.probe])
        rec = [r for r in report["records"] if r["kind"] == "probe"][0]
        rec["level"] = "E0"
        del rec["artefact"]
        self.assertEqual(qp_contract.check(report)[1], [])
        self.assertTrue(qp_contract.full_check(report)[1])

    def test_render_refuses_invalid_report(self):
        good = qp_report.assemble(self.meta(), self.scan, [self.probe])
        bad = copy.deepcopy(good)
        bad["records"].append(self.record(level="E0"))
        p = subprocess.run([sys.executable, SCRIPT, "render", self.write("bad.json", bad)],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(p.returncode, 1)
        self.assertEqual(p.stdout, b"")

    def test_invalid_probe_input_rejected(self):
        broken = copy.deepcopy(self.probe)
        broken["offers"][1]["outcome"] = "authenticated-ish"
        args = [sys.executable, SCRIPT, "assemble", "--meta", self.write("meta.json", self.meta()),
                "--probe", self.write("p.json", broken)]
        p = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(p.returncode, 1)
        self.assertEqual(p.stdout, b"")


class StdlibValidatorParity(unittest.TestCase):  # noqa: D101
    """The standard-library structural check agrees with the jsonschema package on every
    contract example (the frozen schemas are bundled byte-identical in the skill)."""

    def test_bundled_schemas_identical(self):
        bundled = os.path.join(os.path.dirname(os.path.dirname(S.SCANNER)), "references", "schemas")
        for n in qp_contract.SCHEMA_NAMES:
            with open(os.path.join(bundled, n + ".schema.json"), "rb") as a, \
                    open(os.path.join(ig.SCHEMAS, n + ".schema.json"), "rb") as b:
                self.assertEqual(a.read().replace(b"\r\n", b"\n"), b.read().replace(b"\r\n", b"\n"), n)

    def test_examples(self):
        with open(os.path.join(ig.SCHEMAS, "examples", "invalid", "EXPECTED.json")) as fh:
            expected = json.load(fh)
        for path in sorted(glob.glob(os.path.join(ig.SCHEMAS, "examples", "*", "*.json"))):
            name = os.path.basename(path)
            if name == "EXPECTED.json":
                continue
            with open(path, encoding="utf-8") as fh:
                doc = json.load(fh)
            errs = qp_contract.structural_errors(doc)
            if "/valid/" in path.replace(os.sep, "/"):
                self.assertEqual(errs, [], name)
            else:
                rules = expected[name] if isinstance(expected[name], list) else [expected[name]]
                if any("SCHEMA" in r for r in rules):
                    self.assertTrue(errs, name)

    def test_agrees_with_jsonschema_when_installed(self):
        try:
            import jsonschema  # noqa: F401
        except ImportError:
            self.skipTest("jsonschema not installed (covered in the contract CI job)")
        for path in sorted(glob.glob(os.path.join(ig.SCHEMAS, "examples", "*", "*.json"))):
            if path.endswith("EXPECTED.json"):
                continue
            with open(path, encoding="utf-8") as fh:
                doc = json.load(fh)
            k = qp_contract.kind_of(doc)
            self.assertEqual(bool(qp_contract.structural_errors(doc, k)),
                             bool(qp_contract.schema_errors(ig.SCHEMAS, doc, k)), path)


    def test_mutations_agree_with_jsonschema(self):
        """Seeded mutation check: delete or retype fields of every valid example and of the
        golden report; the two validators must agree. The stdlib check is stricter only on
        date-time and uri formats (jsonschema skips those without optional packages)."""
        try:
            import jsonschema  # noqa: F401
        except ImportError:
            self.skipTest("jsonschema not installed (covered in the contract CI job)")
        import random
        rnd = random.Random(20261211)
        docs = sorted(glob.glob(os.path.join(ig.SCHEMAS, "examples", "valid", "*.json")))
        docs.append(os.path.join(S.HERE, "golden", "quantum-preflight-report.json"))
        schemas = qp_contract.load_schemas(ig.SCHEMAS)
        n = 0
        for path in docs:
            with open(path, encoding="utf-8") as fh:
                base = json.load(fh)
            kind = qp_contract.kind_of(base)
            paths = list(_paths(base))[1:]
            for p in rnd.sample(paths, min(15, len(paths))):
                for how in ("del", None, "x", 7, True, -1, [], {}):
                    d = _mutate(base, p, how)
                    if qp_contract.kind_of(d) != kind:
                        continue
                    mine = qp_contract.structural_errors(d, kind, schemas)
                    theirs = qp_contract.schema_errors(ig.SCHEMAS, d, kind)
                    n += 1
                    if mine and not theirs and all("date-time" in e or "uri" in e for e in mine):
                        continue
                    self.assertEqual(bool(mine), bool(theirs), (os.path.basename(path), p, how, mine[:2], theirs[:2]))
        self.assertGreater(n, 1000)


def _paths(node, prefix=()):
    yield prefix
    if isinstance(node, dict):
        for k, v in node.items():
            yield from _paths(v, prefix + (k,))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from _paths(v, prefix + (i,))


def _mutate(doc, path, how):
    d = copy.deepcopy(doc)
    parent = d
    for k in path[:-1]:
        parent = parent[k]
    if how == "del":
        if isinstance(parent, dict):
            del parent[path[-1]]
        else:
            parent.pop(path[-1])
    else:
        parent[path[-1]] = copy.deepcopy(how)
    return d


class R10Consistency(Base):
    def assemble_errors(self, meta, probes=None):
        try:
            report = qp_report.assemble(meta, self.scan, probes if probes is not None else [self.probe])
        except ValueError as exc:
            return [str(exc)]
        return qp_contract.full_check(report)[1]

    def test_meta_cannot_add_probe_record(self):
        m = self.meta()
        m["records"] = [self.record(record_id="rec-dup", kind="probe", run_id=self.rid, result="Pass",
                                    level="E1", artefact="probe:x")]
        self.assertTrue(self.assemble_errors(m))

    def test_meta_cannot_override_probe_aggregate(self):
        """A probe run whose policy is not met (exit 1) yields a Fail record; changing that
        record to Pass is rejected (SR-V3)."""
        with open(os.path.join(ig.SCHEMAS, "examples", "valid", "probe-indeterminate-with-peer-exit1.json"),
                  encoding="utf-8") as fh:
            failing = json.load(fh)
        self.assertEqual(qp_contract.full_check(failing)[1], [])
        report = qp_report.assemble(ig.meta([failing["run"]["run_id"]]), self.scan, [failing])
        self.assertEqual(qp_contract.full_check(report)[1], [])
        rec = [r for r in report["records"] if r["kind"] == "probe"][0]
        self.assertEqual(rec["result"], "Fail")
        rec["result"] = "Pass"
        rec.pop("reason", None)
        self.assertTrue([e for e in qp_contract.full_check(report)[1] if "SR-V3" in e])

    def test_altered_probe_document_rejected(self):
        altered = copy.deepcopy(self.probe)
        altered["aggregate"]["satisfied"] = False  # no longer matches its own offers and exit code
        self.assertTrue(self.assemble_errors(self.meta(), [altered]))

    def test_approval_used_for_wrong_kind(self):
        m = self.meta()
        m["records"] = [self.record(record_id="rec-t", result="Fail", reason="2 tests failed", artefact="t.txt")]
        m["approvals"].append({"id": "ap-cmd", "class": "probe", "scope": {"target": "localhost:8443"}, "session": "s1",
                               "granted": T, "single_use": True, "state": "used",
                               "used_by": {"kind": "record", "id": "rec-t"}})
        self.assertTrue([e for e in self.assemble_errors(m) if "SR-V8" in e])

    def test_change_set_approval_cannot_authorise_a_probe(self):
        m = self.meta()
        m["approvals"][0]["class"] = "change_set"
        m["approvals"][0]["scope"] = {"paths": [{"path": "src/a.py"}]}
        self.assertTrue(self.assemble_errors(m))

    def test_stale_and_replayed_approval(self):
        m = self.meta()
        m["approvals"][0]["state"] = "lapsed"
        self.assertTrue(self.assemble_errors(m))
        m = self.meta()
        m["approvals"].append(dict(m["approvals"][0], id="ap-replay"))
        self.assertTrue(self.assemble_errors(m))

    def test_independence_claim_needs_identity(self):
        m = self.meta()
        m["records"] = [self.record(result="Fail", reason="checked", independence="separate_session",
                                    verifier={"role": "verifier", "session": "s1"})]
        self.assertTrue([e for e in self.assemble_errors(m) if "SR-V4" in e])

    def test_meta_observed_findings_still_dropped_and_annotations_limited(self):
        m = self.meta()
        m["findings"] = [{"id": "f-meta", "rule": "weak-hash-md5", "severity": "critical", "category": "x",
                          "title": "t", "path": "a.py", "line": 1, "snippet": "s", "advice": "a", "source": "observed",
                          "run_id": self.scan["runs"][0]["run_id"]}]
        report = qp_report.assemble(m, self.scan, [self.probe])
        self.assertNotIn("f-meta", [f["id"] for f in report["findings"]])


if __name__ == "__main__":
    unittest.main()
