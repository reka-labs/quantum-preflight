# NFR-04 independent re-timing plan

Prepared with AI assistance on 12 December 2026, **before** any independent measurement. Status: **not measured.** Nothing here claims the target is independently confirmed.

## What NFR-04 asks

The scanner should stay within 1.5 times the pinned upstream scanner, in the legacy format, on a representative synthetic tree, on the same machine. Medians and spread are reported separately for legacy and `json-v2`. A result beyond the target is investigated and justified; it is not a hard pass or fail gate (SPECIFICATION, NFR-04; AT-NFR-04 is a human-reviewed acceptance test).

Internal timings so far are 1.31x to 1.35x legacy and 1.42x to 1.46x `json-v2`. They come from five runs on a shared two-vCPU machine; see `docs/evidence/remediation/rereview/nfr04/`. They are not independent.

## Who and what counts as independent

- **Who:** a person other than the implementer, such as the implementation reviewer, on a machine the implementer does not control.
- **Harness:** run unmodified at a named commit. The measurer records the SHA-256 of `tools/nfr04_timing.py`, `qp_tests/baseline/upstream_snapshot/pqc_scan.py` and `skills/quantum-preflight/scripts/pqc_scan.py` before measuring.
- **Code under test:** the accepted scanner (decision D-NFR04). Any later optimisation, such as one `json.dumps` write, needs its own re-time.

## Measurement environment

Record all of these:
- OS and version;
- CPU model and core count;
- memory;
- power or performance mode;
- whether on battery;
- Python version (`python3 -VV`);
- other load on the machine.

The machine should be otherwise idle: no builds, browsers or virtual machines running. Use a local disk, not a network share.

## Procedure

1. Clone the repository and check out the named commit. Verify the three hashes above.
2. Run the harness five times, as separate invocations, a few minutes apart:

   ```
   python3 tools/nfr04_timing.py --rounds 15 --files 1500 --label "independent run N" > nfr04-independent-N.json
   ```

3. Keep all five JSON files unedited. Each run does the following:
   - builds one synthetic tree (the test corpus plus 1,500 generated Python modules, about 1,630 files and 8.7 MB);
   - warms up each of the three measurements twice, untimed;
   - runs 15 rounds of upstream legacy, adapted legacy and adapted `json-v2`, rotating the order each round;
   - checks every run exits 0 or 1;
   - records raw per-run timings, medians, minima, maxima and population standard deviations.

## Acceptance calculation

Fixed in advance:

1. For each run *k* and each format *f* (legacy, `json-v2`), take *r(k,f)*, the `ratio_*_median` in the run's JSON (adapted median over upstream median). Also take the paired ratio *p(k,f)*.
2. **Headline figure** for each format: the median of *r(1..5, f)*.
3. **Target:** the legacy headline is at most 1.50. `json-v2` is reported against the same 1.50.
4. **Spread, reported in all cases:** the minimum and maximum of *r(k,f)* across runs, the median of *p(k,f)*, and the share of single rounds above 1.5x (from `raw_s`).
5. **Outcome:**
   - legacy headline at most 1.50: target met on that machine;
   - legacy headline above 1.50: target not met; investigate and justify (for example, safety overhead) or optimise, then re-time;
   - `json-v2` above 1.50: reported and investigated, as NFR-04 requires.

A partial or interrupted run is discarded and repeated, not averaged in.

## What to return

- the five JSON files;
- the environment record;
- the three hashes;
- the headline and spread figures;
- the measurer's name and date.

The maintainer adds them under `docs/evidence/acceptance/nfr04-independent/` in a commit that names the measurer. Only then may NFR-04 be described as independently re-timed.
