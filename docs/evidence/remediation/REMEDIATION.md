# Phase 06 remediation: review 6294782830 (R01 to R16)

**Status (12 December 2026): the re-review findings R03, R07, R10 and R12 are fixed, R01, R16 and NFR-04 are reconciled, and the second-round R07 counterexample is corrected. All are awaiting re-review.** This is not acceptance. M2, M3, the integration gate and M4 stay open until the reviewer re-reviews them. The human reviews (H-04, H-08, H-09), the `contract-v1.0` tag and the independent qualified security review are still pending. M4 has further open conditions beyond those three reviews; see the M4 boundary below. Independent NFR-04 timing is a separate acceptance condition and is not claimed.

Review: https://github.com/reka-labs/quantum-preflight/pull/7#pullrequestreview-6294782830 (Haboque, against fd75e99).

## Second-round re-review: R07 correction (12 December 2026)

The second-round review found one remaining R07 counterexample: contradictory output that the classifier still accepted. The QALIS contract and the classifier design are unchanged.

**Counterexample.** On the hybrid or classical offer, s_client output with all of the following:
- a TLS 1.3 handshake;
- `Verification: OK`;
- an allowed negotiated group;
- a connection-error line such as `connect:errno=111`;
- exit status 0.

| | Hybrid, TLS 1.3 | Classical, TLS 1.3 | Hybrid, TLS 1.2 | Classical, TLS 1.2 |
| --- | --- | --- | --- | --- |
| Before (M3 `bfd14a0`, IG/M4 `3ed2b41`) | `authenticated` | `authenticated` | `protocol_below_minimum` | `authenticated` |
| After (M3 `dd8607d`, IG/M4 `4fa7a5d`) | `indeterminate` | `indeterminate` | `indeterminate` | `indeterminate` |

**Correction.** A connection error printed alongside handshake output now contradicts it: the offer is `indeterminate` with a peer response, whatever the exit status. This check sits with the refusal-alert contradiction, after the timeout and local-error checks and before exit status, version, verification, identity and group. A connection error alone keeps its earlier behaviour: `indeterminate` with exit 0, otherwise `transport_failure`. The truth table works on outcomes and is unchanged.

**Regression tests.** `R07ConnectionErrorContradiction` in `qp_tests/test_m3_rereview.py`, 6 tests:

| # | Case | Expected | Before | After |
| --- | --- | --- | --- | --- |
| 1 | TLS 1.3 handshake, connection error, exit 0 (hybrid and classical; error line before and after) | `indeterminate`, peer yes | 4 subtests failed | pass |
| 2 | TLS 1.2 handshake, connection error, exit 0 (hybrid and classical) | `indeterminate`, peer yes | 2 subtests failed | pass |
| 3 | Handshake, connection error, exit 1 or 2 | `indeterminate` | pass | pass |
| 4 | Connection error alone, exit 0, then exit 1 | `indeterminate`, then `transport_failure` | pass | pass |
| 5 | Clean TLS 1.3 hybrid and TLS 1.2 classical handshakes | `authenticated` | pass | pass |
| 6 | Refusal alert with exit 1, with exit 0, and with a handshake | `negotiation_refused`, `indeterminate`, `indeterminate` | pass | pass |

Logs: [r07b-before.txt](rereview/r07b-before.txt) (M3, 6 failures), [r07b-igm4-before.txt](rereview/r07b-igm4-before.txt) (the previous IG/M4 classifier, 6 failures) and [r07b-after.txt](rereview/r07b-after.txt) (all 16 tests in the file pass). No existing test was changed or removed.

**Commits and heads.**

| Branch | Commit | Change |
| --- | --- | --- |
| impl/m3-probe | `dd8607d` | R07 correction in `check_tls.sh`; tests; adaptation hash |
| impl/ig-m4 | `4fa7a5d` | Merge of M3; the classifier is identical apart from the module header line |
| impl/ig-m4 | this record's commit | Evidence only |

M1 `4b868b9` and M2 `d705d72` are unchanged. History is normal merge-forward, with no rebase or force-push.

**Commands and local results** (Linux, Python 3.13.18, OpenSSL 3.5.9 for loopback):
- `python3 -m unittest test_m3_rereview.R07ConnectionErrorContradiction -v`: 6 failures before the fix, OK after.
- `python3 -m unittest discover -s tests`: upstream 49 OK on M3 and IG/M4.
- At M3 `dd8607d`: `QP_OPENSSL_35=<openssl-3.5> python3 -m unittest test_m1_baseline test_m1_contract test_m1_probe_baseline test_m2_scanner test_m2_remediation test_m2_rereview test_m3_probe test_m3_remediation test_m3_rereview` ran 165 tests, OK. This includes the 14 real loopback tests. 3 were Not run: two need a non-root user, one is the Windows junction test.
- At IG/M4: `QP_OPENSSL_35=<openssl-3.5> python3 -m unittest discover -s . -p "test_*.py"` ran 277 tests, OK, with the same 3 Not run.
- Python 3.9.25: `test_m3_rereview` and `test_m3_probe` OK. Ten loopback tests were Not run because `QP_OPENSSL_35` was not set for that run.
- ShellCheck (warning level): clean.

**CI.**

| Head | Push run | PR run | Jobs |
| --- | --- | --- | --- |
| M3 `dd8607d` | 48958720416 | 48958725053 | 13 of 13 passed |
| IG/M4 `4fa7a5d` | 48959098804 | 48959102578 | 15 of 15 passed |

