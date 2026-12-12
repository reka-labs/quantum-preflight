# Acceptance-readiness report (Phase 06)

Prepared with AI assistance on 12 December 2026. This report changes no milestone status and marks no condition complete. Superseded for current status by [PHASE07-READINESS.md](PHASE07-READINESS.md).

## 1. State

- **Heads:** M1 `4b868b9`, M2 `d705d72`, M3 `d84a056`, IG/M4: the commit carrying this pack, on top of `e00fca9`. PRs #4 to #7 are open and mergeable; no tags exist; `main` is at `b08e42d` with no branch protection.
- **R07:** the second-round correction (`dd8607d`, merged forward in `4fa7a5d`) was accepted in review. That acceptance is not yet recorded as a GitHub review (condition C01).
- **Frozen contract:** schemas, the 92 examples and the truth table are byte-unchanged since `a599bbf` on every branch.
- **Crosswalk:** 89 Core requirements: 49 Pass, 39 Partial, 1 Pending. The NFRs are not in the crosswalk; [CONDITIONS.md](CONDITIONS.md) section 3 tracks them.

## 2. Findings that shape the plan

1. **U26 does not block M3.** The frozen requirement (QP-PAR-U26) and the M3 exit criterion say "loopback matrix on Linux" and "macOS and Windows real TLS recorded as pending". macOS and Windows evidence serves the U26 parity claim, the platform-support claim and release.
2. **NFR-06 and NFR-08 human reviews were untracked.** They are now in CONDITIONS.md.
3. **M4 entry requires H-08.** So H-08 goes first among the human reviews.
4. **M4 exit is strict.** It needs every parity row's required evidence, a dated final-name install-and-load test, and the usability review. Only documented unclaimed platforms may stay pending.
5. **JDK 21 guidance was out of date; corrected (D-JDK21).** The JVM scenario found working ML-KEM-768 and ML-DSA-65 in current JDK 21 updates (Ubuntu and Temurin 21.0.13.1), and the vendor release notes confirm the October 2026 backports. `java.md` is now qualified by vendor and update and does not imply JSSE hybrid TLS on JDK 17 or 21. See DECISIONS.md.
6. **Classifier limitation stays.** The TLS classifier recognises a fixed set of connection-error phrases. General transport-error detection is not claimed.

## 3. Work done in this step

| Item | Branch and commit | Evidence |
| --- | --- | --- |
| U26 macOS loopback job | M3 `7dacd50` | Run 48968137491, job "TLS loopback macOS": macOS 15.8.3 arm64, Homebrew OpenSSL 3.5.10, Bash 3.2.57; 66 tests OK, none Not run, including the 14 real-handshake tests |
| U26 Windows (MSYS2) loopback evidence | M3 `84d9839` (manual `platform-evidence` workflow), `da28daf` (OpenSSL 4 fix), `d84a056` (diagnostic) | See section 3a |
| D-R12b: a disposition needs a tier | IG/M4 `e45fad4` | 3 subtests failed before; assembler and oracle agree on all 648 combinations; run 48968236002 passed |
| D-H04: H-04 checklist covers U20 to U22, U24 and U27 | IG/M4 `5fca936` | 233 items; U32 to U41 byte-identical; run 48968386333 passed |
| U37 and U39 runtime scenarios | IG/M4 `5cfaf79` | Job "runtime scenarios (JVM, Rust)" passed: Temurin 21.0.13.1 (observed) and 25.0.5.1 (asserted); rustls 0.23.49 with aws-lc-rs negotiates X25519MLKEM768; ring and a classical kx_groups list do not; ML-KEM-768 round trip |
| U04 to U30 host fixtures | IG/M4, this pack's commit | `tools/host_fixtures.py` and `test_m4_host_fixtures.py`. Fixtures for host sessions; no automated host coverage claimed |
| Acceptance pack | IG/M4, this pack's commit | This folder |

### 3a. Windows evidence and the OpenSSL 4 defect

1. **First run (48968137491, in `ci.yml`).**
   - MSYS2 on Windows ships **OpenSSL 4.1.1**: 60 of 66 tests passed.
   - Two tests assume POSIX behaviour MSYS2 cannot give: an emulated directory symlink, and a `PATH` of linked tools. They are now Not run under MSYS2, with stated reasons; the probe still exited 2 in the `PATH` case.
   - Three real-handshake tests got `indeterminate` where a peer refusal was expected.
