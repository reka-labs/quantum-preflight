# Appendix D: verification review resolution (W01 to W09)

**Status: accepted for implementation.** This records how the findings of the verification review on PR #3 (review of commit b40807e) were resolved in specification version 0.3. That review was a contributor verification review, not an independent security review. This appendix records specification acceptance by the maintainer. It does not verify any implementation, and none existed when it was written.

The review's M1 decision was "ready after listed fixes":
- **W01 to W04** blocked the M1 contract freeze. All four are resolved here.
- **W05** blocks M2. Its specification wording is corrected here, and its fixtures are assigned to WP2.3 and WP2.6.
- **W06 to W09** were should-fix items. All four are resolved in the text here, with implementation fixtures assigned to their work packages.

No accepted QALIS v1.0 decision or DEV contract is changed. In particular, the DEV-02 outcomes, policies, exit order (2, 3, 0, 1), optional-offer rule and strict refusal requirement are unchanged.

## Resolutions

| ID | Severity | Resolution | Where | Remaining implementation work |
| --- | --- | --- | --- | --- |
| W01 | Blocks M1 | **Uniqueness:** unique IDs for runs, records, approvals, findings and changes (SR-V1), and checking stops on a repeat. **Findings and records:** observed findings need a scanner run with an examined-content digest (SR-V2); scan and probe records must match their run kind (SR-V3). **Independence:** must be true as claimed, so a separate session must be a different session, and same-session separation must be a different role (SR-V4). **Embedded probe:** identity must match its run (SR-V7). **Approvals:** bound to what used them through `used_by`, with no replay. A probe run needs a used probe approval for the same target. A change needs a used change-set approval with the same session, the pre-action revision and covering paths (SR-V8). **Changes:** a bounded `changes` list with statuses `prepared`, `incomplete` and `complete`. Records carry `change_id` and `evidence_revision`. Completion needs class-specific passing records, and C4 needs a person-recorded outcome (SR-V9). **Policy and scope:** an honest unavailable policy snapshot is allowed in Learn or chat-only work (SR-V10); Core intensity excludes Assured; SR-V12 is restated as field-aware privacy with seeded canaries | SPEC §8.2, §10; json-v2 schema; `tools/contract_check.py` | Producers (scanner in WP2.6, skill in WP4.2) emit these fields |
| W02 | Blocks M1 | **Counts:** all seven ledger classes are now counted. **Ledger:** entries are required whenever a scanner run is present, and a reason is required for every class except examined and header-inspected. **Completeness:** `complete` forbids unreadable, changed or limited entries, and `partial` needs one of these causes (schema and SR-V6). **Run limits:** Core allows at most one scanner run per report, and coverage describes that run. **No scanner run:** coverage is `not_examined` with zero counts; probe-only reports are valid, and they keep probe evidence in runs and records. Legacy JSON is unchanged | SPEC §8.2; json-v2 schema | WP2.4 ledger; WP2.6 output |
| W03 | Blocks M1 | **Error documents:** a missing, unreadable or invalid CA file produces an error document that keeps `ca_file` trust with a null digest when no bytes were validated. **Completed runs:** a completed CA-file run must record the digest. **System trust:** carries no digest. **Error offers:** every offer is `not_run` or `unsupported_local`, with `primary_reached: no` and exit 2. Malformed usage still emits no JSON | SPEC §8.3; probe schema; examples | WP3.4, WP3.5 |
| W04 | Blocks M1 | **Allowlists:** stated per offer. **Unexpected groups:** an unexpected group with verified chain and identity is `indeterminate` with a peer response, never `authenticated`. A hybrid offer below TLS 1.3 is `protocol_below_minimum`, as DEV-02 already says. A primary offer that misses the total deadline is `not_run`, which is not evidence. **Conditions:** the required conditions per policy are written out. SR-T3 and SR-T4 recompute reachability, satisfaction, exit and reason order from the offers. **B5 and §14:** B5 row 14 is corrected and rows 16 to 18 added; the §14 timeout row now defers to the procedure. **Oracle:** the reference oracle is executable, and its full output over all 990 partitions is published | SPEC §7.2, §8.3, §14; B5; `B5-tls-truth-table.csv` | WP3.2 parser; WP3.3 evaluator must match the CSV |
| W05 | Blocks M2 | **`files_scanned` stages:** the description now matches upstream (key-file handling and successfully read text; env files counted only in `env_files_not_read`). **Bare-identifier exemption:** restricted to source-code classes where the language context makes the identifier a reference; config, env and YAML scalars are masked. **Limited scans:** these keep valid, complete legacy JSON for what was examined, with unchanged thresholds and a stderr warning | SPEC §7.5 | WP2.3, WP2.6 fixtures |
| W06 | Should fix | **Accepted case:** an explicitly named external CA file reached through a leaf or ancestor link is accepted. **Rejected cases:** missing, invalid and unsafe files, and in-root links that escape the root, are now separate test groups | B4.1 AT-TS-04 | WP2.2, WP3.4 |
| W07 | Should fix | **Refusal wording:** the conflicting first sentence in §10 is corrected, so human-only refusals may include instructions for the authorised person and Never refusals give only a safe alternative. **Evidence labels:** U21, U22 and U24 evidence is now F, I, H. **Report oracle:** B8 asserts report content tied to the SR-V9 change records | SPEC §10; A; B8 | WP4.2 to WP4.4 |
| W08 | Should fix | **Line counting:** the header directive is in the first five physical lines; a BOM is ignored and a shebang is line 1. **Comment forms:** a block opening on a header line counts, while continuation lines count only inside a header block. **Coverage:** every recognised named file gets a fixture, and the scanner's scope is unchanged | B6 | WP2.5 |
| W09 | Should fix | **CI matrix:** Linux 3.11 is a required untouched baseline job in M1 and an adapted suite from M2, aligned across SPEC, HANDOFF and ROADMAP. **Platform evidence:** U44 and U45 now say optional platform evidence is never counted as passed. **NFR tests:** B7 adds AT-NFR-01 to 08. **Freeze gate:** the M1 exit and WP1.6 now require every contract check to pass before tagging, and a failing check blocks the freeze | SPEC §15.3, §17; HANDOFF; ROADMAP; A; B7 | WP1.2, WP1.6 |

## Validation actually performed

Environment: Python 3 with jsonschema (development only) and `tools/check_contract_examples.py`.

| Check | Result |
| --- | --- |
| Draft 2020-12 meta-schema check | 4 of 4 schemas pass |
| Valid contract examples (schema and semantic layers) | 16 of 16 pass |
| Invalid contract examples, each rejected for its recorded rule and no other | 76 of 76 |
| Of which structural (schema) rejections | 40 |
| Of which semantic rejections (SR-V, SR-T, SR-P) | 36 |
| Review mutations from the W review (seven ledger counts, unreadable while complete, null-digest observed finding, duplicate run, maker-session verifier, missing CA error with null digest, completed Pass with hybrid not run, Core Assured) | Each is now represented correctly: valid where it is an honest state, rejected where it is a false claim |
| TLS oracle over all partitions | 990 combinations evaluated for both policies; 18 representative rows match the expected exits |

These are design checks of the contract and its reference oracle. They do not show that any product tool works. The scanner, the probe and the skill must each be shown to produce conforming documents by their own milestone tests.

Prepared with AI assistance.
