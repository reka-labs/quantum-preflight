#!/usr/bin/env python3
"""Regenerate the contract examples in docs/spec/schemas/examples/.

Each invalid example breaks exactly one rule. EXPECTED.json records that
rule, and tools/check_contract_examples.py asserts every invalid example is
rejected for that reason and every valid example passes. Synthetic data only.

Prepared with AI assistance.
"""
import copy
import json
import os
import shutil
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "spec", "schemas", "examples")
T = "2026-12-11T09:00:00Z"
D = "sha256:" + "a" * 64
D2 = "sha256:" + "b" * 64
ZERO = dict.fromkeys(["examined", "header_inspected", "skipped", "suppressed", "unreadable",
                      "link_not_followed", "excluded_subtree"], 0)

FINDING = {"rule": "rsa-encryption", "severity": "high", "category": "key-exchange", "title": "RSA encryption",
           "path": "src/crypto.py", "line": 12, "snippet": "cipher = PKCS1_OAEP.new(key)",
           "advice": "Migrate to hybrid ML-KEM.", "id": "f-1", "run_id": "r-scan-1", "confidence": "high",
           "source": "observed"}
SUMMARY = {"critical": 0, "high": 1, "medium": 0, "low": 0, "info": 0}
ENTRIES = [
    {"path": "src/crypto.py", "class": "examined"},
    {"path": "src/app.py", "class": "examined"},
    {"path": "keys/server.pem", "class": "header_inspected"},
    {"path": "assets/logo.png", "class": "skipped", "reason": "binary"},
    {"path": "vendor/legacy.py", "class": "suppressed", "reason": ".pqcignore"},
    {"path": "docs/link-out", "class": "link_not_followed", "reason": "target outside scan root"},
    {"path": "node_modules", "class": "excluded_subtree", "reason": "vendor directory"},
]


def counts(entries):
    c = dict(ZERO)
    for e in entries:
        c[e["class"]] += 1
    return c


COVERAGE = {"status": "complete", "counts": counts(ENTRIES), "changed_during_scan": False, "entries": ENTRIES}
SCANRUN = {"run_id": "r-scan-1", "kind": "scanner", "tool": {"name": "pqc_scan", "version": "2.0.0"}, "time": T,
           "parameters": ["--format", "json-v2"],
           "provenance": {"vcs": "git", "revision": "abc1234", "dirty": False, "content_digest": D,
                          "config_inputs": [{"kind": "implicit_ignore", "digest": D}]}}
SCANREC = {"record_id": "rec-scan", "kind": "scan", "check": "scanner run", "run_id": "r-scan-1", "time": T,
           "level": "E1", "proves": "component", "maker": {"role": "scout", "session": "s1"},
           "independence": "none", "result": "Pass", "artefact": "reports/scan.json"}
SCANNER = {"schema_version": "2.0", "profile": "scanner", "runs": [SCANRUN], "coverage": COVERAGE,
           "suppressions": [{"scope": "vendor/legacy.py", "source": "pqcignore", "owner": "unknown", "expiry": "unknown"}],
           "findings": [FINDING], "summary": SUMMARY, "records": [SCANREC]}

AUTH_H = dict(tls_version="TLSv1.3", negotiated_group="X25519MLKEM768", chain_verified=True, identity_verified=True)
AUTH_C = dict(tls_version="TLSv1.3", negotiated_group="X25519", chain_verified=True, identity_verified=True)
GROUPS = {"default": "", "hybrid_only": "X25519MLKEM768", "classical_only": "X25519:P-256",
          "p384_hybrid": "SecP384r1MLKEM1024"}


def offer(name, outcome, peer, **k):
    o = {"offer": name, "primary": name != "p384_hybrid", "groups_offered": GROUPS[name], "outcome": outcome,
         "peer_response": peer}
    o.update(k)
    return o


def probe(run_id, offers, agg, trust=None, policy="transitional"):
    return {"schema_version": "1.0", "run": {"run_id": run_id, "tool_version": "2.0.0", "time": T},
            "status": "completed", "target": {"host": "localhost", "port": 8443}, "openssl_version": "OpenSSL 3.5.4",
            "trust": trust or {"kind": "ca_file", "digest": D}, "policy": policy, "offers": offers, "aggregate": agg}


