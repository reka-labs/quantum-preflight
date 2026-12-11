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
| 05 | QALIS methodology and traceability | haziqfaris | **In review** | `docs/qalis/QALIS.md` v0.2, `docs/qalis/TRACEABILITY.md` |
| 05b | Engineering specification, architecture and diagrams, implementation handoff | haziqfaris | **Next** | Plan: `docs/qalis/SPEC-PLAN.md` |
| 06 | Claude-first core skill, scanner, references, safe workflows | haboque | Planned | Starts after 05b is reviewed |
| 07 | Optional specialist agent roles and permission boundaries | Both | Planned | |
| 08 | Portable onboarding and platform compatibility checks | haboque | Planned | |
| 09 | Regression, security, interoperability and benchmark evidence | Both, plus independent reviewers | Planned | |
| 10 | Official public release and distribution | REKA Labs | Planned | Release gates in the specification |
| 11 | Community development, upstream and standards tracking | Everyone | Planned | |
| 12 | Separate QuantumScout modernisation initiative | REKA Labs and maintainers | Later | Outside this repository |

## Open items carried forward

| Item | Owner | Due before |
| --- | --- | --- |
| Correct upstream NIST IR 8547 wording in the policy registry (confirmed against the final report) | haziqfaris | Phase 06 references |
| Add lattice-cryptanalysis context to the policy registry, citing original sources | haziqfaris | Phase 06 references |
| Reproduce macOS and Windows test matrix | haboque | Phase 09 |
| Local TLS test servers with OpenSSL 3.5 or later (no external hosts) | haboque | Phase 06 TLS work |
| Implement and test deviations DEV-01 to DEV-05 (approved 11 Dec 2026) | haboque | Phase 06 |
| Identify an independent human security reviewer | REKA Labs | Phase 10 |
