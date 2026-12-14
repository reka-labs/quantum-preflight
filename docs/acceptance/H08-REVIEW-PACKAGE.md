# H-08 review package: policy registry

Prepared with AI assistance on 12 December 2026. Status: **pending**.

## Scope

- **Definition (QALIS REVIEW-RESOLUTION, H-08):** registry entries with primary citations, including the lattice announcement and review statement, and the RSA-2048 resource estimate. The review covers every entry.
- **Requirements:** QP-PAR-U33, U46, QP-QA-06, QP-IF-POLICY.
- **Blocks:** **M4 entry** ("primary citations available (H-08)"), and republication of affected guidance. This is why H-08 comes first among the human reviews.

## Input

An implementer pre-check (not a review) of all 15 entries, with one discrepancy and four partly checked entries, is in [H08-PRECHECK.md](H08-PRECHECK.md).

`skills/quantum-preflight/references/policy-registry.json`, registry `2026.12` (reviewed field `2026-12-11` by the implementer, not by H-08). It has 15 entries: 14 `current` and 1 `draft`. Every entry was retrieved on 2026-12-11 and is due for review on 2027-06-11, except `nsa-cnsa-2-faq`, corrected after the implementer pre-check and retrieved on 2026-12-14 (review by 2027-06-14).

| Entry | Issuer | Status |
| --- | --- | --- |
| nist-fips-203 | NIST | current |
| nist-fips-204 | NIST | current |
| nist-fips-205 | NIST | current |
| nist-fips-206-status | NIST | draft |
| nist-ir-8547 | NIST | current |
| nist-sp-800-227 | NIST | current |
| ietf-rfc-10024 | IETF | current |
| ietf-rfc-9964 | IETF | current |
| nsa-cnsa-2-faq | NSA | current |
| nsa-pp-26-4956 | NSA | current |
| us-omb-m-26-15 | OMB | current |
| eu-pqc-roadmap | EU NIS Cooperation Group | current |
| openssl-3-5 | OpenSSL Project | current |
| cirg-statement-1 | Cryptography Incident Review Group | current |
| gidney-2025-rsa-2048 | Craig Gidney, arXiv:2505.15917 | current |

## Known gaps to check first

- `cirg-statement-1` cites the review group's statement. The original papers it links were not retrieved directly; please retrieve them and confirm the entry.
- QALIS section 13 requires the RSA-2048 resource estimate to be cited before republication: check that `gidney-2025-rsa-2048` is the estimate the guidance relies on, and in which section.
- `nist-fips-206-status` is `draft`. A recommendation citing it is labelled "not supported by current policy", which is by design. Confirm the status.

## Evidence the reviewer must provide, per entry

1. The primary source retrieved: URL, title, version or date, and the section the entry cites.
2. Whether the entry's `requirement` text matches the source: yes, or a correction.
3. Whether `status` (`current`, `draft`, `superseded`, `withdrawn`) is right as of the review date.
4. Whether `applies_to` names the right guidance topics.
5. The retrieval date of the review.

## Recording the outcome

- Corrections are made in a commit the reviewer approves; `test_m4_registry` must stay green.
- The registry's `reviewed` field changes only in that reviewed commit, together with a review record naming the reviewer, date and scope (for example in `M4-EVIDENCE.md`).
- `QP-IF-POLICY` and the H-08 rows in the crosswalk move only after that record exists.