In run 48958720416 (M3):
- baseline: 165 tests OK on Linux (16 Not run), macOS with Python 3.9 (16 Not run) and Windows (88 Not run);
- OpenSSL 3.5 loopback: 50 OK;
- offline: 165 OK (18 Not run).

In run 48959098804 (IG/M4):
- baseline: 277 tests OK on Linux (21 Not run), macOS with Python 3.9 (21 Not run) and Windows (93 Not run);
- OpenSSL 3.5 loopback: 50 OK; Go: 5 OK;
- contract: 32 OK, with all 92 frozen examples keeping their verdicts;
- offline: 277 OK (23 Not run).

Each Not run carries its reason in the job log (loopback tests that run in the TLS job, jsonschema tests that run in the contract job, POSIX-only tests on Windows). The CI run for this evidence commit is reported in the PR #7 comment.

**Milestone impact.** The M3 head moves to `dd8607d` and the IG/M4 head to the commit carrying this record. M1 and M2 are unaffected. No crosswalk row changes (49 Pass, 39 Partial, 1 Pending). No milestone closes: M3, IG and M4 remain open pending re-review.

**Limitations.**
- The classifier still relies on OpenSSL `-brief` output and on the connection-error phrases it recognises. An unrecognised error phrase printed with a clean handshake and exit 0 would not be detected as a contradiction.
- The real-OpenSSL exit-code behaviour is exercised on Linux loopback only.
- Independent NFR-04 timing remains a separate acceptance condition.
- H-04, H-08, H-09, the platform and unmet conditions, the `contract-v1.0` tag and the independent qualified security review remain pending.

## Re-review remediation (12 December 2026)

The re-review of the first remediation left four technical findings (R03, R07, R10 and R12) and three evidence matters (R01, R16 and NFR-04). Each fix sits on the lowest branch it affects and is merged forward with normal merge commits. Before-fix logs, raw timings and the R01 evidence are in [`rereview/`](rereview/).

**Starting state (verified 12 December 2026):** M1 `83352f1`, M2 `b56a362`, M3 `93cbf24`, IG/M4 `eb44870`, as the brief stated. The PR bases are #4 on main, #5 on #4, #6 on #5 and #7 on #6, and each head contains the one below it. No re-review comments were on GitHub; the findings were taken from the re-review brief.

| Finding | Branch | Status | Commit | Regression test | Evidence |
| --- | --- | --- | --- | --- | --- |
| R03 | M2 | Fixed, awaiting re-review | `460710d` | `qp_tests/test_m2_rereview.py` (4 tests, 41 subtests failing before) | [r03-before.txt](rereview/r03-before.txt) |
| R07 | M3 | Fixed, awaiting re-review | `a8ffd4d` | `qp_tests/test_m3_rereview.py` (10 tests, 13 failing before) | [r07-before.txt](rereview/r07-before.txt) |
| R10 | IG | Fixed, awaiting re-review | `5a24043` | `qp_tests/test_ig_rereview.py` `R10EvidenceRelationships` | [r10-r12-before.txt](rereview/r10-r12-before.txt) |
| R12 | M4 | Fixed, awaiting re-review | `5a24043` | `qp_tests/test_ig_rereview.py` `R12TierDisposition` | [r10-r12-before.txt](rereview/r10-r12-before.txt) |
| R01 | M1 | Narrative corrected; guard strengthened | `4b868b9` | `test_m1_baseline.AssertionManifest.test_adaptation_records_match_actual_differences` | [R01-UPSTREAM-TESTS.md](rereview/R01-UPSTREAM-TESTS.md), [r01-guard-demo.txt](rereview/r01-guard-demo.txt) |
| R16 | IG/M4 | Crosswalk accounting extended; no classification changed | this record's commit | `test_m4_remediation.R16Crosswalk` (crosswalk current) | [CROSSWALK.md](../crosswalk/CROSSWALK.md) |
| NFR-04 | IG/M4 | Re-timed; target met by every median, narrowly for json-v2 | this record's commit | not a test (engineering target) | [rereview/nfr04/](rereview/nfr04/) |

### R03: block-comment state across lines (M2)

The lexer reset `code_seen` on every line. So a block comment that opened after code and continued onto the next line lost that context, and an ignore marker in the continuation counted as a header directive. The block state now carries whether the comment began its own line, and only such a comment can hold a directive. Line-prefix checks were not used.

The tests cover:
- a comment after code, continued for one or several lines, including one that closes on the continuation line;
- a comment after a string;
- markers in multiline strings and template literals;
- markers after the five-line header;
- genuine standalone and own-line block directives;
- the after-code pattern in all 33 slash-comment languages.

Each case is checked at the lexer and end to end. Before the fix there were 41 failing subtests; the string, late-marker and valid-marker cases already passed.

### R07: exit status before version (M3)

The classifier returned `protocol_below_minimum` for a hybrid offer reporting TLS 1.2 before it looked at a non-zero exit. The precedence is now:

1. execution error (exit 126 or 127, a local error);
2. timeout;
3. local error;
4. conflicting output;
5. exit status;
6. version, then verification, identity and group.

Handshake output with a non-zero exit is `indeterminate` with a peer response. Three further contradictions between output and exit status are also `indeterminate` (interpretation D-R07):
- a refusal alert with exit 0;
- a connection error with exit 0;
- a completed handshake reported together with a refusal alert.

The tests assert the outcome, peer response and exit code for the six required cases and the contradictions. The truth table works on outcomes, so it is unchanged. The OpenSSL 3.5 loopback tests still pass.

### R10: evidence records may cite a run (IG)

