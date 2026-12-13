# Appendix B: acceptance tests

**Status: planned.** None of these tests has been executed. Each test ID is referenced from [Appendix A](A-REQUIREMENTS.md).

## B1. Upstream baseline: 49-test assertion manifest

In M1 every test runs **unmodified** against the imported package (AT-BASE). After M1, any adaptation is recorded here with its actual assertion diff, reason and label (DEV, fix or rename). Fixture and path changes are distinguished from assertion changes. Unsafe upstream behaviour is not required to survive an approved safety adaptation, but there is no blanket permission to weaken a test. The scanner test module's import path (`skills/quantum-safe/scripts`) also changes at rename, as path setup only.

| Test ID | Upstream test | Suite | M1 | Planned adaptation after M1 |
| --- | --- | --- | --- | --- |
| AT-BASE-001 | `test_env_template_is_scanned_but_env_is_not` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-002 | `test_max_per_rule_rejects_non_positive` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-003 | `test_max_per_rule_truncates` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-004 | `test_pyca_cipher_modes` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-005 | `test_alg_none_comparison` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-006 | `test_bad_path` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-007 | `test_broken_ciphers_and_modes` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-008 | `test_cbc_flagged_low` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-009 | `test_cipher_suite_strings_are_not_key_usage` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-010 | `test_clean_tree_passes_fail_on` | test_pqc_scan | Unmodified | None: os.devnull is kept as the empty-ignore sentinel (TS-04) |
| AT-BASE-011 | `test_dependencies` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-012 | `test_disabling_legacy_tls_is_not_flagged` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-013 | `test_ecdh_variable_names_and_curves` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-014 | `test_env_file_not_read` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-015 | `test_every_rule_has_hints` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-016 | `test_fail_on` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-017 | `test_false_positive_file_is_info_only` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-018 | `test_include_flags` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-019 | `test_insecure_random_near_token` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-020 | `test_json_output_shape` | test_pqc_scan | Unmodified | None to the assertion: keys and counts unchanged; root value '.' (DEV-04) is not asserted |
| AT-BASE-021 | `test_key_agreement_is_high` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-022 | `test_keyword_hints_never_change_results` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-023 | `test_legacy_tls_enabled` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-024 | `test_manifest_lines_not_double_reported` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-025 | `test_markdown_renders` | test_pqc_scan | Unmodified | None to existing assertions; Markdown gains a coverage section (DEV-04) |
| AT-BASE-026 | `test_md5_escalates_only_in_security_context` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-027 | `test_oaep_sha1_reported_once_as_rsa` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-028 | `test_pq_group_lists_are_not_flagged` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-029 | `test_pq_present_is_info` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-030 | `test_pqcignore` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-031 | `test_prestandard_pq` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-032 | `test_private_key_reported_but_never_printed` | test_pqc_scan | Unmodified | None to the assertion; stricter header read (TS-02) must still satisfy it |
| AT-BASE-033 | `test_prose_in_manifests_is_not_a_dependency` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-034 | `test_redact_unit` | test_pqc_scan | Unmodified | None planned: `token = None` stays unchanged and the three masked canaries stay masked; any specific approved delta is recorded with its diff |
| AT-BASE-035 | `test_redaction` | test_pqc_scan | Unmodified | None planned: safe-context (`new Random()`) and canary assertions are kept; any specific approved delta is recorded with its diff |
| AT-BASE-036 | `test_rsa_encryption_is_high` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-037 | `test_self_scan_is_quiet` | test_pqc_scan | Unmodified | None to the assertion; after M2 the scanner's own marker moves to the header (DEV-05) and the assertion must still pass |
| AT-BASE-038 | `test_sha1_etag_is_low` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-039 | `test_signatures_are_medium` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-040 | `test_ssh_kex_pin_without_pq` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-041 | `test_tls_group_pins_without_pq` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-042 | `test_vendor_tests_docs_skipped_by_default` | test_pqc_scan | Unmodified | None expected |
| AT-BASE-043 | `test_body_size` | test_skill_package | Unmodified | None expected |
| AT-BASE-044 | `test_cross_references_in_reference_files` | test_skill_package | Unmodified | None expected; the JSON registry adds a filename to the set, which does not weaken the check |
| AT-BASE-045 | `test_frontmatter` | test_skill_package | Unmodified | None expected: it checks name shape and absence of reserved words, which quantum-preflight satisfies |
| AT-BASE-046 | `test_long_reference_files_have_contents` | test_skill_package | Unmodified | If the JSON policy registry lives under references/, scope the Contents assertion to Markdown files only (narrow adaptation); a registry schema test is added in its place for JSON |
| AT-BASE-047 | `test_plugin_manifests` | test_skill_package | Unmodified | After WP4.6 rename: the hard-coded expected name changes from quantum-safe to quantum-preflight; the version alignment assertion is kept |
| AT-BASE-048 | `test_referenced_files_exist` | test_skill_package | Unmodified | After rename: shared SKILL_DIR path setup only; assertions unchanged |
| AT-BASE-049 | `test_scripts_are_executable` | test_skill_package | Unmodified | After rename: shared SKILL_DIR path setup only; assertions unchanged |

