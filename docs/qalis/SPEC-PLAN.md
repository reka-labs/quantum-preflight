# Plan for the Quantum Preflight engineering specification

**Status: Draft plan for review.** The specification itself is the next deliverable. The specification will be published as the *Quantum Preflight engineering specification*.

## Principles for the specification

- Built on the accepted upstream audit, the parity contract (U01 to U46) and QALIS v0.2.
- Every requirement has an ID, a source (parity row, gap, finding or QALIS principle), a measurable acceptance test and a status word.
- No requirement is written that the implementation phase cannot test.
- Small enough to read: the core specification stays under about 40 pages, with detail in appendices.

## Proposed structure

| # | Section | Main inputs | Output |
| --- | --- | --- | --- |
| 1 | Vision, objectives, scope and non-goals | Canon, QALIS §1 | Bounded scope statement |
| 2 | Users and onboarding | QALIS §1A, START.md | Three personas; first-session flows for chat-only, repository-reading and command-running assistants |
| 3 | System architecture | QALIS §3, §14 | Components (skill, scanner, TLS probe, references, policy registry, report writer, optional roles) and their boundaries; architecture and workflow diagrams |
| 4 | Native Claude skill package | U01 to U03, U43 | Package layout, manifests, progressive disclosure, size limits |
| 5 | Portable instructions for other assistants | QALIS §3 | Capability detection script, honest fallback text, adapter checklist per host |
| 6 | Functional requirements | U04 to U33, U46 | Requirement list with acceptance tests (`AT-…`) |
| 7 | Tool safety requirements | QALIS §15A, D1 to D6, G01 to G03 | Scanner and probe requirements with fixtures |
| 8 | Evidence and report schemas | QALIS §4, §5, §12 | JSON schemas: finding, inventory item, check result, change record, verification result, risk entry; legacy JSON compatibility |
| 9 | Standards and policy registry | QALIS §13, G14 | Registry format, initial entries with sources, review cadence |
| 10 | Permission and approval model | QALIS §8 | Action catalogue with approval rules and refusal tests |
| 11 | Optional agent roles and orchestration | QALIS §14 | Role contracts, shared evidence flow, sequential fallback |
| 12 | Non-functional requirements | Canon | Offline operation, no third-party packages for the scanner, performance bounds, accessibility of reports |
| 13 | Threat model | QALIS §15 | Untrusted repository content, prompt injection, secret leakage, over-reach, false assurance |
| 14 | Failure handling | QALIS §3, §4.3 | Behaviour for missing capability, tool failure, partial scans, stale policy |
| 15 | Test strategy | U44, U45, G13 | Preserved 49-test baseline, new fixture corpus, local TLS servers, refusal tests, OS matrix |
| 16 | Traceability and deviations | TRACEABILITY.md, DEV-01 to DEV-05 | Complete matrix to test IDs |
| 17 | Implementation phases and release gates | ROADMAP.md | Entry and exit criteria per phase |
| 18 | Known limitations and maintenance | G08, G09 | What the tool cannot see; upstream and standards tracking |

## Deliverables in the same pull request

- `docs/spec/SPECIFICATION.md` (sections 1 to 18)
- `docs/spec/schemas/*.json` (draft, not enforced)
- `docs/spec/diagrams/` (architecture, workflow, evidence flow, approval flow)
- `docs/spec/HANDOFF.md` for the implementation lead: order of work, first milestones, test fixtures to build first

## Suggested order of work for implementation (preview)

1. Preserve and run the 49 upstream tests in this repository.
2. Fix D1 to D6 with regression tests, behind compatibility flags where behaviour changes.
3. Local TLS test harness, then the verified-handshake result.
4. Policy registry and reference corrections.
5. Skill instructions with capability detection and the four-item user view.
6. Optional roles last.

Prepared with AI assistance.
