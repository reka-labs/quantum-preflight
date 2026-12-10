# Governance

REKA Labs owns and publishes Quantum Preflight on behalf of REKA. The institutional voice is used for the mission, foundation, policies and official releases; authenticated maintainers retain their real Git authorship.

## Roles

| Role | Responsibilities |
| --- | --- |
| REKA Labs | Mission, stewardship, public roadmap, publication and release approval |
| @haziqfaris | Research, architecture, specifications and governance |
| @haboque | Technical experiments, implementation, adversarial testing and maintenance |
| Community | Feedback, proposals, reproducible tests, documentation and independent contributions |

These are responsibility areas, not claims of independent human reviewers. Independent security review must be genuinely independent of the implementation and properly qualified. Do not count multiple accounts or simulated agent roles as independent human validation.

## Change control

The first foundation commits initialise the empty default branch. Subsequent work should use topic branches and pull requests. Proposed conventions: docs/, research/, spec/, feat/, fix/, lab/, experiment/, redteam/ and test/. Keep experimental changes isolated and names intelligible.

Require documented scope, upstream impact, provenance, risk, tests, limitations and review. Protect main with appropriate rules when configured; require automated checks and review before merging; no force-pushes to shared branches. Administrative controls are not asserted active until verified.

Security-critical changes require qualified review and reproducible evidence. Release maintainers must confirm parity, licence, privacy, permissions, dependencies, compatibility and known limitations. Tag releases and provide checksums for packaged artefacts where applicable; never market an experimental revision as certified. Record exceptions and approval rationale.

Public proposals belong in issues or pull requests; sensitive security reports follow SECURITY.md. Preserve real author attribution and disclose material AI assistance. Private framework extraction decisions remain outside this repository.
