# Phase 06 implementation handoff

**To:** implementation lead (`haboque`) · **From:** research and architecture maintainer (`haziqfaris`)
**Status:** draft, for the implementation-readiness review. Nothing here is implemented.

## 1. What is fixed and what is yours to decide

**Fixed (do not reopen without a technical reason and maintainer approval):**
- the QALIS v1.0 decisions;
- DEV-01 to DEV-05;
- the legacy JSON contract;
- the DEV-02 outcome and exit contract;
- the TS-04 configuration input contract;
- the action catalogue;
- the Core, Advanced and Future boundary;
- the M1 to M4 order and gates.

**Yours to decide, as long as the observable behaviour and acceptance tests hold:**
- internal code structure;
- parsing technique;
- fixture organisation;
- CI tooling;
- the exact wording of diagnostics;
- how instrumentation for read counting is done.

## 2. Order of work

| WP | Work package | Requirements | Tests | Depends on |
| --- | --- | --- | --- | --- |
| WP1.1 | Import pinned upstream unchanged with attribution and provenance notes | QP-PAR-U01 to U46 (baseline) | AT-BASE-001 to 049 | Specification reviewed |
| WP1.2 | CI matrix (Linux, macOS, Windows; Python 3.9 and 3.13; shell checks) | QP-PAR-U44, U45 | AT-PAR-U44, U45 | WP1.1 |
| WP1.3 | Assertion manifest | QP-PAR-U44 | Appendix B §B1 | WP1.1 |
| WP1.4 | Golden corpus: 26 rules, 68 dependency signals | QP-PAR-U10, U11, U12 | AT-RULE-*, AT-DEP-* | WP1.1 |
| WP1.5 | Differential harness: same OS and runtime; normalise only absolute root value and line endings; record cross-OS upstream differences | H-01 | AT-PAR-U05 to U17 (baseline) | WP1.2, WP1.4 |
| WP1.6 | Freeze shared contract and schemas | QP-IF-JSONV2, QP-TS-11, H-07 | AT-IF-JSONV2, AT-TS-11 (schema) | WP1.1 |
| WP2.1 | Containment | QP-TS-03, QP-DEV-03 | AT-TS-03-* | M1 |
| WP2.2 | Configuration inputs | QP-TS-04, H-10 | AT-TS-04-* | M1 |
| WP2.3 | Redaction and key headers | QP-TS-01, QP-TS-02 | AT-TS-01-*, AT-TS-02-* | M1 |
| WP2.4 | Coverage ledger | QP-TS-05 | AT-TS-05-* | WP2.1 |
| WP2.5 | Header markers and self-marker adaptation | QP-TS-06, QP-DEV-05, H-06 | AT-TS-06-*, AT-BASE (self-scan) | M1 |
| WP2.6 | Output contract, `json-v2`, stderr, privacy | QP-DEV-04, QP-IF-LEGACY-JSON, QP-TS-10, QP-TS-11 | AT-DEV-04, AT-IF-LEGACY-JSON, AT-TS-10-* | WP2.1 to WP2.5 |
| WP2.7 | Scanner oracles | H-01 | AT-PAR-U05 to U18 | WP2.6 |
| WP3.1 | Probe argument validation and bounds (fix D1) | QP-TS-09 | AT-TS-09-* | M1 |
| WP3.2 | Parser | QP-TS-08, H-05 | AT-TS-08 | M1 |
| WP3.3 | Outcomes, policies, truth table | QP-TS-07, QP-DEV-02 | AT-TLS-TT | WP3.2 |
| WP3.4 | Trust handling (`--ca-file`) | QP-TS-04, QP-TS-10 | AT-TS-04 (CA cases) | WP3.1 |
| WP3.5 | Probe JSON | QP-TS-11, QP-IF-TLS | AT-IF-TLS | WP3.3 |
| WP3.6 | Linux loopback harness | QP-TS-07 | AT-TLS-INT | WP3.3, WP3.4 |
| IG | Integration gate | QP-IF-JSONV2, QP-IF-LEGACY-JSON | Combined-report tests | M2, M3 |
| WP4.1 | Policy registry and reference corrections | QP-IF-POLICY, H-08 | AT-IF-POLICY | IG, citations |
| WP4.2 | Skill instructions | QP-IF-CAP, QP-IF-APPROVAL, QP-QA-* | AT-QA-*, AT-IF-CAP, AT-IF-APPROVAL | IG |
| WP4.3 | Persistent rules and `QUANTUM_SAFE.md` | QP-IF-RULES, QP-IF-REPORT | AT-IF-RULES, AT-IF-REPORT | WP4.2 |
| WP4.4 | Python and Node sample apps | H-03, QP-IF-VERIFY | AT-PAR-U19 to U24, U28 | WP4.2 |
| WP4.5 | Guidance checklists | H-04 | AT-PAR-U32 to U41 | WP4.1 |
| WP4.6 | Packaging and distribution evidence | QP-IF-DIST, H-09 | AT-IF-DIST, AT-PAR-U01, U02 | WP4.2 |
| WP4.7 | Rename to `quantum-preflight` with manifest mapping | QP-PAR-U43 | AT-BASE (package), AT-PAR-U43 | WP4.6 |

## 3. Rules while implementing

1. **Test before change.** Run the M1 baseline before changing anything, and keep it green except for recorded adaptations.
2. **Record every adaptation.** Any change to an upstream assertion goes in Appendix B §B1, with its label (DEV, fix or rename) and its reason.
3. **Synthetic data only.** Fixtures use synthetic secrets. There are no external hosts in tests, and certificates are throwaway.
4. **No skipped required jobs.** A skipped required job is a failure. A pending platform is recorded as pending and unclaimed.
5. **No AI-assembled cryptography.** No cryptographic construction is written by AI (DEV-01).
6. **Status words.** Describe a tool as implemented only when its TS tests pass. Never describe anything as verified, safe or compliant.
7. **Commits.** Follow the repository conventions: accurate authorship, "Prepared with AI assistance." where it applies, no AI co-author lines.

## 4. Questions to settle early in M1

| # | Question | Proposed answer | Decide by |
| --- | --- | --- | --- |
| Q1 | How to provide Python 3.9 on Linux CI, since upstream excludes it | Pinned container image or explicit setup step | WP1.2 |
| Q2 | Windows replacement for shell syntax and ShellCheck | Run them under Git Bash if available; otherwise record a justified replacement | WP1.2 |
| Q3 | Instrumented read counting for TS-02 and TS-03 | Wrap file-open calls in tests; no production overhead | WP2.1 |
| Q4 | Pinned OpenSSL 3.5+ source for Linux CI | Container image with a recorded version and group list | WP3.6 |
| Q5 | Exact alert-to-outcome evidence for `negotiation_refused` | Determine from the pinned OpenSSL output format; ambiguous cases are `indeterminate` | WP3.2 |

## 5. Definition of done for Phase 06

- **Milestones.** M1 to M4 exit criteria are met, with the evidence listed in SPECIFICATION §17.
- **Parity.** Every Core requirement in Appendix A has its required evidence. Conditional platform evidence may be pending only for documented unclaimed platforms.
- **Migration notes.** Published for DEV-02 to DEV-05.
- **Readiness.** The release candidate is ready for the Phase 10 gates, including independent qualified security review.

Prepared with AI assistance.