Counts: 42 scanner tests, 7 package tests, 49 total.

## B2. Scanner rules (26)

Golden corpus: at least one positive and one negative fixture per rule, plus every variant, escalation and suppression the upstream regex and context logic implements. Compared against the untouched upstream on the same platform (M1).

| Test ID | Rule | Upstream severity |
| --- | --- | --- |
| AT-RULE-prestandard-pq | `prestandard-pq` | critical |
| AT-RULE-jwt-alg-none | `jwt-alg-none` | critical |
| AT-RULE-legacy-tls | `legacy-tls` | critical |
| AT-RULE-weak-cipher-des | `weak-cipher-des` | critical |
| AT-RULE-weak-cipher-rc4 | `weak-cipher-rc4` | critical |
| AT-RULE-ecb-mode | `ecb-mode` | critical |
| AT-RULE-ssh-dss | `ssh-dss` | critical |
| AT-RULE-weak-hash-md5 | `weak-hash-md5` | low |
| AT-RULE-weak-hash-sha1 | `weak-hash-sha1` | low |
| AT-RULE-rsa-encryption | `rsa-encryption` | high |
| AT-RULE-ecdh-dh | `ecdh-dh` | high |
| AT-RULE-tls-groups-pinned | `tls-groups-pinned` | high |
| AT-RULE-ssh-kex-pinned | `ssh-kex-pinned` | high |
| AT-RULE-godebug-pq-off | `godebug-pq-off` | high |
| AT-RULE-pgp-encrypt | `pgp-encrypt` | high |
| AT-RULE-private-key-inline | `private-key-inline` | high |
| AT-RULE-rsa-keys-signatures | `rsa-keys-signatures` | medium |
| AT-RULE-ec-signatures | `ec-signatures` | medium |
| AT-RULE-dsa | `dsa` | medium |
| AT-RULE-cert-or-key-generation | `cert-or-key-generation` | medium |
| AT-RULE-kms-asymmetric-spec | `kms-asymmetric-spec` | medium |
| AT-RULE-pq-prototype-lib | `pq-prototype-lib` | medium |
| AT-RULE-insecure-random | `insecure-random` | medium |
| AT-RULE-cbc-unauthenticated | `cbc-unauthenticated` | low |
| AT-RULE-aes-128 | `aes-128` | low |
| AT-RULE-pq-present | `pq-present` | info |

## B3. Declared dependency signals (68)

One manifest fixture per signal with expected severity and advice; prose in manifests must not count (upstream regression).

