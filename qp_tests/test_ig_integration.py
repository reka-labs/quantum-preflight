"""Integration gate (IG): scanner and probe evidence combined into one assessment report.

Checks shared evidence contracts, combined privacy and redaction, consistent
provenance, coverage accounting, the unchanged legacy JSON envelope, and that no
evidence is lost between components. Prepared with AI assistance.
"""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import _support as S

sys.path.insert(0, os.path.dirname(S.SCANNER))
import pqc_scan  # noqa: E402
import qp_contract  # noqa: E402
import qp_report  # noqa: E402

FAKE = os.path.join(S.HERE, "m3", "fake_openssl.sh")
BASH = shutil.which("bash")
SCHEMAS = os.path.join(S.REPO, "docs", "spec", "schemas")
EXAMPLE_PROBE = os.path.join(SCHEMAS, "examples", "valid", "probe-transitional-pass.json")
CANARIES = ("Zq9Ks1canaryIG", "igsecretvalue")
T = "2026-12-11T09:00:00Z"


def meta(probe_run_ids):
    return {
        "session": "s1",
        "assessment": {"mode": "assess", "intensity": "standard",
                       "policy_snapshot": {"registry_version": "2026.12", "reviewed": "2026-12-11"},
                       "limitations": ["Pattern-based detection"],
                       "protections": {"enforced": ["scanner read-only"], "advisory": ["approvals"]}, "risks": []},
        "capabilities": [{"flag": "read_repo", "state": "available", "scope": "repository root",
                          "evidence": "listed the root", "time": T},
                         {"flag": "network", "state": "permitted", "scope": "localhost:8443",
                          "evidence": "user authorised the target", "time": T}],
        "approvals": [{"id": "ap-%d" % i, "class": "probe", "scope": {"target": "localhost:8443"}, "session": "s1",
                       "granted": T, "single_use": True, "state": "used", "used_by": {"kind": "run", "id": rid}}
                      for i, rid in enumerate(probe_run_ids)],
        "probe_approvals": {rid: "ap-%d" % i for i, rid in enumerate(probe_run_ids)},
    }