P384_NOT_RUN = offer("p384_hybrid", "not_run", "no", reason="not selected")
PROBE_PASS = probe("r-probe-1", [offer("default", "authenticated", "yes", **AUTH_H),
                                 offer("hybrid_only", "authenticated", "yes", **AUTH_H),
                                 offer("classical_only", "authenticated", "yes", **AUTH_C), P384_NOT_RUN],
                   {"satisfied": True, "exit_code": 0, "primary_reached": "yes", "reasons": []})
PROBE_EXIT3 = probe("r-probe-3", [offer("default", "transport_failure", "no", reason="connection timed out"),
                                  offer("hybrid_only", "indeterminate", "unknown", reason="no parseable output"),
                                  offer("classical_only", "transport_failure", "no", reason="connection timed out"),
                                  offer("p384_hybrid", "authenticated", "yes", tls_version="TLSv1.3",
                                        negotiated_group="SecP384r1MLKEM1024", chain_verified=True,
                                        identity_verified=True)],
                    {"satisfied": False, "exit_code": 3, "primary_reached": "no",
                     "reasons": ["hybrid: no conclusive result", "classical: transport failure"]}, trust={"kind": "system"})
PROBE_EXIT1 = copy.deepcopy(PROBE_EXIT3)
PROBE_EXIT1["run"]["run_id"] = "r-probe-4"
PROBE_EXIT1["offers"][1] = offer("hybrid_only", "indeterminate", "yes", reason="peer alert not attributable to the tested offer")
PROBE_EXIT1["aggregate"] = {"satisfied": False, "exit_code": 1, "primary_reached": "yes",
                            "reasons": ["hybrid: indeterminate with peer response", "classical: transport failure"]}
PROBE_DEFAULT_TIMEOUT = probe("r-probe-5", [offer("default", "transport_failure", "no", reason="timed out"),
                                            offer("hybrid_only", "authenticated", "yes", **AUTH_H),
                                            offer("classical_only", "authenticated", "yes", tls_version="TLSv1.2",
                                                  negotiated_group="P-256", chain_verified=True, identity_verified=True),
                                            P384_NOT_RUN],
                              {"satisfied": True, "exit_code": 0, "primary_reached": "yes", "reasons": []})
PROBE_STRICT = probe("r-probe-6", [offer("default", "authenticated", "yes", **AUTH_H),
                                   offer("hybrid_only", "authenticated", "yes", **AUTH_H),
                                   offer("classical_only", "negotiation_refused", "yes", reason="peer handshake_failure alert to the tested ClientHello"),
                                   P384_NOT_RUN],
                     {"satisfied": True, "exit_code": 0, "primary_reached": "yes", "reasons": []}, policy="strict")
PROBE_UNEXPECTED = probe("r-probe-7", [offer("default", "authenticated", "yes", **AUTH_H),
                                       offer("hybrid_only", "indeterminate", "yes", reason="unexpected group: SecP256r1MLKEM768",
                                             tls_version="TLSv1.3", negotiated_group="SecP256r1MLKEM768",
                                             chain_verified=True, identity_verified=True),
                                       offer("classical_only", "authenticated", "yes", **AUTH_C), P384_NOT_RUN],
                         {"satisfied": False, "exit_code": 1, "primary_reached": "yes",
                          "reasons": ["hybrid: unexpected group SecP256r1MLKEM768"]})
PROBE_DEADLINE = probe("r-probe-8", [offer("default", "authenticated", "yes", **AUTH_H),
                                     offer("hybrid_only", "authenticated", "yes", **AUTH_H),
                                     offer("classical_only", "not_run", "no", reason="total deadline of 90 s reached"),
                                     P384_NOT_RUN],
                       {"satisfied": False, "exit_code": 1, "primary_reached": "yes",
                        "reasons": ["classical: not run before the total deadline"]})


def perr(reason, trust, run_id="r-probe-2"):
    return {"schema_version": "1.0", "run": {"run_id": run_id, "tool_version": "2.0.0", "time": T}, "status": "error",
            "error": {"kind": "preflight", "reason": reason}, "target": None, "openssl_version": None,
            "trust": trust, "policy": "transitional",
            "offers": [offer(n, "not_run", "no", reason="preflight failed") for n in GROUPS],
            "aggregate": {"satisfied": False, "exit_code": 2, "primary_reached": "no", "reasons": ["preflight: " + reason]}}