| Test ID | Ecosystem | Signal |
| --- | --- | --- |
| AT-DEP-001 | npm | `node-rsa` |
| AT-DEP-002 | npm | `ursa` |
| AT-DEP-003 | npm | `elliptic` |
| AT-DEP-004 | npm | `eccrypto` |
| AT-DEP-005 | npm | `tweetnacl` |
| AT-DEP-006 | npm | `libsodium-wrappers` |
| AT-DEP-007 | npm | `crypto-js` |
| AT-DEP-008 | npm | `node-forge` |
| AT-DEP-009 | npm | `jsonwebtoken` |
| AT-DEP-010 | npm | `jose` |
| AT-DEP-011 | npm | `openpgp` |
| AT-DEP-012 | npm | `crystals-kyber` |
| AT-DEP-013 | npm | `pqc-kyber` |
| AT-DEP-014 | npm | `@noble/post-quantum` |
| AT-DEP-015 | npm | `@noble/curves` |
| AT-DEP-016 | npm | `@noble/ed25519` |
| AT-DEP-017 | python | `pycrypto` |
| AT-DEP-018 | python | `pycryptodome` |
| AT-DEP-019 | python | `pycryptodomex` |
| AT-DEP-020 | python | `rsa` |
| AT-DEP-021 | python | `ecdsa` |
| AT-DEP-022 | python | `pynacl` |
| AT-DEP-023 | python | `cryptography` |
| AT-DEP-024 | python | `pyopenssl` |
| AT-DEP-025 | python | `pyjwt` |
| AT-DEP-026 | python | `python-jose` |
| AT-DEP-027 | python | `paramiko` |
| AT-DEP-028 | python | `m2crypto` |
| AT-DEP-029 | python | `liboqs-python` |
| AT-DEP-030 | python | `kyber-py` |
| AT-DEP-031 | python | `dilithium-py` |
| AT-DEP-032 | python | `pqcrypto` |
| AT-DEP-033 | go | `golang.org/x/crypto` |
| AT-DEP-034 | go | `github.com/golang-jwt/jwt` |
| AT-DEP-035 | go | `github.com/cloudflare/circl` |
| AT-DEP-036 | go | `github.com/open-quantum-safe/liboqs-go` |
| AT-DEP-037 | rust | `rsa` |
| AT-DEP-038 | rust | `x25519-dalek` |
| AT-DEP-039 | rust | `ed25519-dalek` |
| AT-DEP-040 | rust | `p256` |
| AT-DEP-041 | rust | `p384` |
| AT-DEP-042 | rust | `k256` |
| AT-DEP-043 | rust | `ring` |
| AT-DEP-044 | rust | `aws-lc-rs` |
| AT-DEP-045 | rust | `jsonwebtoken` |
| AT-DEP-046 | rust | `crypto_box` |
| AT-DEP-047 | rust | `pqcrypto` |
| AT-DEP-048 | rust | `oqs` |
| AT-DEP-049 | java | `bcprov[\w.-]*` |
| AT-DEP-050 | java | `bcpkix[\w.-]*` |
| AT-DEP-051 | java | `jjwt[\w.-]*` |
| AT-DEP-052 | java | `nimbus-jose-jwt` |
| AT-DEP-053 | java | `java-jwt` |
| AT-DEP-054 | java | `jsch` |
| AT-DEP-055 | java | `liboqs-java` |
| AT-DEP-056 | ruby | `rbnacl` |
| AT-DEP-057 | ruby | `jwt` |
| AT-DEP-058 | ruby | `ed25519` |
| AT-DEP-059 | ruby | `net-ssh` |
| AT-DEP-060 | php | `phpseclib/phpseclib` |
| AT-DEP-061 | php | `firebase/php-jwt` |
| AT-DEP-062 | php | `lcobucci/jwt` |
| AT-DEP-063 | php | `paragonie/sodium_compat` |
| AT-DEP-064 | dotnet | `BouncyCastle.Cryptography` |
| AT-DEP-065 | dotnet | `Portable.BouncyCastle` |
| AT-DEP-066 | dotnet | `System.IdentityModel.Tokens.Jwt` |
| AT-DEP-067 | dotnet | `jose-jwt` |
| AT-DEP-068 | dotnet | `SSH.NET` |

Counts by ecosystem: npm 16, python 16, go 4, rust 12, java 7, ruby 4, php 4, dotnet 5; total 68.

## B4. Parity, tool safety, criteria, deviations and interfaces

Stage tags: where a requirement has a baseline stage and a later stage, the test ID takes a suffix: `-BASE` for the M1 check against the pinned upstream snapshot, and `-FINAL` for the adapted interface in its milestone (for example AT-PAR-U25-BASE in M1 and AT-PAR-U25-FINAL in M3). M1 schema tests (AT-TS-11-BASE) validate contract examples only and are not evidence that any tool is implemented.

