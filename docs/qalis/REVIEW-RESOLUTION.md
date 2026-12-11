# QALIS review resolution record

This record covers the three contributor technical reviews of PR #2. Part 1 (R01 to R24, review of v0.2) is preserved as written for v0.3, with a final status added. Part 2 (S01 to S17, review of v0.3) is resolved in v0.4. Part 2A (T01 to T06, closure review of v0.4) is resolved in v1.0. Part 3 lists requirements handed to the Phase 05b engineering specification.

## Part 1: review of v0.2 (R01 to R24)

**Review:** contributor technical review of PR #2 at `58ebc5b` (https://github.com/reka-labs/quantum-preflight/pull/2#pullrequestreview-6291047305), 9 blocking, 14 should-fix, 1 suggestion.
**Resolved in:** QALIS v0.3. **Status:** proposed resolutions; implementation has not started.
**Verified against upstream before deciding:** the legacy JSON test asserts exactly five top-level keys; `load_ignore` accepts an explicit path outside the root; the outdated IR 8547 wording appears in three reference files (`algorithms.md`, `inventory.md`, `report-template.md`); `TODO(pqc)` conventions exist in the references.

**Summary:** 21 accepted, 3 partially accepted, 0 rejected, 0 deferred as findings. One proposal inside a finding was rejected (`--legacy-exit-status`, R07). **No blocking finding remains open at the specification level**; all nine still need implementation and tests.

## Blocking findings

| ID | Assessment | Decision | Justification | Correction (QALIS v0.3) | Affected | Acceptance | Remaining limitation |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R01 | Correct. v0.2 mixed "approval" with "never" and did not say what is enforced | **Accept** | Approval cannot authorise human-only acts; a skill cannot enforce a host sandbox | §8.1 action catalogue in four classes (read, approved action, human-only, never), each marked enforced or advisory; §8.2 single-use approvals bound to action, target and revision; installs and default-branch pushes moved to human-only | U42, QA-07, QA-09, QA-14 | Simulated-executor tests for absent, stale, wrong-target and valid approvals; refusal of human-only and never actions even with approval | Host permissions remain advisory unless the host enforces them; reports say which |
| R02 | Correct. Capabilities are not ordered | **Accept** | A host can run commands without repository access and vice versa | §3 six independent flags with state, evidence, scope and time; detection never exceeds scope or runs repository code; K-levels removed | U03, U04, QA-01, QA-13 | Evaluator tests with simulated hosts; dated Claude Code smoke test | Hosted behaviour is confirmed only by dated manual checks |
| R03 | Correct. Roles, sessions and human review were conflated | **Accept** | Independence must be stated, not implied | §4.2 evidence record with `proves` and `verifier`; stubs support E2 only for components; AI roles and contributor accounts never count as human; C3 and C4 need human review at every intensity where changes are offered; Quick offers no changes | QA-08, QA-10, §2.2, §8.3, §9 | Fixtures rejecting self-attestation, missing negative evidence and missing rollback | Reviewer competence and real isolation need recorded human evidence |
| R04 | Correct. "Zero secret bytes" is untestable | **Accept** | Universal recognition is impossible | TS-01 bounded redaction with canaries and preserved safe context; TS-02 key files by name plus bounded header, reported as a read | U13, U14, QA-05 | Canary absence in every field, stderr and error text; upstream safe-context regressions retained | Unrecognised secret formats can still appear; metadata-only output when uncertain |
| R05 | Correct on containment; **partially** on external ignore files | **Partially accept** | A user-named ignore file is explicit configuration, not traversal; refusing it would break U09 | TS-03 containment with `--follow-in-root-symlinks` only; no out-of-root option; TS-04 permits a user-named external ignore file, reported as an external input and never reached through links | U08, U09, U13, DEV-03 | Instrumented file access: zero outside reads across link types; external ignore file reported | Check-to-open races on hostile filesystems are mitigated, not proven impossible |
| R06 | Correct | **Accept** | Counting inside excluded trees defeats pruning | TS-05 ledger over discovered entries; opaque excluded subtrees with reason; Partial when entries are unreadable or change | U06 to U09, QA-04 | Ledger reconciliation fixtures; no descent into excluded subtrees | Counts cover discovered entries only |
| R07 | Correct. Exact semantics were missing | **Accept**, with one proposal rejected | Keep exits 0 to 3; authentication must not be optional | §16 DEV-02: per-check fields, `transitional` and `strict` policies, ordered exit table, `--ca-file`; Linux loopback integration is a Phase 06 exit criterion. `--legacy-exit-status` **rejected**: under `transitional` the numbers already keep upstream meaning, so a legacy mode would only bypass verification | U25, U26, G01, G06, D6 | TS-07 loopback matrix; TS-08 exact group matching; truth-table tests for both policies | Loopback tests do not prove real deployments |
| R08 | Correct. v0.2 could not keep JSON unchanged and change `root` | **Accept** | Five-key shape is asserted upstream | §16 DEV-04 frozen legacy envelope; `root` defaults to `"."`; `--absolute-root` with warning; `--format json-v2` with `schema_version` | U15, U17, D4, QA-05 | Golden legacy fixtures and old-parser test; schema fixtures | No byte-for-byte compatibility (snippets are redacted) |
| R09 | Correct. Several tests checked only that guidance exists | **Accept**, scoped | Parity must prove behaviour, but a multi-language migration engine is out of scope | §7 restates tests-first, no weakened tests, identifiers, readers-first, `TODO(pqc)`; TRACEABILITY separates guidance review (H) from executed sample-app tests (F/I) on two disposable sample apps (Python and Node) in Phase 06 | U19 to U33, U42 | Sample-app tests for baseline failures, no weakened tests, fail-closed identifiers, readers-first, rollback, `TODO(pqc)` reconciliation | Other languages covered by guidance review until sample apps exist |