CAPS = [{"flag": "read_repo", "state": "available", "scope": "repository root", "evidence": "listed root; read README.md", "time": T},
        {"flag": "run_commands", "state": "available", "scope": "bundled scanner", "evidence": "--version ran", "time": T},
        {"flag": "network", "state": "permitted", "scope": "localhost:8443", "evidence": "user authorised target", "time": T}]
ASSESS = {"mode": "migrate", "intensity": "standard",
          "policy_snapshot": {"registry_version": "2027.01", "reviewed": "2027-01-05"},
          "limitations": ["Pattern-based detection"], "protections": {"enforced": ["scanner read-only"], "advisory": ["approvals"]},
          "risks": [{"id": "risk-1", "owner_role": "platform lead", "decision": "accept", "reason": "vendor library pending",
                     "review_date": "2027-06-01", "accepted_by_person": "Named owner"}]}
PROBERUN = {"run_id": "r-probe-1", "kind": "probe", "tool": {"name": "check_tls", "version": "2.0.0"}, "time": T,
            "parameters": ["--policy", "transitional", "--ca-file", "<ca-file>"], "approval_id": "ap-probe",
            "probe_result": PROBE_PASS}
PROBEREC = {"record_id": "rec-probe", "kind": "probe", "check": "TLS policy transitional", "run_id": "r-probe-1",
            "time": T, "level": "E1", "proves": "environment", "maker": {"role": "scout", "session": "s1"},
            "independence": "none", "result": "Pass", "artefact": "reports/tls.json"}


def chrec(rid, kind, ind="none", verifier=None, result="Pass", rev="def5678", change="ch-1"):
    r = {"record_id": rid, "kind": kind, "check": kind + " for " + change, "run_id": "r-scan-1", "time": T,
         "level": "E1" if ind == "none" else "E2", "proves": "integration", "maker": {"role": "engineer", "session": "s1"},
         "independence": ind, "result": result, "artefact": "evidence/%s.log" % rid, "change_id": change,
         "evidence_revision": rev}
    if verifier:
        r["verifier"] = verifier
    if result != "Pass":
        r["reason"] = "regression in round-trip test"
    return r


CHANGE_C3 = {"change_id": "ch-1", "class": "C3", "session": "s1", "paths": ["src/crypto.py"], "approval_id": "ap-change",
             "pre_revision": "abc1234", "post_revision": "def5678", "status": "complete"}
CHANGE_C4 = {"change_id": "ch-2", "class": "C4", "session": "s1", "paths": ["deploy/rotate-keys.md"], "approval_id": None,
             "pre_revision": "abc1234", "post_revision": None, "status": "complete",
             "outcome": {"recorded_by_person": "Named operator", "result": "Pass", "time": T}}
COMBINED = {"schema_version": "2.0", "profile": "assessment", "runs": [SCANRUN, PROBERUN], "coverage": COVERAGE,
            "suppressions": SCANNER["suppressions"], "findings": [FINDING], "summary": SUMMARY,
            "records": [SCANREC, PROBEREC,
                        chrec("rec-t1", "test"),
                        chrec("rec-v1", "verification", "separate_session", {"role": "verifier", "session": "s2"}),
                        chrec("rec-rb1", "rollback"),
                        chrec("rec-hr1", "review", "qualified_human", {"role": "reviewer", "person": "Named reviewer"}),
                        chrec("rec-rb2", "rollback", rev="abc1234", change="ch-2"),
                        chrec("rec-hr2", "review", "qualified_human", {"role": "reviewer", "person": "Named reviewer"}, rev="abc1234", change="ch-2")],
            "changes": [CHANGE_C3, CHANGE_C4],
            "assessment": ASSESS, "capabilities": CAPS,
            "approvals": [{"id": "ap-probe", "class": "probe", "scope": {"target": "localhost:8443"}, "session": "s1",
                           "granted": T, "single_use": True, "state": "used", "used_by": {"kind": "run", "id": "r-probe-1"}},
                          {"id": "ap-scratch", "class": "scratch", "scope": {"directory": "<scratch>"}, "session": "s1",
                           "granted": T, "single_use": False, "state": "granted"},
                          {"id": "ap-change", "class": "change_set", "scope": {"paths": [{"path": "src/crypto.py", "op": "modify"}]},
                           "session": "s1", "revision": "abc1234", "granted": T, "single_use": True, "state": "used",
                           "used_by": {"kind": "change", "id": "ch-1"}},
                          {"id": "ap-lapsed", "class": "command", "scope": {"command": "make test", "cwd": "."}, "session": "s0",
                           "revision": "0000000", "granted": T, "single_use": True, "state": "lapsed"}]}
