# Completing full-list coverage (2026-12-01 to 2026-12-04)
- G2: k=6 off=0, 1 s cap, 285,059 undecided machines with extent < 1000: 435 halts (0.153%), 79.2 core-h. Halt sizes: 1e8:235, 1e9:10, 1e10:70, 1e11:43, 1e12:3, 1e13:50, 1e14:24.
- F2b: k=4, 0.3 s cap on the 35,566 undecided machines F2 had not covered: 0 decided, 2.9 core-h.
- S3b: k=4, 0.3 s on the 8,307 band-C machines S3 never reached: 0 decided, 0.7 core-h.
- Verification (V_G2_k6o2, k=6 off=2): 434 of 435 agree on status, steps, cell; machine 25603 timed out there and at k=4/5, k=6 off 0 (rerun)/1/4, but k=6 off=3 gave the identical 476125196381034 steps, cell B2.
- Totals after all sweeps: 5,939 decided (5,934 H, 5 N); 383,564 remain.