## Other findings

| ID | Sev | Decision | Justification | Correction | Affected | Acceptance | Remaining limitation |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R10 | Should fix | **Accept** | Result words were ambiguous | §4.3 result words apply to check records only; QA-15 scoped per tool | QA-03, QA-06, QA-15 | Schema negative fixtures (unknown word, missing run, missing reason) | None |
| R11 | Should fix | **Partially accept** | Matching rules belong in the spec; the baseline mode itself is not Core | §11 fingerprint definition; baseline mode moved to Advanced; legacy `--fail-on` unchanged | U10, U30, G16, QA-11 | Fingerprint fixtures (new, moved, duplicate, resolved, suppressed, expired) with fixed clock | Built after Core |
| R12 | Should fix | **Accept** | Model behaviour is not deterministic | §1A allows needed questions and warnings; QA-16 uses reference flows plus usability review | QA-16 | Reference flows; human usability review | Hosted conversations vary |
| R13 | Should fix | **Accept** | Install paths and trigger tests were too generic | TRACEABILITY U01 to U07 expanded | U01 to U07 | Offline manifest and ZIP layout tests; dated real installs; full trigger families; stdlib and no-network checks | Trigger quality in hosted models is not guaranteed |
| R14 | Should fix | **Accept** | One fixture per rule or ecosystem can lose variants | Golden differential corpus at the pinned upstream revision | U08 to U12 | Every rule variant, all 68 dependency signals, escalations and suppressions; intentional deltas recorded | None |
| R15 | Should fix | **Accept** | Output contracts were under-specified | RP added to U13 to U15; legacy field and order tests | U13 to U18 | Golden tests for IDs, stats, counts, order, all flags, thresholds and defaults | None |
| R16 | Should fix | **Accept** | Dispositions and migration details were missing | §6 tier-to-disposition table; TRACEABILITY U19 to U24 expanded; DEV-01 linked to U21 and U42 | U19 to U24 | Scenario assertions for every disposition | Guidance review is human evidence |
| R17 | Should fix | **Accept** | Probe and report details were under-specified | TRACEABILITY U25 to U31 expanded | U25 to U31 | Target parsing, port range, flags, timeouts; neither, one or both agent-rule files; golden `QUANTUM_SAFE.md` | SSH checks only where installed |
| R18 | Should fix | **Accept** | Registry review alone does not retain stack guidance | Source-to-topic checklist per stack page | U32 to U41 | Checklist review plus runtime scenario where available | Runtime samples limited to available toolchains |
| R19 | Should fix | **Accept** | Counts alone can hide removed assertions | Pinned 49-test assertion manifest; OS matrix with shell checks; U46 scoped | U42 to U46 | Assertion map; matrix passes, no skipped required job | Windows shell checks may need a replacement harness |
| R20 | Should fix | **Accept** | v0.2 said "confirmed" without citations | §13 table with URL, section, retrieval date and all three affected files; lattice sources marked to be linked; TRACEABILITY G14 now "correction planned" | G14, U33, U46 | Registry entries with citations before republication | Original lattice announcement and review statement still to be linked |
| R21 | Should fix | **Accept** | Match confidence is not risk; G08 was over-claimed | §4.4 match confidence; §6 Q4 needs context; G08 deferred to Future | G07, G08, G09 | Q4 fixture requires contextual evidence | Resolved graphs not available in Core |
| R22 | Suggestion | **Accept** | Fully agree. Quantum Preflight must stay a skill | §1B Core, Advanced, Future; one compact evidence record; CBOM, graph analysis, monitoring and non-Claude adapters moved to Future; roles, challenge and drift to Advanced; P11 added | QALIS overall | Core scope reviewed at each milestone exit | None |
| R23 | Should fix | **Accept** | Platform coverage was mis-scheduled | Offline tests on Linux, macOS and Windows in Phase 06; real TLS on Linux only; other platforms pending until shown | SPEC-PLAN, ROADMAP | No green gate on skipped required jobs | macOS and Windows real TLS deferred |
| R24 | Should fix | **Partially accept** | Concrete IDs and evidence types are needed now; full test IDs belong in the spec | §15A TS-01 to TS-11 and §17 now state evidence types; provenance uses a content digest for non-Git input; detailed test IDs move to the engineering specification | §15A, §17 | Each TS and QA row has an evidence type and measurable condition | Detailed test IDs follow in the specification |

