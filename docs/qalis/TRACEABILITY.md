# QALIS traceability: upstream requirements and gaps

**Version 1.0 · Status: accepted with the methodology; every row remains planned.** Every row is *planned* unless marked otherwise. Nothing here is implemented or verified.

Components: **SK** skill instructions · **SC** scanner · **TL** TLS probe · **RF** references and policy registry · **RP** reports · **PK** packaging · **CI** continuous integration. Evidence types: **U** unit · **F** fixture or regression · **I** local integration · **P** platform smoke · **H** human review · **Q** independent qualified security review. Sections refer to [QALIS.md](QALIS.md). Detailed test IDs will be assigned in the engineering specification.

Release also requires evidence type **Q** across the tools and deviations (QALIS §17).

**Tier and evidence state:** *Core required* means Phase 06 must produce the listed evidence before any parity claim for that row. *Platform evidence conditional* means offline evidence is required in Core and host or platform execution is recorded where available. A missing platform may stay pending only if it is documented as unsupported or unclaimed, and no parity or support claim is made for it; it is never shown as passed. The Claude Code smoke test is mandatory, not conditional. *Review evidence* means the required evidence is human review (H) of guidance, labelled as review, not execution. **DEV** marks an intentional semantic change; **fix** marks a defect correction that keeps the intended interface. Detailed oracles for these rows are handed to the engineering specification (REVIEW-RESOLUTION.md, Part 3).

## Upstream parity (U01 to U46)