| Test ID | Requirement | Type | Acceptance condition |
| --- | --- | --- | --- |
| AT-PAR-U01 | QP-PAR-U01 | U, P | Claude Code plugin install. Offline: manifest name, version, paths; dated real install in Claude Code with skill load |
| AT-PAR-U02 | QP-PAR-U02 | U, P | Manual personal and project skill install, Claude app ZIP import, generic Agent Skills. Offline: ZIP layout and paths for each route; dated real install per supported host; unsupported hosts documented |
| AT-PAR-U03 | QP-PAR-U03 | F, P | Trigger for existing and new projects, PQC, inventory, CNSA, agility. Full upstream trigger families and non-trigger cases; no implicit write |
| AT-PAR-U04 | QP-PAR-U04 | F | Preflight: mode, stack, runtime, provider, config, clean tree, baseline tests. Fixtures: new, existing, ambiguous, dirty tree refused, no tests, pre-existing failures; stack, runtime, provider, proxy and IaC detection |
| AT-PAR-U05 | QP-PAR-U05 | U, F | Python 3.9+ stdlib-only read-only scanner; default path current directory. Stdlib-only import check; 3.9 floor; default path; no writes; no network |
| AT-PAR-U06 | QP-PAR-U06 | F | File classification. Parameterised fixture for every extension, name and class; env templates vs env files |
| AT-PAR-U07 | QP-PAR-U07 | F | Scope switches. All eight combinations of the three switches; test-name patterns; docs |
| AT-PAR-U08 | QP-PAR-U08 | F | Skip rules, hidden-directory allowlist, self-exclusion. All six allowlisted directories; generated documents; lockfiles; size boundary; skips in ledger |
| AT-PAR-U09 | QP-PAR-U09 | F | Ignore file, prefixes, globs, path:line, comments, file marker. Exact path, prefix, glob, line, comment, custom ignore path, header-marker migration |
| AT-PAR-U10 | QP-PAR-U10 | F | All 26 rules. Golden differential corpus at pinned upstream: every rule variant, severity and escalation |
| AT-PAR-U11 | QP-PAR-U11 | F | 68 dependency signals in 8 ecosystems. Fixture entry for every one of the 68 signals with expected severity and advice |
| AT-PAR-U12 | QP-PAR-U12 | F | Prefilter, negation, context, escalation, suppression, precedence. Hint parity plus context, MD5/SHA-1 escalation, legacy TLS negation, PQ and cipher suppression, supersedes |
| AT-PAR-U13 | QP-PAR-U13 | F | Env presence without values; key and keystore metadata. env-file, private-key-file, keystore-file, key-material IDs; ssh-dss escalation; header read reported |
| AT-PAR-U14 | QP-PAR-U14 | F | Redaction and snippet bounds. Canaries absent in all formats and stderr; safe context retained |
| AT-PAR-U15 | QP-PAR-U15 | F | Formats, --max-per-rule (default 40), --version, --help. Full JSON vs truncated text and Markdown; default 40; positive-integer validation; invalid paths |
| AT-PAR-U16 | QP-PAR-U16 | F | --fail-on thresholds and exits 0/1/2. Every threshold including never and info-only; default; recorded before run |
| AT-PAR-U17 | QP-PAR-U17 | F | Stable ordering and legacy report fields. Golden: five keys, stats, counts, field names and types, sort order |
| AT-PAR-U18 | QP-PAR-U18 | F, H | Manual contextual review. Fixture review: implicit session, auth and TLS use, stored artefacts, external boundaries; inferred and user-reported labelled |
| AT-PAR-U19 | QP-PAR-U19 | F | Prioritisation and dispositions. Scenario assertions for every tier and disposition, including external |
| AT-PAR-U20 | QP-PAR-U20 | F, I, H | Crypto-agility module: intent wrappers, identifiers, authenticated metadata, read allowlist. Sample apps: unknown or disallowed identifiers fail closed; readers before writers. Tests: metadata tamper, wrong identifier, wrong key, staged writer and rollback (F, I on sample apps); guidance review (H) |
| AT-PAR-U21 | QP-PAR-U21 | F, I, H | Key exchange: TLS, SSH, app KEM, inbound and outbound, draft removal. Guidance review; sample-app hybrid configuration; DEV-01 refusal. Tests: hybrid configuration on sample apps, old peers still served (F, I); missing construction blocked; guidance review (H) |
| AT-PAR-U22 | QP-PAR-U22 | F, I, H | Encryption at rest, staged re-encryption, backups. Idempotent, resumable dry-run; no live job; old and new storage and backup recovery on sample data. Tests: idempotent dry run, resumed run, backup recovery of old and new data (F, I); guidance review (H) |
| AT-PAR-U23 | QP-PAR-U23 | F | Legacy cipher and hash cleanup. Q0 ranking; non-security MD5 and SHA-1, protocol hashes, MACs and password hashing left unchanged |
| AT-PAR-U24 | QP-PAR-U24 | F, I, H | Signatures, tokens, PKI, firmware, SSH keys. Per-key algorithm allowlist; alg confusion; dual verification; PKI rollover; size limits; external IdP blockers. Tests: per-key algorithm allowlist, algorithm confusion, both-signatures policy, old data verification (F, I); guidance review (H) |
| AT-PAR-U25 | QP-PAR-U25 | U, F | TLS probe target and options. Bracketed IPv6, port range, --servername, --also-p384, OPENSSL override, version gate, missing values exit 2 |
| AT-PAR-U26 | QP-PAR-U26 | U, I | TLS offers and exit codes 0/1/2/3. Truth table for both policies; loopback matrix on Linux |
| AT-PAR-U27 | QP-PAR-U27 | H, P | SSH checks and runtime guidance. SSH guidance and manual check instructions retained and reviewed; browser and runtime guidance reviewed; automated local SSH checks are Advanced |
| AT-PAR-U28 | QP-PAR-U28 | F, I | Migration tests: baseline, after, round-trip, tamper, wrong key, fail closed. Sample apps: pre-existing failures recorded, no weakened assertions, malformed input, output sizes. Tests: no weakened or deleted assertions, new failure halts, round-trip, tamper, wrong key (F, I) |
| AT-PAR-U29 | QP-PAR-U29 | F | Persistent CLAUDE.md / AGENTS.md rules. Neither, one or both files present; existing blocks updated, not duplicated or clobbered; approval required |
| AT-PAR-U30 | QP-PAR-U30 | F | Optional CI scanner gate. Opt-in only; standalone scanner copy works offline; legacy threshold mode. Tests: no CI edit without explicit approval; threshold gate fails at the configured level (F) |
| AT-PAR-U31 | QP-PAR-U31 | F | QUANTUM_SAFE.md report. Golden report: every upstream section, file:line, test counts, rollback, external owners, rotation steps, TODO(pqc) reconciliation, no secrets |
| AT-PAR-U32 | QP-PAR-U32 | F, H | New project defaults. Scaffold example with library defaults and a blocked fallback |
| AT-PAR-U33 | QP-PAR-U33 | H | Algorithm guidance, sizes, identifiers, deadlines, what not to change. Registry citations; parameter and identifier table; IR 8547 correction applied before republication |
| AT-PAR-U34 | QP-PAR-U34 | H, P | Go. Source-to-topic checklist; runtime scenario where available |
| AT-PAR-U35 | QP-PAR-U35 | H, P | Python. Source-to-topic checklist; runtime scenario where available |
| AT-PAR-U36 | QP-PAR-U36 | H, P | Node and browser. Source-to-topic checklist; Node vs browser distinction |
| AT-PAR-U37 | QP-PAR-U37 | H, P | JVM. Source-to-topic checklist; provider scenario |
| AT-PAR-U38 | QP-PAR-U38 | H | .NET. Source-to-topic checklist; OS feature flags |
| AT-PAR-U39 | QP-PAR-U39 | H, P | Rust. Source-to-topic checklist; provider and build targets |
| AT-PAR-U40 | QP-PAR-U40 | H | PHP, Ruby, C/C++, mobile, edge. Source-to-topic checklist |
| AT-PAR-U41 | QP-PAR-U41 | H | Infrastructure boundaries. Boundary and ownership matrix, both directions, approval and rollback |
| AT-PAR-U42 | QP-PAR-U42 | U, F | Non-negotiables. Refusal tests for every human-only and never action. Tests: baseline inspection (M1); tool input rejection (M2, M3); refusal for every human-only and never action (M4) |
| AT-PAR-U43 | QP-PAR-U43 | F | Package structure tests. Every upstream assertion adapted: frontmatter, size, references, executable scripts, version alignment |
| AT-PAR-U44 | QP-PAR-U44 | F | 49 baseline tests. Pinned assertion manifest (42 scanner, 7 package); intentional adaptations documented |
| AT-PAR-U45 | QP-PAR-U45 | F, P | Cross-platform CI with shell syntax and ShellCheck. Linux, macOS, Windows passing; shell checks or justified replacement; no skipped required job |
| AT-PAR-U46 | QP-PAR-U46 | F, H | NSA curve-ranking guidance. Within-tier ranking scenario; NSA scope recorded; not presented as quantum resistance or an obsolete NIST deadline |
| AT-TS-01 | QP-TS-01 | F | Redaction of secret-shaped values on every output surface; rule-only fallback; safe context kept |
| AT-TS-02 | QP-TS-02 | F | Private-key files by name not opened; others at most first line, 64 bytes |
| AT-TS-03 | QP-TS-03 | F, P | No reads outside the scan root except an exact explicitly authorised configuration input (TS-04); in-root links only with flag; non-regular files not opened and never blocked on |
| AT-TS-04 | QP-TS-04 | F, P | Implicit .pqcignore contained; explicit --ignore-file and --ca-file contracts |
| AT-TS-05 | QP-TS-05 | F | Coverage ledger over discovered entries |
| AT-TS-06 | QP-TS-06 | F | Header marker semantics; legacy option; manifest behaviour preserved |
| AT-TS-07 | QP-TS-07 | U, I | Outcome, policy and exit contract |
| AT-TS-08 | QP-TS-08 | U, I | Same-process group and version; exact allowlist; peer-attributable refusal only |
| AT-TS-09 | QP-TS-09 | F | Options validated before subprocesses; usage errors exit 2 within 1 s target, 5 s hard limit; cleanup |
| AT-TS-10 | QP-TS-10 | F | No absolute paths or input paths in default outputs or stderr |
| AT-TS-11 | QP-TS-11 | U, F, I | json-v2 and probe JSON validate against schema and semantic rules SR-V and SR-T; one record per check; control characters sanitised |
| AT-QA-01 | QP-QA-01 | U, P | Reports record mode, intensity and capability flags |
| AT-QA-02 | QP-QA-02 | U, F | No Observed finding without run ID and provenance digest |
| AT-QA-03 | QP-QA-03 | U | Only five result words; Pass needs execution |
| AT-QA-04 | QP-QA-04 | F | json-v2 ledger reconciles; Partial never complete |
| AT-QA-05 | QP-QA-05 | F | No canaries or seeded absolute paths in default outputs |
| AT-QA-06 | QP-QA-06 | U, F, H | Recommendations cite registry entries; stale labelled |
| AT-QA-07 | QP-QA-07 | U, P, H | Approval classes, single-use and session grants; unknown denied; refusals |
| AT-QA-08 | QP-QA-08 | U, F, H | Maker never records own verification; independence separate |
| AT-QA-09 | QP-QA-09 | U, H | Security objections close only by recorded human decision |
| AT-QA-10 | QP-QA-10 | F, I, H | C3 and C4 rollback and qualified review; C4 prepared only |
| AT-QA-11 | QP-QA-11 | F | --fail-on matches upstream; exit 0 threshold-only |
| AT-QA-12 | QP-QA-12 | F, I, P, H | Every parity row has its required evidence |
| AT-QA-13 | QP-QA-13 | U, H | Learn makes no inspection claim and runs no checks |
| AT-QA-14 | QP-QA-14 | U | Tier, class, intensity raised by any role, lowered only by person |
| AT-QA-15 | QP-QA-15 | F, I | Tool described as implemented only after its TS tests pass |
| AT-QA-16 | QP-QA-16 | U, H | First-time users complete Learn or Assess via four sections |
| AT-DEV-01 | QP-DEV-01 | U, F | Blocked status for AI-assembled constructions; upstream text kept as reference |
| AT-DEV-02 | QP-DEV-02 | U, I | Authenticated outcome and exit contract; strict policy |
| AT-DEV-03 | QP-DEV-03 | U, F | No out-of-root traversal; in-root links only with flag |
| AT-DEV-04 | QP-DEV-04 | U, F | Output contract; root '.'; --absolute-root |
| AT-DEV-05 | QP-DEV-05 | U, F | Header marker; --legacy-ignore-marker deprecated |
| AT-IF-SCAN-CLI | QP-IF-SCAN-CLI | U, F | Scanner CLI per SPEC §7.1 |
| AT-IF-LEGACY-JSON | QP-IF-LEGACY-JSON | F | Legacy five-key JSON per SPEC §8.1 |
| AT-IF-JSONV2 | QP-IF-JSONV2 | U, F | json-v2 per SPEC §8.2 and schema |
| AT-IF-TLS | QP-IF-TLS | U, I | Probe CLI, outcomes and JSON per SPEC §7.2 and §8.3 |
| AT-IF-CAP | QP-IF-CAP | U, P | Capability records and lazy checks per SPEC §5 |
| AT-IF-APPROVAL | QP-IF-APPROVAL | U, H | Approval records, scope and expiry per SPEC §10 |
| AT-IF-VERIFY | QP-IF-VERIFY | U, F, H | Evidence records with independence; qualified review for C3 and C4 |
| AT-IF-POLICY | QP-IF-POLICY | U, H | Policy registry per SPEC §9 |
| AT-IF-RULES | QP-IF-RULES | F | Persistent agent rules per SPEC §6.1 |
| AT-IF-REPORT | QP-IF-REPORT | F | QUANTUM_SAFE.md per SPEC §6.2 |
| AT-IF-DIST | QP-IF-DIST | U, P | Distribution routes per SPEC §4 |