The assembler rejected every metadata record with a `run_id`, so the test, verification, rollback and review records of the frozen `combined-assessment.json` could not be assembled.

What metadata still cannot do:
- add a scan or probe record (no invented, duplicated or restated tool result);
- cite a run that is not one of the report's runs;
- cite a run from a record of any other kind (only the four evidence kinds may);
- predate the run it cites (interpretation D-R10b).

Change, revision and approval consistency (SR-V8, SR-V9) is still checked by the contract on the assembled report. A wrong `evidence_revision` is still rejected.

The reviewer's own case now assembles with a clean full check: the frozen example's records, bound to a real scanner run, with its changes and approvals. All 92 frozen examples keep their verdicts.

### R12: tier, disposition and owner (M4)

`check_tiers` accepted a tier without a disposition, and an external owner without one. A tier now needs a disposition that fits it. An external owner always has disposition `external`, and only an external owner may have it. A finding with no tier, disposition or owner stays an unclassified observation, which the contract permits.

An exhaustive comparison covered 3 rules × 6 tiers × 6 dispositions × 3 owners × confirmed or not, which is 648 cases. It found no case where the oracle rejects and the assembler accepts. It found 18 untiered cases where the assembler was stricter, because the oracle did not encode two rules QALIS section 6 states: "recorded with owner external and disposition external", and leave "only after context confirms it".
- **Oracle change:** the two rules were added to the oracle, so it now rejects more, never less. The assembler and oracle agree on all 648 cases.
- **Fixture change:** one earlier R14 test used a tier without a disposition as its no-decision classification. It now uses the QALIS external classification, and its assertion is unchanged.

### R01: upstream test integrity

The reviewer was right about M1 to M3. There, `tests/test_pqc_scan.py` and `tests/test_skill_package.py` are byte-identical to bd93c57 (blobs `9800b34` and `43dae10`, checked against a fresh fetch of the pinned commit), and `adaptations` is empty. The three adapted methods exist only on `impl/ig-m4`, from WP4.1 and WP4.6, with assertion counts unchanged (1, 3 and 1; 106 in total). The earlier record did not say which branch it described; it now does.

The guard now requires the adaptations array to list exactly the methods that differ from the pinned upstream. A manufactured record for an unchanged method fails two checks (`r01-guard-demo.txt`). No adaptation record was added or removed.

### R16: crosswalk accounting

Totals are unchanged at 49 Pass, 39 Partial and 1 Pending; no row changed classification. `CROSSWALK.md` now has two new sections:
- **Real-environment evidence:** what runs for real (OpenSSL 3.5 on loopback, the Claude Code CLI without a model session, the sample-app runtimes) and what does not;
- **Outstanding conditions:** one row per condition, with its kind (human review, platform or host, unmet condition), every requirement it blocks, and the milestone and release boundary those requirements state.

Specific rows:
- **QP-PAR-U27:** automated local SSH checks are Advanced in the requirement text, so the former "P: SSH runtime check" is not a Core condition and is folded into H-04 for the manual check instructions. The row stays Pending. H-04's definition covers SSH, but the generated H-04 checklist covers U32 to U41 only. The same is true for U20, U21, U22 and U24 (decision D-H04).
- **QP-PAR-U28:** the pre-existing-failure scenario stays an instruction-level check. It is now listed as a pending host scenario as well as an unmet condition.
- **QP-QA-10 and QP-IF-VERIFY:** the notes say that the contract can only require a `qualified_human` record naming a person. It cannot show that a qualified person reviewed a real C3 or C4 change, and automated tests are not equivalent.
- **QP-PAR-U30:** the 8 tests in `test_m4_ci_gate.py` cover the automated part of AT-PAR-U30. The row stays Partial: a real user repository's CI service and a host asking before editing CI are not demonstrated.

**M4 boundary:** M4 does not wait only on H-04, H-08 and H-09. It has 12 human-review, 13 platform or host and 11 unmet conditions, and 31 of them are outside those three reviews (see the register). M3 carries one platform condition, U26 real TLS on macOS and Windows, which blocks the parity claim, not the Linux Core claim.

### NFR-04: re-time and reconciliation

**Commit message against the record.** The M2 commit `b56a362` quoted 1.32x legacy and 1.43x json-v2. Those figures came from a first timing run at that head, whose output was not saved. `nfr04-m2-head.json` records a second run (1.31x and 1.48x). The commit message cannot be changed without rewriting history, so the discrepancy is recorded here. The saved files are the record.

**Harness review.** The inputs were equivalent: one synthetic tree, the same interpreter, output to `/dev/null`, upstream legacy JSON as the baseline for both ratios. Four weaknesses were found and fixed:
- json-v2 was never warmed up;
- the order within a round was fixed;
- raw timings were not kept;
- exit codes were not checked.

Each measurement now gets two untimed warm-up runs, the order rotates each round, every run must exit 0 or 1, and raw timings, fixture size and machine details are recorded.

**Runs (12 December 2026, this workspace).**
- Machine: shared Linux virtual machine (kernel 6.18), 2 vCPUs (Intel Xeon, 2.10 GHz), Python 3.13.18.
- Fixture: 1,630 files, 8.7 MB (corpus copy plus 1,500 generated Python modules).
- Procedure: 15 rounds per run, five independent runs.

