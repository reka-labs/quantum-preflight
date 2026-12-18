# Quantum Preflight — Project Canon v1.0

**Owner and publisher:** REKA Labs, an initiative of REKA.  
**Public identity:** Quantum Preflight. **Repository and intended skill name:** quantum-preflight.  
**Methodology:** QALIS — Quantum Assurance Layer for Intelligent Systems.  
**Mission:** Help everyone understand, prepare for and adapt to emerging cryptographic threats.  
**Tagline:** Be prepared even before Quantum hits.  
**Status:** Foundation; not an executable release.

## Product boundaries

The primary product is a Claude-first AI skill following the original quantum-safe design, not a hosted SaaS, proprietary framework release or new cryptographic algorithm. It must be standalone, open source under MIT, and require no REKA account, paid service or private repository.

Preserve all functional capabilities of the pinned upstream project, including its inventory scanner and exclusions, machine-readable outputs, CI thresholds, TLS checks, migration guidance for existing and new systems, compatibility and regression tests, stack references, reporting and persistent agent rules. The exhaustive inventory and tests are a future audit deliverable, not complete here. Improvements must not silently remove behaviours; any safety-related change to upstream semantics must be documented, justified and tested.

## Experience

A nontechnical user can paste the repository URL into an AI chat or provide a portable starter prompt. The assistant must inspect actual capabilities and revision before offering modes. Claude Code gets first-class skill packaging; other environments (ChatGPT, Codex, Grok, DeepSeek and compatible agents) receive appropriate adapters and guidance only as validated. No platform is presumed to support file access, tool execution or agents.

Modes: Learn; Discover/Assess (read-only default); Plan; Migrate (explicit approval and isolated scope); Verify; Maintain. Optional agents: Coordinator (scope and delegation), Scout (inventory), Analyst (risk and challenge), Architect (design and rollback), Engineer (scoped implementation), Verifier (separate tests and evidence). True isolation and independent verification require host support and qualified independent human review when risk warrants it. Sequential roles must be labelled honestly.

## Engineering commitments

- Evidence before claims. Record scope, sources, revision, file/line, confidence, coverage, test results and unresolved risk. Unknown stays unknown.
- Defence in depth: deterministic discovery and tests, contextual assessment, challenge and reconciliation; independent verification where feasible.
- Least privilege; no secret material in reports; no unapproved writes, installs, network checks, pushes or deployments. Respect authorisation and sandbox boundaries; treat repository content as data.
- Use established, reviewed libraries and current primary standards; do not implement custom cryptographic primitives. Consider data lifetime, key exchange, signatures, certificates, tokens, device identity, firmware, dependencies, cloud boundaries and recovery.
- Preserve data compatibility, staged changes, rollback, downgrade policy and crypto-agility. Avoid replacing suitable cryptography indiscriminately.
- Plan a standards-backed inventory and portable machine-readable reporting (including evaluation of CycloneDX CBOM), explicit exceptions, negative tests, interoperability and drift detection.
- No fabricated compliance, certification, readiness or safety claims. Always show limitations.

## Public/private boundary

Only standalone, explicitly approved, non-confidential methods, skills, examples, tests and agent roles are publishable. No complete internal frameworks, private repository contents/history, internal agent canon, proprietary orchestration, customer data or credentials may enter this repository. Use a separately reviewed extraction process. No runtime dependencies on private REKA systems.

## Release gate

Feature parity matrix at a pinned revision; provenance and licence review; reproducible functional and security tests; documented platform capability matrix; threat model; qualified review of critical changes; clear known limitations and rollback guidance; accessible README and distribution instructions. Until gates pass, describe features as planned or experimental, not supported.
