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
| 05 | QALIS methodology and traceability | haziqfaris | **In review** (v0.3) | PR #2: `docs/qalis/QALIS.md`, `TRACEABILITY.md`, `REVIEW-RESOLUTION.md` |
| 05b | Engineering specification, diagrams and implementation handoff (Core only) | haziqfaris | **Next** | Plan: `docs/qalis/SPEC-PLAN.md` |
| 06 | Core implementation: milestones M1 to M4 below | haboque | Planned | Starts after 05b is reviewed |
| 07 | Advanced features: optional roles, challenge protocol, baseline mode, Assured intensity | Both | Planned | After Core is verified |
| 08 | Portable onboarding and host compatibility checks beyond Claude Code | haboque | Planned | Dated host evidence |
| 09 | Regression, security, interoperability evidence; macOS and Windows real TLS | Both, plus independent reviewers | Planned | |
| 10 | Official public release and distribution | REKA Labs | Planned | Release blockers below |
| 11 | Community development, upstream and standards tracking | Everyone | Planned | |
| 12 | Separate QuantumScout modernisation initiative | REKA Labs and maintainers | Later | Outside this repository |

## Phase 06 milestone plan

The contributor review proposed three milestones. The order is right: freeze what exists, then make the scanner safe, then make the probe trustworthy. One milestone is added for the policy corrections, the skill instructions and the sample apps, which depend on the first three.

| | **M1: Freeze the upstream contract** | **M2: Scanner safety and reports** | **M3: Trustworthy TLS probe** | **M4: References, skill and sample apps** |
| --- | --- | --- | --- | --- |
| Goal | Bring in the pinned upstream components with provenance and prove nothing changed | Containment, redaction, coverage, suppression and report contracts | Authenticated, policy-based TLS results | Corrected references, skill instructions with capability flags and approvals, executed migration tests |
| Entry | Engineering specification (Core) reviewed; licence and provenance notes ready | M1 exit | M1 exit (can run in parallel with M2) | M2 and M3 exits; policy registry entries cited |
| Work | Import MIT components with attribution; pin the 49-test assertion manifest; golden differential corpus for 26 rules and 68 dependency signals; offline tests on Linux, macOS and Windows | TS-01 to TS-06, TS-10, TS-11; DEV-03, DEV-04, DEV-05 with migration notes; legacy JSON golden tests; `json-v2` | TS-07 to TS-09; DEV-02 truth table; `--policy`, `--ca-file`, `--format json`; pinned OpenSSL 3.5 or later in CI | G14 corrections in three reference files; flat policy file; capability evaluator and action catalogue tests; two disposable sample apps (Python, Node); golden `QUANTUM_SAFE.md` |
| Exit | 49 upstream tests pass unchanged on all three OSes; corpus outputs match upstream byte for byte (before any deviation) | All scanner TS requirements pass; legacy JSON golden tests pass; old-parser test passes | Full loopback matrix passes on Linux; truth-table tests pass for both policies; usage errors exit 2 within the deadline | All U-rows for skill, references and reports have executed or reviewed evidence of the listed type |
| Artefacts | Provenance notes; assertion manifest; corpus; CI run IDs | Test reports; migration notes; schema | Loopback harness; test certificates (throwaway); CI run IDs | Registry file; sample apps; reports; dated Claude Code smoke test |
| Blockers | Any upstream test failing or removed | Any canary leak or outside read | Any Pass without verified chain and identity | Any recommendation without a registry entry |

Not in Phase 06: CBOM export, dependency graphs, runtime monitoring, optional roles, baseline mode, macOS and Windows real TLS, non-Claude host adapters.

## Release blockers (Phase 10)

- Every Core requirement has evidence of its listed type, with no skipped required job.
- Deviations DEV-01 to DEV-05 implemented, tested and documented with migration notes.
- Independent qualified security review of the scanner, probe and deviations.
- Known limitations published, including what the tests cannot prove.

## Open items carried forward

| Item | Owner | Due before |
| --- | --- | --- |
| Link the original lattice-research announcement and review-group statement in the policy registry | haziqfaris | M4 |
| Apply the NIST IR 8547 correction in `algorithms.md`, `inventory.md` and `report-template.md` | haboque | M4 |
| Independent human security reviewer identified | REKA Labs | Phase 10 |
