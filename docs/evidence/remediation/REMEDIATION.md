# Phase 06 remediation: review 6294782830 (R01 to R16)

**Status: all 16 findings have a documented resolution and are awaiting re-review.** This is not acceptance. The review found M2, M3, the integration gate and M4 needing changes. Those milestones stay open until the reviewer re-reviews them. The human reviews (H-04, H-08, H-09), the `contract-v1.0` tag and the independent qualified security review are still pending.

Review: https://github.com/reka-labs/quantum-preflight/pull/7#pullrequestreview-6294782830 (Haboque, against fd75e99).

## State before the work

On 11 December 2026 the reviewed commit fd75e99 was still the head of PR #7, and no commits had been added after the review. Heads at the start:

| PR | Branch | Head | Base |
| --- | --- | --- | --- |
| #4 | impl/m1-baseline | eb1bee4 | main b08e42d |
| #5 | impl/m2-scanner | 67bc9fd | #4 |
| #6 | impl/m3-probe | afea28a | #5 |
| #7 | impl/ig-m4 | fd75e99 | #6 |

Fixes were made on the lowest affected branch and merged forward with normal merge commits. Nothing was force-pushed, nothing touched `main`, and the stacked bases are unchanged.

## Remediation matrix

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

## Changed files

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

No upstream test was weakened. The three adapted upstream methods keep their assertion counts (1, 3 and 1), now pinned by R01.

## Results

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

## Deviations and interpretations

- **R05, missing implicit `.pqcignore`.** It still means no entries, with no warning. That is the usual case for most repositories, and QALIS's "missing file" warning is written for a named ignore file. What changed is the other cases: an implicit file that exists but cannot be checked, is not a regular file, or resolves outside the root now exits 2. A warning on every scan without a `.pqcignore` would add noise without a safety benefit. This is an interpretation for the reviewer to confirm.
- **R10 rules in the frozen contract.** Rules that would have contradicted frozen examples were kept in the assembler instead. The frozen examples allow test, verification and review records to cite a scanner run, and allow a Pass scan record with partial coverage. All 92 examples keep their verdicts.
- **R08 budget.** Subprocess limits use the whole remaining budget. The wall-clock bound is the deadline plus `timeout`'s 2 s kill grace, which is documented in the script. A reserve was tried first, but it stopped the probe from running any handshake under very short test deadlines.
- **R12 Q4 confirmation.** The schema has no field for a context confirmation, so it travels in `meta.json` (`context_confirmations` → a review or verification record). The assembler enforces it.

## Maintainer decisions

Recorded by Haziq Faris (research and architecture maintainer) on 11 December 2026. Each adopts the interpretation set out above. They are maintainer decisions, not review outcomes: the reviewer may still reject either one at re-review, and the relevant milestone stays open until then.

- **D-R05 (QALIS `.pqcignore` handling).** A missing implicit `.pqcignore` means no entries and gives no warning. An implicit file that exists but cannot be checked, is not a regular file, or resolves outside the root is a configuration error (exit 2). A named ignore file that is missing keeps QALIS's warning.
- **D-R10 (where rules live).** A rule goes into the frozen contract only when all 92 frozen examples keep their verdicts. Any other rule is enforced by `qp_report.py`, the assembler, and tested there. The frozen contract and its examples are not changed.

## Follow-up after the first remediation reply

- **NFR-04 on every head.** See the table above.
- **QP-PAR-U30 (optional CI gate).** `qp_tests/test_m4_ci_gate.py` (8 tests, run in the baseline job on Linux, macOS and Windows) covers the automated part on a disposable fixture repository:
  - the documented CI step runs from a standalone scanner copy;
  - the threshold matrix fails the gate at and above the configured level, and the legacy default format gates the same way as the other formats;
  - accepted exceptions in `.pqcignore` clear the gate;
  - the scanner imports no network module;
  - without opt-in, a scan changes no file, CI files included.

  `SKILL.md` step 9 and `references/testing.md` now class a CI edit as a change set that needs a Change set approval naming the workflow file. Both adaptations are recorded in the import manifest. The row moves from Pending to Partial. A gate run in a real user repository's CI service, and a host asking before it edits CI, remain pending (P, H-09).
- **Crosswalk.** 49 Pass, 39 Partial, 1 Pending. Every remaining Partial row waits on a human review (H-04, H-08, H-09, a qualified review) or on behaviour in a real host. The exception is QP-PAR-U28, where the pre-existing-failure scenario is skill workflow that only a host can execute. No row was moved to Pass without its tests.

## Remaining risks and limitations

- **Redaction.** It recognises secret-shaped keys. A secret with no recognisable key on its own line, such as a bare token in a comment, is not detected; long blobs and hex strings are still masked.
- **Filesystem races.** These are mitigated, not eliminated, in the scanner and for the CA file. A change and a change back between checks cannot be excluded.
- **Lexer scope.** The marker lexer covers the comment and string forms of the recognised file classes. Rare constructs (Rust raw strings, C++ raw strings, PHP heredocs) are treated as code or content conservatively, so they can only fail to suppress.
- **Classifier.** It relies on OpenSSL's `-brief` output format. A future OpenSSL that changes those lines would make results indeterminate, not falsely authenticated.
- **Instructions are not enforcement.** The skill rules are instructions, checked here as text. Whether a host assistant follows them is host behaviour (P, H-09).

## Pending human items

H-04 guidance review, H-08 registry review (including the original lattice papers), H-09 first-time-user usability review, the `contract-v1.0` tag on a599bbf, and the independent qualified security review before any release. None is marked complete.

## Recommendation for the next review

1. Re-run the reviewer's own counterexamples:
   - the extracted redaction and marker cases;
   - the IP plus `--servername` loopback check;
   - the synthetic classifier outputs;
   - report mutations.
2. Read `CROSSWALK.md` rows marked Partial and Pending, and confirm or challenge each unmet condition.
3. Confirm or reject the maintainer decisions D-R05 and D-R10, and check `test_m4_ci_gate.py` against AT-PAR-U30.
4. If they are accepted, take M2, M3 and IG exits first. M4 then waits only on H-04, H-08 and H-09.

Prepared with AI assistance.
