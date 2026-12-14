# M3 evidence: trustworthy TLS probe

**Review 6294782830 (11 December 2026): changes required (R06 to R08). The exit below is reopened.** The findings are resolved in 1161571 and a8dacf0 with regression tests, including real loopback identity tests, and are awaiting re-review; see the [remediation record](../remediation/REMEDIATION.md). The original record below is kept as history.

**Status: exit criteria met** on CI run 48711068871 (commit aab04d3, all 13 jobs passed). "Passed" means the named check ran and passed in the stated environment. A probe result attests only to the offers tested, against the server and trust it was run with. It is not a certification.

## Implementation summary

`skills/quantum-safe/scripts/check_tls.sh` was rewritten under QALIS DEV-02. The change is recorded as an adaptation in `docs/evidence/m1/import-manifest.json`. The upstream usage, offers and the meaning of exit codes 0, 1, 2 and 3 are kept, and `--help` still exits 2.

| WP | Delivered |
| --- | --- |
| WP3.1 (TS-09) | **Arguments:** validated before any subprocess; `--servername` with no value exits 2 at once (D1 fixed). **Deadlines:** 15 s per offer and 90 s in total; `QP_PROBE_DEADLINE_SECONDS` may only lower the total. **No unbounded fallback:** without `timeout` or `perl` the probe exits 2. **Interrupts:** each handshake runs as a waited background timer job, so SIGINT and SIGTERM stop OpenSSL promptly without `pkill`. **OpenSSL choice:** an explicit `OPENSSL` is honoured exactly and never replaced. |
| WP3.2 (TS-08, H-05) | **Parsing:** version, group and verification come from the same process. **Allowlists** per offer. **TLS 1.2:** the temp key is used. **Unexpected group:** `indeterminate` with a peer response. **Refusal:** only an attributable peer alert counts. **Timeouts:** a timeout with no response is `transport_failure`, and a timeout after a partial response is `indeterminate` with an unknown peer response. A timeout is never a refusal. |
| WP3.3 (TS-07, DEV-02) | The transitional and strict policies, and the four-step exit procedure. The optional offer is never aggregated. |
| WP3.4 (TS-04, W06) | **Validation:** `--ca-file` is validated before any connection (missing, empty, invalid, non-regular). **Exclusive trust:** a private copy is used with `-no-CApath -no-CAstore`, and the recorded digest is the SHA-256 of the bytes given to OpenSSL. **Privacy:** the path is never printed. **Errors:** error documents keep `ca_file` trust, with a null digest. |
| WP3.5 (TS-10, TS-11) | Probe JSON and preflight error documents conform to the frozen schema and the semantic rules SR-T1 to SR-T6. |
| WP3.6 | Linux loopback matrix with throwaway certificates; no external hosts. |

Compatibility: the probe runs under Bash 3.2 (macOS `/bin/bash`) with indexed arrays only.

## Tests executed

`qp_tests/test_m3_probe.py`: 29 tests. Highlights:
- **TruthTable:** 720 reachable partitions × 2 policies = 1,440 probe runs through the real parser and evaluator, using a test OpenSSL stand-in. Exit codes and ordered reason keys equal `appendix/B5-tls-truth-table.csv`, and every JSON document passes the semantic checks. The 270 deadline rows the oracle defines cannot all be produced in order. The producible ones are covered by `Deadlines`.
- **Outcomes:** unexpected hybrid group, TLS 1.2 classical, hybrid below TLS 1.3, optional offer never aggregated or unsupported locally, a timeout never counted as refusal, and the text report's limits.
- **Arguments:** 13 usage errors exit 2 within 5 s with no OpenSSL call and no stdout. Old OpenSSL, LibreSSL and a missing PATH give preflight error documents. A required group unsupported locally, and no time-limit tool, both exit 2. An explicit OPENSSL is never replaced.
- **Deadlines:** the total deadline gives `not_run` (never refusal) and finishes within the bound. The deadline cannot be raised. SIGTERM leaves no child running.
- **CAFile:** the digest equals the bytes OpenSSL received (checked inside the stand-in) for all three offers, and the path never appears in output. An ancestor-link external file is accepted. Missing, empty, not-a-certificate, directory and FIFO inputs exit 2 within 5 s, with no connection attempt and an honest error document.
- **LoopbackIntegration (AT-TLS-INT):** 10 scenarios against real OpenSSL 3.5:
  - trusted, with a strict-policy failure because classical is accepted;
  - untrusted under system trust;
  - wrong identity;
  - IP SAN;
  - TLS 1.2-only server;
  - classical-only server;
  - hybrid-only server satisfying strict;
  - P-384 hybrid;
  - unreachable port;
  - silent server timing out without a refusal.