2. **Moved out of `ci.yml`.** That file says every job in it is required, so the Windows job moved to `platform-evidence.yml`: manual, or a push to `evidence/**`. It is not a required check, and it gained a diagnostic step.
3. **Diagnostic (run 48970412474).** OpenSSL 4.1.1 prints a refusal as `tls alert handshake failure ... SSL alert number 40`; OpenSSL 3.x prints `ssl/tls alert ...`. The classifier's alert pattern matched only the 3.x prefix. It failed closed: no false authentication, but strict could not be satisfied. **This was a defect for "OpenSSL 3.5 or later", not an MSYS2 issue.**
4. **Fix (`da28daf`, M3).** The pattern also accepts `tls alert`. Precedence and the R07 rules are unchanged. Regression: `qp_tests/test_m3_openssl4.py`, using the exact line from the run; 2 tests failed before the fix. This is a change to `classify()` after the R07 acceptance, so it needs review (C01).
5. **Re-run (48973115672, `da28daf`).** Windows, MSYS2, OpenSSL 4.1.1: **66 run, OK, 2 Not run** (the MSYS2 reasons above). The job was marked failed only because the diagnostic step ran under `bash -e` and stopped at the expected exit 1; fixed in `d84a056`. Clean re-run: run 48975470223 (`d84a056`): 66 run, OK, 2 Not run; job passed, diagnostic shows the refusal (exit 1) and a hybrid TLS 1.3 handshake with X25519MLKEM768 (exit 0).

Native Windows TLS (Schannel) remains unclaimed (D-U26W).

### 3b. A miss of mine, recorded

Commit `5cfaf79` changed `.gitignore`, an imported upstream file, without refreshing its adaptation record. The import guard failed CI run 48968845694. The record is refreshed in this pack's commit.

## 4. Milestone closure matrix

| | Exit criteria (frozen SPECIFICATION) | Automated evidence | Still needed to close |
| --- | --- | --- | --- |
| M1 | Contract frozen; 49 upstream tests unmodified on required jobs; differential; contract examples | Met (accepted with conditions) | C01 (recorded review); M01 tag before M4 merge |
| M2 | Scanner tests AT-TS-01 to 06, 10, 11; legacy golden; no reads outside root; canaries absent | Met in CI | C01; C11 (NFR-04 independent re-time) is the scanner performance acceptance, not an exit criterion |
| M3 | Truth table for both policies; Linux loopback; deadlines; exit 2 on local failures; CA-file and privacy fixtures; valid probe JSON; macOS and Windows recorded as pending | Met in CI. macOS and Windows (MSYS2) now have evidence beyond the exit criterion | C01 on #6; #4 and #5 merged first (M03) |
| IG | Consistent rendering; legacy JSON unchanged with diagnostics on stderr; no leak in combined output | Met in CI | C01 covering R09, R10 and D-R10b; merged after #6 |
| M4 | Entry: H-08. Exit: unconditional and required platform jobs pass; dated final-name install-and-load; usability review (H); refusal tests; sample rollback; no uncited recommendation; only documented unclaimed platforms pending | Refusal, rollback, policy, runtime scenarios and CI gate pass | C05 (H-08, entry); C06 (H-04); C07 to C10 (H-09 and host checks); C19 (U02, D-U02); C21 (H-04 review of the corrected U37 items); M01 tag before merge |
| Release (Phase 10) | Gates 1 to 8 | No | M04; C15 to C18 and C20; NFR-06, NFR-08; M05 (Q review, independent of all internal testing and CI) |

## 5. Execution sequence

| Step | Work | Depends on | Owner |
| --- | --- | --- | --- |
| 1 | Record reviews on #4 to #6 (and IG on #7) | This pack | Haboque |
| 2 | Branch protection (M02); tag (M01) | None | Maintainer |
| 3 | Merge #4, #5, #6 with merge commits (closes M1 to M3) | 1, 2 | Maintainer |
| 4 | H-08 review | None (start now) | Named reviewer |
| 5 | Decide D-QA10, D-U02 (D-JDK21 resolved) | None | Maintainer |
| 6 | H-04 review, including the corrected U37 items ([handoff](H04-HANDOFF.md)) | None | Named reviewer |
| 7 | H-09 parts A to E, using `tools/host_fixtures.py` | 5 (D-U02) | Maintainer and a first-time user |
| 8 | NFR-04 independent re-time | None | Haboque or another independent person |
| 9 | IG review and merge #7 into the stack; M4 closes when C05 to C10, C19 and C21 are recorded | 3, 4, 6, 7 | Haboque, maintainer |
| 10 | Release gates, including the Q review | 9 | Maintainer; independent qualified reviewer |

## 6. Who can do what

**Claude Code can:**
- write and run automated tests, CI jobs and fixtures;
- regenerate the checklists and crosswalk;
- correct guidance once decided;
- prepare evidence records;
- re-run internal timings (never as independent evidence).

**Needs a person or an outside environment:**
- every H review (H-04, H-08, H-09, U18, QA-08, QA-09, QA-12, NFR-06, NFR-08);
- the authenticated Claude Code session and the Claude app upload;
- the first-time-user review;
- the independent NFR-04 re-time;
- qualified review of a real C3 or C4 change;
- the Q review;
- the tag, branch protection, merges and every decision.
