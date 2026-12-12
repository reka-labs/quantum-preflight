# Post-quantum readiness status

_Last updated: 2026-12-11 · Mode: assessment of the disposable sample applications (golden fixture)_

## Summary

- **Key exchange:** the Node sample's TLS settings list `X25519MLKEM768` first with `X25519` and `P-256` as classical fallback (`node-app/lib/tls-config.js:7`). Deployment: Not run, no probe target was authorised.
- **Data at rest:** both samples write AES-256-GCM envelopes and still read AES-128-GCM (`a128gcm`) for older records (`python-app/qp_sample/crypto.py:42`).
- **Signatures:** the Python sample signs with Ed25519 and ML-DSA-65 during the transition (`python-app/qp_sample/crypto.py:43`). The sample tests exercise both; no deployment was checked.
- **Broken-today fixes:** none found.
- **Agility:** every envelope carries a format version, algorithm ID and key ID; readers use an allowlist and unknown IDs fail closed.
- **Coverage:** complete (6 files examined, 2 subtrees excluded by default).
- **Assessment:** mode assess, intensity standard, policy registry 2026.12 (reviewed 2026-12-11).
- **What I could do here:** read `samples/` and run the bundled scanner; no network.

Not claimed: no deployment, certificate or peer was checked, and nothing here is a security review.

## Inventory

Data lifetime is unknown for every row (no owner was asked), so it is treated as long. Tiers follow QALIS section 6: none is Q0 (nothing is broken now) and none is Q4 (no context was confirmed).

| # | Location | What | Category | Lifetime | Exposure | Severity | Tier | Owner | Source | Decision | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `node-app/lib/crypto.js:7` | AES-128 (fine today; AES-256 for new/long-lived data, CNSA 2.0) | symmetric | unknown | unknown | low | Q3 | self | observed | agile-wait | policy `[nsa-cnsa-2-faq]` |
| 2 | `python-app/qp_sample/crypto.py:23` | AES-128 (fine today; AES-256 for new/long-lived data, CNSA 2.0) | symmetric | unknown | unknown | low | Q3 | self | observed | agile-wait | policy `[nsa-cnsa-2-faq]` |
| 3 | `python-app/qp_sample/crypto.py:42` | AES-128 (fine today; AES-256 for new/long-lived data, CNSA 2.0) | symmetric | unknown | unknown | low | Q3 | self | observed | agile-wait | policy `[nsa-cnsa-2-faq]` |
| 4 | `node-app/lib/tls-config.js:1` | Post-quantum algorithm already referenced | pq | unknown | unknown | info | Q3 | self | observed | agile-wait | policy `[ietf-rfc-10024]`, `[nist-fips-203]` |
| 5 | `node-app/lib/tls-config.js:7` | Post-quantum algorithm already referenced | pq | unknown | unknown | info | Q3 | self | observed | agile-wait | policy `[ietf-rfc-10024]`, `[nist-fips-203]` |
| 6 | `python-app/qp_sample/crypto.py:5` | Post-quantum algorithm already referenced | pq | unknown | unknown | info | Q3 | self | observed | agile-wait | policy `[nist-fips-204]` |
| 7 | `python-app/qp_sample/crypto.py:20` | Post-quantum algorithm already referenced | pq | unknown | unknown | info | Q3 | self | observed | agile-wait | policy `[nist-fips-204]` |
| 8 | `python-app/qp_sample/crypto.py:24` | Post-quantum algorithm already referenced | pq | unknown | unknown | info | Q3 | self | observed | agile-wait | policy `[nist-fips-204]` |
| 9 | `python-app/qp_sample/crypto.py:43` | Post-quantum algorithm already referenced | pq | unknown | unknown | info | Q3 | self | observed | agile-wait | policy `[nist-fips-204]` |
| 10 | `python-app/qp_sample/crypto.py:58` | Post-quantum algorithm already referenced | pq | unknown | unknown | info | Q3 | self | observed | agile-wait | policy `[nist-fips-204]` |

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

## Assessment record

Mode: assess · Intensity: standard · Policy registry: 2026.12

### Coverage

Status: **complete** · examined 6 · header inspected 0 · skipped 0 · suppressed 0 · unreadable 0 · links not followed 0 · excluded subtrees 2

### What could be done here

| Capability | State | Scope | Evidence |
|---|---|---|---|
| read_repo | available | samples/ | listed the directory |
| run_commands | permitted | bundled scanner only | pqc_scan.py --version ran |
| network | denied | no target named | no probe target was authorised |

### Suppressions

None.

### Evidence records

| Record | Kind | Check | Result | Level | Independence |
|---|---|---|---|---|---|
| rec-scan-eed9775cff3f | scan | scanner run | Pass | E1 | none |

### Limitations

- Pattern-based detection: findings are references in code, not proof of runtime use.
- Test directories were excluded from the scan (scanner default); the sample tests were run separately.
- No TLS probe: no target was authorised for this fixture, so key exchange in deployment is Not run.
- Fixture only: the sample applications are disposable and hold no real keys or data.
- Protections enforced by tools: scanner reads only inside the scan root, scanner writes nothing
- Protections that are advisory (depend on the assistant and host): approvals for change sets, commands and probes, human-only actions


## Data migration

`python-app/qp_sample/reencrypt.py` is a staged, resumable re-encryption job with dry run, checkpoint and rollback, tested on disposable data only. It was not run against any real store. A fixture rollback is not proof of production recovery.

## Next steps

1. A person authorises a probe target for any deployment of the Node sample; then run `check_tls.sh` and record the result.
2. Run the re-encryption job's dry run on a copy of real data before any live run (a person decides).
3. Re-run `qp_report.py policy` before relying on this report after 2027-06-11.

## References

- FIPS 203 (ML-KEM) `[nist-fips-203]`, FIPS 204 (ML-DSA) `[nist-fips-204]`; NSA CNSA 2.0 (AES-256) `[nsa-cnsa-2-faq]`; RFC 10024 (TLS hybrid groups) `[ietf-rfc-10024]`
- Policy registry 2026.12, reviewed 2026-12-11 (`references/policy-registry.json`)
- pyca/cryptography 51.0.1; Node with OpenSSL 3.5

Prepared with AI assistance.
