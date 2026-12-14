# Contributing to Quantum Preflight

Thank you for helping us make cryptographic preparation more accessible. We welcome careful research, documentation, accessibility, reproducible tests and constructive disagreement.

## Getting involved

- Read the [canon](docs/CANON.md), [roadmap](docs/ROADMAP.md), [disclaimer](DISCLAIMER.md) and [governance](docs/GOVERNANCE.md).
- Open an issue for non-sensitive proposals; discuss architecture changes before implementing.
- Work on a branch or fork, use a descriptive commit and submit a pull request that explains the problem, scope, evidence, tests and limitations.
- For standards or library claims, cite the primary source, version and date checked.
- For upstream changes, identify the original revision and licence; prefer contributing generic fixes upstream when appropriate.
- Include reproducible, sanitised examples. Never publish customer information, credentials, private keys, exploit details for unresolved vulnerabilities or confidential internal material.

## How to review (open review)

Quantum Preflight's guidance, policy registry, first-time use and scanner timing are reviewed in the open (decision D-REVIEW in `docs/acceptance/DECISIONS.md`). You do not need to be invited. You need to be someone who did not write the material you review, and to cite your evidence.

1. Pick what to review. The H-04 guidance items, with IDs and full text, are in `docs/acceptance/H04-HANDOFF.md`. The H-08 policy registry entries are in `docs/acceptance/H08-REVIEW-PACKAGE.md`. The implementer's pre-checks (`H04-PRECHECK.md`, `H08-PRECHECK.md`) show what was already checked and where to look first. Reviewing one item is useful.
2. Check each claim against a primary source: a standard, vendor release notes, a library changelog or official documentation. Note the URL, section and the date you retrieved it.
3. Open an issue with the matching form: "H-04 guidance review", "H-08 policy registry review", "First-time use report" or "Scanner timing (NFR-04)".
4. A maintainer checks the cited source or output. Confirmed verdicts are recorded with your GitHub handle and date. Corrections go in through a pull request that names the item ID.

Open review is not a security audit. The independent security review and the qualified review of code changes (QA-10) need a reviewer who states a relevant qualification and independence; if that is you, contact the maintainers (see `docs/security/REVIEW-BRIEF.md`). Report vulnerabilities through [SECURITY.md](SECURITY.md), never in a public issue.

## Review expectations

Changes should preserve upstream feature parity, avoid unnecessary cryptographic rewrites and use established implementations rather than bespoke algorithms. Include positive and negative tests as appropriate. Do not describe untested behaviour as supported.

Contributions that modify cryptographic behaviour, permissions, dependency selection, agent execution or release packaging require additional scrutiny. AI-assisted contributions are welcome when the contributor can explain and validate them; disclose material AI assistance and real limitations. Do not fabricate test outputs, identities or independent reviews.

By submitting a contribution, you confirm you have the rights to license it under this project's MIT licence and have retained all applicable third-party notices.

Be respectful, challenge ideas rather than people, and keep experiments in authorised test environments. For vulnerabilities follow [SECURITY.md](SECURITY.md), not public issues.
