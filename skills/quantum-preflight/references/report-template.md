# QUANTUM_SAFE.md template

Write this file at the project root. Be concrete (`file:line`, versions, config keys), honest about what is not done, and never include secret values (key names/ARNs/paths are fine; values are not).

Alongside it, keep the machine-readable record: assemble `quantum-preflight-report.json` with `scripts/qp_report.py assemble` (scanner run, probe runs and your assessment data) and use the output of `scripts/qp_report.py render` as the **Assessment record** section. If assembly reports a contract error, fix the inputs; never edit the evidence to make it pass. Use the result words Pass, Fail, Partial, Not run and Unsupported, and say who verified what (`independence` in the record): an AI role in a separate session is not a human review.

```markdown
# Post-quantum readiness status

_Last updated: <YYYY-MM-DD> · Mode: <migration of existing app | new project baseline>_

## Summary

- **Key exchange:** <e.g. "Hybrid X25519MLKEM768 on the app's TLS server and outbound HTTP clients; classical fallback kept. Load balancer: pending (see Outside the repo).">
- **Data at rest:** <e.g. "New records use AES-256-GCM with DEKs wrapped by symmetric KMS; 1.2M legacy RSA-OAEP-wrapped records await the re-encryption job.">
- **Signatures:** <e.g. "License signing moved to ML-DSA-65 with dual verification. JWTs still RS256 (library lacks ML-DSA) — TODO(pqc).">
- **Broken-today fixes:** <MD5/SHA-1/3DES/TLS 1.0 removals>
- **Agility:** <e.g. "All crypto goes through src/crypto/; outputs carry version + algorithm ID + key ID; writer algorithms set in config/crypto.yaml.">
- **Coverage:** <complete | partial (why) | not examined>, from the scanner's coverage ledger. Exit 0 from the scanner does not mean complete coverage.
- **Assessment:** mode <learn | assess | plan | migrate | verify | maintain>, intensity <quick | standard>, policy registry <version, reviewed date>.
- **What I could do here:** <capabilities checked, e.g. "read the repository and ran the scanner; no network">. Missing evidence is labelled missing, never filled in.

Not claimed: <state plainly what is still classical, e.g. "Public TLS certificates and JWT signatures remain classical.">

## Inventory

| # | Location | What | Category | Lifetime | Exposure | Severity | Tier | Owner | Source | Decision | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | | | | | | | | | observed / inferred / user-reported | | |

## What changed

| Change | Where | Notes / rollback |
|---|---|---|
| <Added X25519MLKEM768 first in TLS groups> | `deploy/nginx.conf:18` | Requires OpenSSL 3.5+ (image bumped in `Dockerfile:1`). Rollback: revert line. |

Tests: <baseline N passed / M failed before → N' passed / M' failed after; list pre-existing failures>. New tests: <list>.

## Still classical, and why

| What | Where | Why | Unblocked by |
|---|---|---|---|
| JWT RS256 | `auth/jwt.ts:12` | `jsonwebtoken` lacks ML-DSA | Library support for RFC 9964 `ML-DSA-65`, or move to `jose` vX |

Every `TODO(pqc)` in the code appears in this table.

## Outside the repo

| System | Current | Needed | Owner | How to check |
|---|---|---|---|---|
| AWS ALB `prod-web` | `ELBSecurityPolicy-TLS13-1-2-2021-06` | `ELBSecurityPolicy-TLS13-1-2-Res-PQ-2025-09` | Platform | ALB connection logs show negotiated group |
| Auth provider (<name>) | RS256 tokens | Provider ML-DSA support | Identity | Provider roadmap |
| Cloud KMS key `<alias>` | RSA_2048 ENCRYPT_DECRYPT | Symmetric key / PQ key type | Platform | |
| Third-party API <name> | <what they support> | <ask them for hybrid PQ TLS> | | `check_tls.sh api.vendor.com` |

## Risk decisions

| Risk | Owner role | Decision | Reason | Evidence | Review by | Accepted by (a person) |
|---|---|---|---|---|---|---|
| | | fix / accept / defer / blocked / external | | | | |

Only a person can accept a risk. Blocked items include *Blocked: requires expert cryptographic design* where no library hybrid exists.

## Key rotation steps

<One block per real key, using the template in tokens-certs-signing.md. Steps only; nothing here was executed.>

## Assessment record

<Replace this section, heading included, with the output of `scripts/qp_report.py render quantum-preflight-report.json`: coverage, TLS checks per target and policy, evidence records with result and independence, risk decisions, limitations and which protections were enforced by tools versus advisory.>

## Data migration

<Re-encryption / re-signing jobs written but not run: how to dry-run, run, monitor, and when old keys can be disabled.>

## Next steps

1. <Ordered, concrete, with owner and the command or config change>
2. ...

## References

- FIPS 203 / 204 / 205 `[nist-fips-203]` `[nist-fips-204]` `[nist-fips-205]`; NIST IR 8547 (final, Oct 2026) `[nist-ir-8547]`: quantum-vulnerable signature and key-establishment algorithms deprecated after 2030 and disallowed after 2035, at any classical strength
- Policy registry version and review date used for this report (from `references/policy-registry.json`)
- <Library docs/versions relied on>
```
