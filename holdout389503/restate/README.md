# Pipeline restatement: fixed-cap re-run (in progress)
Checkpoints only. Repo totals and per-sweep lists do **not** include anything from here until every block is complete.
Driver: `tools/audit/restate_run.py`. Each `P*/Q*.tsv.gz` row: stage k, id, status, steps, iterations, info.
`static_flags.tsv.gz`: for proven non-halters, whether the block engine can ever output N at k=3/4/6 (0 = impossible).