| Run | Upstream legacy | Adapted legacy | Adapted json-v2 | Ratio legacy, json-v2 (medians) | Paired ratio legacy, json-v2 | json-v2 rounds over 1.5x |
| --- | --- | --- | --- | --- | --- | --- |
| Final head, run 1 | 4.05 s (sd 0.29) | 5.45 s (sd 0.62) | 5.76 s (sd 0.32) | 1.35x, 1.42x | 1.36x, 1.45x | 3 of 15 |
| Final head, run 2 | 3.66 s (sd 0.09) | 4.84 s (sd 0.09) | 5.34 s (sd 0.09) | 1.32x, 1.46x | 1.33x, 1.45x | 1 of 15 |
| Final head, run 3 | 3.83 s (sd 0.13) | 5.04 s (sd 0.12) | 5.51 s (sd 0.14) | 1.31x, 1.44x | 1.30x, 1.43x | 1 of 15 |
| M2 head 460710d, run 1 | 3.82 s (sd 0.29) | 5.09 s (sd 0.23) | 5.55 s (sd 0.37) | 1.33x, 1.45x | 1.32x, 1.45x | 5 of 15 |
| M2 head 460710d, run 2 | 3.77 s (sd 0.15) | 4.96 s (sd 0.45) | 5.49 s (sd 0.17) | 1.32x, 1.46x | 1.31x, 1.42x | 1 of 15 |

Times are medians with population standard deviations. "Final head" means the scanner at `5a24043`; later IG/M4 commits do not change the scanner.

**Result.** Every median meets the 1.5x target: legacy 1.31x to 1.35x, json-v2 1.42x to 1.46x. The json-v2 margin is narrow. 11 of 75 individual json-v2 rounds exceeded 1.5x (highest 1.67x), and absolute times varied by about 10% between runs on this shared machine. This is our own timing on one machine. It is not independently verified, and the reviewer may re-time.

**Recommended next optimisation.** A profile of one json-v2 run (`rereview/nfr04/profile-json-v2.txt`) shows the output step dominating: `json.dump` streams the document as about 3.9 million small writes. Serialising once with `json.dumps` and writing the string would remove those calls without changing a byte of output. It was not made here, because it needs its own re-time and review.

### Tests executed locally (12 December 2026)

Linux, Python 3.13.18, OpenSSL 3.5.9 for the loopback tests, at the final IG/M4 code:
- **Upstream suite:** 49 OK.
- **Quantum Preflight suite:** 271 run, OK. 3 were Not run: two need a non-root POSIX user (the workspace runs as root), and one is the Windows junction test. These three run in CI.
- **Real loopback:** the OpenSSL 3.5 loopback and R06 identity tests ran.
- **Python 3.9.25:** the upstream suite and the M1 baseline, re-review, M4 remediation and CI-gate suites were OK.
- **Milestone suites at each head:** M2 `d705d72` (89 tests) and M3 `bfd14a0` (158 tests, with loopback) were OK. M1 `4b868b9`: the upstream suite and the M1 suites were OK, and all 92 frozen examples kept their verdicts.

CI run IDs for the final heads are recorded in the PR #7 comment that accompanies this record, because a commit cannot cite its own run.

### Decisions that need Haziq's approval

- **D-H04 (recommended: yes).** Extend the generated H-04 checklist to the guidance sources of U20, U21, U22, U24 and U27, so H-04's defined topics (SSH, JOSE and JWE, PKI, firmware) become reviewable items. Until then, those rows wait on a review that has no checklist items.
- **D-R07 (recommended: accept).** Treat a refusal alert or connection error reported with exit 0, and a completed handshake reported with a refusal alert, as `indeterminate`. Treat s_client exit 126 or 127 as a local error (exit 2).
- **D-R10b (recommended: accept).** An evidence record may not predate the run it cites.
- **D-R12b (recommended: yes, as a follow-up).** Should a disposition without a tier be rejected? QALIS ties dispositions to tiers, but neither the assembler nor the oracle rejects it today, and the reviewer did not raise it. It is left unchanged until decided.

### Change log (re-review)

| Branch | Commit | Change |
| --- | --- | --- |
| impl/m2-scanner | `460710d` | R03: block-comment eligibility kept across lines; `test_m2_rereview.py` |
| impl/m3-probe | `5d651ab` | Merge of M2 (R03) |
| impl/m3-probe | `a8ffd4d` | R07: classifier precedence; `test_m3_rereview.py` |
| impl/ig-m4 | `c57a8a5` | Merge of M3 (R03, R07) |
| impl/ig-m4 | `5a24043` | R10 and R12 in `qp_report.py`; two QALIS rules added to the oracle; one R14 fixture made valid; `test_ig_rereview.py` |
| impl/m1-baseline | `4b868b9` | R01: adaptation records must match actual differences; M1 evidence note |
| impl/m2-scanner | `d705d72` | Merge of M1 (R01) |
| impl/m3-probe | `bfd14a0` | Merge of M2 (R01) |
| impl/ig-m4 | `48617f9` | Merge of M3 (R01) |
| impl/ig-m4 | this record's commit | R16 crosswalk sections and map notes; NFR-04 harness, raw timings and profile; R01 evidence; this record |

### Remaining risks and limitations (register)

