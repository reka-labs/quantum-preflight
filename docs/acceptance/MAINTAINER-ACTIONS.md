# Maintainer actions: exact steps

Prepared with AI assistance on 13 December 2026. This document covers the actions that only the maintainer can take: the tag, the ruleset, the merges and the maintainer's H-09 session. It also says which people to send which package. Nothing here has been done. Each step says how to check it. The order follows [REGISTER.md](REGISTER.md) section 3.

## 1. `contract-v1.0` tag (M01, R7)

The target is `a599bbfff95fd2fa2c214c5eab6fd2f7ca21463b`. `docs/spec/schemas` is unchanged since that commit on every branch (checked 13 December 2026). The commit is on `impl/m1-baseline` and is not yet on `main`; it reaches `main` when #4 merges.

```sh
git fetch origin
git tag -a contract-v1.0 a599bbfff95fd2fa2c214c5eab6fd2f7ca21463b -m "Quantum Preflight shared contract v1.0"
git push origin contract-v1.0
git rev-parse 'contract-v1.0^{commit}'   # expect a599bbfff95fd2fa2c214c5eab6fd2f7ca21463b
```

Annotated tags cannot be changed in place. If the tag is wrong, delete it (`git push origin :refs/tags/contract-v1.0`) before anyone relies on it, and record why.

## 2. Ruleset on `main` (M02)

**Recommended settings:**
- one approving review;
- the 12 CI checks that run on all of #4 to #7;
- merge commits only (D-MERGE);
- no force-push and no deletion;
- no bypass actors.

The status-check policy is not strict. Strict mode would make each branch merge `main` in before merging, which adds commits the reviews did not see.

The `TLS loopback` and runtime jobs are not on the list: #4 and #5 do not have them. They still run on #6 and #7, and on later pull requests.

Run this with an account that administers the repository:

```sh
cat > /tmp/qp-main-ruleset.json <<'JSON'
{
  "name": "main: reviewed merge commits",
  "target": "branch",
  "enforcement": "active",
  "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
  "rules": [
    {"type": "deletion"},
    {"type": "non_fast_forward"},
    {"type": "pull_request", "parameters": {
      "allowed_merge_methods": ["merge"],
      "dismiss_stale_reviews_on_push": true,
      "require_code_owner_review": false,
      "require_last_push_approval": false,
      "required_approving_review_count": 1,
      "required_review_thread_resolution": false}},
    {"type": "required_status_checks", "parameters": {
      "strict_required_status_checks_policy": false,
      "required_status_checks": [
        {"context": "baseline macos-15 py3.13"},
        {"context": "baseline macos-15 py3.9"},
        {"context": "baseline ubuntu (container) py3.9"},
        {"context": "baseline ubuntu-24.04 py3.11"},
        {"context": "baseline ubuntu-24.04 py3.13"},
        {"context": "baseline windows-2025 py3.13"},
        {"context": "baseline windows-2025 py3.9"},
        {"context": "offline (no network)"},
        {"context": "shared contract (schemas and semantic rules)"},
        {"context": "shell macos-15"},
        {"context": "shell ubuntu-24.04"},
        {"context": "shell windows-2025"}]}}
  ]
}
JSON
gh api -X POST repos/reka-labs/quantum-preflight/rulesets --input /tmp/qp-main-ruleset.json
gh api repos/reka-labs/quantum-preflight/rulesets --jq '.[] | "\(.id) \(.name) \(.enforcement)"'
```

The same settings can be made in the web interface under Settings, then Rules, then Rulesets.

**Approvals.** The pull request author cannot approve their own pull request. #4 (review 6317933597, 13 December 2026), #5 and #6 have GitHub approvals at their current heads. Both #7 reviews have the state "Commented" and do not count as approvals; #7 also needs M4 acceptance.

## 3. Merges #4, #5, #6 (M03)

**Done 13 December 2026** on the maintainer's instruction, before sections 1 and 2, which this session cannot perform: #4 `168ba83`, #5 `b2a8bd0`, #6 `d9935ea`, each at its approved head, through the REST merge endpoint with the head SHA pinned. #7 retargeted to `main`. The steps below are kept for the record.

Prerequisites:
- sections 1 and 2 are done;
- #4 has an approving review (recorded: 6317933597);
- each head below is still the reviewed head.

`delete_branch_on_merge` is off, so GitHub does not retarget the stacked pull requests. Retarget each one to `main` before merging it. `--match-head-commit` makes the merge fail if the head has moved since review.