`qp_tests/test_m1_probe_baseline.py` now characterises the byte-identical upstream snapshot.

### CI run 48711068871 (aab04d3): all 13 jobs passed

| Job | Environment observed | Result |
| --- | --- | --- |
| TLS loopback integration | `alpine:3.22` (digest `sha256:49340b34…898f`), OpenSSL 3.5.10 (1 Dec 2026); hybrid groups X25519MLKEM768, SecP256r1MLKEM768, SecP384r1MLKEM1024 | 29 probe tests, all 10 loopback scenarios passed |
| baseline macos-15 py3.9, py3.13 | **GNU bash 3.2.57** (`/bin/bash`); perl timer path | 49 upstream OK; 102 Quantum Preflight OK (12 skipped: loopback tests run in the integration job, schema layer, POSIX-user and Windows-only cases) |
| baseline ubuntu py3.11, py3.13, container py3.9 | Bash 5; GNU timeout | 49 OK; 102 OK (12 skipped) |
| baseline windows-2025 py3.9, py3.13 | | 49 OK; 102 OK (49 skipped: the Bash probe, POSIX-only tests and loopback) |
| shell (3), contract, offline | ShellCheck 0.9.0 on Linux | Pass |

Local runs with OpenSSL 3.5.9 (source build at 45e844fa) also passed all 29 tests.

### Earlier M3 runs and the defects they found

| Run | Commit | Finding | Fix |
| --- | --- | --- | --- |
| 48710009417 | 17e7037 | ShellCheck 0.9.0 flagged forms 0.11.0 accepts. In slim containers without `pkill`, SIGTERM left the OpenSSL stand-in running, because the background job was a subshell | 0d2bc3d: the timer is the job itself; `if` forms |
| 48710452688 | 0d2bc3d | An explicit OPENSSL that was too old silently fell back to another OpenSSL on the machine, so a test reached a real resolver | aab04d3: an explicit OPENSSL is honoured exactly or fails preflight |

## Requirement coverage

| Requirement | Evidence | Result |
| --- | --- | --- |
| QP-DEV-02, QP-TS-07 | TruthTable; Outcomes; LoopbackIntegration | Pass |
| QP-TS-08 | Outcomes; loopback (real s_client output) | Pass |
| QP-TS-09 | Arguments; Deadlines | Pass |
| QP-TS-04 (CA), W06 | CAFile | Pass |
| QP-TS-10, QP-TS-11, QP-IF-TLS | CAFile privacy; every JSON passes SR-T and the schema where jsonschema is installed | Pass |
| AT-NFR-03 | Loopback on Linux with OpenSSL 3.5.10 | Pass on Linux; macOS and Windows real TLS pending and unclaimed |
| QP-PAR-U25, U26 (FINAL) | The above | Pass |

## Deviations from upstream (all approved under DEV-02 or as fixes)

- Success requires a verified chain and identity.
- Explicit refusal is distinguished from timeout.
- Strict policy is added.
- Exit 3 now means that no primary offer reached the server.
- `--ca-file` and `--format json` are added.
- An explicit OPENSSL is never replaced.

## Known limitations

- Local loopback servers do not prove any real deployment.
- The parser depends on the `s_client -brief` text of OpenSSL 3.5. The version is recorded in each result.
- Alert attribution relies on OpenSSL reporting a received alert. Ambiguous cases are `indeterminate`.
- The CA file is checked as regular before it is copied. A replacement race in that window is mitigated, not eliminated.
- There is no Windows-native probe, and none is claimed.

Prepared with AI assistance.