| Area | Risk or limitation | Effect | Where it is tracked |
| --- | --- | --- | --- |
| Performance | json-v2 medians are 1.42x to 1.46x against a 1.5x target; some single rounds exceed it | A slower or busier machine may exceed the target | NFR-04 above; next optimisation recommended |
| Scanner redaction | Recognises secret-shaped keys; a bare secret on its own line without a key is not detected | A secret could appear in a snippet | First remediation, risks |
| Scanner lexer | Rare constructs (Rust raw strings, C++ raw strings, PHP heredocs) are treated as code or content | Can only fail to suppress, never suppress wrongly | First remediation, risks |
| Filesystem races | Mitigated, not eliminated, for the scanner and the CA file | A change and change-back between checks cannot be excluded | First remediation, risks |
| TLS classifier | Relies on OpenSSL `-brief` output; real exit-code behaviour is exercised with OpenSSL 3.5 on Linux loopback only | A future OpenSSL output change makes results indeterminate, not falsely authenticated | R07; crosswalk U26 |
| Assembler | Stricter than the contract: only four record kinds may cite a run, and a record may not predate its run | Clock skew between tools could reject a legitimate record | D-R10b |
| Classification | A disposition without a tier is accepted by the assembler and the oracle | A decision could be recorded without its tier | D-R12b |
| Human review | The H-04 checklist has no items for U20, U21, U22, U24 and U27 | Those rows cannot be reviewed as listed | D-H04 |
| Host behaviour | Skill rules are instructions, checked as text | Whether a host follows them is not shown | Crosswalk P items, H-09 |
| Local runs | Two non-root tests and one Windows test are Not run in this workspace | Covered only by CI | Results |
| Timing evidence | Our own timing on one shared machine | Not independent | NFR-04 |

## First remediation (11 December 2026)

### State before the work

On 11 December 2026 the reviewed commit fd75e99 was still the head of PR #7, and no commits had been added after the review. Heads at the start:

| PR | Branch | Head | Base |
| --- | --- | --- | --- |
| #4 | impl/m1-baseline | eb1bee4 | main b08e42d |
| #5 | impl/m2-scanner | 67bc9fd | #4 |
| #6 | impl/m3-probe | afea28a | #5 |
| #7 | impl/ig-m4 | fd75e99 | #6 |

Fixes were made on the lowest affected branch and merged forward with normal merge commits. Nothing was force-pushed, nothing touched `main`, and the stacked bases are unchanged.

### Remediation matrix

"Before" means the finding's regression tests were written first and run against the unfixed code; the logs are in this folder. "Tests" are the regression tests added. Every resolved finding is awaiting re-review.