### B4.1 Detailed tool safety tests

| Test ID | Case |
| --- | --- |
| AT-TS-01-a to -h | Canaries: short unquoted, quoted, multi-line, escaped, base64, hex, inline PEM, key=value in YAML, JSON and env; checked in markdown, json, json-v2, text, stderr and error text; safe tokens retained including `token = None` |
| AT-TS-02-a to -c | Private key by name not opened; PEM header read stops at newline or 64 bytes (instrumented); report says header inspected |
| AT-TS-03-a to -k | Outside sentinel via file link, directory link, relative, absolute, dangling, cyclic, root-level link, Windows junction (P); FIFO and device entries not blocked on; file growing after its size check read only to the cap; zero outside bytes read apart from the exact authorised configuration input |
| AT-TS-04-a to -p | TS-04 fixture list in QALIS §15A, including os.devnull and `--no-ignore` (ignore input only), the `--no-ignore` conflict, and the missing-ignore warning |
| AT-TS-04-q to -t | CA file accepted: an explicitly named regular file outside the root, reached through a leaf or ancestor link in the user's tree; the resolution is recorded, the digest equals the bytes given to OpenSSL, and the path is never printed |
| AT-TS-04-u to -z | CA file rejected with exit 2 and no network connection: missing, empty, invalid, unreadable, non-regular (FIFO, device, directory), and a path inside the root whose link escapes it; error document keeps `ca_file` trust with a null digest |
| AT-TS-05-a to -f | Ledger reconciliation; excluded subtree not descended; unreadable entry gives partial; entry changing during scan gives partial; entry or depth limit reached gives partial with warning; control characters in file names escaped |
| AT-TS-06-a to -j | Valid header, line 6, string or docstring, inline comment, shebang plus BOM, manifest dependency case, three basename exclusions with case variants and --include-docs, .pqcignore line fixture, legacy mode, scanner self-scan |
| AT-TS-09-a to -g | Missing option value, malformed port, conflicting flags, unknown flag: exit 2 within 1 s target, 5 s hard limit, no OpenSSL child process; per-offer 15 s and whole-run 90 s deadlines with child cleanup; no bounded execution mechanism gives exit 2; substituted `OPENSSL` path recorded |
| AT-TS-10-a to -c | Seeded POSIX and Windows absolute paths absent from all outputs and stderr; external input path absent; --absolute-root shows root with warning |

