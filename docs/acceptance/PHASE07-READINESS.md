# Phase 07 release-readiness report

Prepared with AI assistance on 13 December 2026; updated the same day for reviews 6317236716 (#7) and 6317933597 (#4) and decisions D-QA10 and D-U02. This report marks no condition, review or milestone complete, and performs no release action. Quantum Preflight is not claimed to be quantum-safe, certified or independently security-reviewed.

## 1. Verdict

**Not ready for release, and M4 is not accepted.** The automated evidence passes. M1 to M3 are accepted and merged into `main`, and the IG review on #7 is recorded at `b551e75` (review 6317236716). What remains is human, independent and maintainer work. Section 5 lists it as the exact blockers; [REGISTER.md](REGISTER.md) sets out owners, evidence, criteria and order.

## 2. Repository state

| Item | State |
| --- | --- |
| `impl/ig-m4` (PR #7) | `b551e75` carried this report and is the reviewed head. The brief named `ee091f1`; `781fcf5`, `c1dcc57` and `b551e75` followed it. A later documentation-only commit synchronises these records with the review |
| #7 review | [6317236716](https://github.com/reka-labs/quantum-preflight/pull/7#pullrequestreview-6317236716), `b551e757ed8abfff3d760aa95ace6c200c3c1222`, 2026-12-13 03:08 UTC: IG accept; D-JDK21 accept; H-04 handoff and Phase 07 documentation accept; M4 not accepted |
| D-JDK21 commits | `46ff9b2a3dbdf4f43aa1cc46093cd0a517cfc0dd` and `ee091f1e113d11ba202bfeacfa49c8c4ec7c3068` are ancestors of the head. Accepted in review 6317236716 |
| Other heads | `main` `d9935ea` (after the #6 merge). M1 `4b868b9`, M2 `d705d72` and M3 `d84a056` are merged into it |
| PRs | #4, #5 and #6 merged on 13 December 2026, in order, with merge commits at their approved heads (#4 `168ba83`, #5 `b2a8bd0`, #6 `d9935ea`), on the maintainer's instruction. #7 retargeted to `main`; open, not merged |
| Tags | None. `contract-v1.0` not created: this session's git proxy refuses tag pushes (HTTP 403) |
| `main` protection | None. This session cannot write rulesets (HTTP 403); #4 to #6 were merged before M02 on the maintainer's instruction |
| History | Merge-forward only; nothing rebased or force-pushed |
| Frozen contract | `docs/spec/schemas` (schemas and examples) unchanged since `a599bbf` |
| Accepted guidance | `skills/` and `docs/evidence/m1/import-manifest.json` unchanged since `ee091f1`, including `java.md` and its adaptation record |

## 2a. Public preview (14 December 2026)

- **Decisions:** D-PREVIEW, D-REVIEW and D-SEC are recorded.
- **Install:** the skill is installable with `/plugin marketplace add reka-labs/quantum-preflight#preview`. A throwaway-configuration install from GitHub succeeded: [preview-install-2026-12-14.txt](../evidence/acceptance/preview-install-2026-12-14.txt).
- **Status:** this is a preview. It does not accept M4, and it does not change the verdict below on a stable release.

## 3. Automated checks (actual results)

Local run at `c1dcc57` on 12 December 2026, 17:45 UTC (13 December, Malaysia time). Full record: [phase07-local-checks.txt](../evidence/acceptance/phase07-local-checks.txt). Environment: Linux x86_64, Python 3.13.18, OpenSSL 3.5.9, Bash 5.2, Node 22, Go 1.24, Ubuntu OpenJDK 21.0.13.1, running as root.

| Check | Result |
| --- | --- |
| Upstream tests (untouched) | 49 run, OK |
| Quantum Preflight suite | 305 run, OK, 5 Not run: two need a non-root user, one needs Windows junctions, and two need `QP_JAVA_17` and `QP_JAVA_25` (both run in CI) |
| Contract examples and truth table | 16 valid, 76 invalid, 990 truth-table rows, 0 mismatches |
| Generated documents (`--check`) | Guidance checklist, H-04 handoff and crosswalk all current |
| Sample applications | Python 15 run, OK; Node 3 run, 3 passed |
| Bash syntax; ShellCheck 0.11.0 | 9 scripts parse. `check_tls.sh` and `plugin_smoke.sh` are clean. A broader run flagged only four scanner corpus fixtures, which are scan inputs, not scripts |
| Package build | `dist/quantum-preflight-skill-2.0.0-dev.zip`, SHA-256 `000d3734cc97aab19a5e737b32cfbccd3336cdfad0d57f5389c997d2b1277e02` (a development build, not a release candidate) |
| CI at `c1dcc57` | Push run 48997662167: 17 of 17 jobs passed. PR run 48997668156: passed |
| CI at `781fcf5` | Run 48996476416 failed 2 of 17 jobs (Windows baseline): the handoff's file digests depended on line endings. Fixed in `c1dcc57` |

CI at `b551e75` (the commit carrying this report): push run 49006447277, 17 of 17 jobs passed; PR run 49006451271 passed.

**Crosswalk:** 89 Core requirements: 49 Pass, 39 Partial, 1 Pending. Unchanged.

These checks are internal. They are not independent assurance, and they do not replace any human review.

## 4. Acceptance position

| Milestone or gate | Position |
| --- | --- |
| M1 (#4) | Merged `168ba83`. Recorded: GitHub **Approved**, review [6317933597](https://github.com/reka-labs/quantum-preflight/pull/4#pullrequestreview-6317933597) at `4b868b9a566c67cc2475821708b9e2e1900107fa` (13 December 2026), for M1 only. Conditions retained: (1) `contract-v1.0` tag on `a599bbf` before the M4 merge; (2) #4, #5, #6 merged in order with merge commits, retargeted to `main`, with `--match-head-commit`; #7 only after M4 is separately accepted |
| M2 (#5) | Merged `b2a8bd0`. Recorded: accept, at `d705d72` |
| M3 (#6) | Merged `d9935ea`. Recorded: accept, at `d84a056` |
| IG (#7) | Recorded: accept, review 6317236716 at `b551e75` (GitHub state Commented, not an approval), covering D-JDK21, the H-04 handoff and this pack. The later synchronisation commit has no recorded review |
| M4 (#7) | Not accepted (review 6317236716 states it is not an M4 approval). Entry needs H-08; exit needs H-04, H-09, host checks, U02 (D-U02), the U37 review (C21) and the tag before merge |
| Release (Phase 10) | Not started: gates 1 to 8, including the Q review |

## 5. Exact outstanding blockers

1. **Reviews not yet contributed.** H-04, H-08, the first-time-user review and the NFR-04 re-time are open to anyone (D-REVIEW), and none has been contributed yet. The independent security reviewer and the C18 qualified reviewer are not identified (D-SEC).
2. **H-08 not performed** (C05). It blocks M4 entry.
3. **H-04 not performed** (C06, C21). 233 items are pending, including the six D-JDK21 U37 items. The handoff is ready.
4. **H-09 Parts A, B, C and E not performed** (C07, C08, C09, C19). D-U02 is decided; the Part B reviewer is not named.
5. **Host checks not performed** (C10; H-09 Part D). The fixtures are built.
6. **Maintainer actions not done:** branch protection on `main` (M02) and the `contract-v1.0` tag (M01).
7. **NFR-04 independent re-time not measured** (C11). It is not a milestone exit, but NFR-04 is not accepted without it.
8. **Release conditions pending:**
    - C15 (U18);
    - C16 (QA-08);
    - C17 (QA-09);
    - C18 (QA-10 and IF-VERIFY);
    - C20 (QA-12, last);
    - NFR-06 and NFR-08;
    - release gates 1 to 7 (M04);
    - the Q review (M05, gate 8).
9. **#7 not merged.** #4 to #6 are merged. #7 waits on M4 acceptance and the tag; #4's approval does not authorise it. The ruleset (M02) is still recommended before it.

## 6. Recommended next actions

| Order | Action | Who |
| --- | --- | --- |
| 1 | Announce the public preview and invite open review through the issue forms (H-04, H-08, first-time use, NFR-04 timing); check each cited source before recording it | Maintainer |
| 2 | Push the `contract-v1.0` tag and create the `main` ruleset from your own machine; this session is refused both (exact steps: [MAINTAINER-ACTIONS.md](MAINTAINER-ACTIONS.md)) | Maintainer |
| 3 | Seek an independent security audit of the scope in `docs/security/REVIEW-BRIEF.md` (funded programme or commissioned), and a qualified reviewer for C18 | Maintainer |
| 4 | After H-08 and H-04 corrections land, run H-09 and the host checks on the rebuilt package | Maintainer; a first-time user |

The implementer can, on request:
- apply reviewed corrections;
- regenerate the checklist, handoff and crosswalk;
- extend automated checks;
- prepare evidence records.

None of that substitutes for the reviews above.