| Finding | Severity | Component | Correction | Tests | Before | Commit |
| --- | --- | --- | --- | --- | --- | --- |
| R01 | Should fix | M1 assertion check | An adapted upstream test method is pinned to its recorded after-state: source hash and assertion calls. Removing upstream assertions needs a recorded reason. The upstream inventory is unchanged. A mutation that weakened `test_self_scan_is_quiet` failed the check; the edit was then reverted. | `AssertionManifest.test_adapted_methods_match_their_recorded_state` | Gap shown by mutation | 83352f1 (#4), a29b58b (#7 records) |
| R02 | Blocking | Scanner redaction | Masking fails closed. After a secret-shaped key, the line is masked to its end unless the value is one of: a single closed literal followed only by punctuation or a comment; a null or boolean literal in code; a clear reference expression. Configuration scalars are always masked. Continuation lines of a secret value get rule-only snippets: unclosed, triple-quoted and template literals, backslash continuations, open brackets, YAML block and plain scalars. | `test_m2_remediation.R02Redaction` (3) | 2 of 3 failed | 280b281 |
| R03 | Blocking | DEV-05 markers | A small lexer decides comment context. Strings, docstrings, template literals, heredocs, YAML blocks and Markdown fences are content. A comment must start its line. Anything the lexer cannot place does not suppress. The upstream self-marker and the legacy option are kept. | `R03Markers` (4) | 2 of 4 failed | 280b281 |
| R04 | Blocking | Coverage and limits | Enumeration reads at most the remaining budget plus one entry. The first excess entry and every unwalked directory are classified. A text file over the byte limit records `max_bytes` (legacy counter unchanged). A failed key-header read is `unreadable`, not inspected. | `R04Coverage` (5) | 3 of 5 failed | 280b281 |
| R05 | Blocking | Scanner privacy | Absolute paths in snippets show as `[path]`. Absolute, home, drive, UNC or escaping ignore patterns show as an opaque digest. Argparse no longer echoes rejected values. An implicit `.pqcignore` that exists but cannot be checked, is not a regular file, or resolves outside the root (links and reparse points) exits 2. | `R05Privacy` (8) | 3 failed; 1 Not run (root user) | 280b281 |
| R06 | Blocking | Probe identity | An explicit `--servername` is always the reference identity. An IP reference uses `-verify_ip` without SNI; a name uses SNI and `-verify_hostname`. The verified identity is reported. | `test_m3_remediation.R06ReferenceIdentity` (4, real loopback) | 1 of 4 failed | 1161571 |
| R07 | Blocking | Probe classifier | All of these are now indeterminate: a non-zero exit with handshake output; a verification error alongside "OK"; an unrecognised protocol; an unexpected group. Group aliases are exact. Only a peer-sent handshake failure, insufficient security or protocol version alert counts as refusal. A local error during a handshake on a primary offer is the step-1 local error: exit 2 and an error document. A timeout is never refusal. | `R07Classifier` (10) | 6 of 10 failed | 1161571 |
| R08 | Blocking | Probe budget and CA input | Every subprocess runs under one total budget as an interruptible job. Wall-clock bound: the deadline plus 2 s kill grace. The CA file is checked by path and by stat identity, copied under a time limit, read twice and compared, then checked again. The digest and trust store use the retained copy. The requested trust mode is reported even when preflight fails. | `R08DeadlinesAndCA` (7) | 6 of 7 failed | 1161571, a8dacf0 |
| R09 | Blocking | Report CLI | A standard-library structural validator implements exactly the schema keywords in use; the schemas are bundled byte-identical. Inputs, assembled reports and rendered reports are validated (structure, then semantics) before anything is written. Output is written to a temporary file and moved into place only on success. | `test_ig_remediation.R09Structure` (9), `StdlibValidatorParity` (4) | 2 of 8 failed (the structure-versus-semantics test was added after the fix) | 7f6f4fa |
| R10 | Blocking | Evidence consistency | Metadata cannot add, restate or override scan or probe records. A probe record must state its run's result. A tool run has at most one record of its own kind. An approval's class must match what used it. These rules stay within the frozen contract: all 92 examples keep their verdicts. | `R10Consistency` (8) | 3 failed; 1 Not run (fixture, since fixed) | 7f6f4fa, 874eb59 |
| R11 | Blocking | SKILL.md workflow | The selected mode controls the workflow, set out in a mode table. Learn stops before preflight; quick offers only learn and assess. Every action is classified first, and an approval never covers another class. Each step names its approval. Human-only actions apply even if asked: rule 8 and `infrastructure.md` were corrected. Compact C1 to C4 gates, maker and verifier roles, qualified review for C3 and C4, and C4 prepared only. The rules block keeps its heading. | `test_m4_remediation.R11Workflow` (6), `R16Scenarios` (4) | 6 of 6 failed against the previous text | f5bd4bb |
| R12 | Blocking | Golden report | Reclassified from available evidence: no Q0 or Q4, Q3 agile-wait, unknown lifetime recorded, correct citations (RFC 10024 and FIPS 203 for TLS groups). `qp_report.py` enforces QALIS section 6. The test oracle is written independently of the builder. | `R12Golden` (5) | 4 of 5 failed (the pure oracle test passed) | f5bd4bb |
| R13 | Blocking | Distribution | `LICENSE` and `NOTICE.md` are in the skill folder, so they travel with the manual copy and the archive. The packager refuses to build without them. | `R13Licence` (3) | 2 of 3 failed | f5bd4bb |
| R14 | Should fix | Policy labels | A migration decision without a current reference is labelled "not supported by current policy". Raw scanner findings and classifications without a decision need no reference. The policy snapshot must match the registry used. | `R14Policy` (5) | 2 of 5 failed | f5bd4bb |
| R15 | Should fix | Wording and evidence | Bounded wording for hybrids, symmetric algorithms, HMAC tokens and the existence of quantum computers. Milestone evidence corrected: M2's masking statement, and M4's "blocked only on human reviews". Exits for M2, M3, IG and M4 are reopened pending re-review. Historical CI records are kept. | `test_m4_skill.Conversation.test_skill_stays_within_limits`; this record | Reviewer evidence | f5bd4bb and this commit |
| R16 | Should fix | Traceability | `docs/evidence/crosswalk/CROSSWALK.md` covers all 89 requirements: acceptance test, evidence types, cited tests (each checked to exist), CI jobs, pending H and P items, unmet conditions, and a derived status. Totals: 49 Pass, 38 Partial, 2 Pending. NFR-04 was measured. | `R16Crosswalk` (1) | Reviewer evidence | 8268bd7, 05dd5eb |

### Changed files

| File | Change |
| --- | --- |
| `skills/quantum-preflight/scripts/pqc_scan.py` | R02 to R05; NFR-04 hot path (one redaction per finding, keyword-anchored continuation search) |
| `skills/quantum-preflight/scripts/check_tls.sh` | R06 to R08 |
| `skills/quantum-preflight/scripts/qp_contract.py` | R09 stdlib structural validator and `full_check`; R10 rules within the frozen contract |
| `skills/quantum-preflight/scripts/qp_report.py` | R09 input and output validation and atomic write; R10 metadata rules; R12 tier rules; R14 decision labels and snapshot match |
| `skills/quantum-preflight/references/schemas/` | Bundled byte-identical copies of the four frozen schemas |
| `skills/quantum-preflight/SKILL.md`, `references/agents-rules.md`, `references/infrastructure.md`, `references/algorithms.md` | R11, R15; recorded adaptations |
| `skills/quantum-preflight/LICENSE`, `NOTICE.md` | R13 |
| `tools/package_skill.py`, `tools/build_golden_report.py`, `tools/differential.py` | R13; R12; allowance A5 now also covers `[path]` |
| `tools/build_crosswalk.py`, `tools/crosswalk_map_source.py`, `docs/evidence/crosswalk/` | R16 |
| `tools/nfr04_timing.py` | NFR-04 paired timings |
| `qp_tests/test_m4_ci_gate.py` | AT-PAR-U30 optional CI gate |
| `skills/quantum-preflight/references/testing.md` | U30: CI edits need a Change set approval |
| `qp_tests/test_m1_baseline.py` | R01 guard |
| `qp_tests/test_m2_remediation.py`, `test_m3_remediation.py`, `test_ig_remediation.py`, `test_m4_remediation.py` | Regression tests (86 in total: 20, 21, 21 and 24) |
| `qp_tests/m3/fake_openssl.sh` | Synthetic output and preflight delays; records preflight PIDs |
| `qp_tests/golden/` | Regenerated from corrected fixtures |
| `docs/evidence/m1/import-manifest.json`, `assertion-manifest.json` | Adaptation hashes; after-state of adapted upstream tests |

Changes to earlier tests, with reasons:
- `test_m4_skill.Refusals.test_unknown_actions_denied_and_approvals_single_use` now checks the stricter R11 wording: classify first, and an approval never stands in for a missing class.
- `test_m4_skill.PolicyLabels.test_missing_draft_and_superseded_labelled` now picks a registry entry no fixture cites. Its assertion is unchanged.
- `test_m4_skill.Conversation.test_skill_stays_within_limits` allows the phrase "not a guarantee" and still forbids an affirmative guarantee.
- `test_ig_integration.meta()` uses the bundled registry snapshot, because R14 rejects a mismatch.

No upstream test was weakened. The three adapted upstream methods exist only on `impl/ig-m4` (M1 to M3 carry the unchanged upstream tests). They keep their assertion counts (1, 3 and 1), now pinned by R01. See [R01-UPSTREAM-TESTS.md](rereview/R01-UPSTREAM-TESTS.md).

### Results

**Local (Linux, Python 3.13.18, OpenSSL 3.5.9 for loopback, Go 1.24.7, Node 22.23.5), 11 December 2026:**
- Upstream suite: 49 OK.
- Quantum Preflight suite: 234 run, OK, 4 skipped. Skipped means Not run here:
  - two tests need a non-root POSIX user (the workspace runs as root);
  - one Windows-only junction test;
  - one jsonschema parity test that needs the package.

  The skipped tests run in CI (non-root Linux and macOS, Windows, and the contract job).
- Samples: Python 15 OK; Node 3 pass, 0 fail.
- Follow-up head (backport merged forward, U30 tests): Quantum Preflight 242 run, OK, 3 skipped. The two non-root tests and the Windows junction test were skipped; the jsonschema parity test ran because the package was installed. At the M2 head b56a362 and the M3 head 93cbf24, the milestone suites and the upstream suite were OK. Python 3.9.25: the U30, M1 baseline and M4 suites were OK.
- Python 3.9.25: upstream 49 OK; the four remediation suites OK (4 skipped, same reasons).
- jsonschema parity (local venv with jsonschema 4.26.0):
  - all 92 examples agree;
  - about 21,500 random mutations agree, apart from date-time and uri formats, where the stdlib check is stricter because jsonschema skips them without optional packages;
  - the seeded mutation test in CI uses over 1,000 mutations.

**CI:**

| Branch | Head | Runs | Result |
| --- | --- | --- | --- |
| impl/m1-baseline | 83352f1 | 48765532982 (push), 48765544855 (PR) | All jobs passed |
| impl/m2-scanner | 1556cda | 48765532976 (push), 48765542251 (PR) | All jobs passed. A second PR run, 48765544158, had one macOS job cancelled before any step failed; no test failed |
| impl/m3-probe | 1161571 | 48767381104 | Failed: the new interrupt test called `pgrep`, which the slim containers lack. Fixed in a8dacf0 |
| impl/m3-probe | a8dacf0 | 48770236070 (push), 48770250296 (PR) | All jobs passed |
| impl/m3-probe | 1f197e4 | 48776768082 (push), 48776776333 (PR) | All jobs passed; the OpenSSL 3.5 job now runs the R06 to R08 tests too |
| impl/ig-m4 | 17a61a3 | 48776796367 (push), 48776803193 (PR) | All 15 jobs passed |
| impl/ig-m4 | 14f1599 | 48779783600 (push), 48779793269 (PR) | All 15 jobs passed |
| impl/m2-scanner | b56a362 | 48804615072 (push), 48804624889 (PR) | All jobs passed. In the push run, one macOS job was cancelled after 15 minutes without being assigned a runner and with no steps run; the job was re-run and passed |
| impl/m3-probe | 93cbf24 | 48805834406 (push), 48805842360 (PR) | All jobs passed |
| impl/ig-m4 | b543d89 | 48809307233 (push), 48809320865 (PR) | Failed on Windows (both Python versions): two new U30 tests decoded the scanner's console output as UTF-8, and Windows writes it in the console code page. This was a test defect; exit codes were not affected. Fixed in the next commit with lenient decoding for messages only |

Highlights from run 48776796367 at 17a61a3:
- **OpenSSL 3.5 loopback job** (Alpine, OpenSSL 3.5.10): 50 probe tests OK, including the four real-loopback R06 identity tests. The Go scenario ran 5 OK (Go 1.24.13); the Node end-to-end test gave 3 pass and 0 fail.
- **Shared contract job** (jsonschema 4.26.0): 32 tests OK, including example parity and the seeded mutation parity test.
- **Baseline jobs:** upstream 49 OK and Quantum Preflight 234 OK on Linux (21 skipped), macOS with Python 3.9 (21 skipped) and Windows (77 skipped). The two non-root tests (R05 inaccessible `.pqcignore`, TS-05 unreadable file) ran and passed on Linux and macOS.
- **Skips are Not run in that job:**
  - loopback and Go tests without OpenSSL 3.5 (these run in the loopback job);
  - jsonschema parity without the package (this runs in the contract job);
  - on Windows, the Bash probe and POSIX-only cases.
- **Offline job** (`--network none`): 49 and 234 OK (23 skipped).

**NFR-04 (AT-NFR-04, engineering target, reviewed by a person):** paired timings, adapted against the pinned upstream snapshot. The run used 1,500 synthetic files plus the corpus, 15 rounds, on Linux with Python 3.13.

| Measurement | Upstream legacy | Adapted legacy | Adapted json-v2 | Ratio (legacy, json-v2) |
| --- | --- | --- | --- | --- |
| After R02, before the hot-path fix (`nfr04-before-fix.json`, 11 rounds) | 3.01 s | 5.61 s | 6.01 s | 1.86x, 2.00x |
| Final (`nfr04-final.json`) | 3.22 s | 4.16 s | 4.74 s | 1.29x, 1.47x |
| PR #5 head b56a362, after the backport (`nfr04-m2-head.json`, 11 rounds) | 2.98 s | 3.90 s | 4.41 s | 1.31x, 1.48x |

The values are medians. The workspace is shared, so expect noise of roughly ±10%. Both heads meet the 1.5x target on this machine; json-v2 is close to it, so a slower machine or a noisier run could exceed it. The hot-path fix was backported to PR #5 (b56a362) and merged forward through PR #6 (93cbf24) to PR #7, so the M2, M3 and final heads run the same scanner code.

### Deviations and interpretations

- **R05, missing implicit `.pqcignore`.** It still means no entries, with no warning. That is the usual case for most repositories, and QALIS's "missing file" warning is written for a named ignore file. What changed is the other cases: an implicit file that exists but cannot be checked, is not a regular file, or resolves outside the root now exits 2. A warning on every scan without a `.pqcignore` would add noise without a safety benefit. This is an interpretation for the reviewer to confirm.
- **R10 rules in the frozen contract.** Rules that would have contradicted frozen examples were kept in the assembler instead. The frozen examples allow test, verification and review records to cite a scanner run, and allow a Pass scan record with partial coverage. All 92 examples keep their verdicts.
- **R08 budget.** Subprocess limits use the whole remaining budget. The wall-clock bound is the deadline plus `timeout`'s 2 s kill grace, which is documented in the script. A reserve was tried first, but it stopped the probe from running any handshake under very short test deadlines.
- **R12 Q4 confirmation.** The schema has no field for a context confirmation, so it travels in `meta.json` (`context_confirmations` → a review or verification record). The assembler enforces it.

### Maintainer decisions

Recorded by Haziq Faris (research and architecture maintainer) on 11 December 2026. Each adopts the interpretation set out above. They are maintainer decisions, not review outcomes: the reviewer may still reject either one at re-review, and the relevant milestone stays open until then.

- **D-R05 (QALIS `.pqcignore` handling).** A missing implicit `.pqcignore` means no entries and gives no warning. An implicit file that exists but cannot be checked, is not a regular file, or resolves outside the root is a configuration error (exit 2). A named ignore file that is missing keeps QALIS's warning.
- **D-R10 (where rules live).** A rule goes into the frozen contract only when all 92 frozen examples keep their verdicts. Any other rule is enforced by `qp_report.py`, the assembler, and tested there. The frozen contract and its examples are not changed.

### Follow-up after the first remediation reply

- **NFR-04 on every head.** See the table above.
- **QP-PAR-U30 (optional CI gate).** `qp_tests/test_m4_ci_gate.py` (8 tests, run in the baseline job on Linux, macOS and Windows) covers the automated part on a disposable fixture repository:
  - the documented CI step runs from a standalone scanner copy;
  - the threshold matrix fails the gate at and above the configured level, and the legacy default format gates the same way as the other formats;
  - accepted exceptions in `.pqcignore` clear the gate;
  - the scanner imports no network module;
  - without opt-in, a scan changes no file, CI files included.

  `SKILL.md` step 9 and `references/testing.md` now class a CI edit as a change set that needs a Change set approval naming the workflow file. Both adaptations are recorded in the import manifest. The row moves from Pending to Partial. A gate run in a real user repository's CI service, and a host asking before it edits CI, remain pending (P, H-09).
- **Crosswalk.** 49 Pass, 39 Partial, 1 Pending. Every remaining Partial row waits on a human review (H-04, H-08, H-09, a qualified review) or on behaviour in a real host. The exception is QP-PAR-U28, where the pre-existing-failure scenario is skill workflow that only a host can execute. No row was moved to Pass without its tests.

### Remaining risks and limitations

- **Redaction.** It recognises secret-shaped keys. A secret with no recognisable key on its own line, such as a bare token in a comment, is not detected; long blobs and hex strings are still masked.
- **Filesystem races.** These are mitigated, not eliminated, in the scanner and for the CA file. A change and a change back between checks cannot be excluded.
- **Lexer scope.** The marker lexer covers the comment and string forms of the recognised file classes. Rare constructs (Rust raw strings, C++ raw strings, PHP heredocs) are treated as code or content conservatively, so they can only fail to suppress.
- **Classifier.** It relies on OpenSSL's `-brief` output format. A future OpenSSL that changes those lines would make results indeterminate, not falsely authenticated.
- **Instructions are not enforcement.** The skill rules are instructions, checked here as text. Whether a host assistant follows them is host behaviour (P, H-09).

### Pending human items

H-04 guidance review, H-08 registry review (including the original lattice papers), H-09 first-time-user usability review, the `contract-v1.0` tag on a599bbf, and the independent qualified security review before any release. None is marked complete.

### Recommendation for the next review

1. Re-run the reviewer's own counterexamples:
   - the extracted redaction and marker cases;
   - the IP plus `--servername` loopback check;
   - the synthetic classifier outputs;
   - report mutations.
2. Read `CROSSWALK.md` rows marked Partial and Pending, and confirm or challenge each unmet condition.
3. Confirm or reject the maintainer decisions D-R05 and D-R10, and check `test_m4_ci_gate.py` against AT-PAR-U30.
4. If they are accepted, take M2, M3 and IG exits first. M4 then still waits on its other open conditions as well as H-04, H-08 and H-09 (superseded by the re-review section above; see the M4 boundary).

Prepared with AI assistance.