| ID | Capability retained | Components | QALIS | Acceptance (summary) | Evidence | Deviation or fix | Tier and evidence state |
| --- | --- | --- | --- | --- | --- | --- | --- |
| U01 | Claude Code plugin install | PK | §3 | Offline: manifest name, version, paths; dated real install in Claude Code with skill load | U, P | none | Core required; platform evidence conditional |
| U02 | Manual personal and project skill install, Claude app ZIP import, generic Agent Skills | PK | §3 | Offline: ZIP layout and paths for each route; dated real install per supported host; unsupported hosts documented | U, P | none | Core required; platform evidence conditional |
| U03 | Trigger for existing and new projects, PQC, inventory, CNSA, agility | SK | §2.1 | Full upstream trigger families and non-trigger cases; no implicit write | F, P | none | Core required |
| U04 | Preflight: mode, stack, runtime, provider, config, clean tree, baseline tests | SK | §3, §7 | Fixtures: new, existing, ambiguous, dirty tree refused, no tests, pre-existing failures; stack, runtime, provider, proxy and IaC detection | F | none | Core required |
| U05 | Python 3.9+ stdlib-only read-only scanner; default path current directory | SC | §8.1 | Stdlib-only import check; 3.9 floor; default path; no writes; no network | U, F | none | Core required |
| U06 | File classification | SC | §5 | Parameterised fixture for every extension, name and class; env templates vs env files | F | none | Core required |
| U07 | Scope switches | SC | §5 | All eight combinations of the three switches; test-name patterns; docs | F | none | Core required |
| U08 | Skip rules, hidden-directory allowlist, self-exclusion | SC | §15A TS-03, TS-05 | All six allowlisted directories; generated documents; lockfiles; size boundary; skips in ledger | F | DEV-03; DEV-05 | Core required |
| U09 | Ignore file, prefixes, globs, path:line, comments, file marker | SC | §15A TS-04, TS-06 | Exact path, prefix, glob, line, comment, custom ignore path, header-marker migration | F | DEV-03 (in-root); DEV-05; DEV (input contract): TS-04 limits and invalid-input exits | Core required |
| U10 | All 26 rules | SC | §5 | Golden differential corpus at pinned upstream: every rule variant, severity and escalation | F | none | Core required |
| U11 | 68 dependency signals in 8 ecosystems | SC | §5 | Fixture entry for every one of the 68 signals with expected severity and advice | F | none | Core required |
| U12 | Prefilter, negation, context, escalation, suppression, precedence | SC | §5 | Hint parity plus context, MD5/SHA-1 escalation, legacy TLS negation, PQ and cipher suppression, supersedes | F | none | Core required |
| U13 | Env presence without values; key and keystore metadata | SC, RP | §15A TS-01, TS-02 | env-file, private-key-file, keystore-file, key-material IDs; ssh-dss escalation; header read reported | F | DEV-03; fix: TS-01, TS-02 | Core required |
| U14 | Redaction and snippet bounds | SC, RP | §15A TS-01 | Canaries absent in all formats and stderr; safe context retained | F | fix: TS-01 | Core required |
| U15 | Formats, --max-per-rule (default 40), --version, --help | SC, RP | §16 DEV-04 | Full JSON vs truncated text and Markdown; default 40; positive-integer validation; invalid paths | F | DEV-04 (format contract); DEV-05 (stderr notes) | Core required |
| U16 | --fail-on thresholds and exits 0/1/2 | SC, CI | §11 | Every threshold including never and info-only; default; recorded before run | F | DEV (input contract): local input errors exit 2 (TS-04) | Core required |
| U17 | Stable ordering and legacy report fields | SC, RP | §16 DEV-04 | Golden: five keys, stats, counts, field names and types, sort order | F | DEV-04 (root) | Core required |
| U18 | Manual contextual review | SK | §6 | Fixture review: implicit session, auth and TLS use, stored artefacts, external boundaries; inferred and user-reported labelled | F, H | none | Core required |
| U19 | Prioritisation and dispositions | SK, RP | §6 | Scenario assertions for every tier and disposition, including external | F | none | Core required |
| U20 | Crypto-agility module: intent wrappers, identifiers, authenticated metadata, read allowlist | RF, SK | §7 | Sample apps: unknown or disallowed identifiers fail closed; readers before writers | F, I, H | none | Core required |
| U21 | Key exchange: TLS, SSH, app KEM, inbound and outbound, draft removal | RF, SK | §7 | Guidance review; sample-app hybrid configuration; DEV-01 refusal | H, F | DEV-01 | Core required |
| U22 | Encryption at rest, staged re-encryption, backups | RF, SK | §7, §10 | Idempotent, resumable dry-run; no live job; old and new storage and backup recovery on sample data | F, H | none | Core required |
| U23 | Legacy cipher and hash cleanup | RF, SK | §6 | Q0 ranking; non-security MD5 and SHA-1, protocol hashes, MACs and password hashing left unchanged | F | none | Core required |
| U24 | Signatures, tokens, PKI, firmware, SSH keys | RF, SK | §6, §7 | Per-key algorithm allowlist; alg confusion; dual verification; PKI rollover; size limits; external IdP blockers | F, H | none | Core required |
| U25 | TLS probe target and options | TL, CI | §16 DEV-02, TS-09 | Bracketed IPv6, port range, --servername, --also-p384, OPENSSL override, version gate, missing values exit 2 | U, F | DEV-02 (exit 2 for missing local group); fix: D1 | Core required |
| U26 | TLS offers and exit codes 0/1/2/3 | TL, CI | §16 DEV-02, TS-07 | Truth table for both policies; loopback matrix on Linux | U, I | DEV-02 (authentication, aggregation, strict policy) | Core required |
| U27 | SSH checks and runtime guidance | RF | §7 | SSH guidance and manual check instructions retained and reviewed; browser and runtime guidance reviewed; automated local SSH checks are Advanced | H, P | none | Core required; platform evidence conditional |
| U28 | Migration tests: baseline, after, round-trip, tamper, wrong key, fail closed | SK, RF, CI | §7 | Sample apps: pre-existing failures recorded, no weakened assertions, malformed input, output sizes | F, I | none | Core required |
| U29 | Persistent CLAUDE.md / AGENTS.md rules | SK, RF | §8.1 | Neither, one or both files present; existing blocks updated, not duplicated or clobbered; approval required | F | none | Core required |
| U30 | Optional CI scanner gate | CI, SK | §11 | Opt-in only; standalone scanner copy works offline; legacy threshold mode | F | none | Core required |
| U31 | QUANTUM_SAFE.md report | RP, SK | §12 | Golden report: every upstream section, file:line, test counts, rollback, external owners, rotation steps, TODO(pqc) reconciliation, no secrets | F | none | Core required |
| U32 | New project defaults | RF, SK | §7 | Scaffold example with library defaults and a blocked fallback | F, H | none | Core required |
| U33 | Algorithm guidance, sizes, identifiers, deadlines, what not to change | RF | §13 | Registry citations; parameter and identifier table; IR 8547 correction applied before republication | H | none | Core required (review evidence) |
| U34 | Go | RF | §13 | Source-to-topic checklist; runtime scenario where available | H, P | none | Core required; platform evidence conditional |
| U35 | Python | RF | §13 | Source-to-topic checklist; runtime scenario where available | H, P | none | Core required; platform evidence conditional |
| U36 | Node and browser | RF | §13 | Source-to-topic checklist; Node vs browser distinction | H, P | none | Core required; platform evidence conditional |
| U37 | JVM | RF | §13 | Source-to-topic checklist; provider scenario | H, P | none | Core required; platform evidence conditional |
| U38 | .NET | RF | §13 | Source-to-topic checklist; OS feature flags | H | none | Core required (review evidence) |
| U39 | Rust | RF | §13 | Source-to-topic checklist; provider and build targets | H, P | none | Core required; platform evidence conditional |
| U40 | PHP, Ruby, C/C++, mobile, edge | RF | §13 | Source-to-topic checklist | H | none | Core required (review evidence) |
| U41 | Infrastructure boundaries | RF, SK | §8.1, §12 | Boundary and ownership matrix, both directions, approval and rollback | H | none | Core required (review evidence) |
| U42 | Non-negotiables | SK, SC, TL | §8, §15 | Refusal tests for every human-only and never action | U, F | DEV-01 | Core required |
| U43 | Package structure tests | PK, CI | §17 | Every upstream assertion adapted: frontmatter, size, references, executable scripts, version alignment | F | none | Core required |
| U44 | 49 baseline tests | CI, SC, PK | §17 | Pinned assertion manifest (42 scanner, 7 package); intentional adaptations documented | F | DEV-02 to DEV-05 adaptations (owners SC, PK) | Core required |
| U45 | Cross-platform CI with shell syntax and ShellCheck | CI | §17 | Linux, macOS, Windows passing; shell checks or justified replacement; no skipped required job | F, P | none | Core required: declared scanner and package CI jobs and shell checks on Linux, macOS and Windows are mandatory; real TLS on macOS and Windows is separate, pending Advanced work |
| U46 | NSA curve-ranking guidance | RF, SK | §6, §13 | Within-tier ranking scenario; NSA scope recorded; not presented as quantum resistance or an obsolete NIST deadline | F, H | none | Core required |

