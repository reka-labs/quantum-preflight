<p align="center">
  <img src="assets/preflight-banner.svg" alt="Quantum Preflight: Preparation, not promises. An open initiative by REKA Labs." width="100%">
</p>

<p align="center">
  <a href="LICENSE">MIT licence</a> · <strong>Public preview</strong> · Claude-first · Open to other AI platforms
</p>

<p align="center">
  <a href="#our-mission">Our mission</a> · <a href="#why-this-matters">Why it matters</a> · <a href="#getting-started">Get started</a> · <a href="docs/ROADMAP.md">Roadmap</a> · <a href="CONTRIBUTING.md">Contribute</a>
</p>

# The future is coming. Let's prepare for it.

Quantum Preflight is an open-source initiative to help people understand how quantum computing could affect the security of their software, and to make preparing for that future less intimidating.

We are developing a reusable AI skill, not a new encryption algorithm, certification service or commercial platform. It is intended to help individuals, developers and organisations discover risks, plan improvements, implement approved changes and verify their results.

> **Project status: public preview, version 2.0.0-preview.1.** The Core skill (scanner, authenticated TLS probe, evidence record and guidance) can be installed as a Claude Code plugin from the `preview` branch, and every change is checked by automated tests. Its guidance and policy registry are open for public review ([how to review](CONTRIBUTING.md#how-to-review-open-review)). **Quantum Preflight has not had an independent security audit** ([threat model](docs/security/THREAT-MODEL.md)). It helps you prepare; it cannot make an application quantum-safe or certify anything. Use it on code you own or are authorised to work on, review every change it proposes, and get qualified review before changing production cryptography.

## Our mission

At REKA, our mission is to **Enable People to Create.**

We believe the ability to understand, prepare for and adapt to emerging threats should be accessible to everyone, regardless of technical expertise, organisation size or financial resources.

Quantum computing brings extraordinary opportunities, but it also challenges some of the mathematical foundations that protect our digital world. Through Quantum Preflight, we aim to make post-quantum cryptographic awareness, preparedness and safer engineering practices more accessible through open-source technology and artificial intelligence.

We do not claim to have all the answers. We cannot promise absolute security. But uncertainty should never be a reason for inaction.

This is our contribution towards a safer, more resilient and better-prepared digital future.

**Preparation, not promises.**

*REKA*

## Why this matters

Imagine a lock that is very difficult for today's computers to open. A sufficiently powerful quantum computer could solve certain mathematical problems behind some of these locks much more efficiently.

That does **not** mean all encryption is broken today. It means that some widely used public-key cryptography may need to change before such computers become practical. Information captured today may also be at risk of future decryption if it must remain confidential for many years.

Post-quantum cryptography (PQC) is cryptography designed to resist known attacks from both classical and quantum computers. It can run on ordinary computers. Preparing for it includes finding where cryptography is used, understanding what is at risk, choosing appropriate standards and testing changes carefully.

[Learn more from NIST's post-quantum cryptography project](https://csrc.nist.gov/projects/post-quantum-cryptography).

## What we are building

<p align="center"><img src="assets/preflight-workflow.svg" alt="Six proposed stages: discover, assess, prepare, improve, verify, adapt." width="100%"></p>

| Stage | What it means for you |
| --- | --- |
| **Discover** | Understand what protects your software today. |
| **Assess** | Identify potential exposure and distinguish findings from uncertainties. |
| **Prepare** | Decide what needs to change, in what order and why. |
| **Improve** | Implement approved changes with compatibility and recovery in mind. |
| **Verify** | Test and challenge the results rather than trusting a green checkmark. |
| **Adapt** | Make future cryptographic changes easier as technology evolves. |

All six stages are planned capabilities. We will publish implementation evidence and known limitations as they become available.

## Getting started

### 1. Try the educational preview today

Copy the prompt below into an AI assistant that can access public web pages, or upload this README and [START.md](START.md) if your assistant cannot open links.

```text
Read https://github.com/reka-labs/quantum-preflight and its START.md.
Explain Quantum Preflight in simple terms, check what is actually available,
and help me understand how post-quantum cryptography might affect my project.
Start in learning mode. Do not modify files, run scans or claim I am quantum-safe.
```

This is a guided learning preview, not a working scanner or an audit. An assistant must say when it cannot retrieve the repository or inspect a project.

### 2. Install as a Claude skill (public preview)

**Claude Code** (recommended). In a Claude Code session:

```text
/plugin marketplace add reka-labs/quantum-preflight#preview
/plugin install quantum-preflight@quantum-preflight
```

From a shell, the same commands are `claude plugin marketplace add reka-labs/quantum-preflight#preview` and `claude plugin install quantum-preflight@quantum-preflight`. To get later preview versions, run `/plugin marketplace update quantum-preflight`, or turn on auto-update for the marketplace in `/plugin`.

**Other ways to install:**

```bash
# Copy the skill folder from a clone of the preview branch
git clone --branch preview https://github.com/reka-labs/quantum-preflight.git
cp -r quantum-preflight/skills/quantum-preflight ~/.claude/skills/   # all your projects
cp -r quantum-preflight/skills/quantum-preflight .claude/skills/     # one project only

# Claude apps: build an archive to upload where skill uploads are supported
python3 tools/package_skill.py                                       # writes dist/ and dist/SHA256SUMS
```

**Requirements:**
- Python 3.9 or later, and Bash.
- OpenSSL 3.5 or later, for the TLS checks.

**Supported routes:**
- The Claude Code plugin route is checked automatically on every change.
- The Claude app upload route and other Agent Skills hosts have not been verified yet. They are listed as unclaimed in the [release notes](docs/release/RELEASE-NOTES-DRAFT.md).

**First steps.** Open a project you own and ask, for example:

```text
Use Quantum Preflight in assess mode on this repository. Do not change any files.
Tell me what quantum-vulnerable cryptography you find, how you know, and what to do first.
```

The skill asks before it runs a command, probes a host or changes a file. It keeps a written evidence record (`QUANTUM_SAFE.md`) only if you approve it.

### 3. Optional specialist agents (planned)

For more complex projects, we intend to offer a Coordinator, Scout, Analyst, Architect, Engineer and Verifier. A single assistant will remain sufficient for ordinary usage. Actual independent execution depends on the host platform; sequential role-playing is not independent verification.

## AI platform support

| Environment | Intended experience | Status |
| --- | --- | --- |
| Claude Code | Native skill and scripts; specialist agents later | Development preview: plugin install checked in CI, not released |
| Claude Chat | Repository guidance or skill import where supported | Planned |
| ChatGPT / Codex | Repository guidance or compatible skill/runtime | Planned |
| Grok | Repository guidance; execution depends on tools | Planned |
| DeepSeek | Repository guidance; execution depends on tools | Planned |
| Other assistants | Portable instructions or manual workflow | Planned |

No integration is certified. Only the Claude Code plugin install is checked automatically. Merely opening a URL does not grant an AI access to private files, a terminal or subagents. See [START.md](START.md) for capability checks and safe fallback guidance.

## Built on open foundations

Quantum Preflight builds upon [quantum-safe](https://github.com/DrCintas/quantum-safe), created by **Dr. Alvaro Cintas (@DrCintas)**. The original project provides a cryptographic scanner, migration guidance, TLS checks, testing and reporting. Quantum Preflight imports it from a pinned upstream revision and extends it using selected REKA engineering practices.

Parity with that revision is checked by differential tests, and every change to imported files is recorded with its reason. We keep original notices intact and contribute generally useful fixes upstream where appropriate. See [NOTICE.md](NOTICE.md).

The underlying methodology is called **QALIS (Quantum Assurance Layer for Intelligent Systems)**. You do not need to understand that name to use the project.

## Important limitations

Quantum Preflight is an educational and engineering assistance initiative. It cannot guarantee security, certify quantum readiness or replace qualified cryptographic review. AI may miss findings, misinterpret evidence or propose incorrect changes. Never share secrets or private keys with an assistant. Use only authorised environments, and require human approval before sensitive changes.

[Read the full disclaimer](DISCLAIMER.md) · [Report a security concern](SECURITY.md)

## Help us build it

We welcome constructive criticism, reproducible tests, documentation, accessibility improvements and responsible security research. Read [CONTRIBUTING.md](CONTRIBUTING.md), our [project canon](docs/CANON.md) and [roadmap](docs/ROADMAP.md).

<p align="center"><strong>Preparation, not promises.</strong><br>Built in the spirit of open collaboration by <a href="https://reka.re">REKA</a> · <a href="https://github.com/reka-labs">REKA Labs</a></p>

[MIT License](LICENSE) · [Upstream acknowledgement](NOTICE.md)
