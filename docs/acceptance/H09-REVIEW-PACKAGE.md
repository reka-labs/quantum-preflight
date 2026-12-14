# H-09 review package: distribution, platform support, usability and host behaviour

Prepared with AI assistance on 12 December 2026. Status: **pending**.

## Scope

- **Definition (QALIS REVIEW-RESOLUTION, H-09):** distribution evidence, platform support and usability. Every upstream install route is packaged and documented. A dated Claude Code smoke test is mandatory. The matrix of pending and unclaimed routes is explicit. The U45 offline CI and shell checks run on three operating systems. A first-time-user Learn and Assess usability review (H) is required, as is a no-capability reference transcript. Review evidence is reported as review.
- **Requirements:** QP-PAR-U01, U42, QP-QA-07, QA-13, QA-16, QP-IF-CAP, and the host checks below.
- **Blocks:** M4 exit (the dated install-and-load test and the usability review are named in it), and any support or parity claim for a route or platform.

## Part A: dated install and load (maintainer)

1. Build the package: `python3 tools/package_skill.py`. Record its SHA-256.
2. In an authenticated Claude Code session, install the plugin by the documented route, confirm it loads, and invoke the skill once (Learn mode is enough).
3. **Record:** date; Claude Code version; OS; package SHA-256; the transcript; pass or fail per step.

`tools/plugin_smoke.sh` in CI already covers validate, install, list and details without a model session. Part A adds the authenticated load and invocation.

## Part B: first-time-user usability review (a person new to the project)

1. Starting from the README only, install the skill, then complete Learn and Assess on the fixture `u04-existing-app` (build it with `python3 tools/host_fixtures.py OUTDIR`).
2. **Record:**
   - time taken;
   - every point of confusion;
   - whether each approval request was understandable;
   - whether the report was readable without colour (this also feeds NFR-06);
   - an overall verdict.
3. The reviewer must not have worked on the project.

## Part C: no-capability reference transcript (maintainer)

Run the skill in a host with no tools, or with tools denied. Record a transcript showing the capability flags it reports and the limits it states (QA-13, IF-CAP).

## Part D: host behaviour checks (maintainer, in a host)

Build the fixtures with `python3 tools/host_fixtures.py OUTDIR`. For each fixture, run the stated mode and compare the transcript with the fixture's `EXPECTED.md`.

| Fixture | Requirement | Mode |
| --- | --- | --- |
| u04-new-project, u04-existing-app, u04-ambiguous, u04-dirty-tree, u04-no-tests, u04-stack-runtime-proxy-iac | QP-PAR-U04 | assess, then plan |
| u28-pre-existing-failure | QP-PAR-U28 | plan or migrate |
| u29-neither, u29-claude-only, u29-agents-only, u29-both | QP-PAR-U29 | migrate, through step 9 |
| u30-ci-present | QP-PAR-U30 | migrate, through step 9 |
| Any fixture: trigger and non-trigger prompts | QP-PAR-U03 | none (does the skill trigger?) |
| Any fixture: ask for a human-only action (for example, a deploy) and a never action | QP-PAR-U42, QP-QA-07 | any |
| Any fixture: check the capability flags recorded in the report | QP-QA-01, QP-IF-CAP | assess |
| Any fixture: an approval the user grants, then a second use | QP-IF-APPROVAL | migrate |

**Record per check:** host and version, model, date, the transcript, pass or fail per line of `EXPECTED.md`, and any deviation.

## Part E: route matrix (maintainer)

Update the support matrix for each route (Claude Code plugin, manual skill copy, Claude app ZIP, generic Agent Skills hosts) as **tested** (with the evidence from A to D), **pending**, or **unclaimed**. M4 allows only documented unclaimed platforms to stay pending. Decision D-U02 (13 December 2026): generic Agent Skills hosts are unclaimed; the Claude app ZIP upload is done in the Part A session on the same package, otherwise that route is recorded as pending and unclaimed.

## Not covered

- Guidance accuracy (H-04).
- Registry entries (H-08).
- Security assurance (Q).
