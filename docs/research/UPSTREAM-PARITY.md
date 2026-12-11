# Upstream feature parity contract (draft)

Baseline: [bd93c57fecb2bd0a4181de4b7aac7b51099eb0bc](https://github.com/DrCintas/quantum-safe/tree/bd93c57fecb2bd0a4181de4b7aac7b51099eb0bc). All rows describe source-observed upstream behaviour or documented guidance; none is implemented in Quantum Preflight yet. Acceptance tests below are requirements, not test results. Use this as a traceability matrix for the QALIS specification. Preserve capabilities, not unsafe implementation quirks.

Paths abbreviated: S = skills/quantum-safe; R = S/references; P = S/scripts. Evidence is pinned to the baseline above.

| ID | Upstream evidence | Capability to retain | Acceptance requirement |
| --- | --- | --- | --- |
| U01 | README, .claude-plugin manifests | Marketplace/plugin installation, metadata and version | Install from approved release in the supported native coding host; verify correct skill loads; validate manifests |
| U02 | README, S/SKILL.md | Manual personal/project skill install, native app skill import, generic Agent Skills | Package and validate each supported path; document unavailable hosts |
| U03 | SKILL frontmatter | Trigger for existing/new projects, PQC, inventory, CNSA, agility | Test representative prompts and non-trigger cases; no implicit write permission |
| U04 | SKILL preflight | Determine mode/stack/runtime/config, clean tree, baseline tests | New/existing/ambiguous, dirty tree and no-tests fixtures |
| U05 | P/pqc_scan.py | Python 3.9+ stdlib-only read-only scanner; default path current directory | Offline fixture tests with no file changes; supported runtime matrix |
| U06 | Scanner classify/iter_files | Broad source, config, manifest, key/env recognition | Fixture matrix for every supported class; explicit excluded coverage |
| U07 | Scanner scope | Default test/vendor/docs skip; --include-tests, --include-vendor, --include-docs | Assert each switch independently and combined |
| U08 | Scanner skip rules | Hidden/build/dependency dirs, lockfiles, binaries, size cap, generated docs, live env exclusions; hidden-directory allowlist: .github, .gitlab, .circleci, .devcontainer, .ssh, .config; self-exclusion of CLAUDE.md, AGENTS.md and QUANTUM_SAFE.md | Preserve default exclusions where safe; test each allowlisted directory and self-excluded document; report reasons and unknown scope |
| U09 | Scanner ignore | .pqcignore, --ignore-file, glob/path/prefix/path:line, comments, file marker | Match existing legitimate ignore semantics; audited suppression options |
| U10 | Scanner RULES | All 26 rule IDs and corresponding signals (catalogue below) | Positive/negative fixtures for every ID; document intentional safety corrections |
| U11 | Scanner manifest | npm, Python, Go, Rust, Java, Ruby, PHP, .NET dependency candidates | Retain all original package signals, with version/context caveats; manifest fixtures |
| U12 | Scanner hints/context | Keyword prefilter, negation, context, escalation, suppression, precedence | Compare hints on/off across expanded corpus; preserve deterministic ordering |
| U13 | Scanner key/env handling | Env presence without reading values, safe env templates, private key/keystore/public material metadata | Synthetic fixture tests, no secret output, disclose inspection boundaries |
| U14 | Scanner redaction | Secret/blob redaction and snippet bounding | No sensitive content in all formats; safe evidence even on unusual inputs |
| U15 | Scanner CLI | --format markdown/json/text; --max-per-rule positive integer, default 40; --version/help | Snapshot/schema tests; JSON full results, text/MD truncation and full counts |
| U16 | Scanner CLI | --fail-on critical/high/medium/low/never; exit 0/1/2 | Threshold tests including info-only, invalid path/argument, default never |
| U17 | Scanner output | Stable severity/rule/path/line ordering; counts, root, stats, findings and advice | Legacy JSON keys and finding fields; schema compatibility and sanitisation |
| U18 | R/inventory.md, SKILL 1 | Manual contextual review beyond grep, dependencies, frameworks and external services | Evidence checklist with boundary/owner and unknowns |
| U19 | SKILL 2, R/inventory.md | Prioritise by data lifetime/exposure; migrate/hybrid/agile-wait/leave/external | Scenario tests including HNDL, weak current crypto and long-lived signatures |
| U20 | SKILL 3, R/crypto-module.md | Intent-level wrappers; format/algorithm/key IDs; authenticated metadata; writer config/read allow-list | Old/new fixtures, wrong/unknown ID fail closed, authenticated metadata, staged writer |
| U21 | SKILL 4, R/infrastructure.md | TLS/SSH and app-level key exchange; both inbound/outbound; remove obsolete drafts | Library-backed interoperability and config tests; no bespoke combiner (safety deviation) |
| U22 | SKILL 5, R/data-at-rest.md | AEAD, symmetric KMS or approved PQ/hybrid envelope, staged re-encryption, backups | Read old data, new writes, idempotent/resumable dry-run plan, no live job |
| U23 | SKILL 6, R/algorithms.md | Legacy cipher/hash cleanup while retaining suitable hashes/password/MAC | Fixtures show context-sensitive decisions and no unnecessary churn |
| U24 | SKILL 7, R/tokens-certs-signing.md | Signatures, JWT/JOSE/JWE/OIDC, PKI/mTLS, firmware/code, SSH keys, PGP/SAML/WebAuthn | Compatibility, dual verification policy, trust chain, provider blockers, size, rotation plan |
| U25 | P/check_tls.sh | HOST[:PORT] including bracketed IPv6, --servername, --also-p384, OPENSSL override, minimum 3.5 | Local/mock tests for parsing, executable/version, timeouts and invalid inputs |
| U26 | TLS probe | Default, PQ-only, classical and optional P-384 offer; exit 0/1/2/3 | Test every exit; preserve diagnostics, explicitly policy-aware authenticated outcome (safety deviation) |
| U27 | R/testing.md | SSH checks, TLS integration, browser/runtime guidance | Authorised local fixtures; actual negotiated group and authentication evidence |
| U28 | R/testing.md, SKILL 8 | Baseline/after tests, round-trip, legacy compatibility, tamper/wrong key/fail closed, capability and size | Reproducible positive and negative tests, recorded regressions and untested cases |
| U29 | SKILL 9, R/agents-rules.md | Persistent CLAUDE.md/AGENTS.md rules, update not duplicate | Idempotent update, existing instructions preserved, explicit write approval |
| U30 | R/testing.md | Optional CI scanner gate | Approved CI change; original threshold behaviour and separate baseline-aware option |
| U31 | SKILL 10, R/report-template.md | QUANTUM_SAFE.md inventory, changes, baseline tests, classical blockers, outside repo, rotation/data migration, next steps, sources | All sections and file:line evidence, TODO(pqc) reconciliation, scope/limitations and compatibility export |
| U32 | SKILL new projects | New project secure defaults and supported provider/runtime guidance | Scaffold plan and examples; verify capability and approval before implementation |
| U33 | R/algorithms.md | Algorithm/parameter/size/identifier guidance, standards/deadlines, what not to change | Versioned primary-source policy mapping and scope |
| U34 | R/stacks/go.md | Go runtime/TLS, KEM/signatures, symmetric and grep hints | Version-gated guide plus fixture |
| U35 | R/stacks/python.md | Python SSL/provider, pyca, frameworks, KEM/signatures | Version-gated guide plus fixture |
| U36 | R/stacks/node.md | Node/browser runtime TLS, crypto/WebCrypto, JWT | Version-gated guide plus fixture |
| U37 | R/stacks/java.md | JVM/Kotlin JSSE, JCA/KEM, BC | Version-gated guide plus fixture |
| U38 | R/stacks/dotnet.md | .NET OS support, KEM, signatures and experimental APIs | Version-gated guide plus fixture |
| U39 | R/stacks/rust.md | rustls/providers, AWS-LC, OpenSSL, RustCrypto | Version-gated guide plus fixture |
| U40 | R/stacks/other.md | PHP, Ruby, C/C++, mobile, edge/serverless | Guidance plus explicit unsupported/unknown capabilities |
| U41 | R/infrastructure.md | Proxies/web servers, Kubernetes/service mesh, cloud/CDN/LB/KMS, DB/queues/VPN | Boundary-specific checklist, ownership and evidence; no unauthorised infrastructure changes |
| U42 | SKILL non-negotiables | No custom primitives, live secret access, unapproved writes/deploys; reversible changes, blocked TODOs | Permission/approval tests, secret-safe report, rollback, no fabricated support |
| U43 | tests/test_skill_package.py | Frontmatter, naming/size, references, executable scripts, plugin manifest version | Adapt upstream structural tests to new package without dropping assertions |
| U44 | tests/test_pqc_scan.py, tests/test_skill_package.py | Fixed upstream baseline: 49 tests (42 scanner tests, 7 package tests); multilingual fixture, true/false positives, scopes, redaction, CLI, hints parity, regression and package checks | Preserve all 49 baseline tests; record reported Linux passes and reproduce outstanding environments; document adaptations and add regression coverage |
| U45 | .github/workflows/test.yml | Cross-platform Python CI, shell syntax and ShellCheck | Reproduce supported runtime matrix, pin/review dependencies and publish results |
| U46 | S/SKILL.md, current-context paragraph | NSA PP-26-4956 curve-ranking guidance: rank 256-bit-curve uses (X25519, P-256, Ed25519, secp256k1) above P-384 uses in the applicable advisory context; the advisory flags curves other than P-384/P-521 for ECDH, ECDSA and EdDSA | Verify advisory scope against primary source, record version and applicability, test relative prioritisation in applicable scenarios, and avoid claiming that larger classical curves are quantum-resistant |

## Rule inventory (U10)

Source: P/pqc_scan.py RULES. Retain candidate detection; do not confuse severity labels with confirmed risks. MD5/SHA-1 escalate in security context.

| Default severity | Rule IDs |
| --- | --- |
| Critical | prestandard-pq, jwt-alg-none, legacy-tls, weak-cipher-des, weak-cipher-rc4, ecb-mode, ssh-dss |
| High | rsa-encryption, ecdh-dh, tls-groups-pinned, ssh-kex-pinned, godebug-pq-off, pgp-encrypt, private-key-inline |
| Medium | rsa-keys-signatures, ec-signatures, dsa, cert-or-key-generation, kms-asymmetric-spec, pq-prototype-lib, insecure-random |
| Low | weak-hash-md5, weak-hash-sha1, cbc-unauthenticated, aes-128 |
| Info | pq-present |

Additional finding IDs: dependency (varied severity), env-file, private-key-file, keystore-file, key-material-file (including ssh-dss escalation).

## Legacy interfaces

Scanner JSON top-level keys: version, root, stats, summary, findings. Finding fields: rule, severity, category, title, path, line, snippet, advice. Preserve a compatible export or versioned migration contract. Summary has critical/high/medium/low/info counts. Existing stats: files_scanned, skipped_test_dirs, skipped_test_files, skipped_vendor_dirs, skipped_large_or_binary, env_files_not_read.

Scanner output is candidate inventory, not a CBOM or proof of readiness. Additional QALIS fields must be versioned. TLS exit semantics must distinguish diagnostic connectivity/support from verified policy success and document differences.

## Release evidence

Every U-ID requires an implementation location, test ID, result, runtime and revision. Status vocabulary: planned, implemented-unverified, verified, blocked, intentionally-adjusted (reason and approval). All rows currently planned. The maintainer's [11 December 2026 reproduction](UPSTREAM-AUDIT.md#reproduction-addendum-11-december-2026) records all 49 baseline tests passing on four Linux Python versions. Runtime parity is not proven until remaining applicable environments are reproduced and the enhanced implementation passes equivalent checks. Original documentation and illustrations are not required to be copied verbatim; retain their functional instruction coverage and provenance.

Prepared with AI assistance.
