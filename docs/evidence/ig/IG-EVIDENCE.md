# Integration gate evidence: combined report

**Review 6294782830 (11 December 2026): changes required (R09, R10). The exit below is reopened.** The findings are resolved in 7f6f4fa and 874eb59 with regression tests and are awaiting re-review; see the [remediation record](../remediation/REMEDIATION.md). The original record below is kept as history.

**Status: exit criteria met** on CI run 48717354015 (commit ed61b71, all 15 jobs passed). "Passed" means the named check ran and passed in the stated environment.

## Implementation summary

| Item | Delivered |
| --- | --- |
| Shared checker in the skill | `skills/quantum-preflight/scripts/qp_contract.py` (stdlib only) carries the schema-independent semantic rules SR-V, SR-T and SR-P. `tools/contract_check.py` now wraps it, so the development tool and the shipped skill run the same checks. |
| Report assembly | `scripts/qp_report.py assemble` combines one scanner `json-v2` document, any number of probe documents and the assistant's assessment data into one `assessment` report. Runs, coverage, findings and probe results are copied as produced; one evidence record is added per probe run; the summary is always recomputed (SR-V5). Probe error documents are refused, so a failed probe becomes a limitation, never a result. |
| Rendering | `scripts/qp_report.py render` writes the Markdown assessment record (coverage line, TLS checks per target, evidence records, risk decisions, limitations, enforced versus advisory protections). M4 added capabilities and suppressions. |
| Rule fix | SR-V8 also reports probe runs and non-C4 changes that name no approval (the stdlib layer previously relied on the schema for this). |

## Tests executed

`qp_tests/test_ig_integration.py`, 9 tests:
- **Shared contract:** the assembled report passes both layers.
- **No evidence lost:** every scanner finding, the scanner run and each probe run reach the combined report unchanged.
- **Consistent provenance:** the scanner content digest and the probe trust record are carried over unchanged, and run IDs are unique.
- **Coverage accounting:** the ledger and counts are copied, never improved.
- **Combined privacy and redaction:** planted canary secrets in a scanned file never appear in the combined JSON or Markdown; no absolute paths.
- **Legacy envelope unchanged:** `--format json` still has exactly the five upstream top-level keys in order, and its findings equal the `json-v2` findings projected onto the upstream fields. Diagnostics on stderr are covered by the M2 tests.
- **Probe-only and chat-only reports** pass the contract; **invalid combinations are rejected** (a probe run with no approval fails SR-V8; a probe error document is refused); and a **CLI round trip** (assemble, then render) succeeds.

On Windows the probe input comes from a contract example because the Bash probe does not run there; on Linux and macOS it is a live probe run against a test OpenSSL stand-in.

## Requirement coverage

| Requirement | Evidence | Result |
| --- | --- | --- |
| QP-IF-JSONV2 | Shared contract, provenance, coverage, round trip | Pass |
| QP-IF-LEGACY-JSON | Legacy envelope unchanged; M2 stderr tests | Pass |
| Blocking: change to legacy JSON | Legacy envelope test; M1 differential | None found |
| Blocking: leak in combined output | Combined privacy test | None found |

## Carried over from M2

The Windows junction test (`TS03WindowsJunction`, AT-TS-03-h), added after the M2 run, ran and passed on windows-2025 with Python 3.9 and 3.13 in run 48717354015: a junction inside the scan root is not followed and nothing outside the root is read. This closes the M2 open item.

## Limitations

- Redaction is tested against recognised secret forms and planted canaries; it cannot recognise every secret format.
- The combined report checks consistency of what it is given; it cannot know whether the assistant's own assessment data (meta) is true. Those fields are labelled by source and independence.

Prepared with AI assistance.
