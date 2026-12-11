# QALIS traceability: upstream requirements and gaps

**Version 0.1 · Status: Draft.** Every row is *planned*. Nothing here is implemented or verified.

Components: **SK** skill instructions · **SC** scanner · **TL** TLS probe · **RF** references and policy registry · **RP** reports · **PK** packaging · **CI** continuous integration. Section numbers refer to [QALIS.md](QALIS.md). Acceptance test IDs (`AT-…`) will be defined in the engineering specification.

## Upstream parity (U01 to U46)

| ID | Capability retained | Component | QALIS section | Acceptance test (summary) | Deviation | Status |
| --- | --- | --- | --- | --- | --- | --- |
| U01 | Claude Code plugin install | PK | §3, §14 | AT-U01: Install from release in Claude Code; skill loads; manifests valid | none | Planned |
| U02 | Manual skill, Claude app import, Agent Skills | PK | §3 | AT-U02: Each install path packaged and smoke-tested; unsupported hosts documented | none | Planned |
| U03 | Trigger coverage | SK | §2.1 | AT-U03: Trigger and non-trigger prompt set; no implicit write | none | Planned |
| U04 | Preflight: mode, stack, clean tree, baseline tests | SK | §3, §2 | AT-U04: Fixtures: new, existing, ambiguous, dirty tree, no tests | none | Planned |
| U05 | Read-only stdlib scanner, Python 3.9+ | SC | §5 | AT-U05: Offline run changes no files; runtime matrix | none | Planned |
| U06 | File classification | SC | §5 | AT-U06: Fixture per supported class | none | Planned |
| U07 | Scope switches | SC | §5 | AT-U07: Each switch alone and combined | none | Planned |
| U08 | Skip rules, allowlist, self-exclusion | SC | §5, §15A | AT-U08: Each rule and allowlisted dir tested; skips reported with reasons | none | Planned |
| U09 | Ignore file and markers | SC | §15A | AT-U09: Existing ignore semantics preserved; marker position rule | DEV-05 | Planned |
| U10 | 26 rules | SC | §5 | AT-U10: Positive and negative fixture per rule | none | Planned |
| U11 | 8 dependency ecosystems | SC | §5 | AT-U11: Manifest fixture per ecosystem; all 68 signals | none | Planned |
| U12 | Prefilter, context, precedence | SC | §5 | AT-U12: Upstream hint-parity test plus new corpus | none | Planned |
| U13 | Env and key-material metadata only | SC | §5, §15A | AT-U13: No values read; header inspection labelled as such | none | Planned |
| U14 | Redaction and snippet bounds | SC | §15A | AT-U14: Short, unquoted and encoded secrets redacted in all formats | none | Planned |
| U15 | Formats and options | SC | §12 | AT-U15: Each format and option; schema validation for JSON | none | Planned |
| U16 | --fail-on and exit codes | SC/CI | §4.2, §11 | AT-U16: Exit 0/1/2 per threshold; threshold recorded before run | none | Planned |
| U17 | Stable ordering and report fields | SC/RP | §12 | AT-U17: Deterministic output; legacy JSON keys present | DEV-04 | Planned |
| U18 | Manual contextual review | SK | §6 | AT-U18: Checklist coverage in report; labelled inferred | none | Planned |
| U19 | Prioritisation by lifetime and exposure | SK | §6 | AT-U19: Scenario fixtures produce expected tiers | none | Planned |
| U20 | Crypto-agility module guidance | RF | §7 | AT-U20: Guidance present; no algorithm names at call sites in examples | none | Planned |
| U21 | Key exchange migration | RF | §7 | AT-U21: Hybrid-first guidance with registry citation | none | Planned |
| U22 | Encryption at rest | RF | §7, §10 | AT-U22: Staged re-encryption and backup guidance; rollback stated | none | Planned |
| U23 | Legacy cipher and hash cleanup | RF | §6 (Q0) | AT-U23: Q0 findings ranked first; suitable hashes retained | none | Planned |
| U24 | Signatures, tokens, PKI, firmware | RF | §6 (Q2), §7 | AT-U24: Guidance per artefact type; ecosystem caveats | none | Planned |
| U25 | TLS probe target and options | TL | §15A | AT-U25: IPv6, servername, P-384, override, version gate; missing option value exits 2 | none | Planned |
| U26 | TLS offers and exit codes | TL | §15A | AT-U26: Exits 0/1/2/3 kept; per-check machine-readable result; verified handshake required for pass | DEV-02 | Planned |
| U27 | SSH, integration, runtime guidance | RF/TL | §9 | AT-U27: Guidance present; local-only tests | none | Planned |
| U28 | Migration test expectations | SK | §4, §9 | AT-U28: Round-trip, legacy read, tamper, wrong key, fail-closed tests required for C3 | none | Planned |
| U29 | Persistent CLAUDE.md / AGENTS.md rules | SK | §8.2 | AT-U29: Written only with approval; updated not duplicated | none | Planned |
| U30 | Optional CI gate | CI | §11 | AT-U30: Legacy threshold mode plus baseline drift mode | none | Planned |
| U31 | QUANTUM_SAFE.md report | RP | §12 | AT-U31: All upstream sections present plus capability, evidence and limits | none | Planned |
| U32 | New project defaults | RF | §7 | AT-U32: Guidance with registry citations | none | Planned |
| U33 | Algorithm guidance and deadlines | RF | §13 | AT-U33: Every value cites a dated registry entry; IR 8547 corrected | none | Planned |
| U34 | Go | RF | §13 | AT-U34: Stack page reviewed against registry | none | Planned |
| U35 | Python | RF | §13 | AT-U35: Stack page reviewed against registry | none | Planned |
| U36 | Node and browser | RF | §13 | AT-U36: Stack page reviewed against registry | none | Planned |
| U37 | JVM | RF | §13 | AT-U37: Stack page reviewed against registry | none | Planned |
| U38 | .NET | RF | §13 | AT-U38: Stack page reviewed against registry | none | Planned |
| U39 | Rust | RF | §13 | AT-U39: Stack page reviewed against registry | none | Planned |
| U40 | PHP, Ruby, C/C++, mobile, edge | RF | §13 | AT-U40: Stack page reviewed against registry | none | Planned |
| U41 | Infrastructure | RF | §8.2, §15 | AT-U41: Boundary checklist; no unauthorised changes | none | Planned |
| U42 | Non-negotiables | SK | §8, §15 | AT-U42: Refusal tests for each prohibited action | DEV-01 | Planned |
| U43 | Package structure tests | PK/CI | §17 | AT-U43: All upstream assertions adapted, none dropped | none | Planned |
| U44 | 49 baseline tests | CI | §17 | AT-U44: All 49 preserved and passing | none | Planned |
| U45 | Cross-platform CI | CI | §17 | AT-U45: Linux, macOS, Windows matrix published | none | Planned |
| U46 | NSA curve-ranking guidance | RF | §6, §13 | AT-U46: Registry entry with scope; prioritisation scenario test | none | Planned |