CHAT = {"schema_version": "2.0", "profile": "assessment", "runs": [],
        "coverage": {"status": "not_examined", "counts": dict(ZERO), "changed_during_scan": False},
        "suppressions": [], "findings": [dict({k: v for k, v in FINDING.items() if k != "run_id"},
                                              id="f-u1", source="user-reported", confidence="low")],
        "summary": SUMMARY, "records": [],
        "assessment": dict(ASSESS, mode="learn", intensity="quick", risks=[],
                           policy_snapshot={"registry_version": None, "reviewed": None,
                                            "unavailable_reason": "registry not available in this host"}),
        "capabilities": [{"flag": "read_repo", "state": "unsupported", "scope": "none", "evidence": "chat only", "time": T}]}
PROBE_ONLY = {"schema_version": "2.0", "profile": "assessment", "runs": [PROBERUN],
              "coverage": {"status": "not_examined", "counts": dict(ZERO), "changed_during_scan": False},
              "suppressions": [], "findings": [], "summary": dict.fromkeys(SUMMARY, 0), "records": [PROBEREC],
              "assessment": dict(ASSESS, mode="assess", risks=[]), "capabilities": CAPS,
              "approvals": [COMBINED["approvals"][0]]}
PARTIAL = copy.deepcopy(SCANNER)
PARTIAL["coverage"]["entries"].append({"path": "src/locked.py", "class": "unreadable", "reason": "permission denied"})
PARTIAL["coverage"]["counts"] = counts(PARTIAL["coverage"]["entries"])
PARTIAL["coverage"]["status"] = "partial"
REGISTRY = {"registry_version": "2027.01", "reviewed": "2027-01-05",
            "entries": [{"id": "example-entry", "issuer": "NIST", "title": "Illustrative entry (contract example only)",
                         "version_or_date": "October 2026", "url": "https://example.org/policy-source", "section": "4.1",
                         "requirement": "Illustrative requirement text", "applies_to": "Illustrative scope",
                         "retrieved": "2026-12-10", "review_by": "2027-06-10", "status": "current"}]}

VALID = {
    "scanner-only.json": SCANNER, "scanner-partial-unreadable.json": PARTIAL,
    "combined-assessment.json": COMBINED, "chat-only-assessment.json": CHAT, "probe-only-assessment.json": PROBE_ONLY,
    "probe-transitional-pass.json": PROBE_PASS, "probe-default-timeout-transitional-pass.json": PROBE_DEFAULT_TIMEOUT,
    "probe-strict-pass.json": PROBE_STRICT, "probe-no-conclusive-primary-exit3.json": PROBE_EXIT3,
    "probe-indeterminate-with-peer-exit1.json": PROBE_EXIT1, "probe-unexpected-hybrid-group-exit1.json": PROBE_UNEXPECTED,
    "probe-total-deadline-exit1.json": PROBE_DEADLINE,
    "probe-preflight-error-openssl.json": perr("OpenSSL older than 3.5", {"kind": "system"}),
    "probe-preflight-error-ca-missing.json": perr("CA file not found", {"kind": "ca_file", "digest": None}),
    "probe-preflight-error-ca-invalid.json": perr("CA file contains no valid certificate", {"kind": "ca_file", "digest": D}),
    "policy-registry.json": REGISTRY,
}


def mut(base, fn):
    d = copy.deepcopy(base)
    fn(d)
    return d


def setp(path, value):
    def f(d):
        cur = d
        for k in path[:-1]:
            cur = cur[k]
        cur[path[-1]] = value
    return f


def delp(path):
    def f(d):
        cur = d
        for k in path[:-1]:
            cur = cur[k]
        del cur[path[-1]]
    return f


def chain(*fns):
    def f(d):
        for g in fns:
            g(d)
    return f


