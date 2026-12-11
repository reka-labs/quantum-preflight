# Draft schemas

**Status: draft, not enforced.** Frozen at the end of milestone M1 (H-07), then used by M2, M3 and M4.

| Schema | Contract |
| --- | --- |
| [legacy-json.schema.json](legacy-json.schema.json) | Scanner `--format json`: exactly the five upstream keys (SPECIFICATION §8.1) |
| [json-v2.schema.json](json-v2.schema.json) | One schema with two profiles: `scanner` (scanner `--format json-v2`) and `assessment` (skill reports with runs, evidence, capabilities and approvals) (§8.2, §5, §10) |
| [tls-probe.schema.json](tls-probe.schema.json) | Probe `--format json` (§8.3, QALIS DEV-02) |
| [policy-registry.schema.json](policy-registry.schema.json) | `references/policy-registry.json` (§9) |

## Examples

[examples/valid/](examples/valid/) and [examples/invalid/](examples/invalid/) hold contract examples: scanner-only, chat-only and combined assessments; probe pass, exit 1, exit 3 and preflight error; and a registry entry. Each invalid example breaks one rule, such as an observed finding without a run, a Pass without an artefact, a human review without a person, a stale or unscoped approval, or a probe aggregate inconsistent with its offers. The examples are design checks of the contract, not evidence that any tool exists.

## Validation approach

- JSON Schema validation is a development and test step only. Runtime code does not need a JSON Schema engine.
- Cross-reference rules that a schema cannot express (SR-V1 to SR-V8, SR-T1 to SR-T6, SR-P1 to SR-P3 in SPECIFICATION) are checked by a small standard-library validator in the test suite.
- No E3 records in Core. The standalone scanner never emits capability or approval records.

Prepared with AI assistance.