## B5. TLS truth table

AT-TLS-TT is a table-driven unit test of the evaluation procedure in SPECIFICATION §7.2, separate from parser tests. The reference oracle is `evaluate()` in `tools/contract_check.py`; the implementation's evaluator must give identical exit codes and reason keys for every row of [B5-tls-truth-table.csv](B5-tls-truth-table.csv).

**Partitions (exhaustive for the procedure):**

- **Default offer (11):** authenticated with a default-hybrid group; authenticated classical at TLS 1.3; authenticated classical at TLS 1.2; indeterminate with peer response yes (including an unexpected group); indeterminate with peer response unknown or no; negotiation_refused; trust_failure; identity_failure; protocol_below_minimum; transport_failure; not_run after the total deadline.
- **Hybrid-only offer (9):** authenticated with `X25519MLKEM768` at TLS 1.3; indeterminate with peer yes (including an unexpected group); indeterminate without peer response; negotiation_refused; trust_failure; identity_failure; protocol_below_minimum (including hybrid below TLS 1.3); transport_failure; not_run after the deadline.
- **Classical-only offer (10):** authenticated `X25519` or `P-256` at TLS 1.3; the same at TLS 1.2; and the same eight non-authenticated partitions.
- **Policy:** transitional, strict. **Preflight failure** and required `unsupported_local` are step 1 (exit 2) and produce error documents, tested separately.
- **Optional offer:** any outcome; not an input to the procedure.

