# Plan for the Quantum Preflight engineering specification

**Status: plan delivered.** The specification is in [docs/spec/](../spec/SPECIFICATION.md). The specification will be published as the *Quantum Preflight engineering specification*.

## Principles for the specification

- Built on the accepted upstream audit, the parity contract (U01 to U46), QALIS v1.0 and the review resolution record (R01 to R24, S01 to S17, T01 to T06), including the Phase 05b handoff requirements H-01 to H-10.
- Every requirement has an ID, a source (parity row, gap, finding or QALIS principle), a measurable acceptance test and a status word.
- No requirement is written that the implementation phase cannot test.
- Small enough to read: the core specification stays under about 40 pages, with detail in appendices.
- Every requirement is tagged Core, Advanced or Future (QALIS §1B). The Phase 06 specification is written in full only for Core.

## Proposed structure

| # | Section | Main inputs | Output |
| --- | --- | --- | --- |
| 1 | Vision, objectives, scope and non-goals | Canon, QALIS §1 | Bounded scope statement |
| 2 | Users and onboarding | QALIS §1A, START.md | Three personas; first-session flows for chat-only, repository-reading and command-running assistants |
| 3 | System architecture | QALIS §1B, §3, §8 | Core components (skill, scanner, TLS probe, references, flat policy file, report writer) and their boundaries; which protections are enforced in code and which are advisory; architecture and workflow diagrams. No services or databases |
| 4 | Native Claude skill package | U01 to U03, U43 | Package layout, manifests, progressive disclosure, size limits |
| 5 | Capability evidence and portable instructions | QALIS §3 | Capability flag contract with lazy, scoped checks (not a universal detection script); `permitted` versus observed states; evaluator tested with simulated hosts; dated Claude Code smoke tests; all upstream distribution routes packaged; other hosts marked not tested |
| 6 | Functional requirements | U04 to U46; handoff H-01 to H-04 | Requirement list with named acceptance tests (`AT-…`), including guidance checklists for U32 to U41 |
| 7 | Tool safety requirements | QALIS §15A, §16; D1 to D6; G01 to G03; H-05, H-06 | Scanner and probe requirements with fixtures; TLS truth table; auxiliary input contract; comment syntax per file class |
| 8 | Report contracts | QALIS §4.2, §5, §16 DEV-04; H-07 | Frozen legacy JSON contract; **one** compact versioned evidence report (`json-v2`) reusing a single record shape for checks, changes and verification; probe JSON. Further schemas only when a consumer needs them |
| 9 | Standards and policy registry | QALIS §13, G14; H-08 | Registry format, entries with primary citations, review cadence |
| 10 | Permission and approval model | QALIS §8 | Action catalogue with approval rules and refusal tests |
| 11 | Optional roles (Advanced) | QALIS §14 | Role responsibilities and sequential fallback; outline only until Core is verified |
| 12 | Non-functional requirements | Canon | Offline operation, no third-party packages for the scanner, performance bounds, accessibility of reports |
| 13 | Threat model | QALIS §15 | Untrusted repository content, prompt injection, secret leakage, over-reach, false assurance |
| 14 | Failure handling | QALIS §3, §4.3 | Behaviour for missing capability, tool failure, partial scans, stale policy |
| 15 | Test strategy | QALIS §15A, §17; U44, U45, G13 | Evidence types U, F, I, P, H, Q per requirement; pinned 49-test assertion manifest; golden differential corpus; Linux loopback TLS; offline tests on Linux, macOS and Windows; two disposable sample apps; no green gate on skipped required jobs |
| 16 | Traceability and deviations | TRACEABILITY.md, DEV-01 to DEV-05 | Complete matrix to test IDs; DEV versus fix labels; per-row tier and evidence state |
| 17 | Implementation phases and release gates | ROADMAP.md | Entry and exit criteria per phase |
| 18 | Known limitations and maintenance | G08, G09 | What the tool cannot see; upstream and standards tracking |

## Deliverables in the same pull request

- `docs/spec/SPECIFICATION.md` (sections 1 to 18)
- `docs/spec/schemas/` with four draft schemas: legacy JSON contract, `json-v2` (including evidence, capability and approval records), probe JSON and policy registry
- `docs/spec/diagrams/` (architecture, workflow, evidence flow, approval flow)
- `docs/spec/HANDOFF.md` for the implementation lead: order of work, first milestones, test fixtures to build first

## Implementation order

Phase 06 milestones, entry and exit criteria are in [ROADMAP.md](../ROADMAP.md#phase-06-milestone-plan).

Prepared with AI assistance.
