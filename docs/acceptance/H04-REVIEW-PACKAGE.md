# H-04 review package: guidance checklists

Prepared with AI assistance on 12 December 2026. Status: **pending**. This package is the input to the review, not the review.

## Scope

- **Definition (QALIS REVIEW-RESOLUTION, H-04):** guidance checklists, including per-key trusted selection, both-signature policy and unsupported provider paths. That covers SSH, JOSE and JWE, external IdP, internal PKI, firmware and boot, and provider constraints. It also covers per-stack versions and unsupported paths, concrete new-project defaults, and the obsolete-names and do-not-change table.
- **Requirements:** QP-PAR-U20, U21, U22, U24, U27 (added by decision D-H04) and U32 to U41.
- **Blocks:** the parity claim for each of those requirements, and M4 exit.

## Inputs

| Input | Where |
| --- | --- |
| Reviewer handoff: all 233 items with full text, coverage, the D-JDK21 sources and empty verdict fields | [H04-HANDOFF.md](H04-HANDOFF.md) |
| Implementer pre-check (not a review): source checks per item, with 5 discrepancies to look at first | [H04-PRECHECK.md](H04-PRECHECK.md) |
| Checklist (233 items: topics, facts and, for U27, manual check commands) | [H04-GUIDANCE-CHECKLIST.md](../evidence/m4/H04-GUIDANCE-CHECKLIST.md) |
| Guidance sources | `skills/quantum-preflight/SKILL.md` steps 3, 4, 5 and 7, and New projects; `skills/quantum-preflight/references/` |
| Policy registry the guidance cites | `skills/quantum-preflight/references/policy-registry.json` (H-08 reviews the entries themselves) |
| Runtime scenarios (automated evidence for a subset of claims) | Go: `test_m4_guidance.GoRuntime`. JVM and Rust: `test_m4_runtime`. Python and Node: `samples/`. TLS: the probe loopback jobs |

## Pre-identified finding (corrected; still to review)

U37 (`references/stacks/java.md`) said that production JDK 17 and 21 "have none of the built-in PQ features". Current JDK 21 updates (Ubuntu OpenJDK and Eclipse Temurin 21.0.13.1) have working ML-KEM-768 and ML-DSA-65, and Oracle JDK 21.0.13 and 17.0.21 and OpenJDK 21u 21.0.13 list the JEP 496 and 497 backports. The text was corrected under decision D-JDK21 (sources and tested behaviour are in [DECISIONS.md](DECISIONS.md)), and `test_m4_runtime.JavaGuidanceClaims` guards it. The implementation reviewer accepted the correction (commits `46ff9b2` and `ee091f1`) in review 6317236716 on PR #7; that acceptance does not review the items. The corrected U37 items are regenerated and `pending`. Please review them like any other item, in particular the qualification by vendor and update, and the statement that JSSE hybrid TLS is not listed for JDK 21.0.13 or 17.0.21.

## Evidence the reviewer must provide

1. **A verdict on every item, in its Review column:**
   - `confirmed <source>`, citing a primary source with URL and section;
   - `corrected in <commit>`, after a correction is merged and the checklist regenerated (carried-over verdicts persist);
   - `not verifiable`, with a one-line reason.
2. **A source list:** every source consulted, with URL, title, version or date, and retrieval date.
3. **Corrections:** each as a commit or a PR comment naming the item ID. The checklist is regenerated with `tools/build_guidance_checklist.py`; the test fails if it goes stale.
4. **The review record row** at the top of the checklist: reviewer name, date, scope and result (for example "all items reviewed; 3 corrected; 2 not verifiable"), replacing `pending`.
5. **Qualification:** a short statement of the reviewer's relevant background, and independence from the guidance author.

## Not covered by this review

- Whether a host follows the guidance (H-09 and the host checks).
- The registry entries themselves (H-08).
- Any production deployment.
