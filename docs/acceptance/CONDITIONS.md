# Outstanding conditions: evidence checklist

Prepared with AI assistance on 12 December 2026. This checklist covers every outstanding condition for M3, IG, M4 and release. Requirement statuses come from [CROSSWALK.md](../evidence/crosswalk/CROSSWALK.md) (89 Core requirements: 49 Pass, 39 Partial, 1 Pending). The NFRs, which the crosswalk does not track, are added in section 3. Nothing here marks a condition complete. The Phase 07 consolidated register, with owners, acceptance criteria and completion order, is [REGISTER.md](REGISTER.md). "Evidence in hand" means automated or platform evidence exists and is waiting for the reviewer to confirm it.

**Categories:**
- **A:** automated implementation or test work;
- **P:** platform or host validation;
- **H:** human review;
- **M:** maintainer or release action;
- **I:** independent assurance.

**Priority:** 1 is the highest.

## 1. Milestone and review conditions

| # | P | Condition | Cat | Requirements | Blocks | Owner | Evidence required to clear | State |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C01 | 1 | Recorded GitHub review on each of #4, #5, #6 and #7 against its current head | H | All | Every milestone closure | Haboque | A review on each PR naming the head SHA and the outcome (accept, accept with conditions, changes required) | Recorded for #4, #5 and #6 at their current heads. #4: review 6313071687 (12 December 2026, GitHub state Commented: accept with conditions), then review [6317933597](https://github.com/reka-labs/quantum-preflight/pull/4#pullrequestreview-6317933597) at `4b868b9` (13 December 2026, GitHub state **Approved**, M1 only; conditions retained: (1) annotated `contract-v1.0` tag on `a599bbf` before the M4 merge; (2) merge #4, #5, #6 in order with merge commits, each retargeted to `main` and merged with `--match-head-commit`; #7 only after M4 is separately accepted). #5: Approved at `d705d72`. #6: Approved at `d84a056` (both 12 December 2026). #7: review [6317236716](https://github.com/reka-labs/quantum-preflight/pull/7#pullrequestreview-6317236716) at `b551e75` on 13 December 2026, GitHub state Commented (not an approval): IG accept; D-JDK21 (`46ff9b2`, `ee091f1`) accept; H-04 handoff and Phase 07 documentation accept; **M4 not accepted** (the review states it is not an M4 approval). Earlier #7 review at `956b7b9`: IG accept, M4 not accepted. Commits after `b551e75` need their own review. See [REGISTER.md](REGISTER.md) section 2 |
| C02 | 1 | U26: real TLS on macOS | P | QP-PAR-U26, NFR-03 | U26 parity and platform claim; release (not M3 exit) | Claude Code (CI) | CI log: OpenSSL 3.5 or later with ML-KEM, then the loopback suites passing | Evidence in hand: run 48968137491, job "TLS loopback macOS". macOS 15.8.3 arm64, OpenSSL 3.5.10, Bash 3.2.57, 66 tests OK, none Not run |
| C03 | 1 | U26: real TLS on a Windows runner (OpenSSL in MSYS2) | P | QP-PAR-U26, NFR-03 | As C02 | Claude Code (platform-evidence workflow) | As C02 | Evidence in hand: run 48973115672 (`da28daf`), MSYS2 with OpenSSL 4.1.1, 66 run, OK, 2 Not run (MSYS2 symlink and PATH). It found and fixed an OpenSSL 4 alert-pattern defect (READINESS 3a). Clean re-run: run 48975470223 (`d84a056`): 66 run, OK, 2 Not run; job passed, diagnostic shows the refusal (exit 1) and a hybrid TLS 1.3 handshake with X25519MLKEM768 (exit 0) |
| C04 | 1 | U26: native Windows TLS (Schannel) | P | QP-PAR-U26 | None while unclaimed | Maintainer | Documented as unclaimed (D-U26W) | Unclaimed |
| C05 | 1 | H-08 registry review | H | U33, U46, QA-06, IF-POLICY | M4 entry; republication of affected guidance | Open review (D-REVIEW): any contributor who did not author the material, via the review issue form; a maintainer checks the sources | See [H08-REVIEW-PACKAGE.md](H08-REVIEW-PACKAGE.md) | Pending |
| C06 | 2 | H-04 guidance review | H | U20 to U22, U24, U27, U32 to U41 | Those parity claims; M4 exit | Open review (D-REVIEW): any contributor who did not author the material, via the review issue form; a maintainer checks the sources | See [H04-REVIEW-PACKAGE.md](H04-REVIEW-PACKAGE.md) and [H04-HANDOFF.md](H04-HANDOFF.md) | Pending (233 items, none reviewed); handoff prepared, no reviewer named |
| C07 | 2 | H-09: dated install and load of the final-name package in an authenticated Claude Code session | P, H | U01, QA-13 | M4 exit | Maintainer | Dated transcript, host version, OS, package checksum | Pending |
| C08 | 2 | H-09: first-time-user usability review (Learn and Assess) | H | QA-16 | M4 exit | Open review (D-REVIEW): a person new to the project, via the first-time-user issue form | See [H09-REVIEW-PACKAGE.md](H09-REVIEW-PACKAGE.md) | Pending |
| C09 | 2 | H-09: no-capability reference transcript | P | QA-13, IF-CAP | M4 exit | Maintainer | Transcript of a session without tools, showing the skill reporting its limits | Pending |
| C10 | 2 | Host behaviour checks: triggers (U03), preflight (U04), pre-existing failures (U28), rules-file selection (U29), CI approval (U30), refusals (U42), capability flags (QA-01, IF-CAP), enforcement (QA-07), approval flow (IF-APPROVAL) | P | Listed | M4 parity; release | Maintainer, in a host | Per-scenario transcripts with pass or fail per step, on fixtures from `tools/host_fixtures.py` | Pending. Fixtures are buildable (C14) |
| C11 | 2 | NFR-04 independent re-time | I | NFR-04 | Scanner performance acceptance (not a milestone exit; AT-NFR-04 is a human-reviewed target) | Open review (D-REVIEW): anyone other than the implementer, on their own machine, via the timing issue form | See [NFR04-RETIMING-PLAN.md](NFR04-RETIMING-PLAN.md) | Plan ready; not measured |
| C12 | 3 | U37 JVM runtime scenario | A | QP-PAR-U37 | U37 parity (with H-04) | Claude Code | CI job "runtime scenarios (JVM, Rust)" passing | Built (`test_m4_runtime.JvmRuntime`); see READINESS.md for CI |
| C13 | 3 | U39 Rust runtime scenario | A | QP-PAR-U39 | U39 parity (with H-04) | Claude Code | As C12 | Built (`test_m4_runtime.RustRuntime`); see READINESS.md for CI |
| C14 | 3 | U04 detection fixtures | A | QP-PAR-U04 | U04 parity (with C10) | Claude Code | `tools/host_fixtures.py` builds the fixture set, with a test. Automated U04 coverage is not claimed: detection is host behaviour | Built in this change |
| C15 | 3 | U18 manual contextual review of the fixture | H | QP-PAR-U18 | U18 parity | Open review (D-REVIEW): any contributor who did not author the material, via the review issue form; a maintainer checks the sources | Review record against the U18 fixture: implicit session, auth, TLS, stored artefacts, external boundaries | Pending |
| C16 | 3 | QA-08 verifier review | H | QP-QA-08 | Release | Open review (D-REVIEW): any contributor who did not author the material, via the review issue form; a maintainer checks the sources | Verifier record, in a separate role or session, on an assessment | Pending |
| C17 | 3 | QA-09 recorded human decision in a real objection | H | QP-QA-09 | Release | Maintainer | A recorded decision on a real objection (the challenge protocol itself is Advanced) | Pending |
| C18 | 3 | QA-10 and IF-VERIFY: qualified review of a real C3 or C4 change | I | QP-QA-10, QP-IF-VERIFY | Release | Qualified person | Review record naming the person and qualification, against a real change (scope: D-QA10) | Pending. D-QA10 decided 13 December 2026: a qualified, independent review of a C3 change to a sample application counts; no such change or reviewer yet |
| C19 | 3 | U02 and IF-DIST: Claude app ZIP upload; generic Agent Skills hosts | P or M | QP-PAR-U02, QP-IF-DIST | M4 parity | Maintainer | A dated upload record, or a documented unclaimed entry | Pending. D-U02 decided 13 December 2026: generic Agent Skills hosts unclaimed; Claude app ZIP upload in the maintainer's H-09 session, otherwise pending and unclaimed. Route matrix (H-09 Part E) not yet updated |
| C20 | 4 | QA-12 reviewer confirms the parity rows | H | QP-QA-12 | Release | Haboque | Review of the final crosswalk | Last; depends on the others |
| C21 | 2 | JDK 21 guidance claim contradicted by current JDK 21 updates (Ubuntu and Temurin 21.0.13.1); corrected under D-JDK21 | H | QP-PAR-U37 | U37 parity | H-04 reviewer or maintainer | A correction commit, or a reviewer verdict on the item | Guidance corrected (D-JDK21); correction and evidence accepted in the recorded #7 review 6317236716. H-04 review of the six corrected U37 items pending |

