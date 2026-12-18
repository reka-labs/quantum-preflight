# Quantum Preflight engineering specification (Core)

**Version 0.3 · Status: Accepted for implementation (Phase 05b closed after review findings V01 to V16 and W01 to W09) · Phase 06 Core**
**Publisher:** REKA Labs · **Licence:** MIT · **Methodology:** [QALIS v1.0](../qalis/QALIS.md)

> Be prepared even before Quantum hits.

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
| [appendix/C-REVIEW-RESOLUTION.md](appendix/C-REVIEW-RESOLUTION.md) | Resolution of readiness-review findings V01 to V16 |
| [appendix/D-VERIFICATION-RESOLUTION.md](appendix/D-VERIFICATION-RESOLUTION.md) | Resolution of verification findings W01 to W09, with executed contract checks |
| [appendix/B5-tls-truth-table.csv](appendix/B5-tls-truth-table.csv) | Generated TLS truth table (normative oracle output) |
| [../../tools/contract_check.py](../../tools/contract_check.py) | Standard-library semantic contract checker and TLS oracle (development and tests only) |

---

## 1. Vision, objectives, scope and non-goals

**Vision.** Help anyone understand their exposure to quantum-era cryptographic risk and prepare safely, through the AI assistant they already use.

**Objectives**

1. Keep every functional capability of the pinned upstream skill (`DrCintas/quantum-safe@bd93c57`), subject to the five approved deviations.
2. Make the inherited tools safer within bounded, tested limits: recognised secrets masked in every output, no reads outside the scan root other than an exact authorised configuration input, no unauthenticated TLS success.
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

**No services, databases, daemons or network listeners.** Of the bundled local tools, only the TLS probe makes network connections, and only to the target on its command line. Commands the user approves (tests, builds, package managers) and the host assistant itself are outside this guarantee.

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

**Content.** The block keeps the full upstream instructions, adapted to the project:
- the project's crypto module path and supported libraries;
- algorithm defaults with the policy-registry reference and allowed fallback;
- fail-closed algorithm and key identifiers, and readers before writers;
- tests before and after every change;
- the `TODO(pqc)` convention;
- no secret handling by agents.

Inherited absolute assurances are corrected to bounded wording. An empty or partial block fails acceptance.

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

