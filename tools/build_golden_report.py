#!/usr/bin/env python3
"""Build the golden QUANTUM_SAFE.md and its machine record (WP4.3, AT-IF-REPORT).

The golden report describes the two disposable sample applications under samples/. It is
built from a real scanner run (json-v2), assessment data written for the fixture, and
`qp_report.py assemble` and `render` with the bundled policy registry as of a fixed date.
No TLS probe is included: no target was authorised for the fixture, and the report says
so instead of filling the gap. A test checks the golden files against the content oracle
in SPECIFICATION section 6.2 and against a fresh scan, so drift fails CI.

Usage: build_golden_report.py

Prepared with AI assistance.
"""
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SCRIPTS = os.path.join(REPO, "skills", "quantum-preflight", "scripts")
sys.path.insert(0, SCRIPTS)
import pqc_scan  # noqa: E402
import qp_report  # noqa: E402

OUT_DIR = os.path.join(REPO, "qp_tests", "golden")
AS_OF = "2026-12-11"
T = AS_OF + "T09:00:00Z"
SAMPLES = os.path.join(REPO, "samples")


def scan():
    """Scan a clean copy of the samples, so caches left by running their tests do not change the ledger."""
    with tempfile.TemporaryDirectory(prefix="qp-golden-") as tmp:
        root = os.path.join(tmp, "samples")
        shutil.copytree(SAMPLES, root, ignore=shutil.ignore_patterns("__pycache__", "node_modules", ".*", "*.pyc"))
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = pqc_scan.main([root, "--format", "json-v2"])
    if code != 0:
        raise SystemExit("scanner exited %d" % code)
    return json.loads(out.getvalue())


def annotations(doc):
    """Classification from the evidence actually available (R12). Data lifetime is unknown,
    no TLS peer was checked and no context was confirmed, so nothing is Q4/leave and a
    reference to a post-quantum algorithm is not treated as verified readiness:
    - AES-128 accepted on read for older records: not a practical quantum risk, but the
      lifetime is unknown and CNSA 2.0 requires AES-256; the code is agile (algorithm IDs,
      AES-256 writes, a staged re-encryption job): Q3, agile-wait.
    - TLS settings listing X25519MLKEM768 first: classical fallback remains and the
      deployment is Not run: Q3, agile-wait, citing the TLS hybrid group and ML-KEM entries.
    - ML-DSA-65 used alongside Ed25519: the classical signature remains for old verifiers:
      Q3, agile-wait, citing ML-DSA."""
    ann = {}
    for f in doc["findings"]:
        if f["rule"] == "aes-128":
            refs = ["nsa-cnsa-2-faq"]
        elif f["rule"] == "pq-present":
            refs = ["ietf-rfc-10024", "nist-fips-203"] if "tls" in f["path"] else ["nist-fips-204"]
        else:
            continue
        ann[f["id"]] = {"tier": "Q3", "owner": {"kind": "self"}, "disposition": "agile-wait", "policy_refs": refs}
    return ann


def meta(doc, registry):
    return {
        "session": "golden-s1",
        "assessment": {
            "mode": "assess", "intensity": "standard",
            "policy_snapshot": {"registry_version": registry["registry_version"], "reviewed": registry["reviewed"]},
            "limitations": [
                "Pattern-based detection: findings are references in code, not proof of runtime use.",
                "Test directories were excluded from the scan (scanner default); the sample tests were run separately.",
                "No TLS probe: no target was authorised for this fixture, so key exchange in deployment is Not run.",
                "Fixture only: the sample applications are disposable and hold no real keys or data.",
            ],
            "protections": {"enforced": ["scanner reads only inside the scan root", "scanner writes nothing"],
                            "advisory": ["approvals for change sets, commands and probes", "human-only actions"]},
            "risks": [],
        },
        "capabilities": [
            {"flag": "read_repo", "state": "available", "scope": "samples/", "evidence": "listed the directory", "time": T},
            {"flag": "run_commands", "state": "permitted", "scope": "bundled scanner only",
             "evidence": "pqc_scan.py --version ran", "time": T},
            {"flag": "network", "state": "denied", "scope": "no target named", "evidence": "no probe target was authorised",
             "time": T},
        ],
        "annotations": annotations(doc),
    }


