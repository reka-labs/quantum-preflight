# M2 evidence: scanner safety and reports

**Review 6294782830 (11 December 2026): changes required (R02 to R05). The exit below is reopened.** The findings are resolved in 280b281 with regression tests and are awaiting re-review; see the [remediation record](../remediation/REMEDIATION.md). The original record below is kept as history, with corrections marked.

**Status: exit criteria met on the declared CI matrix**, subject to the open item below (Windows junction test, added after the run recorded here). "Passed" means the named check ran and passed in the stated environment. It is not a claim of safety or of complete secret detection.

## Implementation summary

All changes are in `skills/quantum-safe/scripts/pqc_scan.py`. The change is recorded as an adaptation in `docs/evidence/m1/import-manifest.json`, with before and after hashes, label, reason and requirement.

| WP | Delivered |
| --- | --- |
| WP2.1 (TS-03, DEV-03) | **Walk.** A contained `os.scandir` walk. Links and junctions are not followed by default. `--follow-in-root-symlinks` follows only targets inside the resolved root, with cycle detection. Non-regular files are never opened, and opens use `O_NOFOLLOW` and `O_NONBLOCK` where available. A root that is itself a link is resolved once and noted on stderr. **Limits:** 500,000 entries, depth 100, and at most 1.5 MB read per file. |
| WP2.2 (TS-04, W06) | **Implicit input:** `.pqcignore` is contained. **Explicit input:** `--ignore-file` follows the resolution and file-type rules. `os.devnull` is recognised by path and never opened. `--no-ignore` exists, and combining it with `--ignore-file` exits 2. **Limits:** 1 MiB, 10,000 entries and 4,096 characters per line, each exiting 2. **Warnings:** a missing ignore file, broad patterns and invalid encoding. **Record:** the input kind and digest go into provenance, never the path. |
| WP2.3 (TS-01, TS-02, W05) | **Redaction:** context-aware; quoted literals are parsed including escapes; configuration and environment scalars are always masked (correction, R02/R15: before 280b281, null and boolean literals in configuration were kept; since then they are masked too, and multiline and embedded secret values are handled). In code, a value is kept only for calls, dotted references or `new X()` with no string literal on the line. A bare word is masked, which fixes D2. An unterminated literal gives a rule-only snippet. **Key files:** private keys by name and binary containers are never opened. A PEM header is read one byte at a time up to the first newline, at most 64 bytes. |
| WP2.4 (TS-05) | **Ledger:** seven classes, sorted, with reasons. **Coverage:** `partial` on unreadable entries, a change during the scan, or a limit reached. |
| WP2.5 (TS-06, DEV-05, W08) | **Marker:** the header-only ignore marker follows the Appendix B section B6 forms, with a BOM ignored and a shebang counted as line 1. Block-comment continuation is handled. Manifests gained `#` and `//` forms. **Elsewhere:** a marker outside the header has no effect, and a stderr note gives the count. `--legacy-ignore-marker` keeps the old behaviour with a deprecation warning. **Self-marker:** the scanner's own marker moved to line 2 as a recorded adaptation, and `test_self_scan_is_quiet` passes unmodified. |
| WP2.6 (DEV-04, TS-10, TS-11) | **Legacy JSON:** the five upstream keys are unchanged, and `root` is `"."` unless `--absolute-root` is given, with a warning. **json-v2:** the scanner profile carries run, provenance (VCS reported as `unavailable`, see Limitations), ledger, suppressions, findings and record. **Reports:** Markdown gets a coverage section and text a final coverage line. **Diagnostics:** sanitised. **Output safety:** control characters in names and snippets are escaped, and stdout never fails on characters the console code page cannot encode (UP-02). |
| WP2.7 (H-01) | **Oracles:** the differential compares against the upstream snapshot in all 36 scenarios. Exit codes must match exactly, and stdout may differ only by allowances A1 to A4. On the corpus and the upstream fixture, findings and stats are identical. |

## Tests executed

