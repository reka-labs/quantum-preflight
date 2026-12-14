# Security policy

## Status

Quantum Preflight has not had an independent security audit. Its own threat model is in [docs/security/THREAT-MODEL.md](docs/security/THREAT-MODEL.md), and the scope offered to independent reviewers is in [docs/security/REVIEW-BRIEF.md](docs/security/REVIEW-BRIEF.md).

## Supported versions

The public preview (the `preview` branch, plugin version `2.0.0-preview.1`) is the only supported version. There is no stable release yet. This policy covers the repository, the preview and its documentation.

## Reporting a vulnerability

Use GitHub's private vulnerability reporting if enabled at https://github.com/reka-labs/quantum-preflight/security/advisories/new . If it is not enabled, contact a maintainer privately through a contact channel listed on the official REKA website (https://reka.re) and request a secure channel before sending sensitive details. Do not post exploit details, credentials or affected customer data in a public issue.

Include a concise description, affected revision, impact, reproducible steps using an authorised test fixture and suggested mitigation if known. Minimise sensitive information. We aim to acknowledge and coordinate reports as resources permit; no response-time guarantee or bounty is offered.

## Responsible research

Only test systems you own or are explicitly authorised to test. Do not access third-party data, disrupt production systems or disclose unresolved vulnerabilities publicly without coordination. The project does not authorise testing of REKA systems or any third party.

Future releases require scoped permissions, secure defaults, versioned dependencies, documented threat models and reproducible checks. No agent should access live key material or alter production services by default. Security-critical changes require qualified review; a passing test is not a guarantee.
