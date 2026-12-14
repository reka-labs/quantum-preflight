# M4 evidence: references, skill and sample applications

**Review 6294782830 (11 December 2026): changes required (R11 to R16). M4 is open.** The findings are resolved in f5bd4bb, 8268bd7 and 05dd5eb and are awaiting re-review; see the [remediation record](../remediation/REMEDIATION.md). The statement that follows, "automated exit criteria met", was not accurate at fd75e99 and is kept only as history. Original status: CI run 48717354015 (commit ed61b71): all 15 jobs passed. The M4 exit in SPECIFICATION section 17 also needs records that only a person can make: the first-time-user usability review (H-09), the H-04 guidance review and the H-08 review of the new registry entries. Those are **pending**, and no automated result stands in for them. "Passed" means the named check ran and passed in the stated environment. Nothing here is a security review or certification.

## Implementation summary

| WP | Delivered |
| --- | --- |
| WP4.1 (QP-IF-POLICY, H-08) | `references/policy-registry.json`, registry 2026.12: 15 entries from primary sources, each with section, retrieval date (2026-12-11) and review date (2027-06-11). Added for H-08: OpenSSL 3.5 release notes, the CIRG statement of 30 November 2026 on the lattice result, and the RSA-2048 resource estimate (arXiv:2505.15917). NIST IR 8547 wording corrected in `algorithms.md`, `inventory.md` and `report-template.md`; every policy statement in those files cites an entry ID. Lattice context added to the skill's current-context paragraph. |
| WP4.2 (QP-IF-CAP, QP-IF-APPROVAL, QA, U18, U42) | `SKILL.md` "How to work": four-part replies; learn mode makes no inspection claim; the SPEC 5.4 fallback texts; lazy capability checks and flags; the action catalogue with single-use approvals; every QALIS human-only and never action refused even with approval; refusal content; result words; independence; DEV-01 block on assistant-assembled hybrid KEMs. |
| WP4.3 (QP-IF-RULES, QP-IF-REPORT) | Rules block extended (DEV-01, approvals and human-only actions, untrusted content, bounded claims) with the upstream heading kept. Report template: readiness-status heading, coverage, assessment and capability lines, tier, owner and source columns, risk decisions, assessment record. `qp_report.py`: `policy` subcommand, policy-reference labelling ("not supported by current policy"), finding annotations, capabilities and suppressions in the record. Golden `QUANTUM_SAFE.md` and machine record for the samples. |
| WP4.4 (H-03, QP-IF-VERIFY) | `samples/python-app` (pyca/cryptography 51.0.1): AES-256-GCM envelopes with authenticated headers, algorithm and key IDs, read allowlist, Ed25519 and ML-DSA-65 signatures with any/both policy, staged re-encryption with dry run, checkpoint, commit and rollback. `samples/node-app`: AES-GCM agility and TLS settings with `X25519MLKEM768` first, probed end to end. No cryptographic construction is assembled by the samples. |
| WP4.5 (H-04) | `docs/evidence/m4/H04-GUIDANCE-CHECKLIST.md`: 169 source-to-topic items for U32 to U41, generated from the guidance and kept in step by a test. Runtime scenarios: Python and Node samples; Go (`crypto/tls` defaults, hard-coded curves, `GODEBUG=tlsmlkem=0`). |
| WP4.6 (QP-PAR-U43) | Renamed to `skills/quantum-preflight/` and plugin `quantum-preflight` 2.0.0-dev. Every changed upstream file is a recorded adaptation in `docs/evidence/m1/import-manifest.json`; changed upstream test methods are recorded in `assertion-manifest.json`. Upstream credited in the plugin description, NOTICE and script headers. |
| WP4.7 (QP-IF-DIST, H-09) | `tools/package_skill.py`: deterministic archive with SHA-256 (no release published). `tools/plugin_smoke.sh`: native plugin validate, marketplace add, install, list and details in a throwaway configuration. README and START describe the development preview and install routes. |

## Tests executed

| Test file | Tests | Covers |
| --- | --- | --- |
| `qp_tests/test_m4_registry.py` | 6 | Registry passes schema and SR-P; primary hosts only; every cited ID exists; policy statements cite entries; IR 8547 error gone; no entry past review |
| `qp_tests/test_m4_skill.py` | 20 | U42 and QA-07 refusal lists and wording; QA-13 and QA-16 (U part); IF-CAP flags and fallbacks; IF-RULES content; IF-REPORT oracle on the template and the golden report; golden record equals a fresh scan; QA-06 policy labels for missing, draft, superseded and out-of-date entries; annotation limits; `policy` command exit codes |
| `qp_tests/test_m4_guidance.py` | 5 | H-04 checklist matches guidance and review stays pending; Go runtime scenario (3 cases) |
| `qp_tests/test_m4_package.py` | 5 | Deterministic archive and checksum; layout; executable bits; manifest and frontmatter agree; manual-copy route runs from an extracted copy |
| `samples/python-app/tests` | 15 | Round trip, tamper, wrong key, unknown and disallowed IDs fail closed, readers before writers, signature policies, re-encryption dry run, resume, rollback |
| `samples/node-app/test` | 3 | Envelope agility and tamper; end-to-end authenticated probe of the Node TLS server |
| Upstream `tests/` | 49 | All pass after recorded adaptations |
| `tools/plugin_smoke.sh` | 1 | Native Claude Code plugin route |

Local results (Linux, 2026-12-11): upstream 49 OK; Quantum Preflight 147 OK with 2 skipped (Windows-only junction case and one POSIX-user case); samples 15 and 3 OK; Python 3.9 rerun of the M4 and IG files OK with ResourceWarnings as errors.

### CI run 48717354015 (ed61b71): all 15 jobs passed

