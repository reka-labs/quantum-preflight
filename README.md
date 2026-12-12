<p align="center">
  <img src="assets/preflight-banner.svg" alt="Quantum Preflight: Preparation, not promises. An open initiative by REKA Labs." width="100%">
</p>

<p align="center">
  <a href="LICENSE">MIT licence</a> · <strong>Foundation stage</strong> · Claude-first · Open to other AI platforms
</p>

<p align="center">
  <a href="#our-mission">Our mission</a> · <a href="#why-this-matters">Why it matters</a> · <a href="#getting-started">Get started</a> · <a href="docs/ROADMAP.md">Roadmap</a> · <a href="CONTRIBUTING.md">Contribute</a>
</p>

# The future is coming. Let's prepare for it.

Quantum Preflight is an open-source initiative to help people understand how quantum computing could affect the security of their software, and to make preparing for that future less intimidating.

We are developing a reusable AI skill, not a new encryption algorithm, certification service or commercial platform. It is intended to help individuals, developers and organisations discover risks, plan improvements, implement approved changes and verify their results.

> **Project status: Core implementation in review (development preview, not released).** The Core skill (scanner, authenticated TLS probe, evidence record and guidance) is implemented in open pull requests and checked by automated tests. It has not had an independent qualified security review, and no release has been published. Advanced capabilities and specialist agents are not implemented. No compatibility or security certification is claimed. Test it yourself, in an authorised environment, before relying on any result.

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

### 2. Install as a skill (development preview)

Claude Code is our primary target. Until the Core work is merged and released, install from a local clone of this repository:

```bash
# Claude Code plugin (from a local clone)
claude plugin marketplace add /path/to/quantum-preflight
claude plugin install quantum-preflight@quantum-preflight

# Or copy the skill folder
cp -r skills/quantum-preflight ~/.claude/skills/      # all your projects
cp -r skills/quantum-preflight .claude/skills/        # this project only

# Claude apps: build an archive to upload where skill uploads are supported
python3 tools/package_skill.py                         # writes dist/ and dist/SHA256SUMS
```

The plugin route is checked automatically (validate, install and inspect in a throwaway configuration). The app upload route and first-time usability have not yet been reviewed by a person. The scripts need Python 3.9 or later and Bash; authenticated TLS checks need OpenSSL 3.5 or later. Other Agent Skills-compatible environments can load `skills/quantum-preflight/` as is, but we have not verified them.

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
