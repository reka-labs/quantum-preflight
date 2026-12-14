# M1 evidence: freeze the upstream contract

**Review 6294782830 (11 December 2026): accepted with conditions.** R01 (adapted upstream test methods were not pinned) is addressed by the guard added in 83352f1. M1 itself adapts no upstream test; the three adapted methods are on `impl/ig-m4` (see [R01-UPSTREAM-TESTS.md](../remediation/rereview/R01-UPSTREAM-TESTS.md)); the `contract-v1.0` tag remains a pending maintainer action. See the [remediation record](../remediation/REMEDIATION.md).

**Status: exit criteria met** (see [Exit check](#exit-check)). This records executed results only. "Passed" means the named check ran and passed in the stated environment. It says nothing about safety, compliance or quantum readiness.

## Implementation summary

| WP | Delivered | Where |
| --- | --- | --- |
| WP1.1 | Pinned upstream imported byte for byte, with attribution. The SHA-256, upstream blob ID and executable bit of every file are recorded | `.claude-plugin/`, `skills/quantum-safe/`, `tests/`, `upstream/`; [import-manifest.json](import-manifest.json) |
| WP1.2 | CI matrix per SPEC §15.3. Actions are pinned to commit SHAs; Linux 3.9 runs in a digest-pinned container; shell checks; a contract job; an offline job | `.github/workflows/ci.yml` |
| WP1.3 | Assertion manifest: 49 tests and 106 assertion calls, each with a source hash. Any change fails unless it is recorded as an adaptation | [assertion-manifest.json](assertion-manifest.json); `tools/build_assertion_manifest.py` |
| WP1.4 | Golden corpus: 28 rule positives covering all 26 rules (including both MD5 and SHA-1 escalations), 26 near-miss negatives, 68 dependency-signal manifests and 8 prose negatives. Expectations come from the rule definitions, not from a scanner run | `qp_tests/corpus/`, `qp_tests/corpus-expected.json`; `tools/build_golden_corpus.py` |
| WP1.5 | Same-platform differential harness: 36 scenarios (2 inputs, 6 option sets, 3 formats). It normalises only the absolute root and line endings, and decodes output with the child's own stdout encoding. The snapshot's outputs are recorded as golden files | `tools/differential.py`; `qp_tests/golden/` |
| WP1.6 | Shared contract frozen at commit a599bbf: 4 schemas, 16 valid and 76 invalid examples, semantic rules SR-V, SR-T and SR-P, and the 990-row truth table, all checked in CI. The annotated tag `contract-v1.0` could not be pushed from the implementation session (see Remaining work) | `docs/spec/schemas/`; `tools/contract_check.py` |

Two further items:
- **Upstream snapshot:** the pinned scanner and probe are kept byte-identical in `qp_tests/baseline/upstream_snapshot/`, outside the release package. A test fails if the snapshot ever changes.
- **Probe characterisation:** the pinned probe runs against a test-only OpenSSL stand-in (`qp_tests/baseline/fake_openssl.sh`), so no network is used.

## Tests executed

### Local (development container, Linux x86_64)

| Interpreter | Upstream suite | Quantum Preflight suite |
| --- | --- | --- |
| Python 3.9.25 | 49 run, OK | 27 run, OK (1 skipped: JSON Schema layer, jsonschema not installed) |
| Python 3.11.18 | 49 run, OK | 27 run, OK (1 skipped, same reason) |
| Python 3.12.3 | 49 run, OK | not run |
| Python 3.13.18 | 49 run, OK | 27 run, OK |

`bash -n` passed, and ShellCheck 0.11.0 reported no findings on the pinned `check_tls.sh`. `tools/check_contract_examples.py` reported 4/4 meta-schema passes, 16/16 valid, 76/76 invalid rejected for their recorded rule, 990 truth-table rows and 0 mismatches.

### CI (GitHub Actions, workflow `ci`)

The final M1 run is listed in [CI runs](#ci-runs).

| Job | Environment observed | Upstream suite | Quantum Preflight suite |
| --- | --- | --- | --- |
| baseline ubuntu-24.04 py3.11 | Python 3.11.18 | 49, OK | 27, OK (1 skipped: schema layer) |
| baseline ubuntu-24.04 py3.13 | Python 3.13 | 49, OK | 27, OK (1 skipped: schema layer) |
| baseline ubuntu (container) py3.9 | `python:3.9.25-slim-bookworm`, digest `sha256:a02e9c54…2d5c`, Python 3.9.25 | 49, OK | 27, OK (1 skipped: schema layer) |
| baseline macos-15 py3.9 | macos-15-arm64, Python 3.9.13 | 49, OK | 27, OK |
| baseline macos-15 py3.13 | macos-15-arm64 | 49, OK | 27, OK |
| baseline windows-2025 py3.9 | windows-2025 | 49, OK | 27, OK (11 skipped) |
| baseline windows-2025 py3.13 | windows-2025-vs2026, Python 3.13.17 | 49, OK | 27, OK (11 skipped) |
| shell ubuntu-24.04 | ShellCheck 0.9.0 (runner) | `bash -n` and ShellCheck pass | |
| shell macos-15, windows-2025 | Git Bash on Windows | `bash -n` passes; ShellCheck only where present | |
| shared contract | Python 3.13, jsonschema 4.26.0 | Both contract layers pass | |
| offline (no network) | `python:3.13-slim-bookworm`, digest `sha256:f0fa218d…24a3`, `--network none` | 49, OK | 27, OK (1 skipped: schema layer) |

**Windows skips (11 per job):**
- 9 probe characterisation tests (POSIX shell only);
- 1 executable-bit test (POSIX file modes);
- 1 JSON Schema layer (run by the contract job).

These skips are not counted as passes. On Windows the required probe evidence is the M3 portable probe unit tests, as HANDOFF Q2 records.

## Requirement coverage (M1 stage)

| Requirement | Test IDs | Result |
| --- | --- | --- |
| QP-PAR-U01 to U46 (baseline stage) | AT-BASE-001 to 049 (the 49 untouched upstream tests) | Pass on every required job |
| QP-PAR-U10, U11, U12 (rules and dependencies) | AT-RULE (28 positives, 26 negatives); AT-DEP-001 to 068; prose negatives | Pass |
| QP-PAR-U05 to U17 (BASE) | Differential: 36 scenarios, candidate equal to snapshot | Pass on every required job |
| QP-PAR-U25, U26 (BASE) | Probe characterisation: 9 tests | Pass on Linux and macOS; not run on Windows |
| QP-PAR-U44, U45 | CI matrix above | Pass |
| QP-IF-JSONV2-BASE, QP-TS-11-BASE | Contract examples and semantic fixtures | Pass |
| AT-NFR-07 | Offline job | Pass for the scanner and test suites |

## Deviations and adaptations

None. `adaptations` is empty in both manifests: no upstream file or assertion has been changed.

Re-review of R01 (12 December 2026): on this branch, and on M2 and M3, `tests/test_pqc_scan.py` and `tests/test_skill_package.py` are byte-identical to the pinned upstream (git blobs `9800b34` and `43dae10` at bd93c57). The R01 guard added in 83352f1 pins adapted methods; none exists here. The first adaptations, three methods, are made on `impl/ig-m4` for WP4.1 and WP4.6 and are pinned there. The guard now also requires the `adaptations` array to list exactly the methods that differ from the pinned upstream.

## Observed upstream behaviour recorded, not endorsed

| ID | Observation | Disposition |
| --- | --- | --- |
| UP-01 | A module path mentioned in a `go.mod` comment is reported as a declared dependency | Preserved in M1; candidate fix to be considered in M2 with a recorded adaptation |
| UP-02 | On Windows, text and Markdown output is written in the ANSI code page (for example cp1252), not UTF-8. The content is the same once decoded with that encoding. Characters outside the code page may fail to encode | Preserved; to be addressed with the M2 output contract (WP2.6) |
| D1 | `--servername` with no value loops forever | Characterised under a 3-second bound; fix in M3 (TS-09) |
| D-TLS | An untrusted certificate, a hostname mismatch and any ML-KEM group all produce PASS | Characterised; replaced in M3 under DEV-02 |

## Known limitations

- No real TLS handshake was run in M1. The probe evidence comes from a stand-in, not a server.
- macOS runners are arm64. No x86_64 macOS job is declared.
- The golden outputs were recorded on Linux. On every required job, the recorded outputs match each platform's snapshot after decoding output with the child's own encoding.
- ShellCheck on the CI Linux runner is 0.9.0; the local run used 0.11.0. Both reported no findings.

## Open defects

None introduced. Upstream defects D1 to D6, UP-01 and UP-02 are tracked for M2 and M3.

## CI runs

| Run | Commit | Result |
| --- | --- | --- |
| 48704555937 | d14f51f | Failure: the 2 Windows baseline jobs. Integrity hashes differed after CRLF checkout, and golden comparison was affected by encoding. Fixed by line-ending-aware hashing, UTF-8 file reads and decoding with the child's own encoding |
| 48704766228 | 2387ba5 | Failure: Windows golden comparison; output decoding and golden reads still depended on the locale |
| 48704984094 | 1d97ee4 | Failure: same cause, diagnosed with the added detail |
| 48705257086 | 0dbfedf | Success: all 12 jobs |
| Final M1 run | see PR | Recorded in the M1 pull request |

## Exit check

| M1 exit criterion (SPEC §17) | Status |
| --- | --- |
| 49 upstream tests pass unmodified on every declared required job | Met (run 48705257086, all 7 baseline jobs including offline) |
| Differential comparison passes | Met: 36 of 36 scenarios on every baseline job |
| Meta-schema check, valid and invalid examples and semantic fixtures pass before tagging | Met (contract job) |
| No required job skipped | Met: no job skipped; per-test skips are listed above with reasons |

## Remaining work

M2 and M3 may start from the frozen contract (commit a599bbf).

**Maintainer action pending:** create the annotated tag `contract-v1.0` on a599bbf. The implementation session's git proxy refuses tag pushes and tag creation through the API. W05, W06 and W08 are scheduled in M2 work packages, and W06 also in M3 (WP3.4).

Prepared with AI assistance.
