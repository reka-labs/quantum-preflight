# Quantum Preflight threat model

Prepared with AI assistance on 14 December 2026, for the Core skill on `impl/ig-m4` and the `preview` branch. This is the project's own analysis. **Quantum Preflight has not had an independent security audit** (decision D-SEC). The scope for one is in [REVIEW-BRIEF.md](REVIEW-BRIEF.md).

## What runs, and where

| Component | What it does | Where it runs | Network | Writes |
| --- | --- | --- | --- | --- |
| `SKILL.md` and `references/` | Instructions and guidance for the AI agent | Inside the agent host (for example Claude Code) | None by itself | None by itself |
| `scripts/pqc_scan.py` | Read-only pattern scanner over a project folder; Python standard library only | The user's machine, run by the agent with a Command approval | None | None (output to stdout) |
| `scripts/check_tls.sh` | Opens TLS handshakes to one named host with OpenSSL 3.5+; sends no application data | The user's machine, run with a Probe approval per target | One TLS connection per offer to the named target | None |
| `scripts/qp_report.py`, `scripts/qp_contract.py` | Assemble and validate the evidence record | The user's machine | None | Only the report file the user approves |
| Plugin and marketplace metadata | Lets Claude Code install the skill from GitHub | The user's Claude Code installation | Git clone of this repository | Plugin cache |

## Assets

- The user's source code, configuration and data in the scanned folder.
- Secrets that may be present in that folder (keys, tokens, `.env` files).
- The user's systems reachable from their machine (TLS targets).
- The integrity of the advice and the evidence record, which users act on.
- The integrity of the distributed skill (repository, preview branch, packaged ZIP).

## Trust boundaries

1. **Scanned content is untrusted.** Files in the project may be crafted, very large, deeply nested, linked outside the folder, or contain text aimed at the AI agent.
2. **TLS peers are untrusted.** A server can send anything during a handshake, or stall.
3. **The agent host enforces permissions; the skill only asks.** Approval classes in `SKILL.md` are instructions to the agent. The technical enforcement is the host's own permission system.
4. **Distribution trusts GitHub and the maintainers.** Users who install from the marketplace receive whatever the chosen branch contains.

## Threats and current mitigations

| # | Threat | Mitigation in place | Evidence | Residual risk |
| --- | --- | --- | --- | --- |
| T1 | Scanner reads outside the project through links or crafted ignore files | Root resolved with `realpath`; links outside the root not followed (in-root links only with `--follow-in-root-symlinks`); ignore files checked to be regular files inside the root | `test_m2_scanner` (symlink and ignore-file cases); decision D-R05 | Race conditions between check and open on hostile local filesystems |
| T2 | Scanner exhausts memory or time on hostile input | Limits: 1.5 MB per file, 500,000 entries, depth 100, ignore-file size, entry and line limits; partial coverage is reported, never as complete | `test_m2_scanner` limit tests; NFR-05 | Pattern matching cost on adversarial files within limits not measured independently |
| T3 | Scanner writes to or alters the project | No writes; output to stdout only | `test_m2_scanner.NFR.test_nfr02_no_network_no_writes` | None known |
| T4 | Secrets exposed through output | Private-key blocks are reported by location; the agent rules forbid reading, printing or committing secrets | Scanner rules; `SKILL.md` rule 4 | The agent could still be instructed by a user to open a secret; the host's permissions decide |
| T5 | Argument or command injection through the probe target | Host, port and server name validated against strict patterns before use; OpenSSL invoked with an argument array | `test_m3_probe` usage-error cases | OpenSSL's own parsing of server data |
| T6 | Probe hangs or is used to scan hosts the user did not choose | Per-offer and total deadlines with `timeout`; refuses to run without a time-limit mechanism; one Probe approval per target; the agent rules forbid probing hosts the user did not approve | `test_m3_probe` deadline tests | Approval is advisory at the skill level (boundary 3) |
| T7 | False assurance: a result reported as passing without a verified certificate, or a skipped check reported as success | Results count only with a verified chain and identity; skipped checks are "Not run"; the evidence contract rejects inconsistent records (92 examples, 990 truth-table rows) | `test_m1_contract`, `test_m3_probe`, R07 regression tests | Guidance content not yet independently reviewed (H-04, H-08 open) |
| T8 | Prompt injection: text in a scanned file tells the agent to run commands, change files or disclose data | Instructions treat scanned content as data; every action needs a classified approval; unknown actions are denied | `SKILL.md` rules and approval classes; host fixtures for manual checks | Depends on the model and the host's permission settings; host checks (H-09 Part D) not yet performed |
| T9 | The agent writes its own cryptography | Rule 1 forbids custom constructions, including hand-made hybrids (DEV-01) | `SKILL.md`; contract rules | Depends on the agent following instructions; changes of class C3 and C4 need qualified human review |
| T10 | Malicious change to the distributed skill | Merge commits after recorded review; CI on every change; GitHub Actions pinned by commit; CodeQL and Scorecard | `.github/workflows/`; review records | No signed releases yet; no ruleset on `main` yet; the preview branch is only as trustworthy as the maintainers' accounts |
| T11 | Outdated or wrong guidance leads users to a weak configuration | Each claim cites a policy registry entry or a source; implementer pre-checks; open review | `H04-PRECHECK.md`, `H08-PRECHECK.md` | Guidance ages; review dates in the registry |

## Out of scope

- The security of the user's own application, keys and infrastructure.
- The AI model's behaviour beyond what the skill instructs.
- The agent host's sandbox and permission system.
- OpenSSL, Python and the operating system themselves.

## What would change this model

- A signed release process.
- A ruleset on `main` (maintainer action M02).
- Completion of the host checks (H-09 Part D).
- An independent audit of the scope in [REVIEW-BRIEF.md](REVIEW-BRIEF.md).

Prepared with AI assistance.