## 2. Maintainer and release actions

| # | Action | Cat | When | State |
| --- | --- | --- | --- | --- |
| M01 | `contract-v1.0` tag on `a599bbf` | M | Before the M4 merge (ROADMAP; condition 1 of #4 approval 6317933597). The contract is unchanged since `a599bbf` | Pending. Not created: this session's git proxy refuses tag pushes (HTTP 403, 13 December 2026). Still required before the M4 merge; command in [MAINTAINER-ACTIONS.md](MAINTAINER-ACTIONS.md) |
| M02 | Branch protection or ruleset on `main` | M | Before the first merge | Pending. Not created: this session cannot write rulesets (HTTP 403). #4 to #6 were merged before it on the maintainer's instruction; it is still recommended before the #7 merge |
| M03 | Merge #4, #5 and #6 in order with merge commits (closes M1 to M3), then #7 | M | After C01 for each PR. Condition 2 of #4 approval 6317933597: retarget each to `main`, merge with `--match-head-commit`; #7 only after M4 is separately accepted | Partly done. #4, #5 and #6 merged on 13 December 2026 on the maintainer's instruction, in order, with merge commits at their approved heads: #4 `168ba83`, #5 `b2a8bd0`, #6 `d9935ea`. #5 and #6 were retargeted to `main` first. #7 retargeted to `main` and still open; it merges only after M4 is separately accepted |
| M04 | Phase 10 release gates 1 to 7: provenance and licence; clean package; Core evidence; deviations; open defects; support matrix; host-facing review | M | Release | Pending |
| M05 | Independent qualified security review (Q), release gate 8, reviewer identified before the final candidate | I | Release | Pending. Separate from internal testing and CI, which are not independent assurance |

## 3. Non-functional requirements (not in the crosswalk)

| NFR | Acceptance | Type | State |
| --- | --- | --- | --- |
| NFR-01 | Scanner suites on every required interpreter job | U | Automated evidence: baseline jobs (Linux 3.9, 3.11, 3.13; macOS and Windows 3.9, 3.13) |
| NFR-02 | No network, no writes | U | Automated evidence: `test_m2_scanner.NFR.test_nfr02_no_network_no_writes` |
| NFR-03 | Probe with Bash and OpenSSL 3.5; macOS and Windows recorded | I | Linux loopback in CI. macOS and Windows (MSYS2): see C02 and C03 |
| NFR-04 | Paired timings reviewed against 1.5x | H | Internal timings recorded; independent re-time pending (C11) |
| NFR-05 | Deterministic output | U | Automated evidence: `test_m2_scanner` `test_nfr05_deterministic_after_normalising_run_fields` |
| NFR-06 | Reports readable without colour; status in words | H | **Pending, untracked until now.** Reviewer reads a rendered `QUANTUM_SAFE.md` and the CLI outputs |
| NFR-07 | Offline suites | U | Automated evidence: offline job |
| NFR-08 | No runtime dependency beyond stdlib, Bash, OpenSSL | H | **Pending, untracked until now.** Reviewer checks the skill package. Test fixtures (sample `cryptography`, Rust crates, JDKs, Go) are test-only and are not shipped in the package |

## 4. Known limitations that stay

- The TLS classifier recognises a fixed set of connection-error phrases. An unrecognised phrase printed beside a clean handshake with exit 0 is not detected as a contradiction. No claim of general transport-error detection is made.
- Real TLS is exercised on loopback only: Linux and macOS (OpenSSL 3.5.10), and Windows under MSYS2 (OpenSSL 4.1.1). Native Windows TLS is unclaimed.
- OpenSSL 4 support rests on that run and the alert-pattern fix. Other OpenSSL 4 output changes not yet seen would make results indeterminate (fail closed), never authenticated.
- Runtime scenarios cover a subset of guidance claims; the H-04 review is still required.