```sh
R=reka-labs/quantum-preflight
gh pr merge 4 -R $R --merge --match-head-commit 4b868b9a566c67cc2475821708b9e2e1900107fa
gh pr edit 5 -R $R --base main
gh pr merge 5 -R $R --merge --match-head-commit d705d722283f7a75b9fbe51d1380c7b795bc9025
gh pr edit 6 -R $R --base main
gh pr merge 6 -R $R --merge --match-head-commit d84a056ff429841d5acad5bbbd9d91e73e796a8d
gh pr edit 7 -R $R --base main      # retarget only; #7 is not merged until M4 is accepted
git fetch origin && git merge-base --is-ancestor a599bbfff95fd2fa2c214c5eab6fd2f7ca21463b origin/main && echo "contract commit on main"
```

**Check after each merge:**
- `main` has a new merge commit;
- the PR shows "merged";
- the next PR's diff against `main` contains only its own milestone.

Do not merge #7 until M4 is accepted (REGISTER R8).

## 4. Maintainer's H-09 session (R3, R4)

Do this after the H-08 and H-04 corrections land (REGISTER stage 5), in one authenticated host session, following [H09-REVIEW-PACKAGE.md](H09-REVIEW-PACKAGE.md):

1. **Part A.** Run `python3 tools/package_skill.py`, record the SHA-256, then install, load and invoke once. Record the date, host version, OS and transcript.
2. **Claude app ZIP upload (D-U02).** Upload the same ZIP in the Claude app and invoke it once. Record the date, the ZIP SHA-256 and the result. If it is not done, the route stays pending and unclaimed.
3. **Part C.** Record a transcript with tools denied.
4. **Part D.** Run the host checks on fixtures from `python3 tools/host_fixtures.py OUTDIR`, recording pass or fail per line of each `EXPECTED.md`.
5. **Part E.** Update the route matrix:
   - Claude Code plugin and manual copy: tested, with the evidence from Parts A to D;
   - Claude app ZIP: tested or unclaimed;
   - generic Agent Skills hosts: unclaimed (D-U02).

## 5. Reviews: open review and the remaining gaps

Under D-REVIEW, the reviews below are open to anyone who did not author the material, through the issue forms in `.github/ISSUE_TEMPLATE/`; a maintainer checks each cited source or output before recording it. C18 and the security review stay qualified reviews (D-SEC).

| Item | Material | Who |
| --- | --- | --- |
| H-08 (R2) | [H08-REVIEW-PACKAGE.md](H08-REVIEW-PACKAGE.md) and `skills/quantum-preflight/references/policy-registry.json` | Open review: any contributor who did not author the registry |
| H-04 (R1) | [H04-HANDOFF.md](H04-HANDOFF.md) and [H04-REVIEW-PACKAGE.md](H04-REVIEW-PACKAGE.md) | Open review: any contributor who did not author the guidance |
| H-09 Part B (R3) | The README only, and the fixture `u04-existing-app` | Open review: anyone new to the project |
| NFR-04 (R5) | [NFR04-RETIMING-PLAN.md](NFR04-RETIMING-PLAN.md) | Open review: anyone other than the implementer, on their own machine |
| C18 (D-QA10) | A C3 change to a sample application, with its evidence records | A qualified person independent of the maker |
| Q review (R6) | The final release candidate, when it exists | An independent qualified security reviewer, identified before the final candidate |

## 6. Public preview (D-PREVIEW)

**State on 14 December 2026:**
- **Preview branch:** `preview` is at `7ef5d879d4f9e78cd195dcbc2f862d2e31391485`. CI passed (17 of 17) and CodeQL ran.
- **Install check:** installing from GitHub with `reka-labs/quantum-preflight#preview` was checked in a throwaway configuration. The transcript is in [preview-install-2026-12-14.txt](../evidence/acceptance/preview-install-2026-12-14.txt). This is not the H-09 host session.

**Maintainer switches, none of which this session can make:**

| Step | How | Why |
| --- | --- | --- |
| Turn on private vulnerability reporting | Settings, then Security, then "Private vulnerability reporting" | `SECURITY.md` points to it; it is off |
| Open the README pull request for `main` | Open a PR from `docs/preview-notice` into `main` (README only) and merge it after review | Visitors land on `main`, whose README still describes the foundation stage |
| Create the issue labels | `review`, `H-04`, `H-08`, `first-time-use`, `NFR-04` | The issue forms apply them; GitHub skips labels that do not exist |
| Read the CodeQL results | Security, then Code scanning | This session cannot read code-scanning alerts |
| Optional: list in Anthropic's plugin directory | Claude Code documentation, "Submit to Anthropic's directory" | Wider reach; the directory runs its own safety scan and policy review |

**Updating the preview:**
1. Push to `impl/ig-m4`.
2. Wait for CI to pass.
3. Move `preview` to that commit (fast-forward only): `git push origin impl/ig-m4:preview`.

Raise `version` in `.claude-plugin/plugin.json` and `marketplace.json` (for example `2.0.0-preview.2`) whenever the skill's files change. Installed users only receive an update when the version changes.