`qp_tests/test_m2_scanner.py` has 45 tests (46 with the Windows junction test). Highlights:
- **Canaries:** six canary values do not appear in any of the four formats or on stderr.
- **Safe context:** retained, including `token = None`, `new Random()`, a call and a dotted reference.
- **Reads:** instrumented `os.open` and `os.read` show that a private key file is never opened, that a header read is at most 64 bytes and the first line only, and that no byte outside the root is read, with or without `--follow-in-root-symlinks`. Links tested: absolute, relative, directory, dangling, cyclic, in-root and root-level.
- **Special files:** a FIFO in the tree or as an ignore file never blocks.
- **Ledger:** reconciles; limits produce `partial` with a warning; a change during the scan produces `partial`.
- **Markers:** every recognised file class has a header-directive check; non-header forms are ignored and counted.
- **Formats:** json-v2 output for three trees passes both contract layers; the legacy envelope is exact.
- **NFR-02:** no socket and no file writes.
- **NFR-05:** identical output after normalising the run ID and time.

### CI run 48707925008 (commit 66d0db7): all 12 jobs passed

| Job | Upstream (49) | Quantum Preflight (72) |
| --- | --- | --- |
| ubuntu-24.04 py3.11, py3.13 | OK | OK (1 skipped: schema layer, run by the contract job) |
| ubuntu container py3.9 (digest-pinned) | OK | OK (1 skipped) |
| macos-15 py3.9, py3.13 | OK | OK (1 skipped) |
| windows-2025 py3.9, py3.13 | OK | OK (20 skipped: POSIX-only link, FIFO, control-character and probe tests; schema layer) |
| shell (3), contract, offline | pass | pass |

### Earlier M2 run

| Run | Commit | Result |
| --- | --- | --- |
| 48707607935 | 91fd95b | **Failure (macOS):** an in-root ignore-file link that escapes the root was accepted. macOS temporary directories sit under `/var`, which links to `/private/var`, and the check compared a lexical path with the resolved root. **Fix (66d0db7):** "lexically inside" is now judged against both the root as given and the resolved root. The failing test passes on all platforms. |

## Requirement coverage

| Requirement | Tests | Result |
| --- | --- | --- |
| QP-TS-01, QP-TS-02 | `TS01Redaction`, `TS02KeyHeaders`; upstream redaction tests unmodified | Pass |
| QP-TS-03, QP-DEV-03 | `TS03Containment` (POSIX); `TS03WindowsJunction` (Windows, pending its first CI run) | Pass on POSIX |
| QP-TS-04 | `TS04ConfigInputs` | Pass (link and FIFO cases POSIX) |
| QP-TS-05 | `TS05Coverage` | Pass (unreadable-file case needs a non-root POSIX user; it ran on macOS and Ubuntu) |
| QP-TS-06, QP-DEV-05 | `TS06Markers`; upstream self-scan test | Pass |
| QP-TS-09, QP-TS-10, QP-DEV-04 | `TS09And10CLI` | Pass |
| QP-TS-11, QP-IF-JSONV2, QP-IF-LEGACY-JSON | `TS11Structured`; contract job | Pass |
| QP-PAR-U05 to U17 (FINAL) | Differential with allowances; 49 upstream tests unmodified | Pass |
| W05, W08 | `W05Counters`; class enumeration test | Pass |
| AT-NFR-02, AT-NFR-05 | `NFR` | Pass |

## Deviations and adaptations

**Adaptation:** `pqc_scan.py` (one recorded adaptation). No upstream test or assertion was changed.

**Differential allowances:**
- A1: version string.
- A2: root shown as `.`.
- A3: Markdown coverage section.
- A4: text coverage line.
- A5: stricter snippet masking. It was not triggered by the corpus or the upstream fixture.

## Known limitations

- **Provenance:** the scanner records `vcs: "unavailable"`. Determining the dirty state honestly would need running `git`, and a repository can configure `git` to run programs (for example `core.fsmonitor`). Integrity rests on the examined-content digest. The M4 skill may record Git metadata through an approved command.
- **Redaction:** masks recognised secret forms in the tested fixtures. It cannot recognise every format.
- **Windows:** opens cannot use `O_NOFOLLOW`. Links and junctions are detected before opening, and a race window remains. This is documented in SPEC §13.
- **Read races:** mitigated by type checks on the open handle and change detection. Not eliminated.

## Open items

- **Windows junction test** (`TS03WindowsJunction`) was added after run 48707925008. Its first CI result is recorded in the M3 or integration-gate evidence.
- **UP-01** (a commented module path in `go.mod`): preserved. No change is proposed in Core.

Prepared with AI assistance.