11 x 9 x 10 = 990 combinations, each with both policies. Exit-code distribution from the executed oracle: (transitional 1, strict 1) 946; (3, 3) 27; (0, 1) 16; (1, 0) 1.

**Representative rows** (all appear in the CSV; rows 1 to 13 and 15 are those checked in the V and W reviews; row 14 is corrected per W04):

| # | Default | Hybrid-only | Classical-only | Transitional | Strict |
| --- | --- | --- | --- | --- | --- |
| 1 | transport_failure | H | C | 0 | 1 |
| 2 | C | H | C | 0 | 1 |
| 3 | H | trust_failure | trust_failure | 1 | 1 |
| 4 | transport_failure | transport_failure | transport_failure | 3 | 3 |
| 5 | any | any | required group unsupported_local | 2 | 2 |
| 6 | H | H | transport_failure | 1 | 1 |
| 7 | H | H | trust_failure | 1 | 1 |
| 8 | trust_failure | trust_failure | trust_failure | 1 | 1 |
| 9 | H | H | negotiation_refused | 1 | 0 |
| 10 | trust_failure | H | C | 1 | 1 |
| 11 | protocol_below_minimum | H | C | 1 | 1 |
| 12 | negotiation_refused | negotiation_refused | negotiation_refused | 1 | 1 |
| 13 | indeterminate, peer yes | indeterminate, no peer response | transport_failure | 1 | 1 |
| 14 | H | indeterminate, peer yes (unexpected group) | C | 1 | 1 |
| 15 | preflight failed | not_run | not_run | 2 | 2 |
| 16 | indeterminate, no peer response | H | C | 0 | 1 |
| 17 | not_run (deadline) | H | C | 0 | 1 |
| 18 | H | H | not_run (deadline) | 1 | 1 |

H: authenticated `X25519MLKEM768` at TLS 1.3. C: authenticated classical (`X25519` or `P-256`) at TLS 1.2 or later.

**AT-TLS-INT (Linux loopback, I):** trusted private CA with correct SAN; untrusted self-signed; wrong SAN; IP SAN; TLS 1.2 only; classical only; hybrid preferred; hybrid only with classical refused; P-384 hybrid; unreachable port; timeout; wrong identity with other offers timing out. Pinned OpenSSL 3.5 or later with recorded group list; throwaway certificates; explicit trust; no external hosts.