MD = """# Post-quantum readiness status

_Last updated: {date} · Mode: assessment of the disposable sample applications (golden fixture)_

## Summary

- **Key exchange:** the Node sample's TLS settings list `X25519MLKEM768` first with `X25519` and `P-256` as classical fallback (`node-app/lib/tls-config.js:7`). Deployment: Not run, no probe target was authorised.
- **Data at rest:** both samples write AES-256-GCM envelopes and still read AES-128-GCM (`a128gcm`) for older records (`python-app/qp_sample/crypto.py:42`).
- **Signatures:** the Python sample signs with Ed25519 and ML-DSA-65 during the transition (`python-app/qp_sample/crypto.py:43`). The sample tests exercise both; no deployment was checked.
- **Broken-today fixes:** none found.
- **Agility:** every envelope carries a format version, algorithm ID and key ID; readers use an allowlist and unknown IDs fail closed.
- **Coverage:** {coverage} ({examined} files examined, {excluded} subtrees excluded by default).
- **Assessment:** mode assess, intensity standard, policy registry {registry} (reviewed {reviewed}).
- **What I could do here:** read `samples/` and run the bundled scanner; no network.

Not claimed: no deployment, certificate or peer was checked, and nothing here is a security review.

## Inventory

Data lifetime is unknown for every row (no owner was asked), so it is treated as long. Tiers follow QALIS section 6: none is Q0 (nothing is broken now) and none is Q4 (no context was confirmed).

| # | Location | What | Category | Lifetime | Exposure | Severity | Tier | Owner | Source | Decision | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|
{inventory}

## What changed

Nothing in this assessment: mode assess makes no changes. The samples were written with these patterns from the start.

Tests: Python sample 15 passed / 0 failed; Node sample 3 passed / 0 failed (run separately; see the M4 evidence).

## Still classical, and why

| What | Where | Why | Unblocked by |
|---|---|---|---|
| Ed25519 signatures alongside ML-DSA-65 | `python-app/qp_sample/crypto.py:43` | Old verifiers still need them during the transition | Every verifier accepting ML-DSA-65 `[nist-fips-204]` |
| Classical TLS groups after `X25519MLKEM768` | `node-app/lib/tls-config.js:7` | Clients without hybrid support; deployment Not run | Probe of an authorised target `[ietf-rfc-10024]` |
| AES-128-GCM accepted on read | `python-app/qp_sample/crypto.py:42`, `node-app/lib/crypto.js:7` | Older records; new writes use AES-256-GCM | The staged re-encryption job finishing |

There is no `TODO(pqc)` in the samples.

## Outside the repo

| System | Current | Needed | Owner | How to check |
|---|---|---|---|---|
| Any deployment of the Node sample | Unknown: Not run | Runtime built with OpenSSL 3.5+ | Platform (a person) | `check_tls.sh host:port --ca-file CA` after a person authorises the target |

## Risk decisions

| Risk | Owner role | Decision | Reason | Evidence | Review by | Accepted by (a person) |
|---|---|---|---|---|---|---|
| None recorded | | | | | | |

Only a person can accept a risk.

## Key rotation steps

None: the samples hold only throwaway keys generated in memory by their tests.

{record}
## Data migration

`python-app/qp_sample/reencrypt.py` is a staged, resumable re-encryption job with dry run, checkpoint and rollback, tested on disposable data only. It was not run against any real store. A fixture rollback is not proof of production recovery.

## Next steps

1. A person authorises a probe target for any deployment of the Node sample; then run `check_tls.sh` and record the result.
2. Run the re-encryption job's dry run on a copy of real data before any live run (a person decides).
3. Re-run `qp_report.py policy` before relying on this report after {review_by}.

## References

- FIPS 203 (ML-KEM) `[nist-fips-203]`, FIPS 204 (ML-DSA) `[nist-fips-204]`; NSA CNSA 2.0 (AES-256) `[nsa-cnsa-2-faq]`; RFC 10024 (TLS hybrid groups) `[ietf-rfc-10024]`
- Policy registry {registry}, reviewed {reviewed} (`references/policy-registry.json`)
- pyca/cryptography 51.0.1; Node with OpenSSL 3.5

Prepared with AI assistance.
"""


def inventory(report):
    rows = []
    for n, f in enumerate(report["findings"], 1):
        rows.append("| {} | `{}:{}` | {} | {} | unknown | unknown | {} | {} | {} | {} | {} | {} |".format(
            n, f["path"], f["line"], qp_report._md(f["title"]), f["category"], f["severity"], f.get("tier", ""),
            f.get("owner", {}).get("kind", ""), f["source"], f.get("disposition", ""),
            "policy " + ", ".join("`[%s]`" % r for r in f.get("policy_refs", []))))
    return "\n".join(rows)


def build():
    with open(qp_report.DEFAULT_REGISTRY, encoding="utf-8") as fh:
        registry = json.load(fh)
    doc = scan()
    warnings = []
    report = qp_report.assemble(meta(doc, registry), doc, [], registry, AS_OF, warnings)
    if warnings:
        raise SystemExit("policy warnings in the golden fixture: %s" % warnings)
    review_by = min(e["review_by"] for e in registry["entries"])
    c = report["coverage"]
    md = MD.format(date=AS_OF, coverage=c["status"], examined=c["counts"]["examined"],
                   excluded=c["counts"]["excluded_subtree"], registry=registry["registry_version"],
                   reviewed=registry["reviewed"], inventory=inventory(report), record=qp_report.render(report),
                   review_by=review_by)
    return report, md


def main():
    report, md = build()
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "quantum-preflight-report.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    with open(os.path.join(OUT_DIR, "QUANTUM_SAFE.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(md)
    print(OUT_DIR)
    return 0


if __name__ == "__main__":
    sys.exit(main())