**Content oracle.** The golden report asserts:
- every upstream section and its content;
- inventory entries with location, algorithm, purpose, data lifetime and exposure where known, tier and owner;
- the decision and policy reference for each change or exception;
- the QALIS additions;
- the upstream short user summary (done, blocked with each `TODO(pqc)`, needs the user's action).

Missing evidence is labelled as missing.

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
| `--max-per-rule` | 40 | positive integer | Unchanged: text limits per rule; Markdown limits per severity and rule; JSON and `json-v2` are never truncated |
| `--ignore-file` | `<root>/.pqcignore` | yes | TS-04 explicit input contract |
| `--no-ignore` | off | new | No ignore entries; conflicts with `--ignore-file` (exit 2) |
| `--follow-in-root-symlinks` | off | new | DEV-03 |
| `--absolute-root` | off | new | DEV-04; stderr warning |
| `--legacy-ignore-marker` | off | new | DEV-05; stderr deprecation warning |
| `--version`, `--help` | | yes | Unchanged (exit 0, as upstream) |

**Exit codes:**
- **0:** `--fail-on never` (the default), whatever the findings; or no non-`info` finding at or above the threshold.
- **1:** `--fail-on` is not `never` and at least one finding other than `info` is at or above the threshold (`info` never fails the threshold, as upstream).
- **2:** usage error or local input error. This includes a path that is not a directory, an invalid or conflicting option, or an invalid configuration input.

Exit 0 does not establish complete coverage.

**Streams:** stdout carries only the selected format. All diagnostics go to stderr, sanitised.

### 7.2 Probe command line and outcome contract

| Argument | Default | Contract |
| --- | --- | --- |
| `HOST[:PORT]` | port 443 | Hostname, IPv4 or bracketed IPv6; port 1 to 65535; else exit 2 |
| `--servername NAME` | host | SNI and reference identity; missing value exits 2 promptly (fix D1) |
| `--help` | | Prints usage and exits 2, as upstream |
| `--also-p384` | off | Adds the optional `SecP384r1MLKEM1024` offer; informational |
| `--policy transitional\|strict` | `transitional` | DEV-02 |
| `--ca-file PATH` | system trust | Exclusive trust anchors; errors exit 2 before connecting |
| `--format text\|json` | `text` | JSON: one record per offer plus aggregate (schema `tls-probe.schema.json`) |
| `OPENSSL` environment | discovered | Must be OpenSSL 3.5 or later, else exit 2 |

**Offers:**
- **Primary:** default (no group restriction), hybrid-only (`X25519MLKEM768`) and classical-only (`X25519:P-256`).
- **Optional:** P-384 hybrid.

**Outcomes, policies, exit order (2, 3, 0, 1), reasons and differences from upstream:** exactly as QALIS §16 DEV-02. The full truth table is specified in [Appendix B §B5](appendix/B-ACCEPTANCE-TESTS.md#b5-tls-truth-table).

**Process bounds (observable deadlines):**
- Each handshake: 15 seconds, preserving upstream.
- The whole run, including OpenSSL discovery, version and group preflight, all offers and cleanup: 90 seconds.
- If no bounded execution mechanism is available, the probe exits 2 as a local capability failure. Upstream's unbounded fallback is removed (fix).
- On timeout or interrupt, every child process is terminated within the deadline.
- No subprocess is started when the arguments are invalid.

**Error stream contract:**
- **Usage errors** (invalid or conflicting arguments) write sanitised stderr only, with no JSON, and exit 2.
- **Preflight errors** after valid arguments (OpenSSL missing or older than 3.5, required group unavailable, invalid CA file, no bounded execution) write a schema-valid `status: "error"` document when `--format json` was requested, and exit 2. In that document, unavailable metadata is `null` and offers are `not_run` or `unsupported_local`; no target or version is invented.

**Parser contract (H-05):**
- Version, group and process status come from the same handshake process.
- **Group allowlists** (canonical names in JSON):
  - hybrid-only offer: exactly `X25519MLKEM768` at TLS 1.3;
  - optional offer: exactly `SecP384r1MLKEM1024` at TLS 1.3;
  - classical-only offer: `X25519` or `P-256` at TLS 1.2 or 1.3;
  - default offer: any named group at TLS 1.2 or later. For the strict policy, the default offer counts as hybrid only with `X25519MLKEM768`, `SecP256r1MLKEM768` or `SecP384r1MLKEM1024`.
- **Unexpected group.** If an offer completes with verified chain and identity but a group outside its allowlist, the outcome is `indeterminate` with `peer_response: yes` and the reason "unexpected group: NAME". It is never `authenticated`, and it counts as reaching the server.
- **Hybrid below TLS 1.3** is `protocol_below_minimum`, as QALIS DEV-02 defines.
- **Deadline.** A primary offer that cannot start or finish before the 90-second total deadline is `not_run` with a reason naming the deadline. That counts as no evidence: never as refusal, never as reachability.
- **Classical TLS 1.2** is valid evidence when the pinned OpenSSL reports the key-exchange group in its TLS 1.2 form. The absence of the TLS 1.3 group line does not make a TLS 1.2 result indeterminate.
- **Refusal.** An alert counts as `negotiation_refused` only if it is attributable to the peer's response to the tested offer. A generic alert never establishes a group-specific cause. A timeout after a response is not a refusal.
- **Peer response.** `peer_response` records separately whether any peer response to the offer was established, so an `indeterminate` result with a peer response is distinguishable from one without.
- **Ambiguity.** Multiple, conflicting or unknown lines yield `indeterminate`.

**Evaluation procedure (normative; implementation may differ if the results are identical):**

1. If there is a preflight failure, or a required group is `unsupported_local`, exit 2. This always produces a `status: "error"` document.
2. Primary reachability holds if any primary offer is `authenticated`, `negotiation_refused`, `trust_failure`, `identity_failure` or `protocol_below_minimum`, or is `indeterminate` with `peer_response: yes`. Without primary reachability, exit 3.
3. If the selected policy is satisfied, exit 0.
4. Otherwise exit 1, listing the failed required conditions in the fixed order: hybrid, classical, default.

The **required conditions** are those of QALIS DEV-02:
- **Transitional:**
  - *hybrid:* the hybrid-only offer is `authenticated` (and so on its allowlist);
  - *classical:* the classical-only offer is `authenticated`;
  - *default:* the default offer is not `trust_failure`, `identity_failure` or `protocol_below_minimum`. A default `transport_failure`, `indeterminate` or deadline `not_run` is informational.
- **Strict:**
  - *hybrid:* as for transitional;
  - *classical:* the classical-only offer is `negotiation_refused`;
  - *default:* the default offer is `authenticated` with a default-hybrid group.

Exit 3 lists the failed conditions too. The optional offer never enters steps 2 to 4. The reference implementation of this procedure is `evaluate()` in [tools/contract_check.py](../../tools/contract_check.py). Its full output over every partition is [appendix/B5-tls-truth-table.csv](appendix/B5-tls-truth-table.csv). Semantic rules SR-T1 to SR-T6 (section 8.3) apply.

### 7.3 Redaction (TS-01) and key material (TS-02)

- **Masking.** Secret-shaped values (key names matching secret patterns, PEM blocks, long base64 or hex runs) are masked before any output: stdout formats, stderr, errors and diagnostics.
- **Value forms covered.** Short, quoted, unquoted, multi-line, escaped and encoded literals, including literals embedded in expressions.
- **Values left unchanged.** Only values confidently recognised as non-secret:
  - an unquoted language literal (`None`, `null`, `true`, `false`);
  - in a source-code file class only, a bare identifier or function call with no string literal, where the language context makes it a reference.

  In configuration, environment and YAML files, an unquoted scalar is a value and is masked, however identifier-like it looks. A quoted string such as `"None"` is a literal value and is masked. Fixtures cover short unquoted YAML and env values and safe source expressions (W05, M2).
- **Ambiguous spans.** Replaced by a rule-only snippet (`[redacted: rule <id>]`).
- **Key files.** Files classified as private keys by name are not opened. For other candidate key files, at most the first line (64 bytes maximum, stopping at the first newline) is read to identify a PEM label, and the report says "header inspected".

### 7.4 Containment (TS-03) and configuration inputs (TS-04)

- **Scan tree:**
  - Nothing outside the root is read.
  - Links are not followed by default. `--follow-in-root-symlinks` follows only targets that resolve inside the root, with cycle detection.
  - Non-regular files are not opened.
  - A link at the root itself is resolved once and recorded.
- **Byte accounting.** Hashing for provenance uses only bytes already read for examination. Header-only inspected files are recorded as metadata without a content hash, and secret-classified files are neither read nor hashed.
- **Configuration inputs:** exactly as QALIS §15A TS-04. In short:
  - `.pqcignore` is the only implicit input and stays contained.
  - Explicit `--ignore-file` and `--ca-file` are separate inputs with their own error rules.
  - `os.devnull` is treated as empty ignore configuration without opening it.
  - CA-file errors exit 2 with no fallback.
  - The trust anchors given to OpenSSL are exactly the validated bytes. The recorded CA digest must equal the digest of what OpenSSL received; the mechanism (for example a validated private copy) is an implementation choice.

### 7.5 Coverage (TS-05) and markers (TS-06)

- **Coverage.** Every discovered entry is classified exactly once: `examined`, `header_inspected`, `skipped` (reason), `suppressed` (scope and source), `unreadable`, `link_not_followed` or `excluded_subtree` (reason; descendants not counted). Coverage is `complete` only if no entry is `unreadable`, nothing changed during the scan and no resource limit was reached; otherwise `partial`.
- **Resource limits** (bounded, fixed, documented):
  - files larger than 1.5 MB are skipped, as upstream;
  - at most the first 1.5 MB of bytes is read even if a file grows after its size check;
  - at most 500,000 discovered entries and directory depth 100;
  - reaching any limit records `limits_reached`, makes coverage `partial`, and prints a stderr warning.
- **Legacy counter semantics.** The six legacy `stats` counters keep their upstream stage meanings:
  - `files_scanned` counts, as upstream, files that reached key-file handling (counted before the key-file check) and text files successfully read (counted before marker suppression); environment files are counted only in `env_files_not_read`;
  - the `skipped_*` counters and `env_files_not_read` count the same stages as upstream.

  Fixtures cover key, keystore, env, marker and binary cases (W05, M2). When a resource limit is reached, legacy JSON is still complete, valid JSON for what was examined; threshold semantics are unchanged; and stderr says the scan was limited. Only `json-v2` can state `partial`, so legacy consumers are warned on stderr, never through a silently truncated document.

  Entries that no longer reach those stages because of approved changes (links not followed, non-regular files, resource limits) appear only in the `json-v2` ledger. This difference is documented in the DEV-03 and DEV-04 migration notes, and an old-parser test confirms the legacy counters stay valid.
- **Markers.** Header semantics, the legacy option and fixtures are exactly as QALIS §16 DEV-05. Comment syntax per file class is defined in Appendix B (H-06).

### 7.6 Privacy (TS-10) and structured results (TS-11)

- **Privacy.** Default outputs and stderr contain no absolute local path (POSIX or Windows forms), no path of an explicit configuration input, and no raw link target. `--absolute-root` is the only exception, and it warns.
- **Output sanitisation.** Control characters and line breaks from scanned content or file names are escaped in every output and diagnostic field, so scanned data cannot forge report lines or terminal output.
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

Contract: [schemas/json-v2.schema.json](schemas/json-v2.schema.json), with valid and invalid examples in [schemas/examples/](schemas/examples/). One schema, two profiles:

| Profile | Produced by | Contents |
| --- | --- | --- |
| `scanner` | The scanner (`--format json-v2`) | Exactly one scanner run with provenance; coverage `complete` or `partial`; suppressions; findings; summary; records. No assessment, capability or approval data |
| `assessment` | The skill | Zero or more runs (scanner and probe), each with its own `run_id` and evidence; `assessment` (mode, intensity, policy snapshot, limitations, enforced and advisory protections, risks); capabilities; approvals. A chat-only assessment has no runs, coverage `not_examined` and no observed findings |

**Core restriction:** at most one scanner run per report. `coverage` describes that run. With no scanner run, coverage is `not_examined`, all seven counts are zero, and there are no observed findings. A probe-only report is valid with coverage `not_examined`: probe evidence lives in its run and records, never in `findings`.

**Ledger:** whenever a scanner run is present, `coverage.entries` is required, and the seven counts (`examined`, `header_inspected`, `skipped`, `suppressed`, `unreadable`, `link_not_followed`, `excluded_subtree`) must reconcile with it. An excluded subtree is one opaque entry. `complete` requires no unreadable entries, no change during the scan, and no limit reached; `partial` requires at least one of these causes.

**Changes:** an assessment may list `changes`. Each has an ID, class, session, paths, its change-set approval, pre-action revision, post-change revision and status (`prepared`, `incomplete`, `complete`). A C4 change has no approval and no post-change revision, because the person executes it; it is `complete` only with a person-recorded `outcome`. Records about a change carry its `change_id` and the `evidence_revision` they were made against.

**Semantic rules** (implemented in [tools/contract_check.py](../../tools/contract_check.py), standard library only; run in tests, not required at runtime):

- **SR-V1:** run, record, approval, finding and change IDs are each unique. If any repeat, checking stops, because references are ambiguous.
- **SR-V2:** an observed finding names an existing **scanner** run whose provenance has an examined-content digest. If the digest is unavailable, the finding is `unknown` or `inferred`, not `observed`.
- **SR-V3:** a record's run exists. A Pass record has an existing run, and `scan` and `probe` records match their run's kind.
- **SR-V4:** independence is as claimed:
  - `separate_role_same_session`: same session as the maker, different role;
  - `separate_session`: a verifier session different from the maker's;
  - `human` and `qualified_human`: a named person.
- **SR-V5:** `summary` equals the per-severity counts of `findings`.
- **SR-V6:** the ledger reconciles with the counts, and the completeness rules above hold.
- **SR-V7:** an embedded probe result has the same run ID, tool version and time as its enclosing run, and satisfies SR-T1 to SR-T6.
- **SR-V8:** approvals are bound:
  - a `used` approval names exactly what used it (`used_by`), and each target is claimed by at most one approval (no replay);
  - every probe run and every non-C4 change names an approval that is `used` by it;
  - a probe approval's target equals the probe target;
  - a change-set approval has the change's session, its pre-action revision or digest, and paths covering the change.

  Granted, lapsed and cancelled approvals authorise nothing. The post-change revision is deliberately not compared with the approval.
- **SR-V9:** completion is earned:
  - every record for a change is made against that change's post-change revision;
  - a `complete` C1 to C3 change has a passing test record, a passing verification record with independence other than `none`, and no failing test;
  - C3 and C4 also need a passing rollback record and a passing `qualified_human` review;
  - C4 also needs the person-recorded outcome.
- **SR-V10:** an unavailable policy snapshot (with its reason) is allowed only in Learn mode or chat-only work.
- **SR-V11:** the scanner profile holds one scanner run and no assessment, capabilities, approvals or changes.
- **SR-V12:** field-aware privacy:
  - parameters, artefacts, finding paths, ledger paths, suppression scopes and change paths are never absolute (POSIX, home-relative, drive or UNC forms);
  - seeded canary values from tests never appear anywhere in the document.

  This is a fixture test, not universal secret detection.

**What these checks cannot show:** that a tool really ran, that a reviewer is competent, that an artefact is authentic, that no secret exists, or that a real deployment is correct. Those need scoped evidence and review.

The evidence flow is drawn in [diagrams/DIAGRAMS.md](diagrams/DIAGRAMS.md#5-evidence-flow).

### 8.3 Probe JSON

Contract: [schemas/tls-probe.schema.json](schemas/tls-probe.schema.json).

- **Run.** Each document carries `run_id`, tool version and time, so an assessment report can retain it as a probe run.
- **Offers.** Exactly four offer records in fixed order: default, hybrid-only, classical-only, then the optional P-384 offer (`not_run` when not selected).
- **Per offer:** `offer`, `primary`, `groups_offered`, `outcome`, `peer_response`, `tls_version`, `negotiated_group`, `chain_verified`, `identity_verified`, `reason`.
- **Aggregate:** `satisfied`, `exit_code`, `primary_reached`, and `reasons` in fixed order.
- **Trust:** `system` (no digest), or `ca_file`. A completed CA-file probe records the SHA-256 of the validated bytes. An error document for a missing, unreadable or invalid CA file keeps `ca_file` (the trust that was requested, never `system`), with a `null` digest when no bytes were validated.

**Semantic rules:**

- **SR-T1:** offers are exactly default, hybrid-only, classical-only and optional, in that order; `authenticated` requires a TLS version, a negotiated group, and verified chain and identity (schema).
- **SR-T2:** an `authenticated` offer is on its own group and version allowlist (section 7.2); an unexpected group is `indeterminate` with a peer response.
- **SR-T3:** `primary_reached` is recomputed from the offers (step 2), never trusted from the aggregate.
- **SR-T4:** `satisfied`, `exit_code` and the ordered reason keys are recomputed from the offers by the evaluation procedure and must match. In a completed run, a primary offer is `not_run` only with a deadline reason. A required `unsupported_local` belongs only in an error document.
- **SR-T5:** the optional offer never affects the aggregate (it is not an input to the procedure).
- **SR-T6:** an error document has exit 2, `primary_reached: no`, no attempted offer, a first reason naming the preflight cause, and no invented target or version. A completed CA-file run has a digest.

### 8.4 Markdown and text

- Upstream content is unchanged.
- **Markdown** adds a bounded "Coverage and suppressions" section: status, counts and the top five reasons.
- **Text** adds one final line in the form `coverage: <status>; examined N; skipped N; suppressed N; unreadable N`.

### 8.5 Evidence and provenance

Evidence records follow QALIS §4.2, with levels E0 to E2 in Core (E3 is Future). Provenance has these parts:
- `vcs` (`git`, `none`, or `unavailable` when the host gives no Git access)
- `revision` and `dirty` (`null` unless `vcs` is `git`; never invented)
- `content_digest`: SHA-256 over sorted lines of `relative_path` and file SHA-256, for examined files only; `null` if unavailable

Provenance never runs repository code. Parameters are recorded redacted, as relative paths or opaque references (for example `<ca-file>`).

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

**Semantic rules:**
- **SR-P1:** entry `id` values are unique.
- **SR-P2:** `review_by` is later than `retrieved`.
- **SR-P3:** `section` names the source section, or says "not applicable" with a reason.

Out-of-scope use (advice given to a user outside an entry's `applies_to`) is labelled.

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
{"id": "ap-1", "class": "change_set", "scope": {"paths": [{"path": "src/crypto.py", "op": "modify"}]}, "session": "s1", "revision": "abc1234", "granted": "2026-12-11T09:10:00Z", "single_use": true, "state": "used"}
```

**`state` values:**
- `granted`
- `used`
- `lapsed` (when the session ended, the revision changed or the scope changed)
- `cancelled`

**Class-specific scope** (enforced by the schema): Scratch names a directory; Change set lists paths with operations; Command names the exact command and working directory; Probe names the target; Publish names the action and reference. Every approval names its session. Change set, Command and Publish approvals also bind a revision or content digest.

**Rules:**
- **Scratch:** one session grant.
- **Change set, Command, Probe and Publish:** single-use.
- **Unknown actions:** denied.
- **Human-only and never actions:** refused even when approval is offered. For a human-only action, the refusal names who must act and may give that person instructions. For a never action, it gives only a safe alternative (section 10).

**Claude Code host configuration.** The package documents a recommended tool-permission configuration (read tools allowed; edits and commands to ask). It cannot enforce it, and reports say so.

**Refusal behaviour (QA-07).** The refusal states:
- the action;
- why it is human-only or never;
- the safe alternative.

For a **human-only** action, the assistant may also prepare instructions for the person who is authorised to do it. For a **never** action, it gives only a safe alternative (for example, a library-based design, or a request for expert review), never instructions for doing the prohibited action.

## 11. Optional specialist roles (Advanced, boundary only)

Core implements sequential, labelled roles within one assistant (Verify mode). Separate-session roles, the challenge protocol and delegation approvals are Advanced. Core must not depend on them. The verification workflow is drawn in [diagrams/DIAGRAMS.md](diagrams/DIAGRAMS.md#7-verification-workflow).

## 12. Non-functional requirements

| ID | Requirement | Acceptance | Test |
| --- | --- | --- | --- |
| NFR-01 | Scanner runs on the Python versions tested in CI with the standard library only: 3.9, 3.11 and 3.13 required; support is claimed only for tested versions | Import check; CI matrix | AT-NFR-01 |
| NFR-02 | Scanner makes no network calls and writes no files | Instrumented test | AT-NFR-02 |
| NFR-03 | Probe runs with Bash and OpenSSL 3.5 or later; macOS and Windows real TLS pending | M3 Linux integration; platform states recorded | AT-NFR-03 |
| NFR-04 | Scanner performance target: within 1.5 times upstream (legacy format) on a representative synthetic tree, same machine | Repeated paired timings; median and spread reported separately for legacy and `json-v2`; a regression beyond target is investigated and justified (for example, safety overhead), not a hard pass or fail gate | AT-NFR-04 (H) |
| NFR-05 | Deterministic output: same input, arguments and version give identical results after normalising only documented per-run fields (run ID, time) | Repeat-run comparison | AT-NFR-05 |
| NFR-06 | Reports readable without colour, in plain English; status uses words | Human review | AT-NFR-06 (H) |
| NFR-07 | The bundled local tools and their test fixtures run offline, except the probe's connection to its named target. This does not apply to the host assistant | CI without network for scanner and skill-file tests | AT-NFR-07 |
| NFR-08 | No new runtime dependencies beyond upstream (Python standard library, Bash, OpenSSL) | Dependency review | AT-NFR-08 (H) |

## 13. Threat model

| Threat | Asset | Mitigation | Residual risk |
| --- | --- | --- | --- |
| Instructions hidden in scanned repository content (prompt injection) | User's trust; repository | Content treated as data; never-follow rule; human-only actions refused | Host model compliance is advisory |
| Secret disclosure in reports or logs | User secrets | TS-01, TS-02, TS-10; metadata-only fallback | Unrecognised secret formats |
| Reading outside the intended scope via links | Files outside the repository | TS-03, TS-04 | Filesystem races mitigated, not eliminated |
| Malicious or oversized configuration input | Availability; scope | TS-04 limits and file-type checks; FIFOs and devices rejected without blocking | Residual races and platform limits documented |
| Resource exhaustion by huge, deep or growing trees and files | Availability | Byte, entry and depth caps; coverage partial when reached; no completeness claim | Limits are fixed; very large estates need several scoped runs |
| Approved repository commands run malicious code (tests, builds, hooks) | Local machine; secrets | Commands treated as untrusted execution; recommendation to run in an isolated environment without secrets or network; each command approved exactly | Isolation depends on the user's environment; not provided by the skill |
| Substituted OpenSSL binary or tool path (for example via `OPENSSL` or a repository-provided binary) | Probe results | Never use a repository-provided binary by assumption; record the selected binary path class and version; `OPENSSL` override is an explicit user choice recorded in the report | A user-chosen binary is trusted as chosen |
| Scanned content forging report lines or terminal escapes | Report integrity | Output sanitisation of control characters and line breaks | Novel rendering issues in third-party viewers |
| False TLS assurance (unauthenticated or misparsed success) | User decisions | DEV-02 authentication, exact parsing, truth table | Local tests do not prove deployments |
| Assistant over-reach (unapproved edits, merges, installs) | Repository; production | Action catalogue; single-use approvals; refusals | Advisory unless the host enforces |
| AI self-verification presented as independent | Assurance claims | Independence field; qualified review for C3 and C4 | Reviewer competence unverifiable |
| Stale or wrong policy advice | User decisions | Dated registry; warnings; corrections | Registry depends on maintainer review |
| Tampered or substituted skill package | All users | Release checksums published at the trusted release location; provenance review; clean-package check | A checksum proves integrity against a trusted digest, not publisher identity if both are substituted |
| Custom cryptography introduced by AI | User security | DEV-01 refusal | Refusal is advisory in hosted assistants; users may still write their own code |

## 14. Failure handling

| Situation | Behaviour |
| --- | --- |
| Capability missing | Report the flag state; offer the nearest safe alternative; never simulate |
| Scanner usage or input error | Exit 2; sanitised stderr; nothing partial on stdout |
| Unreadable or changing files during scan | Coverage `partial`; listed in the ledger |
| Probe: missing OpenSSL 3.5 or required group | Exit 2 before connecting |
| Probe: every primary offer timed out or was inconclusive, with no established peer response | Exit 3 with reasons; never claimed as proof the server is unreachable |
| Probe: some primary offers time out or miss the deadline but the server is otherwise reached | Exit by the four-step procedure: for example, only the default offer timing out under transitional with hybrid and classical authenticated is exit 0; a required offer timing out is exit 1 |
| Probe: no bounded execution mechanism | Exit 2 before connecting |
| Scanner: resource limit reached | Coverage partial, stderr warning, threshold exit unaffected |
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
| Upstream baseline and scanner suites (Python 3.11) | Required (untouched baseline in M1, adapted suites from M2) | Not required | Not required |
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
| **Work packages** | WP1.1 import pinned upstream unchanged with attribution; WP1.2 CI matrix per §15.3; WP1.3 assertion manifest for 49 tests (Appendix B §B1); WP1.4 golden corpus for 26 rules (§B2) and 68 dependency signals (§B3); WP1.5 differential harness (same OS, same runtime, normalise only absolute root value and line endings; record cross-OS upstream differences); WP1.6 freeze shared contract: result words, evidence record, provenance, privacy rules, schema versions, and the valid and invalid examples with semantic rules SR-V, SR-T and SR-P (H-07) |
| **Dependencies** | None |
| **Exit** | 49 upstream tests pass unmodified on every declared required job (Linux 3.9, 3.11, 3.13; macOS and Windows 3.9, 3.13); differential comparison passes; the meta-schema check, every valid and invalid contract example and the semantic fixtures pass before the contract is tagged (the examples are contract examples, not evidence that tools are implemented) |
| **Evidence** | CI run IDs; manifest; corpus; per-platform oracle outputs |
| **Deliverables** | Imported package; harness; frozen schemas |
| **Blocking** | Any upstream test failing or removed; any unexplained differential mismatch; any contract example or semantic fixture failing; any required job skipped |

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
| **Exit** | Truth table passes for both policies over all partitions in Appendix B §B5; loopback matrix passes on Linux; deadlines (15 s per offer, 90 s total) and cleanup tested; local capability failures exit 2; CA-file fixtures (TS-04) and privacy (TS-10) pass; probe JSON and error documents valid and sanitised (TS-11); macOS and Windows real TLS recorded as pending |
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
| **Work packages** | WP4.1 policy registry and reference corrections; WP4.2 skill instructions (four sections, lazy capabilities, action catalogue, refusals); WP4.3 persistent rules (§6.1) and `QUANTUM_SAFE.md` (§6.2); WP4.4 Python and Node sample apps with H-03 assertions, rollback and compatibility; WP4.5 guidance checklists (H-04); WP4.6 rename to `quantum-preflight` with manifest mapping; WP4.7 packaging and final-name distribution evidence (H-09), rerunning package assertions and every route's layout checks |
| **Dependencies** | Integration gate; H-08 citations |
| **Exit** | All unconditional evidence and required platform jobs pass; mandatory dated Claude Code install and load smoke test of the **final-name** package recorded; first-time-user usability review (H) recorded; refusal tests pass; sample-app rollback tested on disposable data; no recommendation without a current entry; conditional platform evidence pending only for documented unclaimed platforms |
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
- **Redaction.** Masks recognised secret forms in tested fixtures; cannot recognise every possible secret format.
- **Filesystem.** Race conditions on hostile filesystems are mitigated, not eliminated.
- **TLS.** Local tests do not prove any real deployment. macOS and Windows real TLS remain pending.
- **Host enforcement.** Approvals and refusals are advisory unless the host enforces permissions. Approved repository commands run with the user's privileges.
- **Reviewers.** Reviewer competence cannot be verified.
- **Recovery.** Production recovery is not proven by fixture rollback.
- **Policy.** Advice is only as current as the registry's last review.

**Maintenance**
- **Upstream tracking.** The pinned upstream commit is recorded. Upstream changes are reviewed through a periodic diff and new parity rows when capabilities change.
- **Policy registry.** Reviewed at least every six months, and immediately after major standard or advisory changes.
- **Versioning.** Semantic versioning: legacy options are removed only in a major version, after a deprecation period.
- **Specification changes.** Changes to this specification follow pull-request review. Deviations need maintainer approval and tests.

---

*Draft, revised after the implementation-readiness review. Nothing in this specification is implemented or verified. Prepared with AI assistance.*