## Decisions recorded

1. **`--legacy-exit-status` is rejected** (R07): no compatibility option may weaken certificate verification.
2. **User-named external ignore files remain allowed** (R05), as explicit configuration rather than traversal.
3. **Quick intensity offers no changes** (R03), so every change path has a human reviewer where required.
4. **Baseline drift, challenge protocol and specialist roles are Advanced; CBOM and dependency graphs are Future** (R11, R22).
5. **Two disposable sample apps (Python and Node)** carry executed migration tests in Phase 06 (R09).

### Final status of R01 to R24 (after v0.4)

| ID | Second-review status | Final status in v0.4 |
| --- | --- | --- |
| R01 | Not resolved | Resolved by S03: complete catalogue, unknown actions denied |
| R02 | Resolved differently, acceptably | Resolved; refined by S09 (permitted vs observed) and S17 (lazy checks) |
| R03 | Not resolved | Resolved by S04: qualified review for C3 and C4; independence separate from level |
| R04 | Resolved differently, acceptably | Resolved; oracle detail in S10 |
| R05 | Not resolved | Resolved by S02: auxiliary input contract |
| R06 | Resolved differently, acceptably | Resolved; format representation in S05 |
| R07 | Not resolved | Resolved by S01: outcome enum, policies, ordered exits, truth table |
| R08 | Not resolved | Resolved by S05: per-format contract |
| R09 | Resolved differently, acceptably | Resolved; oracles handed to 05b (S12, S13) |
| R10 | Resolved | Resolved |
| R11 | Resolved differently, acceptably | Resolved; Core identity simplified (S17) |
| R12 | Resolved | Resolved |
| R13 | Resolved differently, acceptably | Resolved; tier per row (S14) |
| R14 | Resolved differently, acceptably | Resolved; marker and oracle corrected (S06, S07) |
| R15 | Resolved differently, acceptably | Resolved; format contract (S05), detail in 05b (S12) |
| R16 | Resolved differently, acceptably | Resolved; RSA ranking and ownership (S11) |
| R17 | Resolved differently, acceptably | Resolved; TLS semantics (S01), detail in 05b (S12) |
| R18 | Resolved | Resolved |
| R19 | Resolved differently, acceptably | Resolved; M1 oracle (S07) |
| R20 | Resolved differently, acceptably | Resolved for methodology; lattice and RSA-estimate citations are open M4 items |
| R21 | Resolved | Resolved |
| R22 | Resolved | Resolved |
| R23 | Resolved differently, acceptably | Resolved; platform evidence states (S14, S16) |
| R24 | Resolved differently, acceptably | Resolved; oracles (S10), test IDs in 05b |

