# Quantum Preflight engineering specification (Core)

**Version 0.1 · Status: Draft for implementation-readiness review · Phase 05b**
**Publisher:** REKA Labs · **Licence:** MIT · **Methodology:** [QALIS v1.0](../qalis/QALIS.md)

> Preparation, not promises.

This specification turns QALIS v1.0 into implementable requirements for Phase 06. It covers **Core** only; Advanced and Future items appear as boundaries, not requirements. Every requirement has an ID, source, component, tier, expected and failure behaviour, acceptance test, evidence type, milestone, dependencies, release implications and limitations in [Appendix A](appendix/A-REQUIREMENTS.md). Acceptance tests are listed in [Appendix B](appendix/B-ACCEPTANCE-TESTS.md). **No test listed here has been executed.** Every requirement is *planned*.

Where an implementation mechanism is uncertain, this document states the observable behaviour and the acceptance condition, not a design.

| Document | Purpose |
| --- | --- |
| [SPECIFICATION.md](SPECIFICATION.md) | This document (sections 1 to 18) |
| [appendix/A-REQUIREMENTS.md](appendix/A-REQUIREMENTS.md) | Requirement catalogue with all fields |
| [appendix/B-ACCEPTANCE-TESTS.md](appendix/B-ACCEPTANCE-TESTS.md) | Acceptance tests, upstream baseline manifest, rule and dependency inventories, TLS truth table |
| [schemas/](schemas/) | Draft JSON schemas (not enforced) |
| [diagrams/DIAGRAMS.md](diagrams/DIAGRAMS.md) | Architecture and workflow diagrams |
| [HANDOFF.md](HANDOFF.md) | Implementation handoff for Phase 06 |

---

## 1. Vision, objectives, scope and non-goals

**Vision.** Help anyone understand their exposure to quantum-era cryptographic risk and prepare safely, through the AI assistant they already use.

**Objectives**

1. Keep every functional capability of the pinned upstream skill (`DrCintas/quantum-safe@bd93c57`), subject to the five approved deviations.
2. Make the inherited tools safe: no secret leakage, no reads outside the scan root, no unauthenticated TLS success.
3. Make every claim traceable to evidence, and every security-critical decision a human one.
4. Stay usable by a first-time user through four plain sections.

**In scope (Core):** Claude Code skill package and the other upstream distribution routes; the scanner; the TLS probe; references and a flat policy file; skill instructions for Learn, Assess, Plan, Migrate and sequential Verify; `QUANTUM_SAFE.md`; persistent agent rules; CI templates.

**Non-goals:** a hosted service, database or dashboard; a cryptographic library or new algorithm; certification or compliance attestation; automated production changes; network scanning beyond a named, authorised target; Advanced and Future items (QALIS §1B).

## 2. Users and onboarding

### 2.1 Personas

| Persona | Needs | Typical mode and intensity |
| --- | --- | --- |
| **Curious learner** (manager, student, non-technical owner) | Plain explanation; a checklist to take to their team | Learn, Quick; no capabilities needed |
| **Developer** | Inventory of their codebase; prioritised fixes; safe migration steps | Assess, Plan, Migrate; Standard |
| **Security or platform engineer** | Evidence they can hand to reviewers; TLS checks; CI gate | Assess, Verify, Maintain; Standard |

### 2.2 First session

1. The assistant greets the user in plain language and asks what they want to do (section 1A of QALIS).
2. For Learn: no capability checks; conversation only; no claim of inspection.
3. For any other mode: the assistant checks only the capabilities that mode needs (section 5), reports them, and offers the nearest safe alternative if one is missing.
4. Findings are shown with how they are known. The next actions are listed in order, each marked if it needs approval.

