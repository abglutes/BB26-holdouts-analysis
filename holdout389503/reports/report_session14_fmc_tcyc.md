# Session 14: block macro with generalised translated-cycler detection (`M1_fmc_tcyc`)

Status: **COMPLETE** (2026-12-27 to 2026-12-31). One frozen setting over all 283,462 open machines.
**1,577 decided (0.556%): 725 halting, 852 proved non-halting. 281,885 remain.**
Cumulative: **107,618 decided** (8,924 H, 98,694 N) = 27.63% of 389,503.

## 1. Aim
Teach the block-macro simulator to recognise cyclers and translated cyclers, then run one setting over every open
machine, deciding as much as possible per hour and reaching further than the earlier block-macro stages, so that new
halts turn up as well. Budget 150 h.

## 2. Method (`tools/bbx/fmc.cpp`)
The fast block machine (k cells per block, run-length tape, chain steps, 4 machines interleaved per thread) with:
* **Blank events.** When the head is about to enter a side on which everything is blank, compare with a snapshot taken
  at an earlier such event: same state and direction, and the same blocks behind the head as deep as the head went back
  in between. A shift of any number of blocks (including zero) is then a (translated) cycle. A match is rejected if the
  blank edge has moved back towards the data (see section 6).
* This needs no relation between the block size and the period or shift: the run is compared where the block machine
  sees it, and the certificate records micro steps t1, t2 and the shift D in cells.
* Blank runaways, in-place cyclers (whole-tape probe) and loops inside one block.
* Detection runs only in the last 3/4 of the move budget (a cycle never stops once begun), costing about 10-15%.

Engine speed-ups tried before the sweep gave nothing worth having over the existing `fastmacro`.

## 3. Setting (never changed; one bug fix, section 6)
`fmc --k=8 --off=0 --cap=3.5e8 --det=0.75 --win=4096`; input = the 283,462 open ids shuffled with
`random.Random(20261227)`; 71 chunks of 4,000. Driver `tools/bbx/drive_M1.sh` (or `run_M1.sh`), fold-in
`tools/bbx/build_M1.py`. See `sweeps/M1_fmc_tcyc/SETTING.txt`.

## 4. Results
* Halting steps: 2.2e9 to **2.22e16**, median 1.7e14. 277 exceed 1e15 (all earlier sweeps together had 291) and 17
  exceed 8e15, past the longest block-macro halt of F1-G (7.97e15). Hash-life (H1) has found far longer ones.
* 9 of the halts are of machines with 2+ undefined transitions.
* Non-halting by type: translated cycler right 440, left 410, in-place cycler 1, blank runaway 1.
* Certificates: first snapshot t1 up to 3.1e15; period median 8.6e7, max 6.3e13; shift median 2,168 cells, max 2.4e7.
  568 of the 852 have t1 beyond 2.2e9 steps, the reach of the direct sweep D5.
* Undecided: 281,855 hit the move cap, 30 the tape limit. 46,346 of them were simulated beyond 1e15 steps, but the
  median is only 3.7e9, so M1 does **not** raise the uniform floor of 2.2e9 (D5).
* Cost: about 104 h wall on 2 cores (~208 core-h), ~15 decisions per wall hour, ~7.6 per core-hour.

## 5. Checks before the sweep
* 1,461 known cyclers: found again (1,460 at k=10, one at k=6); exact period and preperiod matched on a 200 sample
  (prototype).
* 8,199 known halters: none claimed non-halting; halting steps agreed at k=8.
* 166,793 proofs on random machines all passed the checker; the checker rejected 9 altered certificates.

## 6. One false certificate, caught and fixed
Chunk 009 stopped on machine 362203: `verify_tcyc` rejected its certificate, and plain step-by-step simulation
confirmed it was false (40 cells differ). The finder had accepted a match when the blank edge had retreated towards the
data, where comparing only the revisited blocks proves nothing. The finder now rejects such matches. All 108
certificates of chunks 000-008 had passed the checker and the fixed binary reproduces them identically; only 362203 was
re-run. The same flaw is in the earlier pilot program `cycmacro.cpp` (not in this repo): do not use its proofs unchecked.

## 7. Verification
* **Non-halting:** all 852 certificates re-checked by `tools/bbx/verify_tcyc.cpp`, which shares no code with the finder
  (own parser and simulator, block size 8 with no offset): 852/852 OK
  (`verification/M1_certificates_check.tsv.gz`).
* **Halting:** all 725 reproduced by the reference engine `bbx macro` with the same step count and undefined cell, in a
  different block setting (`verification/M1_halts_reference_engine.tsv.gz`). 18 had not finished in the driver's
  100 s limit and were re-run with a longer one (17 at k=8 off=4, 1 at k=12 off=0;
  `verification/M1_halts_recheck_log.tsv`).
* Coverage: 283,462 distinct result ids = the open set; no overlap with earlier decisions (asserted by `build_M1.py`).
* Not formally verified; finder and checker share an author.

## 8. Observations
* The translated-cycle detector is a new source of proofs on this list: every one of these 852 machines had survived
  L1-L3, the rule provers and certificate variation.
* k=8 is one choice. Other block sizes reach different machines, as earlier block-macro stages showed, so a second
  block size over the leftovers is the obvious next pilot (not run).