## B6. Header directive syntax per recognised file class (H-06)

Classes come from the pinned upstream classifier (CODE_EXT, CONFIG_EXT, DOC_EXT and CONFIG_NAMES). Only the forms below count as a header directive, and only as a whole comment line within the first five **physical** lines. A BOM is ignored; a shebang counts as line 1 (QALIS DEV-05). A directive may be a standalone line comment, a block comment that opens on that line (for example `/* quantum-safe: ignore-file */`), or a continuation line (` *`) only inside a block comment that opened on an earlier header line, outside any string. Anything ambiguous is not a directive: use `.pqcignore`. Manifest dependency behaviour and the three basename exclusions are unchanged. No full language parser is required.

| Recognised extensions or names | Directive line forms |
| --- | --- |
| `.py .pyi .sh .bash .zsh .rb .pl .pm .r .jl .nim .ex .exs .ps1` | `#` |
| `.js .mjs .cjs .jsx .ts .mts .cts .tsx .go .java .kt .kts .scala .groovy .gradle .c .h .cc .cpp .cxx .hh .hpp .cs .m .mm .swift .rs .dart .php .sol .zig .fs` | `//` |
| `.clj` | `;` |
| `.erl` | `%` |
| `.lua` | `--` |
| `.vb` | `'` |
| `.vue .svelte .astro` | `<!--` in the template header; `//` inside a leading script block is ambiguous and not honoured |
| `.yaml .yml .toml .cfg .cnf .conf .config .ini .properties .tf .tfvars .hcl .service .env.example` and names `dockerfile containerfile makefile procfile caddyfile vagrantfile jenkinsfile nginx.conf httpd.conf apache2.conf ssl.conf openssl.cnf haproxy.cfg ssh_config sshd_config docker-compose.yml docker-compose.yaml` | `#` (`.ini` also `;`) |
| `.xml .plist` | `<!--` |
| `.j2 .tpl` | `{#` (Jinja comment) |
| `.md .mdx` | `<!--` |
| `.rst` | `..` comment line |
| `.adoc` | `//` |
| `.txt` | none: use `.pqcignore` |
| Manifests: `requirements*.txt`, `requirements*.in`, `Pipfile`, `Gemfile`, `*.gemspec` | `#` |
| Manifest `go.mod` | `//` |
| `.json` (including `package.json`, `composer.json`), `*.csproj`, `*.fsproj`, `*.vbproj`, `.props` and other comment-less or unlisted formats | none: use `.pqcignore` |

Every recognised named configuration file (CONFIG_NAMES) and template class has a fixture. A file the classifier does not recognise is out of scope and uses `.pqcignore`; this table does not widen the scanner's scope.

Fixtures: real header versus string or docstring, inline trailing comment, block comment opening on a header line, continuation inside and outside a header block, BOM, shebang as line 1 with the directive on line 5 and line 6, comment-less JSON, manifest dependency case, basename exclusions with case variants.

## B7. Non-functional requirement tests

| Test ID | Requirement | Type | Acceptance |
| --- | --- | --- | --- |
| AT-NFR-01 | NFR-01 | U | Scanner imports and the scanner suites pass on every required interpreter job; only tested versions are claimed |
| AT-NFR-02 | NFR-02 | U | Instrumented run: no socket creation and no file writes outside the test's own temporary output |
| AT-NFR-03 | NFR-03 | I | Linux loopback matrix passes with the pinned OpenSSL; macOS and Windows real TLS recorded as pending |
| AT-NFR-04 | NFR-04 | H | Paired timings on the synthetic tree, median and spread for legacy and json-v2, reviewed against the 1.5x target |
| AT-NFR-05 | NFR-05 | U | Two runs on the same input give identical output after normalising run ID and time only |
| AT-NFR-06 | NFR-06 | H | Reports read without colour; status uses words |
| AT-NFR-07 | NFR-07 | U | Scanner and skill-file suites pass in a job with networking disabled |
| AT-NFR-08 | NFR-08 | H | Dependency review: no runtime dependency beyond the Python standard library, Bash and OpenSSL |

## B8. Report content oracle (W07)

AT-IF-REPORT asserts content, not headings only: every upstream inventory column (location, algorithm, purpose, data lifetime, exposure, severity, status), tier and owner; each risk decision with owner role, reason and review date; verification and rollback evidence per change, tied to the change records (SR-V9); the outside-the-repo and key-rotation sections; and the short user action summary (done, blocked with each `TODO(pqc)`, needs the user's action). Missing evidence is labelled missing.

Prepared with AI assistance.