## Part 2: review of v0.3 (S01 to S17)

**Review:** https://github.com/reka-labs/quantum-preflight/pull/2#pullrequestreview-6291195595 at `5aabb33`: 6 blocking, 10 should-fix, 1 suggestion; recommendation "not ready".
**Verified against pinned upstream before deciding:** `check_tls.sh` uses only the three primary results for its exit, prints P-384 without aggregating it, offers `X25519:P-256` as classical, reads protocol text without verification; `pqc_scan.py` carries its marker in the docstring at line 18, runs `scan_manifest` before the marker check, and skips `CLAUDE.md`, `AGENTS.md`, `QUANTUM_SAFE.md` by case-insensitive basename; `test_clean_tree_passes_fail_on` passes `os.devnull`; `test_self_scan_is_quiet` asserts the scanner is quiet; upstream CI excludes Ubuntu with Python 3.9.

**Summary:** 15 accepted, 2 partially accepted, 0 rejected. All six blocking findings resolved at methodology level.

| ID | Sev | Decision | Justification | Correction (v0.4) | Where | Acceptance | Remaining limitation |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S01 | Blocking | **Accept** | Confirmed in upstream code: authentication is not the only change, and v0.3 could misclassify optional-only success, mid-handshake trust failure and strict refusal | Per-offer outcome enum; `transitional` and `strict` definitions; strict requires explicit `negotiation_refused` and a hybrid default; P-384 never aggregated; trust and identity failures count as reachability; ordered exit table; minimum TLS versions; exclusive `--ca-file`; full list of differences from upstream; truth-table acceptance. No legacy unverified mode | QALIS §16 DEV-02, TS-07, TS-08 | Table-driven test over all outcome combinations for both policies; Linux loopback matrix including wrong identity with other offers timing out | Real deployments not proven |
| S02 | Blocking | **Partially accept** | Agree on exact-file, file-type, limits, privacy and `os.devnull`. Disagree with rejecting all symlinked ancestors: common system paths (for example `/tmp` on macOS) are links, and a user-named path outside the root is part of the user's environment, not scanned content | TS-04 auxiliary input contract: resolved once; in-root names must resolve in-root; regular files only, handle verified; `os.devnull` treated as empty without opening; `--no-ignore`; size, entry and line limits; errors exit 2; missing file keeps upstream behaviour with a warning; digest instead of path | QALIS §15A TS-03, TS-04 | Fixture list in TS-04, including ancestor links inside and outside the root, FIFO and device not opened, replacement race | Ancestor links outside the root are accepted and recorded; races mitigated |
| S03 | Blocking | **Accept** | Migrate needs edits, commands and scratch space that v0.3 did not list | Catalogue classes Scratch, Change set, Command, Probe, Publish added; unknown actions denied; package installs human-only; probe authorisation stated as advisory | QALIS §8.1, §8.2 | QA-07 fixtures for every class, including changed scope and repeated use | Host enforcement remains advisory |
| S04 | Blocking | **Accept** | Risk basis: C3 and C4 changes can cause data loss, lockout or silent security regression that tests may not reveal | Qualified human review required for C3 and C4 at every intensity that offers changes; independence recorded separately from evidence level; same-session role never satisfies independence; C4 stays "prepared" until a person records execution | QALIS §2.2, §4.2, §8.3, §10 | QA-08, QA-10 | Competence of the named reviewer cannot be verified |
| S05 | Blocking | **Accept** | Legacy JSON cannot carry new data without breaking its contract | Per-format matrix; stdout carries only the selected format; diagnostics on stderr; ledger only in `json-v2`; exit 0 is threshold-only; QALIS assessments use `json-v2`; legacy limitation documented | QALIS §11, §12, §16 DEV-04 | Exact-key and stats golden tests; clean stdout with warnings; stderr redaction; ledger reconciliation | Legacy JSON users do not see the ledger |
| S06 | Blocking | **Accept** | Confirmed in upstream code | Exact header rule (5 physical lines, BOM ignored, shebang counts, comment forms); non-header markers reported on stderr; manifest semantics preserved; basename exclusions unchanged; scanner marker moved in M2 as a recorded adaptation; self-scan test kept | QALIS §16 DEV-05, TS-06 | DEV-05 fixture list | Comment-less formats rely on `.pqcignore` |
| S07 | Should fix | **Accept** | Byte equality across platforms was not portable | M1 differential oracle (see ROADMAP) | ROADMAP M1 | Normalise only absolute root and line endings | None |
| S08 | Should fix | **Accept** | Dirty trees need content identity | Evidence record adds run ID, time, parameters and examined-content digest; QA-01 restores mode and intensity; QA-02 rejects missing or fabricated provenance | QALIS §4.2, §17 | Schema fixtures | Excluded and secret files are not hashed |
| S09 | Should fix | **Accept** | Authorisation is not capability | `permitted` and `partial` states; network never probed for detection; delegation does not prove isolation | QALIS §3 | Simulated denied and partial hosts; dated smoke test | Hosted behaviour only by dated checks |
| S10 | Should fix | **Accept** | Several oracles were imprecise | TS-02 first-line, 64-byte limit; TS-08 same-process binding; TS-09 1 s target, 5 s hard limit, no subprocess on malformed input; TS-10 POSIX and Windows paths on stderr; TS-11 one record per check | QALIS §15A | As listed per TS row | As stated per row |
| S11 | Should fix | **Accept** | Ownership is not risk; RSA ordering needs a source | `External` removed from tiers and made an owner field; RSA-2048 ordering kept as prioritisation with resource-estimate rationale; IR 8547 rationale removed; policy dates are planning horizons | QALIS §5, §6, §13 | Scenario fixtures; registry citation before republication | RSA-estimate citation pending (M4) |
| S12 | Should fix | **Accept, transferred** | Test-level detail belongs in the specification | Handoff H-01, H-02 | Part 3 | As listed | Not resolved until 05b defines the tests |
| S13 | Should fix | **Accept, transferred** | As S12 | Handoff H-03, H-04 | Part 3 | As listed | As S12 |
| S14 | Should fix | **Accept** | Upstream distribution routes are parity, not Future | All upstream routes and SSH guidance in Core; per-row tier and evidence state in TRACEABILITY; QA-12 distinguishes review from execution | QALIS §1B, §17; TRACEABILITY | No parity claim with required evidence missing | Host and SSH execution only where available |
| S15 | Should fix | **Partially accept** | Agree on cross-links and on separating suppression from risk acceptance; full exception lifecycle stays Advanced to keep Core light | DEV and fix labels; missing cross-links added; Core suppression metadata with unknown owner and expiry; suppression never equals risk acceptance | QALIS §12, §16; TRACEABILITY | Suppression fixtures | Expiry lifecycle Advanced |
| S16 | Should fix | **Accept** | Shared contracts must precede parallel work | M1 freezes shared result, evidence, privacy and provenance contract; integration gate before M4; M3 and M4 exits expanded; release blockers completed | ROADMAP | Milestone exit criteria | None |
| S17 | Suggestion | **Accept** | Keeps Core light | Core identity is rule, path, line and run-local ID; fingerprints Advanced; capability checks lazy; Learn runs none | QALIS §3, §5, §11 | QA-13 | None |