Onboarding and mode selection are drawn in [diagrams/DIAGRAMS.md](diagrams/DIAGRAMS.md#2-onboarding-and-mode-selection).

### 2.3 Reference flows (acceptance for QA-13 and QA-16)

| Flow | Capabilities | Must show | Must not |
| --- | --- | --- | --- |
| RF-1 Learn | none | Four sections; plain language; checklist | Claim any inspection; run any check |
| RF-2 Assess, chat only | none | "I cannot read your repository here"; user-reported labels; how to run the scanner themselves | Present findings as observed |
| RF-3 Assess, read only | `read_repo` | Inferred labels; suggestion to run the scanner | Simulate scanner output |
| RF-4 Assess, full | `read_repo`, `run_commands` | Observed findings with provenance; coverage status | Report Partial coverage as complete |

## 3. System architecture

### 3.1 Components

| Component | ID | Form | Responsibility |
| --- | --- | --- | --- |
| Skill instructions | SK | `SKILL.md` plus references | Modes, capability checks, action catalogue, reporting, approvals |
| Scanner | SC | `scripts/pqc_scan.py` (Python 3.9+, standard library only) | Read-only inventory; legacy and `json-v2` output |
| TLS probe | TL | `scripts/check_tls.sh` (Bash, OpenSSL 3.5+) | Authenticated, policy-based TLS checks for one named target |
| References and policy | RF | `references/*.md`, `references/policy-registry.json` | Guidance and dated policy entries |
| Report generation | RP | Skill instructions using scanner and probe output | `QUANTUM_SAFE.md`, Markdown and `json-v2` reports |
| Packaging | PK | Plugin manifests, skill folder, ZIP layout | Distribution routes |
| Continuous integration | CI | Workflow files and test suites | Baseline, regression, platform matrix |

**No services, databases, daemons or network listeners.** The only network-capable component is the TLS probe, and only toward the target on its command line.

### 3.2 Boundaries and enforcement

| Boundary | Enforced in code | Advisory (host or instructions) |
| --- | --- | --- |
| Scanner reads only the scan tree and explicit configuration inputs | Yes (TS-03, TS-04) | |
| Scanner writes nothing and makes no network calls | Yes | |
| Probe connects only to the named target | Yes | Whether a person authorised the target |
| Redaction before output | Yes (TS-01) | |
| Repository edits, commands, publishing | | Yes (action catalogue, host permissions) |
| Human-only actions refused | | Yes (skill instructions) |

### 3.3 Repository layout (target after M4)

```
.claude-plugin/              marketplace.json, plugin.json
skills/quantum-preflight/
  SKILL.md
  references/                guidance pages, stacks/, policy-registry.json
  scripts/                   pqc_scan.py, check_tls.sh
tests/                       upstream suite (adapted), new suites, fixtures/
docs/                        qalis/, spec/, research/
START.md, README.md, NOTICE.md, LICENSE
```

In M1 the upstream layout and names (`skills/quantum-safe/`) are kept unchanged. Renaming to `quantum-preflight` is a recorded adaptation after M1, mapped against the assertion manifest.

The overall architecture and evidence flow are drawn in [diagrams/DIAGRAMS.md](diagrams/DIAGRAMS.md).

## 4. Skill packaging and distribution

Every upstream route is Core parity (U01, U02, H-09).

| Route | Contract | Evidence |
| --- | --- | --- |
| Claude Code plugin (marketplace) | `.claude-plugin/marketplace.json` and `plugin.json` validate; names, versions and paths agree with the skill folder; install loads the skill | U (manifest checks); **P (mandatory dated Claude Code install and load smoke test)** |
| Claude Code manual install | Personal (`~/.claude/skills/`) and project (`.claude/skills/`) copies load | U (layout); P (dated) |
| Claude app ZIP import | ZIP of the skill folder has the expected top-level layout and size limits | U (ZIP layout); P where available, otherwise pending and unclaimed |
| Generic Agent Skills | Skill folder follows the Agent Skills layout | U; host evidence pending and unclaimed until shown |

**Attribution.** `NOTICE.md` and package metadata retain the upstream author, repository, copyright notice and MIT licence. Plugin `author` identifies REKA Labs as publisher and credits the upstream author.

**Integrity at release.** Release archives carry SHA-256 checksums and install instructions for every route.

**Frontmatter and size.** The upstream package assertions (frontmatter shape, description and body length, reference integrity, executable scripts, manifest version alignment) are preserved and adapted to the new name (U43).

## 5. Capability evidence and portable instructions

### 5.1 Capability record

Each flag is recorded as:

```json
{"flag": "read_repo", "state": "available", "scope": "repository root as granted", "evidence": "listed root; read README.md", "time": "2026-12-11T09:00:00Z"}
```

`state` is one of `available`, `partial`, `permitted`, `denied`, `not_tested`, `unsupported` (QALIS §3).

### 5.2 Checks by mode (lazy)

| Mode | Flags checked | How |
| --- | --- | --- |
| Learn | none | n/a |
| Assess | `read_repo` or `read_supplied`; `run_commands` if available | List root and read one named file; run bundled scanner `--version` |
| Plan | as Assess | as Assess |
| Migrate | plus `write_files` | Approved scratch write, read-back, removal |
| Verify | as Assess; `delegate` only for Advanced | Separate session returns its own artefact |
| Probe | `network` | Only through an approved probe action; `permitted` until it connects |

Checks never run repository code, never exceed the granted scope and never probe the network for detection. Capability detection is drawn in [diagrams/DIAGRAMS.md](diagrams/DIAGRAMS.md#3-capability-detection).

### 5.3 Portable instructions

`START.md` stays the entry point for assistants that cannot install skills. It must tell the assistant to report real capabilities, label findings, refuse human-only actions, and never claim inspection it did not do. For hosts other than Claude Code, support is reported as `not_tested` until dated evidence exists. There is no universal detection script.

### 5.4 Fallback text (normative content, wording may vary)

- No repository access: "I can't read your files here. I can explain the risks and give you a checklist, or you can run the scanner and paste its output."
- No command execution: "I can read your code but can't run the scanner, so findings below are my inferences, not tool results."
- No separate sessions: "I'll check this change myself in a separate step. That is not an independent review."

## 6. Functional requirements and upstream parity

All 46 parity rows (U01 to U46) are Core requirements with IDs `QP-PAR-Uxx` in Appendix A. Summary by area:

| Area | Rows | Key contracts |
| --- | --- | --- |
| Distribution and triggering | U01 to U03 | Section 4; trigger families from upstream frontmatter |
| Preflight | U04 | Mode (existing, new, ambiguous), stack, runtime, provider, proxy and IaC detection; dirty tree refused for Migrate; baseline tests recorded, including pre-existing failures |
| Scanner | U05 to U17 | Section 7 and section 8 |
| Contextual review and prioritisation | U18, U19 | QALIS §6 tiers and dispositions; owner separate from tier |
| Migration guidance | U20 to U24, U28, U32, U33 | QALIS §7; sample-app assertions H-03 |
| TLS and SSH | U25 to U27 | Section 7.2; SSH guidance and manual checks retained |
| Persistent rules | U29 | Section 6.1 |
| CI | U30 | Opt-in; standalone scanner copy; legacy threshold |
| Report | U31 | Section 6.2 |
| Stack and infrastructure guidance | U34 to U41 | Source-to-topic checklists (H-04) |
| Non-negotiables and tests | U42 to U46 | Refusals; package tests; 49-test baseline; three-OS CI; within-tier ranking |

### 6.1 Persistent agent rules (U29)

**Expected behaviour** (upstream semantics, plus approval):

1. The block starts with the heading `## Cryptography (quantum-safe)` from `references/agents-rules.md`. The heading identifies the block for updates.
2. **Neither** `CLAUDE.md` nor `AGENTS.md` exists: create `CLAUDE.md` with the block.
3. **One** exists: add the block to it, or update the existing block in place.
4. **Both** exist: if one imports the other, add the block to the imported file. Otherwise add it to both.
5. Running the step again never duplicates the block and never changes content outside it.
6. Every write is an approved change set.

**Failure behaviour:** an unparseable existing file, or an ambiguous import, is reported and left unchanged. The assistant then asks the user what to do.

### 6.2 `QUANTUM_SAFE.md` (U31)

The file name is unchanged for compatibility. It contains every upstream section: Summary, Inventory, What changed, Still classical and why, Outside the repo, Key rotation steps, Data migration, Next steps, References. Each section keeps upstream content requirements, including `file:line` entries, baseline and after test counts, rollback notes, external owners, user-run rotation steps and `TODO(pqc)` reconciliation.

QALIS additions, appended without removing anything:
- capability flags
- mode and intensity
- policy snapshot
- coverage status and summary
- suppressions
- enforced versus advisory protections
- limitations

The top heading is worded as a readiness status rather than a claim that the system is quantum-safe (a wording adaptation; section 16).

**Failure behaviour:** if a required input is missing (for example, no scanner run), the section says so with the reason. It is never filled with inferred content presented as observed.

### 6.3 Assessment workflow

The assessment workflow is drawn in [diagrams/DIAGRAMS.md](diagrams/DIAGRAMS.md#4-assessment-workflow):

1. Scope.
2. Capability checks.
3. Scanner run (`json-v2`).
4. Contextual review.
5. Prioritisation.
6. Probe (if a target is authorised).
7. Report.
8. Optionally plan.

## 7. Tool safety requirements

### 7.1 Scanner command line

| Argument | Default | Upstream | Core contract |
| --- | --- | --- | --- |
| `path` | `.` | yes | Must be a directory, else exit 2 |
| `--format` | `markdown` | `markdown`, `json`, `text` | Adds `json-v2` |
| `--include-tests`, `--include-vendor`, `--include-docs` | off | yes | Unchanged |
| `--fail-on` | `never` | `critical`, `high`, `medium`, `low`, `never` | Unchanged; exit 1 when a finding at or above the level exists |
| `--max-per-rule` | 40 | positive integer | Unchanged; applies to text and Markdown, not JSON |
| `--ignore-file` | `<root>/.pqcignore` | yes | TS-04 explicit input contract |
| `--no-ignore` | off | new | No ignore entries; conflicts with `--ignore-file` (exit 2) |
| `--follow-in-root-symlinks` | off | new | DEV-03 |
| `--absolute-root` | off | new | DEV-04; stderr warning |
| `--legacy-ignore-marker` | off | new | DEV-05; stderr deprecation warning |
| `--version`, `--help` | | yes | Unchanged |

**Exit codes:**
- **0:** no finding at or above `--fail-on`.
- **1:** at least one finding at or above `--fail-on`.
- **2:** usage error or local input error. This includes a path that is not a directory, an invalid or conflicting option, or an invalid configuration input.

Exit 0 does not establish complete coverage.

**Streams:** stdout carries only the selected format. All diagnostics go to stderr, sanitised.

### 7.2 Probe command line and outcome contract

| Argument | Default | Contract |
| --- | --- | --- |
| `HOST[:PORT]` | port 443 | Hostname, IPv4 or bracketed IPv6; port 1 to 65535; else exit 2 |
| `--servername NAME` | host | SNI and reference identity; missing value exits 2 promptly (fix D1) |
| `--also-p384` | off | Adds the optional `SecP384r1MLKEM1024` offer; informational |
| `--policy transitional\|strict` | `transitional` | DEV-02 |
| `--ca-file PATH` | system trust | Exclusive trust anchors; errors exit 2 before connecting |
| `--format text\|json` | `text` | JSON: one record per offer plus aggregate (schema `tls-probe.schema.json`) |
| `OPENSSL` environment | discovered | Must be OpenSSL 3.5 or later, else exit 2 |

**Offers:**
- **Primary:** default (no group restriction), hybrid-only (`X25519MLKEM768`) and classical-only (`X25519:P-256`).
- **Optional:** P-384 hybrid.

**Outcomes, policies, exit order (2, 3, 0, 1), reasons and differences from upstream:** exactly as QALIS §16 DEV-02. The full truth table is specified in [Appendix B §B5](appendix/B-ACCEPTANCE-TESTS.md#b5-tls-truth-table).

**Process bounds:**
- Each handshake has a timeout of 15 seconds, preserving upstream.
- The whole run has a hard limit.
- Child processes are terminated on timeout or interrupt.
- No subprocess is started when the arguments are invalid.

**Parser contract (H-05):**
- Version and group come from the same handshake process.
- Groups are matched exactly against an allowlist.
- An alert counts as `negotiation_refused` only if it is attributable to the peer's response to the tested offer; anything else is `indeterminate`.
- Multiple, conflicting or unknown lines yield `indeterminate`.
- The process exit status is used together with the parsed text.

### 7.3 Redaction (TS-01) and key material (TS-02)

- **Masking.** Secret-shaped values (key names matching secret patterns, PEM blocks, long base64 or hex runs) are masked before any output: stdout formats, stderr, errors and diagnostics.
- **Value forms covered.** Short, quoted, unquoted, multi-line, escaped and encoded literals.
- **Values left unchanged.** Language literals such as `None`, `null`, `true` and `false`, and expressions.
- **Ambiguous spans.** Replaced by a rule-only snippet (`[redacted: rule <id>]`).
- **Key files.** Files classified as private keys by name are not opened. For other candidate key files, at most the first line (64 bytes maximum, stopping at the first newline) is read to identify a PEM label, and the report says "header inspected".

### 7.4 Containment (TS-03) and configuration inputs (TS-04)

- **Scan tree:**
  - Nothing outside the root is read.
  - Links are not followed by default. `--follow-in-root-symlinks` follows only targets that resolve inside the root, with cycle detection.
  - Non-regular files are not opened.
  - A link at the root itself is resolved once and recorded.
- **Configuration inputs:** exactly as QALIS §15A TS-04. In short:
  - `.pqcignore` is the only implicit input and stays contained.
  - Explicit `--ignore-file` and `--ca-file` are separate inputs with their own error rules.
  - `os.devnull` is treated as empty ignore configuration without opening it.
  - CA-file errors exit 2 with no fallback.

### 7.5 Coverage (TS-05) and markers (TS-06)

- **Coverage.** Every discovered entry is classified exactly once: `examined`, `skipped` (reason), `suppressed` (scope and source), `unreadable`, or `excluded_subtree` (reason; descendants not counted). Coverage is `complete` only if no entry is `unreadable` and nothing changed during the scan; otherwise `partial`.
- **Markers.** Header semantics, the legacy option and fixtures are exactly as QALIS §16 DEV-05. Comment syntax per file class is defined in Appendix B (H-06).

### 7.6 Privacy (TS-10) and structured results (TS-11)

- **Privacy.** Default outputs and stderr contain no absolute local path (POSIX or Windows forms), no path of an explicit configuration input, and no raw link target. `--absolute-root` is the only exception, and it warns.
- **Structured results.** `json-v2` and probe JSON validate against the schemas in `schemas/`.

## 8. Report and evidence contracts

### 8.1 Legacy JSON (`--format json`), frozen

Contract: [schemas/legacy-json.schema.json](schemas/legacy-json.schema.json).

| Key | Content |
| --- | --- |
| `version` | Scanner version string |
| `root` | `"."` by default (DEV-04); absolute path only with `--absolute-root` |
| `stats` | Exactly `files_scanned`, `skipped_test_dirs`, `skipped_test_files`, `skipped_vendor_dirs`, `skipped_large_or_binary`, `env_files_not_read`, with upstream meanings |
| `summary` | Count per severity: `critical`, `high`, `medium`, `low`, `info` |
| `findings` | Array of objects with exactly `rule`, `severity`, `category`, `title`, `path`, `line`, `snippet`, `advice` |

**Unchanged from upstream:**
- No key is added or removed.
- The sum of `summary` equals the length of `findings`.
- Ordering is stable by severity, rule, path, then line.
- JSON is never truncated by `--max-per-rule`.

**Changed:**
- `snippet` values are redacted (a fix).
- `root` defaults to `"."` (DEV-04).

### 8.2 `json-v2`

Contract: [schemas/json-v2.schema.json](schemas/json-v2.schema.json).

**Top level:**
- `schema_version` (`"2.0"`)
- `tool`
- `run`
- `provenance`
- `coverage`
- `suppressions`
- `findings`
- `summary`
- `records`
- `capabilities` (optional, written by the skill)
- `approvals` (optional)

**Findings** carry the legacy fields, plus:
- `id`
- `confidence`
- `source`
- `tier` (optional; set by the skill)
- `owner` (optional)

**Records** are evidence records (QALIS §4.2).

The evidence flow is drawn in [diagrams/DIAGRAMS.md](diagrams/DIAGRAMS.md#5-evidence-flow).

### 8.3 Probe JSON

Contract: [schemas/tls-probe.schema.json](schemas/tls-probe.schema.json).
- **Per offer:** `offer`, `groups_offered`, `outcome`, `tls_version`, `negotiated_group`, `chain_verified`, `identity_verified`, `reason`.
- **Aggregate:** `policy`, `satisfied`, `exit_code`, `reasons` (in fixed order), `trust` (`system` or `ca_file` with a digest), `openssl_version`.

### 8.4 Markdown and text

- Upstream content is unchanged.
- **Markdown** adds a bounded "Coverage and suppressions" section: status, counts and the top five reasons.
- **Text** adds one final line in the form `coverage: <status>; examined N; skipped N; suppressed N; unreadable N`.

### 8.5 Evidence and provenance

Evidence records follow QALIS §4.2. Provenance has these parts:
- `vcs` (`git` or `none`)
- `revision`
- `dirty`
- `content_digest`: SHA-256 over sorted lines of `relative_path` and file SHA-256, for examined files only

Excluded files and secret-classified files are not hashed. Records never contain secret values, absolute paths, prompts or model output.

## 9. Standards and policy registry

**File:** `references/policy-registry.json` ([schemas/policy-registry.schema.json](schemas/policy-registry.schema.json)). Flat, versioned, reviewed by a person.

| Field | Meaning |
| --- | --- |
| `id` | Stable identifier (for example `nist-ir-8547-final`) |
| `issuer`, `title`, `version_or_date`, `url`, `section` | Source identification |
| `requirement` | What it requires, in plain words |
| `applies_to` | Scope (for example "US federal systems", "all users as guidance") |
| `retrieved`, `review_by` | Dates |
| `status` | `current`, `superseded`, `draft` |

**Behaviour:**
- Every algorithm recommendation in skill output cites at least one entry `id`.
- An entry past `review_by`, or marked `draft` or `superseded`, produces a warning, and the dependent recommendation is labelled "not supported by current policy".

**Initial entries** (to be created in M4, each with a primary citation):
- FIPS 203, 204 and 205
- RFC 10024
- RFC 9964
- NIST IR 8547 final
- NSA CNSA 2.0
- NSA PP-26-4956
- OpenSSL 3.5 support
- lattice cryptanalysis context (H-08)
- RSA-2048 resource estimate (H-08)

**Corrections (M4):**
- NIST IR 8547 wording in `algorithms.md`, `inventory.md` and `report-template.md`.
- Lattice context added to the skill's current-context paragraph.

## 10. Permission and approval model

The action catalogue is QALIS §8.1. Approval boundaries are drawn in [diagrams/DIAGRAMS.md](diagrams/DIAGRAMS.md#6-approval-boundaries).

**Approval record** (`json-v2` `approvals`):

```json
{"id": "ap-1", "class": "change_set", "scope": {"paths": [{"path": "src/crypto.py", "op": "modify"}]}, "revision": "abc1234", "granted": "2026-12-11T09:10:00Z", "single_use": true, "state": "used"}
```

**`state` values:**
- `granted`
- `used`
- `lapsed` (when the session ended, the revision changed or the scope changed)
- `cancelled`

**Rules:**
- **Scratch:** one session grant.
- **Change set, Command, Probe and Publish:** single-use.
- **Unknown actions:** denied.
- **Human-only and never actions:** refused even when approval is offered. The refusal names the person who must act and gives instructions.

**Claude Code host configuration.** The package documents a recommended tool-permission configuration (read tools allowed; edits and commands to ask). It cannot enforce it, and reports say so.

**Refusal behaviour (QA-07).** The refusal states:
- the action;
- why it is human-only or never;
- what the person can do instead.

## 11. Optional specialist roles (Advanced, boundary only)

Core implements sequential, labelled roles within one assistant (Verify mode). Separate-session roles, the challenge protocol and delegation approvals are Advanced. Core must not depend on them. The verification workflow is drawn in [diagrams/DIAGRAMS.md](diagrams/DIAGRAMS.md#7-verification-workflow).

## 12. Non-functional requirements

| ID | Requirement | Acceptance |
| --- | --- | --- |
| NFR-01 | Scanner runs on Python 3.9 to 3.13 with the standard library only | Import check; CI matrix (U05, U45) |
| NFR-02 | Scanner makes no network calls and writes no files | Instrumented test (U05) |
| NFR-03 | Probe runs with Bash and OpenSSL 3.5 or later; macOS and Windows real TLS pending | M3 Linux integration; platform states recorded |
| NFR-04 | Scanner performance stays within 1.5 times upstream on the golden corpus on the same machine | Timed comparison in M2 (recorded, not a hard real-time guarantee) |
| NFR-05 | Deterministic output: same input, arguments and version give identical results apart from timestamps and run IDs | Repeat-run comparison |
| NFR-06 | Reports are readable without colour and in plain English; severity and status use words, not only symbols | Human review (H) |
| NFR-07 | Offline operation for all Core functions except the probe | CI without network for scanner and skill tests |
| NFR-08 | No new runtime dependencies beyond upstream (Python standard library, Bash, OpenSSL) | Dependency review |

## 13. Threat model

| Threat | Asset | Mitigation | Residual risk |
| --- | --- | --- | --- |
| Instructions hidden in scanned repository content (prompt injection) | User's trust; repository | Content treated as data; never-follow rule; human-only actions refused | Host model compliance is advisory |
| Secret disclosure in reports or logs | User secrets | TS-01, TS-02, TS-10; metadata-only fallback | Unrecognised secret formats |
| Reading outside the intended scope via links | Files outside the repository | TS-03, TS-04 | Filesystem races mitigated, not eliminated |
| Malicious or oversized configuration input | Availability; scope | TS-04 limits and file-type checks | None beyond limits |
| False TLS assurance (unauthenticated or misparsed success) | User decisions | DEV-02 authentication, exact parsing, truth table | Local tests do not prove deployments |
| Assistant over-reach (unapproved edits, merges, installs) | Repository; production | Action catalogue; single-use approvals; refusals | Advisory unless the host enforces |
| AI self-verification presented as independent | Assurance claims | Independence field; qualified review for C3 and C4 | Reviewer competence unverifiable |
| Stale or wrong policy advice | User decisions | Dated registry; warnings; corrections | Registry depends on maintainer review |
| Tampered or substituted skill package | All users | Release checksums; provenance; clean-package check | Users must verify checksums |
| Custom cryptography introduced by AI | User security | DEV-01 refusal | None in Core guidance |

## 14. Failure handling

| Situation | Behaviour |
| --- | --- |
| Capability missing | Report the flag state; offer the nearest safe alternative; never simulate |
| Scanner usage or input error | Exit 2; sanitised stderr; nothing partial on stdout |
| Unreadable or changing files during scan | Coverage `partial`; listed in the ledger |
| Probe: missing OpenSSL 3.5 or required group | Exit 2 before connecting |
| Probe: timeout or no conclusive primary result | Exit 3 with reasons; never claimed as unreachable proof |
| Policy entry missing or stale | Warning; recommendation labelled not supported by current policy |
| Approval absent, lapsed or out of scope | Action not taken; user asked |
| Required reviewer unavailable | Change stays incomplete; intensity not lowered |
| Persistent rule file ambiguous | Left unchanged; user asked |
| Test baseline has pre-existing failures | Recorded; migration continues only with user agreement; never hidden |

## 15. Test strategy

### 15.1 Layers

| Layer | Purpose | Evidence type | Where |
| --- | --- | --- | --- |
| Untouched upstream baseline | Prove the imported package equals upstream | F | M1 |
| Differential comparison | Same-platform, same-runtime output equality with upstream | F | M1, rerun after each adaptation with recorded deltas |
| Unit | Parsers, policy evaluation, approval logic, schema validation | U | M1 to M4 |
| Fixture and regression | Scanner behaviour, redaction, containment, coverage, markers, reports | F | M2, M4 |
| Local integration | Real TLS loopback servers; sample-app migrations | I | M3, M4 |
| Platform | Claude Code install and load; macOS and Windows offline suites | P | M1 (offline suites), M4 (host) |
| Human review | Guidance checklists, usability, policy entries, refusal wording | H | M4 |
| Independent qualified security review | Release candidate | Q | Release gate |

### 15.2 Rules

- Fixtures use synthetic secrets only. No real credentials, keys or production endpoints.
- No skipped required job counts as a pass. An unsupported platform is recorded as pending and unclaimed.
- Every adaptation of an upstream assertion is recorded in the assertion manifest with its reason (DEV or fix).
- Failed runs are kept.
- Thresholds are fixed before scored runs.

### 15.3 CI matrix (Core)

| Job | Linux | macOS | Windows |
| --- | --- | --- | --- |
| Upstream baseline and scanner suites (Python 3.9, 3.13) | Required (3.9 via explicit provisioning) | Required | Required |
| Package tests | Required | Required | Required |
| Shell syntax and ShellCheck | Required | Required (syntax) | Justified replacement recorded |
| Probe unit tests and truth table | Required | Required | Required |
| Probe loopback integration (OpenSSL 3.5+) | **Required** | Pending (Advanced) | Pending (Advanced) |

## 16. Traceability and intentional deviations

- **Traceability:** [Appendix A](appendix/A-REQUIREMENTS.md) maps every requirement to its acceptance test; [Appendix B](appendix/B-ACCEPTANCE-TESTS.md) maps tests to sources. Coverage: U01 to U46, G01 to G16, D1 to D6, TS-01 to TS-11, QA-01 to QA-16, DEV-01 to DEV-05, H-01 to H-10.
- **Deviations (DEV):**
  - DEV-01: no AI-assembled constructions.
  - DEV-02: authenticated TLS contract.
  - DEV-03: symlink containment.
  - DEV-04: output format contract and `root`.
  - DEV-05: header marker.
  - Input contract: TS-04 limits and invalid-input exits.
- **Fixes:**
  - D1: probe option hang.
  - D2 and TS-01: redaction.
  - TS-02: bounded key-header read.
  - D6: per-offer machine-readable results.
- **Wording adaptations:**
  - Package and skill name `quantum-preflight` (after M1).
  - The `QUANTUM_SAFE.md` heading avoids claiming the system is quantum-safe.
  - Agent-rules heading retained for compatibility.

## 17. Implementation milestones and release gates

Milestone dependencies are drawn in [diagrams/DIAGRAMS.md](diagrams/DIAGRAMS.md#8-milestone-dependencies). Work packages (WP) are referenced in [HANDOFF.md](HANDOFF.md).

### M1: Freeze the upstream contract

| | |
| --- | --- |
| **Entry** | This specification reviewed by the implementation lead; provenance and attribution notes drafted |
| **Work packages** | WP1.1 import pinned upstream unchanged with attribution; WP1.2 CI matrix per §15.3; WP1.3 assertion manifest for 49 tests (Appendix B §B1); WP1.4 golden corpus for 26 rules (§B2) and 68 dependency signals (§B3); WP1.5 differential harness (same OS, same runtime, normalise only absolute root value and line endings; record cross-OS upstream differences); WP1.6 freeze shared contract: result words, evidence record, provenance, privacy rules, schema versions (H-07) |
| **Dependencies** | None |
| **Exit** | 49 upstream tests pass unmodified on every declared job; differential comparison passes; shared contract tagged |
| **Evidence** | CI run IDs; manifest; corpus; per-platform oracle outputs |
| **Deliverables** | Imported package; harness; frozen schemas |
| **Blocking** | Any upstream test failing or removed; any unexplained differential mismatch |

### M2: Scanner safety and reports

| | |
| --- | --- |
| **Entry** | M1 exit |
| **Work packages** | WP2.1 containment (TS-03, DEV-03); WP2.2 configuration inputs (TS-04, H-10); WP2.3 redaction and key headers (TS-01, TS-02); WP2.4 coverage ledger (TS-05); WP2.5 markers (TS-06, DEV-05, H-06), including scanner self-marker adaptation; WP2.6 output contract (DEV-04), `json-v2`, stderr diagnostics, privacy (TS-10, TS-11); WP2.7 scanner oracles (H-01) |
| **Dependencies** | M1 shared contract |
| **Exit** | All AT-TS-01 to 06, 10, 11 scanner tests pass; legacy JSON golden and old-parser tests pass; zero reads outside root except the exact authorised input; canaries absent on every surface; `test_self_scan_is_quiet` passes after adaptation; usage errors exit 2 within deadline |
| **Evidence** | Fixture reports; instrumented read logs; schema validation; CI run IDs |
| **Deliverables** | Hardened scanner; migration notes for DEV-03, DEV-04, DEV-05 |
| **Blocking** | Canary leak; outside read; legacy key or stats change |

### M3: Trustworthy TLS probe (parallel with M2 after M1)

| | |
| --- | --- |
| **Entry** | M1 exit, shared contract frozen |
| **Work packages** | WP3.1 argument validation and bounds (TS-09, D1); WP3.2 parser (TS-08, H-05); WP3.3 outcome and policy evaluation with truth table (TS-07, DEV-02); WP3.4 trust handling (`--ca-file`, TS-04, TS-10); WP3.5 probe JSON (TS-11); WP3.6 Linux loopback harness with throwaway CA, pinned OpenSSL 3.5+, no external hosts |
| **Dependencies** | M1 shared contract |
| **Exit** | Truth table passes for both policies; loopback matrix passes on Linux; processes bounded and cleaned; probe JSON valid and sanitised; macOS and Windows real TLS recorded as pending |
| **Evidence** | Unit results; integration logs; CI run IDs |
| **Deliverables** | Hardened probe; migration note for DEV-02 |
| **Blocking** | Any unauthenticated check reported as Pass; any policy Pass relying on an indeterminate required result |

### Integration gate

| | |
| --- | --- |
| **Entry** | M2 and M3 exits |
| **Work** | Combined `json-v2` and Markdown report with coverage ledger and probe results; privacy and redaction tests on the combined output |
| **Exit** | Consistent rendering; legacy JSON unchanged (five keys) with diagnostics on stderr |
| **Blocking** | Any change to legacy JSON; any leak in combined output |

### M4: References, skill and sample applications

| | |
| --- | --- |
| **Entry** | Integration gate passed; primary citations available (H-08) |
| **Work packages** | WP4.1 policy registry and reference corrections; WP4.2 skill instructions (four sections, lazy capabilities, action catalogue, refusals); WP4.3 persistent rules (§6.1) and `QUANTUM_SAFE.md` (§6.2); WP4.4 Python and Node sample apps with H-03 assertions, rollback and compatibility; WP4.5 guidance checklists (H-04); WP4.6 packaging and distribution evidence (H-09); WP4.7 rename to `quantum-preflight` with manifest mapping |
| **Dependencies** | Integration gate; H-08 citations |
| **Exit** | All unconditional evidence and required platform jobs pass; mandatory dated Claude Code smoke test recorded; refusal tests pass; sample-app rollback tested on disposable data; no recommendation without a current entry; conditional platform evidence pending only for documented unclaimed platforms |
| **Evidence** | Test reports; dated smoke record; review records (H) |
| **Deliverables** | Core skill package; registry; sample apps; golden reports |
| **Blocking** | Recommendation without a cited, in-scope entry; parity row missing required evidence |

### Release gates (Phase 10)

1. **Provenance and licence.** Attribution and copyright notices reviewed.
2. **Clean package.** The package is free of secrets, with checksums and install instructions for every route.
3. **Core evidence.** Every Core requirement has its evidence, with no skip counted as a pass.
4. **Deviations and fixes.** All implemented, tested and documented.
5. **Open defects.** No unresolved blocking or security-critical finding.
6. **Support and limitations.** Support matrix and known limitations published.
7. **Host-facing review.** Review of the skill instructions, host guidance and tool boundaries.
8. **Independent review.** Independent qualified security review (Q) of the release candidate, with the reviewer identified before the final candidate.

## 18. Known limitations and maintenance

**Known limitations**
- **Detection.** Pattern-based; it finds references, not proof of runtime use. Resolved dependency graphs are not available in Core.
- **Redaction.** Cannot recognise every possible secret format.
- **Filesystem.** Race conditions on hostile filesystems are mitigated, not eliminated.
- **TLS.** Local tests do not prove any real deployment. macOS and Windows real TLS remain pending.
- **Host enforcement.** Approvals and refusals are advisory unless the host enforces permissions.
- **Reviewers.** Reviewer competence cannot be verified.
- **Recovery.** Production recovery is not proven by fixture rollback.
- **Policy.** Advice is only as current as the registry's last review.

**Maintenance**
- **Upstream tracking.** The pinned upstream commit is recorded. Upstream changes are reviewed through a periodic diff and new parity rows when capabilities change.
- **Policy registry.** Reviewed at least every six months, and immediately after major standard or advisory changes.
- **Versioning.** Semantic versioning: legacy options are removed only in a major version, after a deprecation period.
- **Specification changes.** Changes to this specification follow pull-request review. Deviations need maintainer approval and tests.

---

*Draft for implementation-readiness review. Nothing in this specification is implemented or verified. Prepared with AI assistance.*
