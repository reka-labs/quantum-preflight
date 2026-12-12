# Maintainer decisions log (Phase 06 acceptance)

Prepared with AI assistance. Decisions are recorded by Haziq Faris, research and architecture maintainer. A maintainer decision is not a review outcome: the implementation reviewer may still challenge any of them.

| ID | Decision | Date | Status | Where it is applied |
| --- | --- | --- | --- | --- |
| D-R05 | A missing implicit `.pqcignore` gives no warning; an implicit file that exists but cannot be checked, is not a regular file, or resolves outside the root exits 2 | 11 December 2026 | Decided | `pqc_scan.py` (M2) |
| D-R10 | A rule goes into the frozen contract only if all 92 examples keep their verdicts; other rules are enforced by the assembler | 11 December 2026 | Decided | `qp_report.py` (IG) |
| D-R07 | Output that contradicts the exit status is `indeterminate`: a refusal alert or a connection error with exit 0, and a handshake reported with a refusal alert or a connection error. s_client exit 126 or 127 is a local error (exit 2) | 12 December 2026 | Confirmed; the R07 correction was accepted in review | `check_tls.sh` (M3) |
| D-R10b | An evidence record may not predate the run it cites | 12 December 2026 | Approved | `qp_report.py` (IG) |
| D-R12b | A disposition needs a tier (the external disposition included) | 12 December 2026 | Approved and implemented (`e45fad4`) | `qp_report.py` and the oracle in `test_m4_remediation.py` (M4) |
| D-H04 | The H-04 checklist also covers U20, U21, U22, U24 and U27 | 12 December 2026 | Approved and implemented (`5fca936`) | `tools/build_guidance_checklist.py`, `H04-GUIDANCE-CHECKLIST.md` |
| D-U26W | Windows platform evidence for U26 is the loopback suite under MSYS2 (OpenSSL in MSYS2 on a Windows runner). Native Windows TLS (Schannel) is unclaimed | 12 December 2026 | Approved | CI job `TLS loopback Windows (MSYS2 OpenSSL)` (M3) |
| D-NFR04 | The independent NFR-04 re-time measures the accepted scanner first; the `json.dumps` output optimisation is a separate, later change with its own re-time | 12 December 2026 | Approved | [NFR04-RETIMING-PLAN.md](NFR04-RETIMING-PLAN.md) |
| D-MERGE | PRs #4 to #7 are merged in order with merge commits (not squash), so `a599bbf` and the reviewed history stay on `main` | 12 December 2026 | Approved; merges themselves are pending reviews | Maintainer action |

## Open (need the maintainer)

| ID | Question | Why it matters |
| --- | --- | --- |
| D-QA10 | Does a C3 change to a sample application, reviewed by a qualified person, count as "a real C3 or C4 change" for QA-10 and IF-VERIFY, or must it be a change in a user's project? | Decides whether QA-10 and IF-VERIFY can be satisfied inside this repository |
| D-U02 | Will the maintainer perform the Claude app ZIP upload, or declare it and generic Agent Skills hosts unclaimed? | M4 exit allows only documented unclaimed platforms to stay pending |
| D-JDK21 | `references/stacks/java.md` says JDK 17 and 21 have none of the built-in PQ features. Current JDK 21 updates (Ubuntu OpenJDK and Eclipse Temurin 21.0.13.1, November 2026) have working ML-KEM-768 and ML-DSA-65 (`test_m4_runtime.JvmRuntime`, CI job "runtime scenarios (JVM, Rust)"). Correct the guidance now, or leave it for the H-04 reviewer to correct? | Known-inaccurate guidance; H-04 records corrections as `corrected in <commit>` |

## Maintainer actions (not decisions)

- **`contract-v1.0` tag on `a599bbf`.** Pending. The frozen schemas, the 92 examples and the truth table are byte-unchanged since `a599bbf` on every branch, so the tag target is still correct. The ROADMAP requires the tag before the M4 merge. The implementation environment refuses tag creation; the maintainer runs `git tag -a contract-v1.0 a599bbf -m "Quantum Preflight shared contract v1.0" && git push origin contract-v1.0`.
- **Branch protection on `main`.** `main` has no protection or ruleset, so "required reviews and checks" are a convention, not enforced. The recommendation is a ruleset that requires one approving review and the CI checks before merge.