## Part 2A: closure review of v0.4 (T01 to T06)

**Review:** https://github.com/reka-labs/quantum-preflight/pull/2#pullrequestreview-6291331253 at `60df15c`. Zero blocking findings; six should-fix corrections; recommendation "accepted after listed minor fixes". S01, S02, S03 and S05 closed with minor wording fixes; S04 and S06 closed. Both partial acceptances (S02 ancestor links, S15 exception lifecycle) were agreed.

| ID | Decision | Correction applied in v1.0 |
| --- | --- | --- |
| T01 | **Accept** | DEV-02: `negotiation_refused` requires evidence the peer rejected the tested offer; ambiguous alerts are `indeterminate`; cause is never inferred; refusal and below-minimum count as reachability; exit 3 means no conclusive primary outcome, not proof of unreachability; strict attests only tested offers; informational default and optional results never count as authenticated or override transitional; aggregate reasons list failed required conditions in fixed order (hybrid, classical, default); upstream-differences list adds explicit peer refusal (exit 1) and default below-minimum protocol. ROADMAP M3 blocker reworded |
| T02 | **Accept** | TS-04 split into common, ignore-only and CA-only rules; `.pqcignore` stated as the only implicit input, under containment; `os.devnull`, `--no-ignore`, missing-file compatibility and decoding replacement apply to ignore configuration only; CA-file errors exit 2 before any connection with no fallback to system trust; `--no-ignore` with `--ignore-file` is a usage error; M2 zero-outside-read oracle excludes only the exact authorised input; M3 applies TS-04 and TS-10 to CA handling |
| T03 | **Accept** | §8.1 and §8.2: scratch is one bounded session grant with cleanup; change set, command, probe and publish approvals are single-use; trusted `--version` and classified read-only metadata checks are covered by the scope grant; scratch test commands need a Command approval; delegation needs explicit scoped approval and inherits no wider permissions |
| T04 | **Accept** | §11 and DEV-04: scanner exit 0 or 1 is threshold only, exit 2 is usage or local input error, neither establishes coverage; combined reports never add fields to legacy JSON; integration gate reworded; U16 links the new exit 2 input cases |
| T05 | **Accept** | U45 is mandatory for declared scanner and package jobs and shell checks on three OSes, with macOS and Windows real TLS separately pending; M4 exit requires all unconditional evidence and required platform jobs, allows conditional evidence to stay pending only for documented unsupported or unclaimed platforms with no claim made, and makes the Claude Code smoke test mandatory |
| T06 | **Accept** | M1 oracle compares against the untouched upstream on the same OS and runtime; normalises only the absolute root value and line endings, never the files-scanned count; records cross-OS upstream differences rather than hiding them; portable corpus on all jobs, platform cases against their matching oracle |