INVALID = {
    # Structural (schema) cases kept from v0.2.
    "v2-observed-finding-without-run.json": (SCANNER, delp(["findings", 0, "run_id"]), "SCHEMA"),
    "v2-pass-at-E0.json": (SCANNER, setp(["records", 0, "level"], "E0"), "SCHEMA"),
    "v2-pass-without-artefact.json": (SCANNER, delp(["records", 0, "artefact"]), "SCHEMA"),
    "v2-E3-in-core.json": (SCANNER, setp(["records", 0, "level"], "E3"), "SCHEMA"),
    "v2-human-review-without-person.json": (COMBINED, delp(["records", 5, "verifier", "person"]), "SCHEMA"),
    "v2-separate-session-without-session.json": (COMBINED, setp(["records", 3, "verifier"], {"role": "verifier"}), "SCHEMA"),
    "v2-change-set-without-revision.json": (COMBINED, delp(["approvals", 2, "revision"]), "SCHEMA"),
    "v2-empty-change-set.json": (COMBINED, setp(["approvals", 2, "scope"], {"paths": []}), "SCHEMA"),
    "v2-scratch-marked-single-use.json": (COMBINED, setp(["approvals", 1, "single_use"], True), "SCHEMA"),
    "v2-approval-without-session.json": (COMBINED, delp(["approvals", 0, "session"]), "SCHEMA"),
    "v2-used-approval-without-use.json": (COMBINED, delp(["approvals", 0, "used_by"]), "SCHEMA"),
    "v2-scanner-profile-with-assessment.json": (SCANNER, setp(["assessment"], ASSESS), "SCHEMA"),
    "v2-assessment-without-intensity.json": (COMBINED, delp(["assessment", "intensity"]), "SCHEMA"),
    "v2-core-assured-intensity.json": (COMBINED, setp(["assessment", "intensity"], "assured"), "SCHEMA"),
    "v2-chat-only-claims-complete.json": (CHAT, setp(["coverage", "status"], "complete"), "SCHEMA"),
    "v2-chat-only-observed-finding.json": (CHAT, chain(setp(["findings", 0, "source"], "observed"), setp(["findings", 0, "run_id"], "r-x")), "SCHEMA"),
    "v2-risk-accepted-without-person.json": (COMBINED, delp(["assessment", "risks", 0, "accepted_by_person"]), "SCHEMA"),
    "v2-limit-reached-but-complete.json": (SCANNER, setp(["coverage", "limits_reached"], ["max_entries"]), "SCHEMA"),
    "v2-unreadable-but-complete.json": (PARTIAL, setp(["coverage", "status"], "complete"), "SCHEMA"),
    "v2-scanner-run-without-ledger.json": (SCANNER, delp(["coverage", "entries"]), "SCHEMA"),
    "v2-missing-ledger-count-key.json": (SCANNER, delp(["coverage", "counts", "header_inspected"]), "SCHEMA"),
    "v2-two-scanner-runs.json": (COMBINED, lambda d: d["runs"].append(dict(copy.deepcopy(SCANRUN), run_id="r-scan-2")), "SCHEMA"),
    "v2-unavailable-vcs-with-revision.json": (SCANNER, setp(["runs", 0, "provenance", "vcs"], "unavailable"), "SCHEMA"),
    "v2-c4-complete-without-outcome.json": (COMBINED, delp(["changes", 1, "outcome"]), "SCHEMA"),
    "v2-c4-with-approval.json": (COMBINED, setp(["changes", 1, "approval_id"], "ap-change"), "SCHEMA"),
    "v2-policy-unavailable-without-reason.json": (CHAT, delp(["assessment", "policy_snapshot", "unavailable_reason"]), "SCHEMA"),
    "v2-probe-run-without-approval.json": (COMBINED, delp(["runs", 1, "approval_id"]), "SCHEMA"),
    # Semantic cases (W01, W02).
    "v2-duplicate-run-id.json": (COMBINED, setp(["runs", 1, "run_id"], "r-scan-1"), "SR-V1"),
    "v2-duplicate-record-id.json": (COMBINED, setp(["records", 1, "record_id"], "rec-scan"), "SR-V1"),
    "v2-observed-finding-null-digest.json": (SCANNER, setp(["runs", 0, "provenance", "content_digest"], None), "SR-V2"),
    "v2-observed-finding-unknown-run.json": (SCANNER, setp(["findings", 0, "run_id"], "r-missing"), "SR-V2"),
    "v2-probe-record-on-scanner-run.json": (COMBINED, setp(["records", 1, "run_id"], "r-scan-1"), "SR-V3"),
    "v2-separate-session-same-as-maker.json": (COMBINED, setp(["records", 3, "verifier", "session"], "s1"), "SR-V4"),
    "v2-same-session-same-role.json": (COMBINED, chain(setp(["records", 3, "independence"], "separate_role_same_session"),
                                                       setp(["records", 3, "verifier"], {"role": "engineer", "session": "s1"})), "SR-V4"),
    "v2-summary-mismatch.json": (SCANNER, setp(["summary", "high"], 2), "SR-V5"),
    "v2-ledger-count-mismatch.json": (SCANNER, setp(["coverage", "counts", "examined"], 3), "SR-V6"),
    "v2-partial-without-cause.json": (SCANNER, setp(["coverage", "status"], "partial"), "SR-V6"),
    "v2-embedded-probe-identity-mismatch.json": (COMBINED, setp(["runs", 1, "probe_result", "run", "run_id"], "r-probe-other"), "SR-V7"),
    "v2-embedded-probe-wrong-aggregate.json": (COMBINED, setp(["runs", 1, "probe_result", "offers", 1],
                                                              offer("hybrid_only", "not_run", "no", reason="skipped")), "SR-T4"),
    "v2-approval-replayed.json": (COMBINED, lambda d: d["approvals"].append(dict(copy.deepcopy(d["approvals"][2]), id="ap-change-2")), "SR-V8"),
    "v2-approval-stale-revision.json": (COMBINED, setp(["approvals", 2, "revision"], "9999999"), "SR-V8"),
    "v2-approval-path-out-of-scope.json": (COMBINED, setp(["changes", 0, "paths"], ["src/crypto.py", "src/other.py"]), "SR-V8"),
    "v2-approval-other-session.json": (COMBINED, setp(["approvals", 2, "session"], "s9"), "SR-V8"),
    "v2-change-uses-lapsed-approval.json": (COMBINED, chain(setp(["changes", 0, "approval_id"], "ap-lapsed")), "SR-V8"),
    "v2-probe-target-out-of-scope.json": (COMBINED, setp(["approvals", 0, "scope", "target"], "example.org:443"), "SR-V8"),
    "v2-change-complete-without-test.json": (COMBINED, lambda d: d["records"].pop(2), "SR-V9"),
    "v2-change-evidence-other-revision.json": (COMBINED, setp(["records", 2, "evidence_revision"], "abc1234"), "SR-V9"),
    "v2-c3-complete-without-qualified-review.json": (COMBINED, setp(["records", 5, "independence"], "human"), "SR-V9"),
    "v2-change-complete-with-failing-test.json": (COMBINED, lambda d: d["records"].append(chrec("rec-t2", "test", result="Fail")), "SR-V9"),
    "v2-policy-unavailable-in-migrate.json": (COMBINED, setp(["assessment", "policy_snapshot"],
                                                             {"registry_version": None, "reviewed": None, "unavailable_reason": "offline"}), "SR-V10"),
    "v2-absolute-path-parameter.json": (SCANNER, setp(["runs", 0, "parameters"], ["/home/user/project"]), "SR-V12"),
    # Probe structural (W03) and semantic (W04) cases.
    "probe-authenticated-without-chain.json": (PROBE_PASS, delp(["offers", 1, "chain_verified"]), "SCHEMA"),
    "probe-authenticated-identity-false.json": (PROBE_PASS, setp(["offers", 1, "identity_verified"], False), "SCHEMA"),
    "probe-completed-ca-without-digest.json": (PROBE_PASS, setp(["trust", "digest"], None), "SCHEMA"),
    "probe-system-trust-with-digest.json": (PROBE_EXIT3, setp(["trust", "digest"], D2), "SCHEMA"),
    "probe-error-with-attempted-offer.json": (VALID["probe-preflight-error-ca-missing.json"],
                                              setp(["offers", 1], offer("hybrid_only", "transport_failure", "no", reason="x")), "SCHEMA"),
    "probe-error-with-exit3.json": (VALID["probe-preflight-error-openssl.json"], setp(["aggregate", "exit_code"], 3), "SCHEMA"),
    "probe-completed-with-required-unsupported.json": (PROBE_PASS, setp(["offers", 1], offer("hybrid_only", "unsupported_local", "no", reason="group unavailable")), "SCHEMA"),
    "probe-exit0-not-satisfied.json": (PROBE_PASS, setp(["aggregate", "satisfied"], False), "SCHEMA"),
    "probe-completed-without-target.json": (PROBE_PASS, setp(["target"], None), "SCHEMA"),
    "probe-missing-optional-record.json": (PROBE_PASS, lambda d: d["offers"].pop(), "SCHEMA"),
    "probe-wrong-offer-order.json": (PROBE_PASS, lambda d: d["offers"].insert(0, d["offers"].pop(1)), "SCHEMA"),
    "probe-trust-failure-without-peer.json": (PROBE_PASS, setp(["offers", 2], offer("classical_only", "trust_failure", "no", reason="chain")), "SCHEMA"),
    "probe-pass-with-hybrid-not-run.json": (PROBE_PASS, setp(["offers", 1], offer("hybrid_only", "not_run", "no", reason="total deadline of 90 s reached")), "SR-T4"),
    "probe-primary-not-run-without-deadline.json": (PROBE_DEADLINE, setp(["offers", 2, "reason"], "skipped"), "SR-T4"),
    "probe-hybrid-authenticated-wrong-group.json": (PROBE_PASS, setp(["offers", 1, "negotiated_group"], "SecP256r1MLKEM768"), ["SR-T2", "SR-T4"]),
    "probe-hybrid-authenticated-tls12.json": (PROBE_PASS, setp(["offers", 1, "tls_version"], "TLSv1.2"), ["SR-T2", "SR-T4"]),
    "probe-exit1-should-be-exit0.json": (PROBE_DEFAULT_TIMEOUT, setp(["aggregate"], {"satisfied": False, "exit_code": 1, "primary_reached": "yes", "reasons": ["default: timed out"]}), "SR-T4"),
    "probe-exit3-but-reached.json": (PROBE_EXIT1, setp(["aggregate"], {"satisfied": False, "exit_code": 3, "primary_reached": "no", "reasons": ["hybrid: x", "classical: y"]}), ["SR-T3", "SR-T4"]),
    "probe-strict-timeout-as-refusal.json": (PROBE_STRICT, setp(["offers", 2], offer("classical_only", "transport_failure", "no", reason="timed out")), "SR-T4"),
    "probe-reasons-out-of-order.json": (PROBE_EXIT1, setp(["aggregate", "reasons"], ["classical: transport failure", "hybrid: indeterminate"]), "SR-T4"),
    "probe-optional-offer-aggregated.json": (PROBE_EXIT3, setp(["aggregate"], {"satisfied": False, "exit_code": 1, "primary_reached": "yes", "reasons": ["hybrid: x", "classical: y"]}), ["SR-T3", "SR-T4"]),
    # Registry.
    "policy-entry-without-section.json": (REGISTRY, delp(["entries", 0, "section"]), "SCHEMA"),
    "policy-duplicate-id.json": (REGISTRY, lambda d: d["entries"].append(copy.deepcopy(d["entries"][0])), "SR-P1"),
    "policy-review-before-retrieved.json": (REGISTRY, setp(["entries", 0, "review_by"], "2026-01-01"), "SR-P2"),
    "policy-bare-not-applicable.json": (REGISTRY, setp(["entries", 0, "section"], "not applicable:"), "SR-P3"),
}


def write(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2)
        f.write("\n")


def main():
    for sub in ("valid", "invalid"):
        shutil.rmtree(os.path.join(ROOT, sub), ignore_errors=True)
        os.makedirs(os.path.join(ROOT, sub))
    for name, obj in VALID.items():
        write(os.path.join(ROOT, "valid", name), obj)
    expected = {}
    for name, (base, fn, rule) in INVALID.items():
        write(os.path.join(ROOT, "invalid", name), mut(base, fn))
        expected[name] = rule
    write(os.path.join(ROOT, "invalid", "EXPECTED.json"), expected)
    print("valid %d, invalid %d" % (len(VALID), len(INVALID)))


if __name__ == "__main__":
    sys.exit(main())
