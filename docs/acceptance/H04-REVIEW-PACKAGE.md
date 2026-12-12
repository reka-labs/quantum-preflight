# H-04 review package: guidance checklists

Prepared with AI assistance on 12 December 2026. Status: **pending**. This package is the input to the review, not the review.

## Scope

- **Definition (QALIS REVIEW-RESOLUTION, H-04):** guidance checklists, including per-key trusted selection, both-signature policy and unsupported provider paths. That covers SSH, JOSE and JWE, external IdP, internal PKI, firmware and boot, and provider constraints. It also covers per-stack versions and unsupported paths, concrete new-project defaults, and the obsolete-names and do-not-change table.
- **Requirements:** QP-PAR-U20, U21, U22, U24, U27 (added by decision D-H04) and U32 to U41.
- **Blocks:** the parity claim for each of those requirements, and M4 exit.

## Inputs

| Input | Where |
| --- | --- |
| Checklist (233 items: topics, facts and, for U27, manual check commands) | [H04-GUIDANCE-CHECKLIST.md](../evidence/m4/H04-GUIDANCE-CHECKLIST.md) |
| Guidance sources | `skills/quantum-preflight/SKILL.md` steps 3, 4, 5 and 7, and New projects; `skills/quantum-preflight/references/` |
| Policy registry the guidance cites | `skills/quantum-preflight/references/policy-registry.json` (H-08 reviews the entries themselves) |
| Runtime scenarios (automated evidence for a subset of claims) | Go: `test_m4_guidance.GoRuntime`. JVM and Rust: `test_m4_runtime`. Python and Node: `samples/`. TLS: the probe loopback jobs |

## Pre-identified finding

U37 (`references/stacks/java.md`) says production JDK 17 and 21 "have none of the built-in PQ features". On 12 December 2026 both an Ubuntu OpenJDK 21.0.13.1 build and Eclipse Temurin 21.0.13.1 (the 17 November 2026 LTS update) had working ML-KEM-768 (SunJCE) and ML-DSA-65 (SUN); see `test_m4_runtime.JvmRuntime.test_jdk21_observation` and the CI job "runtime scenarios (JVM, Rust)". The claim therefore looks out of date for current JDK 21 updates, not just one vendor. Please verify against vendor release notes and correct the line, or mark it `not verifiable` with a note. Decision D-JDK21 is open on whether the maintainer corrects it first.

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
