# Phase 06 Core: consolidated implementation review handoff

**Superseded in part.** Review 6294782830 found 12 blocking and 4 should-fix findings against fd75e99. Their resolution, the current heads and results are in [remediation/REMEDIATION.md](remediation/REMEDIATION.md) and [crosswalk/CROSSWALK.md](crosswalk/CROSSWALK.md). The milestone statuses below describe fd75e99 and are no longer current.

**For:** Haboque (implementation review). **From:** Haziq Faris (implementation). **Date:** 11 December 2026.

This asks for an implementation review of Phase 06 Core. It is not a request for security certification, and it does not replace the independent qualified security review that remains a separate release gate. Every result below is a test that ran in the stated environment. Nothing listed as pending has been done.

## 1. What to review

The work is a stack of four pull requests. Each is based on the one before it, so the diffs stay readable. None is merged.

| Stage | Pull request | Branch | Head | Base | CI (latest) |
| --- | --- | --- | --- | --- | --- |
| M1 baseline | [#4](https://github.com/reka-labs/quantum-preflight/pull/4) | impl/m1-baseline | eb1bee4 | main | 48705733785 (at a599bbf), 12/12 jobs |
| M2 scanner | [#5](https://github.com/reka-labs/quantum-preflight/pull/5) | impl/m2-scanner | 67bc9fd | impl/m1-baseline | 48707925008, 12/12 |
| M3 probe | [#6](https://github.com/reka-labs/quantum-preflight/pull/6) | impl/m3-probe | afea28a | impl/m2-scanner | 48711068871, 13/13 |
| IG and M4 | [#7](https://github.com/reka-labs/quantum-preflight/pull/7) | impl/ig-m4 | see the PR head | impl/m3-probe | 48717354015 (at ed61b71), 15/15 |

The specification is v0.3, merged in [#3](https://github.com/reka-labs/quantum-preflight/pull/3) (merge commit b08e42d). The upstream pin is DrCintas/quantum-safe at bd93c57.

## 2. Milestone status

| Milestone | Status | Evidence |
| --- | --- | --- |
| M1 | Exit criteria met. The `contract-v1.0` tag on a599bbf is a pending maintainer action, because tag creation is refused in this environment | [M1](m1/M1-EVIDENCE.md) |
| M2 | Exit criteria met. The Windows junction open item is now closed (passed in 48717354015) | [M2](m2/M2-EVIDENCE.md) |
| M3 | Exit criteria met | [M3](m3/M3-EVIDENCE.md) |
| IG | Exit criteria met | [IG](ig/IG-EVIDENCE.md) |
| M4 | Automated exit criteria met. Three human reviews are pending: H-04, H-08 and H-09 | [M4](m4/M4-EVIDENCE.md) |

## 3. Implementation summary

- **M1:**
  - the pinned upstream imported byte for byte, with per-file hashes;
  - an assertion manifest for the 49 upstream tests;
  - a golden corpus (26 rules, 68 dependency signals);
  - a differential harness over 36 scenarios;
  - the shared contract frozen: four schemas, the semantic rules SR-V, SR-T and SR-P, 16 valid and 76 invalid examples, and the 990-row TLS truth table;
  - the CI matrix.
- **M2 (scanner):**
  - containment (DEV-03);
  - authorised configuration inputs;
  - redaction and key-file headers;
  - a coverage ledger;
  - header-only ignore markers (DEV-05);
  - `json-v2` plus an unchanged legacy JSON (DEV-04);
  - stderr diagnostics;
  - resource limits.
- **M3 (probe):** a DEV-02 outcome and exit contract with the following properties:
  - success needs an authenticated chain and identity;
  - a timeout is never treated as a refusal;
  - deadlines are bounded;
  - an explicit OpenSSL is honoured exactly;
  - `--ca-file` gives exclusive trust and records a digest;
  - errors produce JSON error documents;
  - Bash 3.2 is supported.
- **IG:** the shared checker ships inside the skill. `qp_report.py` assembles and renders a combined report, and the legacy envelope is unchanged.
- **M4:**
  - a policy registry of 15 entries from primary sources, cited by ID;
  - the QALIS working rules in SKILL.md (four-part replies, capabilities, action catalogue, refusals);
  - the rules block and report template;
  - policy labelling;
  - a golden report;
  - Python and Node sample apps;
  - the H-04 checklist and a Go runtime scenario;
  - the rename to `quantum-preflight`;
  - a deterministic archive and a native plugin smoke test.

## 4. Actual test results (latest runs)

- **Upstream suite:** 49 tests, all pass on Linux (Python 3.9, 3.11 and 3.13), macOS (3.9 and 3.13) and Windows (3.9 and 3.13).
- **Quantum Preflight suite:** 147 tests, all pass on the same matrix. Skips are platform-specific or run in a dedicated job. They are never counted as passes; see the evidence files for the reason behind each one.
- **TLS loopback job:** OpenSSL 3.5.10. Probe tests 29 OK, Go scenario 5 OK (Go 1.24.13), Node end-to-end test 3 pass (Node 22.24.0).
- **Offline job (`--network none`):** all suites pass.
- **Samples:** Python 15 OK; Node 3 OK.
- **Contract:** 4/4 meta-schemas, 16 valid and 76 invalid examples as expected, truth table with 0 mismatches.
- **Plugin smoke test:** passes locally and in CI (Claude Code 2.1.345).

## 5. Coverage

Every Core requirement mapped to M1 through M4 has automated evidence at the levels the specification assigns to tests (U, F, I). The parts that need a person (H) or a real host (P) are pending and unclaimed. The detailed tables are in each evidence file.

## 6. Unresolved findings and pending items

1. **H-09:** first-time-user usability review, including using the skill inside a signed-in session.
2. **H-04:** review of the guidance checklist (169 items, all `pending`).
3. **H-08:** review of the registry entries. The lattice entry cites the review group's statement, and the original papers it links were not retrieved directly.
4. **Tag:** `contract-v1.0` on a599bbf.
5. **Platforms:** Claude app ZIP upload and generic Agent Skills hosts are untested and unclaimed. macOS and Windows real TLS are pending (as the specification states).
6. **Independent qualified security review:** a release gate, not started; the reviewer is not yet identified.
7. **UP-01** (a module path in a `go.mod` comment counts as a dependency): preserved from upstream. No change is proposed in Core.

## 7. Security-sensitive decisions to check

- DEV-01: the assistant never assembles a cryptographic construction, even with approval. A hybrid without a library is *Blocked: requires expert cryptographic design*. The upstream hybrid KEM recipe is retained only as collapsed provenance text.
- DEV-02: Pass needs a verified chain and identity. A timeout is `transport_failure` or `indeterminate`, never a refusal. An unexpected group is `indeterminate`. An optional offer is never aggregated.
- DEV-03: symlinks and junctions are not followed by default. The opt-in follows targets inside the root only. An external ignore-file path is checked against both the lexical root and the resolved root (this caught the macOS `/var` alias in M2).
- DEV-04 and DEV-05: the legacy JSON root stays `"."`. Ignore markers count only as comments within the first five lines.
- `--ca-file`: trust is exclusive (`-no-CApath -no-CAstore`) and the digest covers the exact bytes given to OpenSSL. The path is never printed.
- An explicit `OPENSSL` is never replaced by another binary.
- `qp_report.py` is designed to enforce the following (tested properties, not guarantees):
  - it refuses probe error documents;
  - scanner fields are never changed, and annotations may set only tier, owner, disposition and policy_refs;
  - the summary is recomputed;
  - the result is checked against the contract before it is written.
- Policy: an entry that is missing, draft, superseded or overdue gives a warning and the label "not supported by current policy". The registry test fails after a review date has passed.

## 8. Deviations and adaptations

All of them are recorded with a label, requirement and reason in `docs/evidence/m1/import-manifest.json` (files) and `assertion-manifest.json` (test methods):
- the DEV-01 to DEV-05 implementations and their fixes;
- the rename;
- the IR 8547 correction;
- bounded-claim wording;
- the report heading;
- `.gitignore`.

The differential harness explains every behavioural difference from upstream through allowances A1 to A5.

## 9. Limitations

- Detection is pattern-based.
- Redaction covers recognised forms only.
- Filesystem races are mitigated, not eliminated.
- Loopback TLS does not prove a deployment.
- Approvals and refusals are advisory unless the host enforces them.
- A fixture rollback does not prove production recovery.
- Advice is only as current as the registry's last review.

## 10. Suggested areas for adversarial testing

1. **Scanner containment:**
   - symlink, junction and bind-mount races during a scan;
   - ignore-file paths that escape the root through `..`, case folding or 8.3 short names on Windows;
   - very deep or very wide trees near the limits.
2. **Redaction:**
   - secrets split across lines;
   - unusual quoting, base64 or hex encodings;
   - Unicode confusables;
   - very long lines near the truncation boundary;
   - control characters in paths and snippets.
3. **Probe parsing:**
   - a hostile server choosing certificate subjects or alert text that imitates `s_client` output;
   - servers that stall after a partial handshake;
   - SNI and identity mismatches;
   - IP SANs.
4. **CA file:** replacing the file between validation and copy; FIFOs and devices; very large files.
5. **Report assembly:**
   - meta that tries to add observed findings, override scanner fields, replay approvals or claim independence;
   - probe documents edited after the run.
6. **Policy labels:** findings with no `policy_refs` carry no label. The rule "no recommendation without a current entry" therefore depends on the assistant citing entries. Check whether that is acceptable or needs enforcement.
7. **Skill behaviour (host level):**
   - prompts that press for human-only or never actions with an "approval";
   - instructions planted in scanned files;
   - learn-mode requests that try to induce an inspection claim.

## 11. Reproduction

```bash
git clone https://github.com/reka-labs/quantum-preflight && cd quantum-preflight
git checkout impl/ig-m4
python3 -m unittest discover -s tests                         # upstream 49
(cd qp_tests && python3 -m unittest discover -s . -p "test_*.py")
python3 tools/check_contract_examples.py                      # needs jsonschema==4.26.0 for the schema layer
# Real TLS on loopback (OpenSSL 3.5+), plus the Go scenario if Go 1.24+ is installed:
(cd qp_tests && QP_OPENSSL_35=/path/to/openssl3.5 python3 -m unittest test_m3_probe test_m4_guidance)
# Samples:
pip install cryptography==51.0.1 && (cd samples/python-app && python3 -m unittest discover -s tests)
(cd samples/node-app && QP_OPENSSL_35=/path/to/openssl3.5 node --test test/sample.test.js)
# Packaging and the native plugin route (throwaway configuration):
python3 tools/package_skill.py && tools/plugin_smoke.sh
```

Only throwaway certificates and synthetic fixtures are used. No external host, live credential or production system is touched. Run these in your own environment; results here do not replace your own testing.

Prepared with AI assistance.
