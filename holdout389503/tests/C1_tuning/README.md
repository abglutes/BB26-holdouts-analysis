# C1_cfar tuning and validation data (session 13)
s1..s4: pilots (hits_p*.tsv.gz = every valid variant found, log_p*.txt = per-family calls/hits/cpu); v1: end-to-end validation of the frozen binary on 2,000 shuffled leftovers;
halters/: the frozen setting on 1,000 known halting machines (0 claimed N); gen2/: second-generation pilot (150 new DFAs, 30,000 remaining machines, 3 hits, NOT counted as decided);
train1_transfer_all_pairs.tsv.gz: all valid (pool entry:frame:size) pairs for 400 L1-decided machines; xcheck.cpp (kernel vs lfar verify), prof3.cpp (cycle profile), train.cpp, hs.py (summary helper), bench_off*.log (first transfer benchmark).
Pilot families and arguments are listed in reports/report_session13_cfar.md section 3. Hit files are verify_lfar.py-compatible certificate rows.
