<p align="center">
  <img src="assets/preflight-banner.svg" alt="Quantum Preflight: Be prepared even before Quantum hits. An open initiative by REKA Labs." width="100%">
</p>

<p align="center">
  <a href="LICENSE">MIT licence</a> · <strong>Public preview</strong> · Claude-first · Open to other AI platforms
</p>

<p align="center">
  <a href="#getting-started">Get started</a> · <a href="#how-it-works">How it works</a> · <a href="#using-it">Using it</a> · <a href="#why-this-matters">Why it matters</a> · <a href="docs/ROADMAP.md">Roadmap</a> · <a href="CONTRIBUTING.md">Contribute</a>
</p>

# The future is coming. Let's prepare for it.

Quantum Preflight is an open-source initiative to help people understand how quantum computing could affect the security of their software, and to make preparing for that future less intimidating.

It is a reusable AI skill, not a new encryption algorithm, certification service or commercial platform. It helps individuals, developers and organisations find quantum-vulnerable cryptography, plan improvements, make approved changes and check the results.

> **Project status: public preview, version 2.0.0-preview.1.** The Core skill (scanner, authenticated TLS check, evidence record and guidance) can be installed as a Claude Code plugin from the `preview` branch, and every change is checked by automated tests. Its guidance and policy registry are open for public review ([how to review](https://github.com/reka-labs/quantum-preflight/blob/preview/CONTRIBUTING.md#how-to-review-open-review)). **Quantum Preflight has not had an independent security audit** ([threat model](https://github.com/reka-labs/quantum-preflight/blob/preview/docs/security/THREAT-MODEL.md)). It helps you prepare; it cannot make an application quantum-safe or certify anything. Use it on code you own or are authorised to work on, review every change it proposes, and get qualified review before changing production cryptography.

## Getting started

### 1. Install the skill in Claude Code

In a Claude Code session:

```text
/plugin marketplace add reka-labs/quantum-preflight#preview
/plugin install quantum-preflight@quantum-preflight
```

From a shell, the same commands are `claude plugin marketplace add reka-labs/quantum-preflight#preview` and `claude plugin install quantum-preflight@quantum-preflight`.

**Requirements:**
- Python 3.9 or later, and Bash.
- OpenSSL 3.5 or later, only for checking a server's TLS.

### 2. Run your first assessment

Open a project you own and ask:

```text
Use Quantum Preflight in assess mode on this repository. Do not change any files.
Tell me what quantum-vulnerable cryptography you find, how you know, and what to do first.
```

The skill asks before it reads beyond the folder you grant, runs a command, checks a host or changes a file. It writes the evidence record (`QUANTUM_SAFE.md`) only if you approve it.

### 3. No Claude Code? Learn first

Any AI assistant that can open public web pages can explain the project and the risks. Paste this prompt, or upload this README and [START.md](START.md) if your assistant cannot open links:

```text
Read https://github.com/reka-labs/quantum-preflight and its START.md.
Explain Quantum Preflight in simple terms, check what is actually available,
and help me understand how post-quantum cryptography might affect my project.
Start in learning mode. Do not modify files, run scans or claim I am quantum-safe.
```

This gives you an explanation and a checklist, not a scan. An assistant must say when it cannot retrieve the repository or inspect a project.

### Other ways to install

```bash
# Copy the skill folder from a clone of the preview branch
git clone --branch preview https://github.com/reka-labs/quantum-preflight.git
cp -r quantum-preflight/skills/quantum-preflight ~/.claude/skills/   # all your projects
cp -r quantum-preflight/skills/quantum-preflight .claude/skills/     # one project only

# Claude apps: build an archive to upload where skill uploads are supported
python3 tools/package_skill.py                                       # writes dist/ and dist/SHA256SUMS
```

The Claude Code plugin route is checked automatically on every change. The Claude app upload route and other Agent Skills hosts have not been verified yet. They are listed as unclaimed in the [release notes](https://github.com/reka-labs/quantum-preflight/blob/preview/docs/release/RELEASE-NOTES-DRAFT.md).

## How it works

<p align="center"><img src="assets/preflight-how-it-works.svg" alt="Six steps: choose a mode, inventory, plan, change with approval, verify, record. Assess runs steps 1 to 3 and 6; plan adds a written change plan; migrate runs all six; verify runs step 5; maintain runs steps 2 and 6 with a policy refresh; learn only explains. You approve every scope, command, host check, change set and commit; merges, deploys, installs, live keys and production stay with you." width="100%"></p>

1. **Choose.** You pick the mode and how strict the evidence must be. The skill never guesses a mode from what a folder contains.
2. **Inventory.** A bundled scanner reads your code, dependencies and configuration for RSA, elliptic-curve, Diffie-Hellman and legacy cryptography, and records how much of the project it actually examined.
3. **Plan.** Each finding is ranked: migrate now, move to hybrid, make it easy to change later, or leave it with a reason. Key exchange comes first, because encrypted traffic recorded today could be decrypted later.
4. **Change.** In migrate mode, the skill makes small, reversible change sets on a separate branch, one at a time and only with your approval. It runs your tests before and after each one. It never writes its own cryptography; it uses your platform's standard libraries.
5. **Verify.** The scanner runs again, the tests run again and, if you name a server, an authenticated TLS check confirms what it negotiates. The skill labels its own check as not independent.
6. **Record.** `QUANTUM_SAFE.md` lists what changed, what is still classical and why, what lives outside the repository, and the remaining steps with owners.

Merging, deploying, installing packages, touching live keys or certificates and changing production systems always stay with a person, even if you ask the skill to do them.

## Using it

### Pick a mode

| Mode | What it does | Changes files? | Try asking |
| --- | --- | --- | --- |
| **learn** | Explains the risks and gives a checklist | No, and it reads nothing | "Use Quantum Preflight in learn mode. What should a small web app worry about?" |
| **assess** | Inventories the project and ranks the findings | No | "Use Quantum Preflight in assess mode on this repository." |
| **plan** | Assess, plus a written change plan with rollback for each step | No | "Use Quantum Preflight in plan mode. Plan the key exchange changes first." |
| **migrate** | Makes the approved changes on a separate branch | Yes, each change set with your approval | "Use Quantum Preflight in migrate mode. Start with TLS key exchange." |
| **verify** | Checks changes already made, as a separate role | No | "Use Quantum Preflight in verify mode on the pqc branch." |
| **maintain** | Re-runs the inventory against the current policy registry | No, unless you approve new changes | "Use Quantum Preflight in maintain mode. Has anything changed since the last record?" |

If you don't name a mode, the skill asks. Starting a new project? Say so, and it sets up a crypto-agile module from the start.

### Check a server's TLS

Ask the skill to check a host you control, for example "Check whether my-server.example:443 offers hybrid post-quantum key exchange." It asks for approval once per host. To run the check yourself from a clone of the `preview` branch:

```bash
bash skills/quantum-preflight/scripts/check_tls.sh my-server.example:443
bash skills/quantum-preflight/scripts/check_tls.sh my-server.example:443 --policy strict
```

The check opens real TLS handshakes and sends no data. A result counts only if the certificate and host name verify. The default `transitional` policy passes when the server accepts hybrid `X25519MLKEM768` and still serves classical clients. `strict` also requires hybrid by default and refuses classical-only clients. Exit codes: `0` policy met, `1` reached but policy not met, `2` local problem (for example OpenSSL older than 3.5), `3` server not reached.

### Run the scanner yourself

From a clone of the `preview` branch:

```bash
python3 skills/quantum-preflight/scripts/pqc_scan.py /path/to/your/project
python3 skills/quantum-preflight/scripts/pqc_scan.py /path/to/your/project --format markdown > inventory.md
```

The scanner only reads files. Here is its output on a small two-file example project:

```text
pqc_scan 2.0.0.dev0: 2 files; critical=0 high=0 medium=3 low=0 info=0
[MEDIUM] ec-signatures server.py:3 :: signer = ec.generate_private_key(ec.SECP256R1())
[MEDIUM] rsa-keys-signatures server.py:2 :: key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
[MEDIUM] rsa-keys-signatures token.js:2 :: const token = [REDACTED]
coverage: complete; examined 2; skipped 0; suppressed 0; unreadable 0
```

Findings are candidates to confirm, not verdicts. Values that look like secrets or tokens are masked in the output. The coverage line tells you what was examined, skipped or unreadable, so a clean result on a partial scan is visible as partial. Test, vendor and documentation folders are skipped unless you add `--include-tests`, `--include-vendor` or `--include-docs`. Run with `--help` for all options.

### Update or remove

```text
/plugin marketplace update quantum-preflight       # get the latest preview
/plugin uninstall quantum-preflight@quantum-preflight
/plugin marketplace remove quantum-preflight
```

You can also turn on auto-update for the marketplace in `/plugin`.

### If something doesn't work

- **"OpenSSL 3.5 or later not found".** The TLS check needs OpenSSL 3.5+. Install it, then point the script at it with `OPENSSL=/path/to/openssl`. The scanner does not need OpenSSL.
- **The skill can't run commands or read files.** Some hosts don't allow it. The skill says so and falls back to explaining, or to working from output you paste in.
- **A finding looks wrong.** Open the location and check it. If the scanner is mistaken, please [open an issue](https://github.com/reka-labs/quantum-preflight/issues) with a minimal example.
- **You found a security problem in the skill itself.** Please follow [SECURITY.md](SECURITY.md) rather than opening a public issue.

## Why this matters

Imagine a lock that is very difficult for today's computers to open. A sufficiently powerful quantum computer could solve certain mathematical problems behind some of these locks much more efficiently.

That does **not** mean all encryption is broken today. It means that some widely used public-key cryptography may need to change before such computers become practical. Information captured today may also be at risk of future decryption if it must remain confidential for many years.

Post-quantum cryptography (PQC) is cryptography designed to resist known attacks from both classical and quantum computers. It can run on ordinary computers. Preparing for it includes finding where cryptography is used, understanding what is at risk, choosing appropriate standards and testing changes carefully.

[Learn more from NIST's post-quantum cryptography project](https://csrc.nist.gov/projects/post-quantum-cryptography).

## What we are building

<p align="center"><img src="assets/preflight-workflow.svg" alt="Six preflight stages: discover, assess, prepare, improve, verify, adapt." width="100%"></p>

| Stage | What it means for you | In the preview |
| --- | --- | --- |
| **Discover** | Understand what protects your software today. | Available: scanner inventory with a coverage record. |
| **Assess** | Identify potential exposure and distinguish findings from uncertainties. | Available: *assess* mode. |
| **Prepare** | Decide what needs to change, in what order and why. | Available: *plan* mode. |
| **Improve** | Implement approved changes with compatibility and recovery in mind. | Available: *migrate* mode, approved changes only. Algorithm, data-format and key changes need qualified human review before they count as complete. |
| **Verify** | Test and challenge the results rather than trusting a green checkmark. | Available: *verify* mode and the TLS check. The skill's own check is not an independent review. |
| **Adapt** | Make future cryptographic changes easier as technology evolves. | Partly: a crypto-agile module in *migrate* mode, and *maintain* mode re-checks against the current policy registry. |

"Available" means the preview implements it and automated tests cover it. It does not mean it has been independently reviewed: none of it has yet. Known limitations are in the [release notes](https://github.com/reka-labs/quantum-preflight/blob/preview/docs/release/RELEASE-NOTES-DRAFT.md).

### Optional specialist agents (planned)

For more complex projects, we intend to offer a Coordinator, Scout, Analyst, Architect, Engineer and Verifier. A single assistant will remain sufficient for ordinary usage. Actual independent execution depends on the host platform; sequential role-playing is not independent verification.

## AI platform support

| Environment | Intended experience | Status |
| --- | --- | --- |
| Claude Code | Native skill and scripts; specialist agents later | Public preview: plugin install checked in CI |
| Claude Chat | Repository guidance or skill import where supported | Planned; skill upload not yet verified |
| ChatGPT / Codex | Repository guidance or compatible skill/runtime | Planned |
| Grok | Repository guidance; execution depends on tools | Planned |
| DeepSeek | Repository guidance; execution depends on tools | Planned |
| Other assistants | Portable instructions or manual workflow | Planned |

No integration is certified. Only the Claude Code plugin install is checked automatically. Merely opening a URL does not grant an AI access to private files, a terminal or subagents. See [START.md](START.md) for capability checks and safe fallback guidance.

## Our mission

At REKA, our mission is to **Enable People to Create.**

We believe the ability to understand, prepare for and adapt to emerging threats should be accessible to everyone, regardless of technical expertise, organisation size or financial resources.

Quantum computing brings extraordinary opportunities, but it also challenges some of the mathematical foundations that protect our digital world. Through Quantum Preflight, we aim to make post-quantum cryptographic awareness, preparedness and safer engineering practices more accessible through open-source technology and artificial intelligence.

We do not claim to have all the answers. We cannot promise absolute security. But uncertainty should never be a reason for inaction.

This is our contribution towards a safer, more resilient and better-prepared digital future.

**Be prepared even before Quantum hits.**

*REKA*

## Built on open foundations

Quantum Preflight builds upon [quantum-safe](https://github.com/DrCintas/quantum-safe), created by **Dr. Alvaro Cintas (@DrCintas)**. The original project provides a cryptographic scanner, migration guidance, TLS checks, testing and reporting. Quantum Preflight imports it from a pinned upstream revision and extends it using selected REKA engineering practices.

Parity with that revision is checked by differential tests, and every change to imported files is recorded with its reason. We keep original notices intact and contribute generally useful fixes upstream where appropriate. See [NOTICE.md](NOTICE.md).

The underlying methodology is called **QALIS (Quantum Assurance Layer for Intelligent Systems)**. You do not need to understand that name to use the project.

## Important limitations

Quantum Preflight is an educational and engineering assistance initiative. It cannot guarantee security, certify quantum readiness or replace qualified cryptographic review. AI may miss findings, misinterpret evidence or propose incorrect changes. Never share secrets or private keys with an assistant. Use only authorised environments, and require human approval before sensitive changes.

[Read the full disclaimer](DISCLAIMER.md) · [Report a security concern](SECURITY.md)

## Help us build it

We welcome constructive criticism, reproducible tests, documentation, accessibility improvements and responsible security research. The guidance, the policy registry and first-time use are open for anyone to review: see [how to review](https://github.com/reka-labs/quantum-preflight/blob/preview/CONTRIBUTING.md#how-to-review-open-review). Read [CONTRIBUTING.md](CONTRIBUTING.md), our [project canon](docs/CANON.md) and [roadmap](docs/ROADMAP.md).

<p align="center"><strong>Be prepared even before Quantum hits.</strong><br>Built in the spirit of open collaboration by <a href="https://reka.re">REKA</a> · <a href="https://github.com/reka-labs">REKA Labs</a></p>

[MIT License](LICENSE) · [Upstream acknowledgement](NOTICE.md)