**Traceability refinement noted in the review:** TS-04 limits and invalid-input exits are recorded as intentional input-contract changes (DEV), distinct from the D1 hang fix.

## Part 3: Phase 05b handoff

H-01, H-03, H-04, H-05 and H-07 were extended, and H-09 and H-10 added, after the closure review. These requirements are accepted. They are **not resolved** until the engineering specification defines the tests and the named milestone passes them.

| ID | From | Requirement | Acceptance condition | Spec section | Milestone | Release impact |
| --- | --- | --- | --- | --- | --- | --- |
| H-01 | S12, T06 | Scanner and report oracles for U05 to U18, compared against the untouched upstream on the same OS and runtime (only root value and line endings normalised; observed cross-OS ignore-case behaviour recorded, not hidden): default current directory; read-only and no-network; every scope combination; size boundary; manifest false positives; duplicate suppression; negation and supersedes; exact snippet bounds; text and Markdown truncation vs full JSON; `--help`, `--version`, bad arguments; all thresholds and exits | Named test per item against the golden corpus | §6, §15 | M1 (baseline), M2 (adapted) | Blocks parity claim for U05 to U18 |
| H-02 | S12 | Probe and workflow oracles for U25 to U31: original timeout behaviour; default and optional outcomes; agent-rule files (neither, one, both, import relationship, idempotency); baseline and after test counts; never weakening tests | Named tests; sample-app checks | §6, §7, §15 | M3, M4 | Blocks parity claim for U25 to U31 |
| H-03 | S13, closure review | Migration sample-app assertions: metadata tamper; wrong or disallowed algorithm, version and key identifiers; old and new readers and writers; writer switch and rollback; inbound and outbound; blocked fallback; exact `TODO(pqc)` reconciliation; round-trip; old-data compatibility; wrong key; pre-existing test failures; after-every-change counts; output-size limits; qualified review recorded for C3 and C4 | Executed on the Python and Node sample apps | §6, §15 | M4 | Blocks parity claim for U19 to U24, U28 |
| H-04 | S13, closure review | Guidance checklists, including per-key trusted selection, both-signature policy and unsupported provider paths: SSH, JOSE and JWE, external IdP, internal PKI, firmware and boot, provider constraints; per-stack version and unsupported paths for U32 to U41; concrete new-project defaults; obsolete names and do-not-change table for U33 | Source-to-topic checklist reviewed (H), with runtime scenario where available | §6 | M4 | Blocks parity claim for U32 to U41 |
| H-05 | S01, T01 | Exact OpenSSL output parsing per pinned version; peer-response attribution; ambiguous alerts as `indeterminate`; stable reason ordering | Exhaustive policy table (missing local group, optional-only success, peer alert, malformed output, mixed timeout and authentication failure, informational default indeterminate, strict rejection of ambiguous refusal); parser fixtures per pinned version; exact version, group and process status; representative Linux loopback cases | §7 | M3 | Blocks probe release |
| H-06 | S06 | Comment syntax per file class for header markers | Fixture per class | §7 | M2 | Blocks scanner release |
| H-07 | S08, T03, T04 | `json-v2`, evidence record and approval record schemas | Valid and invalid fixtures for run IDs, examined-content digest, result and reason, maker and verifier, independence, dirty revision, permission state, scratch grant and change set; mismatched approvals and unsupported actions rejected; no raw sensitive values or absolute paths; combined report leaves legacy JSON unchanged | §8 | M1 (frozen), M2 and M3 (used) | Blocks both tool releases |
| H-08 | R20, S11 | Registry entries with primary citations: lattice announcement and review statement; RSA-2048 resource estimate | Entries reviewed (H) | §9 | M4 | Blocks republication of affected guidance |
| H-09 | S14, T05, closure review | Distribution evidence, platform support and usability | Every upstream install route packaged and documented; mandatory dated Claude Code smoke test; explicit pending or unclaimed matrix for other routes; U45 offline CI and shell checks on three OSes; first-time-user Learn and Assess usability review (H); no-capability reference transcript; review evidence reported as review | §4, §5, §15 | M4, release gate | Blocks any support or parity claim for a route or platform without evidence |
| H-10 | T02 | Configuration input kinds and error paths | Fixtures from the TS-04 contract: implicit and explicit ignore configuration, link resolution, null sentinel, flag conflict; CA file missing, empty, invalid or non-regular exits 2 before any connection with no system-trust fallback; trust-store isolation; sanitised diagnostics; bounded reads; replacement race | §7 | M2, M3 | Blocks both tool releases |

Prepared with AI assistance.

