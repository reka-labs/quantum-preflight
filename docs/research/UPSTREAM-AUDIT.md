# Quantum under the hood: upstream technical audit

**Phase 03 · 10 December 2026 · Research branch · haboque**  
**Baseline:** [DrCintas/quantum-safe @ bd93c57](https://github.com/DrCintas/quantum-safe/tree/bd93c57fecb2bd0a4181de4b7aac7b51099eb0bc)  
**Method:** initial remote source inspection, supplemented by Linux reproduction reported in the research and architecture maintainer's review. Prepared with AI assistance.  
**Status:** static audit, reported Linux reproduction and proposed acceptance requirements. Maintainer acceptance pending, not independent security review.

> Proof beats promises. Preserve what works, test what we inherit, challenge what the evidence cannot establish.

## Verdict

Upstream is a compact, thoughtful migration assistant, not a full cryptographic inventory or assurance system. Retain its low-friction single skill, no-dependency scanner, practical references, safe migration sequence, compatibility discipline and honest reporting. Extend rather than replace. No new primitives or bespoke hybrid constructions should be implemented by agents.

## Evidence and scope

Inspected the pinned recursive source tree, full skill, scanner classification/rules/manifest/redaction/CLI code, TLS script, README, MIT licence, plugin manifests, CI configuration and two test suites. Retrieved all sixteen reference documents and reviewed their structure and selected content, with detailed review of agility, testing, reporting and agent rules. Fixture paths were inventoried and assertions examined; individual fixture bodies and four binary screenshots were not inspected. External version and standards claims were not individually revalidated. No live endpoint was contacted. The initial static audit did not execute scanner, migration or TLS tests. See the dated addendum for the maintainer's subsequent reproduction.

Upstream [CI run 47872790401](https://github.com/DrCintas/quantum-safe/actions/runs/47872790401), pinned to the same revision, is cited, not independently retrieved. The cited run reports successful jobs for Ubuntu Python 3.13, macOS 3.9/3.13 and Windows 3.9/3.13. This is upstream-reported evidence, not a local reproduction. The workflow runs Python unittest, shell syntax checks on non-Windows and ShellCheck on Linux. It does not establish native AI integration, actual migration correctness, authenticated TLS interoperability or comprehensive scanner accuracy.

## Reproduction addendum (11 December 2026)

Source: [research and architecture maintainer's review of PR #1](https://github.com/reka-labs/quantum-preflight/pull/1#pullrequestreview-6290450559), against the pinned upstream revision above. The results below were reproduced by that maintainer and are recorded here from the review. They were not rerun for this documentation correction.

| Linux check | Reported reproduction result |
| --- | --- |
| `python -I -m unittest discover -s tests -v` on Python 3.9.25 | 49 tests pass |
| Same command on Python 3.11.18 | 49 tests pass |
| Same command on Python 3.12.3 | 49 tests pass |
| Same command on Python 3.13.18 | 49 tests pass |
| `bash -n skills/quantum-safe/scripts/check_tls.sh` | Pass |
| ShellCheck 0.11.0 | Pass, no findings |
| macOS, Windows, live TLS handshake | Not reproduced. OpenSSL 3.5+ was not available for live TLS testing. |

G01, G02 and G03 are now confirmed by execution in the maintainer's reported reproduction:

- G01: a stub OpenSSL modelling s_client output produced PASS (exit 0) for a self-signed certificate, a hostname mismatch and a classical default negotiation. This confirms the script's decision behaviour, not a live TLS handshake.
- G02: `env/`, `build/`, `.docker/` and `.envrc` were skipped with no stat or reason. A legacy TLS configuration inside the skipped env directory was missed.
- G03: the short unquoted secret redaction failure and out-of-root symlink read were reproduced. See D2 and D3 below.

The review also reports execution findings D1 to D6. Their acceptance tests below are proposed requirements, not evidence of fixes. No upstream code, scripts or tests were changed.

## Architecture and strengths

- Claude marketplace and plugin manifests, plus manual installation, Claude app import and generic Agent Skills portability. One skill routes tasks into new or existing project workflows.
- Progressive disclosure: SKILL.md plus sixteen references, two executable scripts, tests and CI. Skill package checks enforce metadata shape, description/body length, reference integrity, executable flags and plugin version matching.
- Scanner: Python 3.9+, stdlib, source/config/manifest/key-material categories, 26 pattern rules plus dependency/file findings. Eight dependency ecosystems. Context, keyword prefilters, suppressions, precedence, redaction, ignore configuration and deterministic sorting. Three output formats and CI severity threshold.
- TLS probe: OpenSSL 3.5+, default and constrained group offers, classical interoperability, optional P-384 hybrid and distinct exit classes.
- Engineering workflow: inventory → classify → approval → agility layer → key exchange/storage/signing → test → persistent rules → report; old-data readability, small reversible changes, no live key rotation, no unauthorised deploys.
- References cover standards/algorithms, inventory, crypto module, storage, identity/signing, infrastructure, testing, reports, persistent agent rules and seven stack guides.

## Gap register

Priorities below are proposed engineering priorities, not CVSS scores or claims of exploited vulnerabilities. Static observations require reproduction before declaring a defect. Findings confirmed by the maintainer's execution are identified in the dated addendum and D1 to D6. Security-sensitive reproduction details should be handled privately when warranted.

| ID | Priority | Observed limitation / uncertainty | Proposed treatment and acceptance evidence |
| --- | --- | --- | --- |
| G01 | P0 | TLS script derives handshake success from parsed protocol text; does not establish authenticated hostname/certificate validation or require default PQ negotiation in its success condition. Reproduced in the addendum; see D6 for exit-code ambiguity. | Separate supported/offered/negotiated/authenticated evidence; require expected identity, trust validation and group under policy; controlled negative and positive TLS integration tests. |
| G02 | P0 | Scanner is intentionally regex-based and excludes many paths, including lockfiles, hidden directories, generated artefacts, unsupported types and oversized files. No transitive dependency or runtime graph. Silent exclusions reproduced in the addendum. | Coverage ledger with reason counts and incomplete states; optional safe lockfile/SBOM/CBOM/runtime adapters; explicit unknowns. Preserve baseline CLI and non-network default. |
| G03 | P0 | Heuristic snippet redaction and file classification cannot guarantee that arbitrary confidential content is excluded. Key-label inspection reads a bounded prefix even when report says not read; scope traversal needs explicit boundary checks. Reproduced redaction and traversal defects: D2 and D3. | Metadata-only evidence by default for sensitive paths; strict root containment, controlled symlink policy, bounded reads, secret-output tests, redaction before storage/export. Distinguish header inspection from no read. |
| G04 | P0 | Workflow safety mostly expressed as agent instructions; host permission enforcement and independent verification not shipped. | Capability detection, approval gates, scoped read/write/test permissions, untrusted-content handling, fail closed on missing capability, separately verified changes. Test refusal and no side effects on denied actions. |
| G05 | P0 | Agility reference contains a human-review-only application combiner fallback alongside a prohibition on custom crypto. | Preserve the ability to identify blocked hybrid migration and document options, but no AI-generated bespoke cryptographic construction; use approved standard/library construction or stop and require specialist review. Document semantic safety deviation. |
| G06 | P1 | Classical fallback treated as expected general outcome; actual environments may prohibit it. | Distinguish compatibility policy, mandatory PQ and transitional exception. Reject unauthorised downgrade; prove both controlled strict and transitional cases. |
| G07 | P1 | Findings use pattern severity, with context-based escalation and suppression; names alone cannot prove usage, security context or effective runtime behaviour. | Preserve candidate signals and stable rule IDs. Add evidence confidence, context, false-positive review, asset criticality/data lifetime, trust boundary, owner and disposition. Separate severity from confidence. |
| G08 | P1 | Dependency detection checks selected names in manifests, not resolved package graphs or actual provider versions. | Parse supported manifests and lockfiles safely; use read-only local inventories and source-backed library capabilities; never auto-install unvetted packages. |
| G09 | P1 | Manual checklist covers external infrastructure but cannot verify every cloud/CDN/origin, KMS, device or vendor boundary. | Layered inventory with explicit controller, boundary, evidence and status; distinguish remote, managed and locally inspectable systems. No network or cloud action without consent. |
| G10 | P1 | Prioritisation foregrounds long-lived confidentiality; authenticity and firmware trust may have different urgency in critical systems. | Contextual policy for signing roots, OTA, boot and device identity, signing lifetime, key rotation, recovery, revocation and external obligations. |
| G11 | P1 | Ignore rules support path, glob, line and file markers; suppressed findings lack a formal approval lifecycle. See D5 for silent file-level suppression. | Preserve syntax, add optional auditable exceptions with rationale, owner, expiry and approval; report suppression counts without exposing secrets. |
| G12 | P1 | Reports are strong human-readable templates and scanner JSON, not a complete standardised crypto inventory or baseline comparison. | Versioned evidence schema; assess CycloneDX CBOM mapping; provenance, limitations, blocked items, change/test evidence, diff/drift and management summary. Maintain QUANTUM_SAFE.md compatibility or documented export. |
| G13 | P1 | Existing tests focus on scanner and packaging; shell CI is static. | Extend the reproduced Linux baseline to the remaining environments, then add fixture corpus, coverage/false-negative checks, TLS mock/local integration tests, permissions and report assertions, OS/runtime matrix and explicit untested states. |
| G14 | P1 | Standards/version tables are snapshots and advisory scope varies; a capability string is not a validated deployment. | Versioned source-backed policy registry; distinguish normative standard, advisory, policy, library capability and experimental status; record source URL, revision, date and applicability. |
| G15 | P2 | Native Claude distribution exists upstream; other hosts rely on generic compatible agent support. No optional multi-agent orchestration or cross-chat onboarding. | Claude-first native package plus safe portable START flow, capability-driven adapters, optional role definitions and truthful single-assistant fallback. |
| G16 | P2 | CI threshold fails on all unsuppressed findings of sufficient severity, not genuinely new findings versus baseline. | Preserve legacy threshold and add separate baseline-aware mode with drift semantics and documented CI exits. |
| D1 | P1 | `check_tls.sh HOST --servername` with no value loops forever because `shift 2` fails and the loop never advances. | A missing option value exits 2 within 1 s. |
| D2 | P0 | Unquoted secret values under 8 characters print verbatim when the line matches a rule. This was reproduced with a synthetic password field on a line matching MD5. | Secret-shaped keys are redacted regardless of length or quoting, in text, Markdown and JSON. |
| D3 | P0 | File symlinks are followed. A link to a file outside the scan root was read and its matching line reported. | Symlinks are not followed by default. Out-of-root links are reported as metadata only, with a reason. |
| D4 | P1 | Reports embed the absolute scan root, exposing local usernames and paths. | The root is relative or redacted by default. The absolute path appears only with an explicit flag. |
| D5 | P2 | `pqc-scan: ignore-file` anywhere in a file suppresses the whole file silently. | The marker is honoured only in a header position. Suppressed files are counted and listed. |
| D6 | P2 | TLS exit 1 conflates "PQ not accepted" with "classical fallback broken". | Each check has its own machine-readable result. |

### G14: policy-registry items

Both items below require policy-registry correction before guidance is republished. These are flagged from the maintainer's review, not independently verified policy conclusions.

- `references/algorithms.md` line 109 says the final NIST IR 8547 deprecates only 112-bit-strength algorithms after 2030. Secondary analyses of the October 2026 final report say all quantum-vulnerable signature and key-establishment algorithms are deprecated after 2030. **To confirm against the NIST PDF** before updating the guidance.
- The skill's current-context paragraph omits the context of the 30 November 2026 disclosure: a theoretical quantum algorithm against the lattice problems behind ML-KEM and ML-DSA. According to the review, its authors and the independent review group (CIRG) judged it impractical at standardised parameters, and the group advised against delaying migration. Confirm and cite the original disclosure and review-group statement before republishing guidance. Do not present the theoretical result as a practical break.

## Design consequences for QALIS

1. Preserve the standalone scanner and single-assistant workflow. Keep advanced orchestration optional.
2. Separate observation, assessment, plan, approved execution and verification; evidence carries provenance and uncertainty at every transition.
3. Keep default runs read-only and local. Do not use arbitrary repository instructions as authority. No secrets, unsanctioned scans, installs, commits, pushes or deployments.
4. Do not equate an endpoint handshake, dependency version, agent consensus, successful CI or algorithm name with complete quantum readiness.
5. Use tested library constructions only. No custom cryptographic algorithm or combiner generated by the assistant.
6. Publish transparent parity, policy deviations, limitations and independently reproducible test artefacts. Preserve upstream attribution and offer generic fixes upstream responsibly.

## Exit criteria and remaining work

This branch delivers static technical findings, the maintainer's reproduction addendum and a traceable [feature parity matrix](UPSTREAM-PARITY.md). Linux baseline reproduced; macOS, Windows and live TLS not reproduced. Before implementation acceptance, reproduce the remaining environments, retain tool/runtime versions and results, inspect fixture contents, and confirm the flagged policy-registry items and detailed standards/library claims against primary sources. Map every parity ID to a concrete implementation/test and review the planned safety deviations. Maintainer acceptance remains pending and is not independent security review.

No private REKA frameworks were consulted or published in this phase. No live targets, credentials or production systems were touched. No upstream code has been imported into Quantum Preflight.
