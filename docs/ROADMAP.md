# Roadmap and phase tracker

This is the planned sequence, not a release schedule. No executable capability is claimed until it is implemented and verified. Status words: **Done** (merged and reviewed), **In review**, **Next**, **Planned**, **Later**.

*Last updated 11 December 2026.*

| Phase | Deliverable | Lead | Status | Evidence |
| --- | --- | --- | --- | --- |
| 00 | Public repository and maintainer access | REKA Labs | Done | Repository live |
| 01 | Mission, visual README, project canon, safe onboarding preview | REKA Labs | Done | `d21d0ab` |
| 02 | Upstream acknowledgement, licence and governance | REKA Labs | Done; operational settings pending | `NOTICE.md`, `docs/GOVERNANCE.md` |
| 03 | Pinned upstream audit and feature parity contract | haboque | **Done** | PR #1 merged (`c92f1d9`); Linux baseline reproduced: 49 tests on four Python versions |
| 04 | Extraction of standalone engineering principles | haziqfaris | **Done** (approved) | Private record; public text written independently |
| 05 | QALIS methodology and traceability | haziqfaris | **Done** (v1.0 accepted on merge of PR #2) | `docs/qalis/QALIS.md`, `TRACEABILITY.md`, `REVIEW-RESOLUTION.md` |
| 05b | Engineering specification (Core), diagrams and implementation handoff | haziqfaris | Done (accepted by the maintainer after review rounds V and W) | `docs/spec/SPECIFICATION.md` (v0.3), appendices A to D, schemas with examples, `tools/contract_check.py`, diagrams, `docs/spec/HANDOFF.md` |
| 06 | Core implementation: milestones M1 to M4 below | haziqfaris (implementation); haboque (implementation review) | **In review**: review 6294782830 requested changes; R01 to R16 resolved; re-review findings R03, R07, R10 and R12 fixed and R01, R16 and NFR-04 reconciled, awaiting re-review; human reviews and other M4 conditions pending | Milestone evidence under `docs/evidence/` |
| 07 | Advanced features: optional roles, challenge protocol, baseline mode, Assured intensity, automated SSH checks | Both | Planned | After Core is verified |
| 08 | Portable instructions for hosts beyond the upstream routes | haboque | Planned | Dated host evidence |
| 09 | Regression, security, interoperability evidence; macOS and Windows real TLS | Both, plus independent reviewers | Planned | |
| 10 | Official public release and distribution | REKA Labs | Planned | Release blockers below |
| 11 | Community development, upstream and standards tracking | Everyone | Planned | |
| 12 | Separate QuantumScout modernisation initiative | REKA Labs and maintainers | Later | Outside this repository |

A methodology merge is not completion of Phase 06 and not release approval.

## Phase 06 milestone plan

The authoritative milestone contracts, including work packages, dependencies, evidence and deliverables, are in [SPECIFICATION.md §17](spec/SPECIFICATION.md#17-implementation-milestones-and-release-gates) and [HANDOFF.md](spec/HANDOFF.md). The summary below is kept for orientation.

M2 and M3 run in parallel only after M1 freezes the shared contract. An integration gate closes both before M4.

### M1: Freeze the upstream contract

**Status: exit criteria met** (evidence: [docs/evidence/m1/M1-EVIDENCE.md](evidence/m1/M1-EVIDENCE.md)).

- **Entry:** Core engineering specification reviewed; MIT provenance and attribution notes ready.
- **Work:**
  - Import the pinned upstream components unchanged, with attribution.
  - Run the untouched upstream package in an isolated snapshot on each declared OS and runtime: Linux (pinned image, Python 3.9 provided explicitly, because upstream CI excludes Ubuntu with 3.9, plus 3.11 and 3.13), macOS and Windows with Python 3.9 and 3.13.
  - Build the 49-test assertion manifest (42 scanner, 7 package) and the golden corpus for 26 rules and 68 dependency signals.
  - Freeze the shared contract: result words, evidence record fields, provenance fields, redaction and privacy rules, and the `json-v2` and probe JSON schema versions (H-07).
- **Differential oracle:**
  - **What is compared.** The unchanged imported package against the untouched pinned upstream oracle, on the same OS and Python version, with the same fixture tree, arguments, locale and encoding.
  - **Permitted normalisation.** Only the absolute root value (in JSON `root` and in the Markdown root line, never the files-scanned count or any other value on that line) and line endings.
  - **What must match.** All other values, ordering and exit codes.
  - **Cross-platform differences.** Differences between operating systems in upstream's own output (for example, case handling in ignore patterns, or filesystem capabilities) are recorded explicitly. They are not normalised away, and they are not required to disappear before adaptations.
  - **Corpus.** A common portable corpus runs on every declared job. Platform-specific cases are compared only against the oracle from the same platform.
  - **Raw artefacts.** Kept where they contain no secrets.
- **Exit:**
  - All 49 upstream tests pass unmodified on every declared OS and runtime.
  - The differential comparison passes.
  - The shared contract is frozen and versioned.
  - No rename or safety adaptation has been applied yet: those are recorded later, one by one, against the assertion manifest.
- **Artefacts:** provenance notes; assertion manifest; corpus; per-platform outputs; CI run IDs; frozen contract.

### M2: Scanner safety and reports

- **Entry:** M1 exit.
- **Work:**
  - Requirements: TS-01 to TS-06, TS-10 and TS-11.
  - Auxiliary input contract (TS-04), including `os.devnull` and `--no-ignore`.
  - DEV-03, DEV-04 (format contract) and DEV-05 (header marker), including the scanner's own marker moved as a recorded adaptation.
  - Core suppression metadata.
  - Comment syntax per file class (H-06).
  - Scanner oracles from H-01.
- **Exit:**
  - Instrumented containment shows zero reads outside the root, other than the exact authorised auxiliary input; auxiliary inputs are bounded and fixture-tested.
  - Canaries are absent on every output surface.
  - The coverage ledger reconciles, and Partial is never reported as complete.
  - Legacy JSON golden tests pass, including exact keys and stats, with clean stdout while warnings go to stderr.
  - `json-v2` schema tests pass.
  - Marker migration fixtures pass, and `test_self_scan_is_quiet` passes after the adaptation.
  - Usage errors exit 2 within the deadline.
- **Blocker:** any canary leak, any outside read, any change to legacy JSON keys or stats semantics.

### M3: Trustworthy TLS probe (parallel with M2 after M1)

- **Entry:** M1 exit, including the frozen shared contract.
- **Work:**
  - DEV-02 outcome and exit contract.
  - TS-07, TS-08, TS-09 and TS-11.
  - Parser fixtures per pinned OpenSSL version (H-05).
  - Pinned OpenSSL 3.5 or later in CI.
  - Throwaway CA and certificates.
  - Loopback servers only.
  - Exclusive `--ca-file` as an auxiliary input under TS-04 and TS-10: errors exit 2 before any connection, no fallback to system trust.
  - Probe oracles from H-02.
- **Exit:**
  - The full truth table passes for both policies.
  - The Linux loopback integration matrix passes, including wrong identity with other offers timing out.
  - Process execution is bounded and cleaned up.
  - Probe JSON is schema-valid and sanitised.
  - No external hosts are contacted in tests.
  - A missing required local group exits 2.
  - No `authenticated` or policy Pass without verified chain and identity.
  - macOS and Windows real-TLS status recorded as pending.
- **Blocker:** any unauthenticated check reported as Pass, or any policy Pass that relies on an indeterminate required result.

### Integration gate (after M2 and M3)

Both tools emit records under the same frozen contract. A combined rich report (`json-v2`, Markdown) renders the coverage ledger, suppressions and probe results consistently. Legacy JSON remains the exact five-key scanner envelope, with its bounded diagnostics on stderr. Privacy and redaction tests pass on the combined output.

### M4: References, skill and sample apps

- **Entry:** integration gate passed; primary citations available for H-08.
- **Work:**
  - Flat policy file with primary-source entries, reviewed for citation and scope.
  - Corrections in `algorithms.md`, `inventory.md` and `report-template.md`.
  - Skill instructions covering the four-section view, lazy capability flags and the action catalogue.
  - Capability, approval and refusal fixtures (QA-07).
  - All upstream distribution routes packaged.
  - Python and Node disposable sample apps with H-03 assertions, including rollback and compatibility.
  - Guidance checklists (H-04).
  - Golden `QUANTUM_SAFE.md`.
- **Exit:**
  - All unconditional evidence and every required platform job passes. Conditional platform evidence may remain pending only for a documented unsupported or unclaimed platform, and no parity or support claim is made for it. Review evidence is labelled as review, never as runtime success.
  - A dated Claude Code smoke test is recorded (mandatory).
  - Refusal tests pass for human-only and never actions.
  - Sample-app rollback is tested on disposable data.
  - No recommendation is presented without a current registry entry.
- **Blocker:** any recommendation without a cited, in-scope entry; any parity row missing its required evidence.

Not in Phase 06: CBOM export, dependency graphs, runtime monitoring, optional roles, baseline mode, automated SSH checks, macOS and Windows real TLS, hosts beyond the upstream routes.

## Release blockers (Phase 10)

1. **Provenance and licence.** Upstream attribution and copyright notices, the MIT licence and provenance notes are all present and reviewed.
2. **Clean package.** The release package is free of secrets and confirmed so. Release checksums and install instructions are published for every distribution route.
3. **Core evidence.** Every Core requirement and parity row has its required evidence type. There are no skipped required jobs and no skip counted as a pass.
4. **Deviations.** Each one is implemented, tested and documented with a migration note, labelled DEV or fix.
5. **Open defects.** No unresolved blocking or security-critical finding.
6. **Support matrix and limitations.** An explicit support matrix (hosts, operating systems, OpenSSL versions) and published known limitations, including what the tests cannot prove.
7. **Review of host-facing parts.** Review of the skill instructions, host guidance and tool boundaries.
8. **Independent review.** An independent qualified security review of the release candidate: the tools, the deviations and the skill's safety boundaries. The reviewer must be identified before the final candidate.

## Open items carried forward

| Item | Owner | Due before |
| --- | --- | --- |
| Review the H-08 registry entries (review-group statement cited; original lattice papers to be confirmed; RSA-2048 estimate cited) | haziqfaris | M4 exit |
| Review the IR 8547 corrections applied in three reference files (applied in M4) | haboque | M4 exit |
| H-04 guidance review using `docs/evidence/m4/H04-GUIDANCE-CHECKLIST.md` | haboque | M4 exit |
| First-time-user usability review (H-09) | REKA Labs | M4 exit |
| Create tag `contract-v1.0` on a599bbf | haziqfaris | Before M4 merge |
| Identify an independent qualified security reviewer | REKA Labs | Before the final release candidate |
