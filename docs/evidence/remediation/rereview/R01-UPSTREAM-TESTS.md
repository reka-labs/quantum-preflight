# R01 re-review: upstream test integrity, branch by branch

Prepared with AI assistance on 12 December 2026.

## The discrepancy

The re-review found that `assertion-manifest.json` lists 49 test methods, 106 assertion calls and an empty `adaptations` array. It also found that both upstream test files are identical to the pinned upstream. Yet the remediation record spoke of three adapted upstream test methods.

Both statements were true, but of different branches. The earlier record did not say which branch each applied to. This document says so, with the evidence.

## How it was checked

1. Fetched the pinned commit `DrCintas/quantum-safe@bd93c57fecb2bd0a4181de4b7aac7b51099eb0bc` with git, into an empty repository.
2. Compared the git blob IDs of `tests/test_pqc_scan.py` and `tests/test_skill_package.py` there with each branch head.
3. Diffed the two files on `impl/ig-m4` against the pinned commit.
4. Compared each branch's `docs/evidence/m1/assertion-manifest.json` with those results.

## Result

| Branch | `tests/test_pqc_scan.py` blob | `tests/test_skill_package.py` blob | Same as pinned upstream | `adaptations` |
| --- | --- | --- | --- | --- |
| pinned upstream bd93c57 | `9800b34` | `43dae10` | | |
| `impl/m1-baseline` | `9800b34` | `43dae10` | Yes, byte-identical | empty |
| `impl/m2-scanner` | `9800b34` | `43dae10` | Yes, byte-identical | empty |
| `impl/m3-probe` | `9800b34` | `43dae10` | Yes, byte-identical | empty |
| `impl/ig-m4` | `b58c9ca` | `19ee0c1` | No | three methods |

On every branch the upstream inventory is unchanged: 49 methods and 106 assertion calls.

## The three adaptations on `impl/ig-m4`

They were made in e2c7cc1 and e634326 (WP4.1 and WP4.6, before review 6294782830). Each is recorded in `assertion-manifest.json` with its after-state.

| Suite | Method | Change | Assertion calls, upstream then now | Upstream source hash | Current source hash |
| --- | --- | --- | --- | --- | --- |
| `test_skill_package` | `test_long_reference_files_have_contents` | Skips non-Markdown files before the unchanged `assertIn` (JSON policy registry, WP4.1) | 1, 1 | `bf4fc48e2c67` | `6fea3594b3d0` |
| `test_skill_package` | `test_plugin_manifests` | Two expected name literals become `quantum-preflight`; version check unchanged (WP4.6) | 3, 3 | `f4b4ad404d13` | `53ec9d708c0a` |
| `test_pqc_scan` | `test_self_scan_is_quiet` | Scanned directory follows the renamed package; assertion unchanged (WP4.6) | 1, 1 | `ef1a8cc645fa` | `539a9c5b3d3f` |

Three module-level lines also change. These are the docstring path, `sys.path.insert`, and `SKILL_DIR`. They are path setup outside any test method, and the manifest records them in its `path_setup` field.

No upstream assertion was removed or weakened on any branch.

## What R01 changed

- **83352f1 (M1, first remediation).** Added `AssertionManifest.test_adapted_methods_match_their_recorded_state`. It pins any adapted method to its recorded after-state, meaning its source hash and assertion calls. On M1 to M3 there is nothing for it to pin. The first remediation record says a mutation that weakened `test_self_scan_is_quiet` failed the check. That method is adapted only on `impl/ig-m4`, so this guard could only have caught the mutation there. On M1 to M3, an edit to that method is caught by the older unchanged-method check instead.
- **This re-review (M1, merged forward).** The guard now requires the `adaptations` array to list exactly the methods whose source differs from the pinned upstream. A record for a method that matches the upstream fails, as does an unrecorded change. A record therefore cannot be added to make the evidence agree with a statement.

## Corrections made

- `REMEDIATION.md` now says the three adaptations exist only on `impl/ig-m4`, and that M1 to M3 carry the unchanged upstream tests.
- `M1-EVIDENCE.md` on `impl/m1-baseline` keeps its statement that no upstream file or assertion is changed, and adds a re-review note. On `impl/ig-m4`, the review-status line no longer implies that adapted methods exist on M1.
