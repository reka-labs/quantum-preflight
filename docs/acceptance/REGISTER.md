# Consolidated acceptance register (Phase 07)

Prepared with AI assistance on 13 December 2026, at `impl/ig-m4` head `c1dcc57` plus the commit carrying this file; section 2 updated on 13 December 2026 for reviews 6317236716 (#7) and 6317933597 (#4). This register consolidates the items that stand between the implementation and release. It closes nothing, names no owner who has not been named in the project's records, and records no review that has not happened. Finer-grained conditions stay in [CONDITIONS.md](CONDITIONS.md); IDs in brackets point there.

**Owner** is the role the project's records assign. Where a person must still be chosen, the entry says so.

**Status** uses these words only:
- **Not started:** no evidence exists;
- **Ready to start:** the inputs exist and nothing upstream blocks it;
- **Blocked:** waiting for the item named in "Depends on";
- **Recorded:** the evidence exists in the place named.

## 1. Register

| # | Item | Owner | Evidence required | Acceptance criteria | Status (13 December 2026) | Depends on |
| --- | --- | --- | --- | --- | --- | --- |
| R1 | **H-04 guidance review** (C06, C21) | Open review (D-REVIEW): any contributor who did not author the material, via the review issue form; a maintainer checks the sources | Completed [H04-HANDOFF.md](H04-HANDOFF.md): reviewer record, sources table, a verdict with source and retrieval date on all 233 items; corrections as commits or PR comments naming item IDs | Every item has `confirmed`, `corrected in <commit>` or `not verifiable` with a reason; corrections merged and the checklist regenerated; the review record row in the checklist names the reviewer, date, scope and result; qualification and independence stated (the maintainer confirms sufficiency) | **Ready to start.** Handoff and implementer pre-check prepared; 233 items pending, including the six D-JDK21 U37 items; open for review | None (open review) |
| R2 | **H-08 policy registry review** (C05) | Open review (D-REVIEW): any contributor who did not author the material, via the review issue form; a maintainer checks the sources | Per entry (15): primary source URL, title, version, cited section; whether `requirement`, `status` and `applies_to` are right; retrieval date. See [H08-REVIEW-PACKAGE.md](H08-REVIEW-PACKAGE.md) | Every entry confirmed or corrected in a reviewed commit; `test_m4_registry` green; a review record naming reviewer, date and scope; the registry `reviewed` field changed only in that commit | **Ready to start.** Package and implementer pre-check prepared; not performed; open for review | None (open review) |
| R3 | **H-09 distribution, platform and usability** (C07, C08, C09, C19) | Parts A, C and E: maintainer. Part B: open review (D-REVIEW), a person new to the project via the first-time-user issue form | A: dated install-and-load transcript in an authenticated host session with host version, OS and package SHA-256. B: first-time-user record (time, confusions, approvals understood, readable without colour, verdict). C: no-capability transcript. E: route matrix. See [H09-REVIEW-PACKAGE.md](H09-REVIEW-PACKAGE.md) | Each part recorded with date and evidence; every route marked tested, pending or unclaimed; only documented unclaimed routes stay pending (M4 exit) | **Not started.** D-U02 decided 13 December 2026 (generic hosts unclaimed; Claude app upload in the Part A session). Recommended after R1 and R2 corrections land (section 3) | R1, R2 corrections (recommended); Part B reviewer named |
| R4 | **Host and platform checks** (C10; C02 to C04) | Host checks: maintainer, in a host. Platform jobs: implementer (automated) | Host checks: per-scenario transcripts on fixtures from `tools/host_fixtures.py`, pass or fail per line of each `EXPECTED.md`, with host, version, model and date (H-09 Part D). Platform: CI logs | Host: every fixture and check in H-09 Part D recorded, deviations explained. Platform: macOS and Windows (MSYS2) loopback evidence recorded; native Windows TLS documented as unclaimed (D-U26W) | Host checks **Not started** (fixtures built and tested). Platform evidence **Recorded**: macOS run 48968137491; Windows MSYS2 run 48975470223; Schannel unclaimed | R1, R2 corrections (recommended) |
| R5 | **NFR-04 independent re-time** (C11) | Open review (D-REVIEW): anyone other than the implementer, via the timing issue form | Five unedited JSON outputs of `tools/nfr04_timing.py` at a named commit, with the three file hashes and the environment record. See [NFR04-RETIMING-PLAN.md](NFR04-RETIMING-PLAN.md) | Calculation fixed in the plan: legacy headline median ratio at most 1.50 on that machine, or a documented investigation; `json-v2` reported and investigated if above 1.50; spread reported | **Ready to start.** Plan fixed before measurement; internal timings only (1.31x to 1.35x legacy), not independent | Measurer confirmed. A later scanner change needs its own re-time |
| R6 | **Independent qualified security review (Q)** (M05; release gate 8) | An independent qualified reviewer who states a qualification and independence (D-SEC); not yet identified. Open gap | A review record naming the reviewer, qualification, independence, scope, the reviewed commit and findings | Review performed on the final release candidate; findings resolved or accepted by the maintainer; kept separate from internal testing and CI | **Not started.** Reviewer to be identified before the final candidate | Final candidate (R1 to R4 done, release gates 1 to 7) |
| R7 | **`contract-v1.0` tag** (M01) | Maintainer | The annotated tag `contract-v1.0` on `a599bbf`, pushed | Tag exists on `a599bbf`; schemas, the 92 examples and the truth table unchanged since `a599bbf` | **Ready to start.** Not created. This session's git proxy refuses tag pushes (HTTP 403, 13 December 2026), so the maintainer pushes it ([MAINTAINER-ACTIONS.md](MAINTAINER-ACTIONS.md)). `docs/spec/schemas` unchanged since `a599bbf`, which is now on `main` through #4 | None |
| R8 | **Required merges** (M02, M03) | Maintainer | Branch protection or ruleset on `main`; merge commits for #4, #5, #6, then #7 | #4, #5, #6 merged in order with merge commits, each after its recorded review at the merged head; #7 merged only after M4 is accepted and R7 exists; no rebase or squash | #4 to #6: **Recorded.** Merged on 13 December 2026, in order, with merge commits at their approved heads (#4 `168ba83`, #5 `b2a8bd0`, #6 `d9935ea`), on the maintainer's instruction and before the ruleset (M02), which this session cannot create (HTTP 403). #7: **Blocked** on M4 acceptance and R7; #4's approval does not authorise merging #7 | For #7: M4 acceptance and R7; M02 recommended first |

## 2. Recorded implementation reviews (C01)

These are recorded GitHub reviews by Haboque. They are implementation reviews, not security certification or independent qualified security review.

GitHub review state (Approved, Commented) is shown separately from the technical outcome written in the review.

| PR | Review | Head | GitHub state | Technical outcome | Date (UTC) |
| --- | --- | --- | --- | --- | --- |
| #4 M1 | 6313071687 | `4b868b9` | Commented | Accept with conditions: tag before the M4 merge; keep merge-forward order | 2026-12-12 13:26 |
| #4 M1 | [6317933597](https://github.com/reka-labs/quantum-preflight/pull/4#pullrequestreview-6317933597) | `4b868b9a566c67cc2475821708b9e2e1900107fa` (current head) | **Approved** | M1 approval, for #4 only. Conditions retained, in order: (1) annotated `contract-v1.0` tag on `a599bbf` before the M4 merge; (2) merge #4, #5, #6 in order with merge commits, retargeting each to `main` and using `--match-head-commit`; #7 only after M4 is separately accepted. Not M4 acceptance; not a security certification; no tag or merge performed | 2026-12-13 04:57 |
| #5 M2 | 6313071811 | `d705d72` (current head) | Approved | Accept | 2026-12-12 13:26 |
| #6 M3 | 6313071913 | `d84a056` (current head) | Approved | Accept | 2026-12-12 13:26 |
| #7 IG/M4 | 6313072032 | `956b7b9` (superseded) | Commented | IG: accept. M4: not accepted. Item 2e: changes required for D-JDK21 | 2026-12-12 13:26 |
| #7 IG/M4 | [6317236716](https://github.com/reka-labs/quantum-preflight/pull/7#pullrequestreview-6317236716) | `b551e75` | Commented (not an approval) | See below. M4: not accepted | 2026-12-13 03:08 |

**Current #7 review.** Review [6317236716](https://github.com/reka-labs/quantum-preflight/pull/7#pullrequestreview-6317236716), GitHub state Commented (a review comment, not an approval), at `b551e757ed8abfff3d760aa95ace6c200c3c1222`, 2026-12-13 03:08 UTC:

| Scope | Outcome |
| --- | --- |
| IG | Accept |
| D-JDK21 (`46ff9b2`, `ee091f1`) | Accept. Accepts the correction and its evidence; does not complete the H-04 item review |
| H-04 handoff (`781fcf5`, `c1dcc57`) | Accept. All 233 verdicts remain unfilled |
| Phase 07 register and readiness pack (`b551e75`) | Accept |
| M4 | **Not accepted.** The review states it is not an M4 approval |

Every commit up to `b551e75` on #7 is covered by a recorded review. The documentation commit that synchronises these records with review 6317236716 came after it and has no recorded review.

## 3. Completion order

Items in the same stage can run in parallel.

| Stage | Work | Why here |
| --- | --- | --- |
| 0 | Open the reviews to contributors (D-REVIEW, issue forms) and seek an independent security reviewer (D-SEC). (D-QA10 and D-U02 decided 13 December 2026; the IG review on #7 is recorded: review 6317236716 at `b551e75`.) | Nothing else in stages 2 to 5 can start without people and decisions |
| 1 | Branch protection on `main` (M02); `contract-v1.0` tag (R7). Exact steps: [MAINTAINER-ACTIONS.md](MAINTAINER-ACTIONS.md). #4 approval 6317933597 recorded; its conditions are this tag and the stage 2 order | Branch protection precedes the first merge; the tag has no dependency and is required before the M4 merge |
| 2 | **Done 13 December 2026** (#4 `168ba83`, #5 `b2a8bd0`, #6 `d9935ea`). Merge #4, then #5, then #6 with merge commits (R8). Confirm each PR's base is `main` before merging; a stacked PR is retargeted automatically only when its base branch is deleted | Closes M1 to M3; approvals are recorded at these heads. Condition 2 of #4 approval 6317933597: retarget each to `main` and merge with `--match-head-commit` |
| 3 | H-08 (R2) first, then or alongside H-04 (R1); NFR-04 re-time (R5) at any point | H-08 is the M4 entry condition. NFR-04 is independent of the others, but must be repeated after any scanner change |
| 4 | Corrections from R1 and R2: reviewed commits, checklist and handoff regenerated, review recorded on #7 | Guidance and registry must be final before the package is installed and tested |
| 5 | H-09 Parts A to E (R3) and host checks (R4) on the package built after stage 4 | The install-and-load record names the package checksum; testing an earlier package would need a repeat |
| 6 | M4 acceptance review on #7 at its final head, with C05 to C10, C19 and C21 recorded; then merge #7 (R8) | M4 exit conditions; R7 must already exist |
| 7 | Release conditions C15 to C18 and C20 (QA-12 last), NFR-06 and NFR-08, release gates 1 to 7 (M04) | Phase 10 release gates |
| 8 | Q review (R6) on the final release candidate; then the maintainer's release decision | Gate 8 must review what is released |

## 4. What this register does not claim

- That Quantum Preflight is quantum-safe, certified or independently security-reviewed.
- That any human or independent review in section 1 has taken place.
- That runtime scenarios or CI replace H-04, H-08, H-09, the host checks, the NFR-04 re-time or the Q review.
- That D-JDK21's tested Temurin and Ubuntu results hold for every JDK 17 or 21 build, or that JDK 17 or 21 has JSSE hybrid TLS.