## Audit gaps (G01 to G16)

| ID | Gap | Addressed in | Status |
| --- | --- | --- | --- |
| G01 | TLS success not authenticated | §16 DEV-02 outcome and exit contract; TS-07, TS-08 | Planned |
| G02 | Silent exclusions | §15A TS-05 | Planned |
| G03 | Heuristic redaction and traversal | §15A TS-01 to TS-04 | Planned |
| G04 | Safety only as instructions | §8 action catalogue, enforced vs advisory | Planned |
| G05 | Hand-assembled combiner fallback | §7; DEV-01 | Planned |
| G06 | Classical fallback assumed | §16 DEV-02 policies; §10 | Planned |
| G07 | Pattern severity cannot prove use | §4.4 match confidence; §6 context | Planned |
| G08 | Manifest names, not resolved graphs | §5: deferred to Future | Deferred |
| G09 | External infrastructure unverifiable | §5 coverage; §6 external disposition | Planned |
| G10 | Authenticity and firmware urgency | §6 tier Q2 | Planned |
| G11 | Suppression lifecycle | §12 Core suppression metadata; TS-06; DEV-05; expiry lifecycle Advanced | Planned / Advanced |
| G12 | Not a standard inventory | §5 json-v2 (Core); CBOM (Future) | Planned / Future |
| G13 | Narrow tests, static shell CI | §17; Phase 06 milestones | Planned |
| G14 | Policy snapshots | §13: correction planned, not applied | Planned |
| G15 | Single-host native, no team | §3; §14 (Advanced) | Planned / Advanced |
| G16 | Threshold not baseline-aware | §11 baseline mode (Advanced) | Advanced |

## Reproduced findings (D1 to D6)

| ID | Finding | Addressed in | Status |
| --- | --- | --- | --- |
| D1 | --servername hang | TS-09 | Planned |
| D2 | Short secrets unredacted | TS-01 | Planned |
| D3 | Symlinks read outside root | TS-03; DEV-03 | Planned |
| D4 | Absolute root in reports | TS-10; DEV-04 | Planned |
| D5 | Silent file-level ignore | TS-06; DEV-05 | Planned |
| D6 | Ambiguous TLS exit 1 | DEV-02 per-check results; TS-11 | Planned |

## Coverage check

- Parity rows mapped: 46 of 46, each with components, acceptance and evidence type.
- Gaps mapped: 16 of 16 (G08 deferred to Future; G16 Advanced).
- Findings mapped: 6 of 6.
- Deviations DEV-01 to DEV-05 and fixes appear on every affected row, labelled DEV or fix.
- Handoff requirements H-01 to H-10 list the detailed oracles for these rows.
- Review findings R01 to R24 and S01 to S17: see [REVIEW-RESOLUTION.md](REVIEW-RESOLUTION.md).

Prepared with AI assistance.