| Job | Environment observed | Result |
| --- | --- | --- |
| baseline ubuntu py3.11, py3.13; container py3.9; macos-15 py3.9, py3.13; windows-2025 py3.9, py3.13 | macOS with GNU bash 3.2.57 | Upstream 49 OK in every job; Quantum Preflight 147 tests OK. Skips are the loopback and Go tests (run in the integration job), the schema layer where jsonschema is absent, platform-specific cases, and on Windows the Bash probe |
| offline (`--network none`) | python:3.13-slim-bookworm, pinned digest | 49 OK; 147 OK (16 skipped) |
| TLS loopback integration | alpine:3.22, pinned digest; OpenSSL 3.5.10 (1 Dec 2026); Go 1.24.13; Node 22.24.0 with OpenSSL 3.5.10 | Probe 29 OK; Go scenario 5 OK; Node end to end 3 pass, 0 fail |
| sample applications | ubuntu-24.04, Python 3.13, cryptography 51.0.1 | 15 OK |
| Claude Code plugin smoke test | ubuntu-24.04, `@anthropic-ai/claude-code@2.1.345` in a local prefix | smoke: ok |
| shared contract | jsonschema 4.26.0 | 16 valid, 76 invalid as expected, 990-row truth table; contract and registry tests OK |
| shell (3) | ShellCheck 0.9.0 on Linux | Pass |

### Dated Claude Code smoke record (final-name package)

| Date | Where | Claude Code | Steps | Result |
| --- | --- | --- | --- | --- |
| 2026-12-11 | Local Linux, throwaway `CLAUDE_CONFIG_DIR` and `HOME` | 2.1.345 | validate, marketplace add (local checkout), install `quantum-preflight@quantum-preflight`, list, details | Validation passed; installed and enabled at user scope; component inventory lists one skill, `quantum-preflight` |
| 2026-12-11 | CI job "Claude Code plugin smoke test", ubuntu-24.04 | 2.1.345 (pinned npm package) | Same script | Pass (run 48717354015) |

The plugin loader discovered and parsed the skill. Invoking the skill inside an authenticated model session was not run: it needs a signed-in session, which this work does not use. That step belongs to the usability review below.

### CI runs during M4

| Run | Commit | Result |
| --- | --- | --- |
| 48715499936 (push), 48715520709 (PR) | e634326 | Windows failed: the registry test used OS path separators as keys. Fixed in abdb954. Plugin smoke test, samples and the Node end-to-end test passed on their first run. |
| 48715804140 | abdb954 | All jobs passed, including the Go scenario in the Alpine OpenSSL 3.5 job |
| 48716649209 | ce481e9 | Golden report test failed in every baseline job and the offline job: the fixture had counted cache directories left by local sample runs. Fixed in ed61b71 (the builder scans a clean copy). |
| 48717354015 | ed61b71 | All 15 jobs passed |

## Requirement coverage

| Requirement | Evidence | Result |
| --- | --- | --- |
| QP-IF-POLICY (U part), H-08 citations | test_m4_registry; registry entries | Pass (U). H-08 review: pending |
| QP-QA-06 | PolicyLabels | Pass (U, F). H part pending |
| QP-PAR-U42, QP-QA-07 | Refusals | Pass (U, F). Host behaviour (P) and review (H): pending |
| QP-QA-13, QP-QA-16 | Conversation | Pass (U). First-time-user completion (H): pending |
| QP-IF-CAP, QP-IF-APPROVAL | Conversation, Refusals; contract rules SR-V8 | Pass (U). Host checks (P) and review (H): pending |
| QP-IF-RULES | RulesBlock | Pass |
| QP-IF-REPORT | Report (template, golden, fresh scan) | Pass |
| H-03, QP-PAR-U19 to U24, U28 | Sample tests; Node end to end; DEV-01 block | Pass (F, I). Guidance review (H): pending |
| QP-PAR-U32 to U41 (H-04) | Checklist; Python, Node and Go scenarios | Checklist ready; review pending |
| QP-PAR-U43 | Package tests; recorded adaptations | Pass |
| QP-IF-DIST, QP-PAR-U01, U02 | Package tests; plugin smoke record | Claude Code plugin and manual copy: Pass. Claude app ZIP upload: layout checked, real upload pending and unclaimed. Generic Agent Skills hosts: not tested, unclaimed |
| H-09 usability | None | Pending |

## Deviations and adaptations

- Rename: every changed upstream file and test method is recorded with label, requirement and reason.
- Inherited absolute assurances reworded to bounded wording (SKILL.md description and three sentences, one guidance sentence, the report heading), per SPEC 6.1 and 6.2.
- `.gitignore` gains `dist/`.
- The FIPS 206 entry is deliberately `draft`; `qp_report.py policy` lists it as unable to support a recommendation and exits 0 unless an entry is past review.

## Limitations

- Sample apps are disposable fixtures; fixture rollback is not proof of production recovery.
- The Go scenario proves the Go 1.24 defaults on loopback only. JVM, .NET, Rust and the other stacks have source review only.
- The lattice entry cites the review group's statement. The original papers it links were not retrieved directly; the H-08 reviewer should confirm them.
- Refusals are advisory unless the host enforces permissions.
- Registry entries are due for review on 2027-06-11; after that date the registry test fails until a person re-checks the sources.

## Remaining work for M4 exit (human)

1. First-time-user usability review (H-09, QA-16): a person new to the project installs the plugin and completes Learn or Assess using the four parts.
2. H-04 review: a reviewer records verdicts in the checklist.
3. H-08 review of the registry entries, including the original lattice papers.
4. Maintainer action from M1: create tag `contract-v1.0` on a599bbf.

Prepared with AI assistance.
