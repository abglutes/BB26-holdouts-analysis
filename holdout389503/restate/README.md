# Pipeline restatement: fixed-cap re-run (complete, 2026-12-26)
Raw data behind stages F1, F2, F5 and G. See `../reports/report_restatement.md`.
- Drivers: `tools/audit/restate_run.py`, `tools/audit/runcap_rerun.py`; fold-in: `tools/run_scripts/build_restate.py`; check: `tools/audit/check_restate.py`.
- `P??/Q??.tsv.gz` rows: stage k, id, status, steps, iterations, info. P = machines already decided before the re-run, Q = holdouts.
- `Q??.verify.tsv.gz`: the second-configuration run for every new halt.
- `runcap.tsv.gz`: machines that hit the engine's tape limit (1e6 runs), re-run with 1e8; these rows replace the ones above.
- G3's rows for holdouts (k=6, 2.2e8) are in `../sweeps/history/G3_k6_2p2e8/`.
- `static_flags.tsv.gz`: for proven non-halters, whether the block engine can ever output N at k=3/4/6 (0 = impossible).