class Gate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = tempfile.mkdtemp(prefix="qp-ig-")
        cls.root = os.path.join(cls.d, "project")
        shutil.copytree(S.CORPUS, cls.root)
        with open(os.path.join(cls.root, "rules", "leaky.py"), "w", encoding="utf-8") as fh:
            fh.write('API_KEY = "Zq9Ks1canaryIG"  # md5 token\npassword = igsecretvalue  # sha1\n')
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            pqc_scan.main([cls.root, "--format", "json-v2"])
        cls.scan = json.loads(out.getvalue())
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            pqc_scan.main([cls.root, "--format", "json"])
        cls.legacy = json.loads(out.getvalue())
        if os.name != "nt" and BASH:
            ca = os.path.join(cls.d, "ca.pem")
            with open(ca, "w") as fh:
                fh.write("-----BEGIN CERTIFICATE-----\nMIIBsynthetic\n-----END CERTIFICATE-----\n")
            env = dict(os.environ, OPENSSL=FAKE)
            p = subprocess.run([BASH, S.PROBE, "localhost:8443", "--ca-file", ca, "--format", "json"],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
            cls.probe = json.loads(p.stdout.decode())
            cls.probe_source = "live probe with a test OpenSSL stand-in"
        else:
            with open(EXAMPLE_PROBE, encoding="utf-8") as fh:
                cls.probe = json.load(fh)
            cls.probe_source = "contract example (no Bash on this platform)"
        cls.report = qp_report.assemble(meta([cls.probe["run"]["run_id"]]), cls.scan, [cls.probe])
        cls.text = json.dumps(cls.report)
        cls.md = qp_report.render(cls.report)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d, True)

    def test_shared_contract(self):
        self.assertEqual(qp_contract.check(self.report, canaries=CANARIES)[1], [])
        try:
            self.assertEqual(qp_contract.schema_errors(SCHEMAS, self.report, "json-v2"), [])
        except ImportError:
            pass

    def test_no_evidence_lost(self):
        self.assertEqual(self.report["findings"], self.scan["findings"])
        self.assertEqual(self.report["coverage"], self.scan["coverage"])
        self.assertEqual(self.report["suppressions"], self.scan["suppressions"])
        self.assertEqual(self.report["runs"][0], self.scan["runs"][0])
        self.assertEqual(self.report["runs"][1]["probe_result"], self.probe)
        self.assertIn(self.scan["records"][0], self.report["records"])
        self.assertEqual(len([r for r in self.report["records"] if r["kind"] == "probe"]), 1)

    def test_consistent_provenance(self):
        prov = self.report["runs"][0]["provenance"]
        self.assertEqual(prov["content_digest"], self.scan["runs"][0]["provenance"]["content_digest"])
        self.assertEqual(self.report["runs"][1]["probe_result"]["trust"], self.probe["trust"])
        self.assertEqual(len({r["run_id"] for r in self.report["runs"]}), 2)

    def test_coverage_accounting(self):
        cov = self.report["coverage"]
        self.assertEqual(sum(cov["counts"].values()), len(cov["entries"]))
        self.assertIn("Status: **complete**", self.md)

    def test_combined_privacy_and_redaction(self):
        for c in CANARIES:
            self.assertNotIn(c, self.text)
            self.assertNotIn(c, self.md)
        for secret_path in (self.d, os.path.realpath(self.d)):
            self.assertNotIn(secret_path, self.text)
            self.assertNotIn(secret_path, self.md)

    def test_legacy_envelope_unchanged(self):
        self.assertEqual(list(self.legacy), ["version", "root", "stats", "summary", "findings"])
        self.assertEqual(self.legacy["findings"], [{k: f[k] for k in ("rule", "severity", "category", "title", "path",
                                                                     "line", "snippet", "advice")}
                                                   for f in self.scan["findings"]])

    def test_probe_only_and_chat_only(self):
        r = qp_report.assemble(meta([self.probe["run"]["run_id"]]), None, [self.probe])
        self.assertEqual(qp_contract.check(r)[1], [])
        self.assertEqual(r["coverage"]["status"], "not_examined")
        m = meta([])
        m["assessment"]["mode"] = "learn"
        m["assessment"]["policy_snapshot"] = {"registry_version": None, "reviewed": None, "unavailable_reason": "chat only"}
        r = qp_report.assemble(m, None, [])
        self.assertEqual(qp_contract.check(r)[1], [])

    def test_invalid_combinations_rejected(self):
        m = meta([self.probe["run"]["run_id"]])
        m["probe_approvals"] = {}
        r = qp_report.assemble(m, self.scan, [self.probe])
        self.assertTrue(any(e.startswith("SR-V8") for e in qp_contract.check(r)[1]))
        err = dict(self.probe, status="error")
        with self.assertRaises(ValueError):
            qp_report.assemble(m, self.scan, [err])

    def test_cli_round_trip(self):
        paths = {}
        for name, doc in (("meta", meta([self.probe["run"]["run_id"]])), ("scan", self.scan), ("probe", self.probe)):
            paths[name] = os.path.join(self.d, name + ".json")
            with open(paths[name], "w", encoding="utf-8") as fh:
                json.dump(doc, fh)
        out = os.path.join(self.d, "report.json")
        script = os.path.join(os.path.dirname(S.SCANNER), "qp_report.py")
        p = subprocess.run([sys.executable, script, "assemble", "--meta", paths["meta"], "--scan", paths["scan"],
                            "--probe", paths["probe"], "--out", out], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(p.returncode, 0, p.stderr)
        p = subprocess.run([sys.executable, script, "render", out], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn(b"### TLS checks", p.stdout)


if __name__ == "__main__":
    unittest.main()