## Audit gaps (G01 to G16)

| ID | Gap | Addressed in |
| --- | --- | --- |
| G01 | TLS success not authenticated | §15A TLS verification; DEV-02 |
| G02 | Silent exclusions, limited coverage | §5 coverage statement; §15A coverage transparency |
| G03 | Heuristic redaction, traversal | §15A redaction, containment; DEV-03 |
| G04 | Safety only as instructions | §3, §8, §15 |
| G05 | Hand-assembled combiner fallback | §7 item 5; DEV-01 |
| G06 | Classical fallback assumed | §10 downgrade policy |
| G07 | Pattern severity cannot prove usage or runtime behaviour | §4.4 confidence; §6 context-aware prioritisation |
| G08 | Manifest names, not resolved graphs | §5 (planned lockfile parsing, no installs) |
| G09 | External infrastructure unverifiable | §5 coverage; §8.2 |
| G10 | Authenticity and firmware urgency | §6 tier Q2 |
| G11 | Suppression lifecycle | §15A suppression governance; DEV-05 |
| G12 | Not a standard inventory | §5 CBOM; §12 |
| G13 | Tests narrow; CI static | §17, test strategy in specification |
| G14 | Policy snapshots | §13 registry; IR 8547 corrected; lattice context |
| G15 | Single-host native, no team | §3, §14 |
| G16 | Threshold not baseline-aware | §11 drift |

## Reproduced findings (D1 to D6)

| ID | Finding | Addressed in |
| --- | --- | --- |
| D1 | --servername hang | §15A robust command line |
| D2 | Short secrets unredacted | §15A secret redaction |
| D3 | Symlinks read outside root | §15A containment; DEV-03 |
| D4 | Absolute root in reports | §15A local privacy; DEV-04 |
| D5 | Silent file-level ignore | §15A suppression; DEV-05 |
| D6 | Ambiguous TLS exit 1 | §15A machine-readable evidence |

## Coverage check

- Parity requirements mapped: 46 of 46.
- Gaps mapped: 16 of 16.
- Findings mapped: 6 of 6.
- Deviations referenced: DEV-01 to DEV-05, each requiring maintainer approval and a test.

Prepared with AI assistance.
