# Holdout #14 — halting proof

Machine: `1RB3LA1RA1LA0LA0LA_2LA5LB4RB2RB---0RB` (A0=1RB A1=3LA A2=1RA A3=1LA A4=0LA A5=0LA; B0=2LA B1=5LB B2=4RB B3=2RB B4=--- B5=0RB).

## Theorem
Started on the blank tape in state A, the machine halts: after exactly **4,192,172,638** steps state B reads a 4 and B4 has no transition.

## Proof
The machine is deterministic and the tape is initially blank, so its trajectory is a single sequence of configurations. Simulating that sequence step by step for 4,192,172,638 steps reaches a configuration (state B, head at cell 714, scanned symbol 4) for which the table has no rule. A finite computation that exhibits the halt is a complete proof of halting; no lemma, invariant or induction is involved. The computation is reproduced by four programs that share no code:

| Engine | Time | Result |
|---|---|---|
| fastsim (accelerated block-chain engine) | 6 s | status=halt steps=4192172638 halt_read=B4, pos 714, min -56737, max 879 |
| fastsim --naive (one cell per step) | 27 s | identical |
| independent C simulator (embedded in `holdout14_proof_check.py`, earlier `symlife.c`) | ~18 s | identical, plus usage table identical to fastsim |
| pure-Python simulator | 2e6 steps only | agrees with the C simulator's state at step 2e6 (state, head, extents, scanned symbol); used as a cross-check of the C transition decoding |

## The halting event (explanatory, not part of the proof)
4 is written only by B2 (4RB); B1 (5LB) moves left and stays in B. Hence halting is equivalent to "state B reads a 2 whose right neighbour is a 1" (B2 writes 4 and steps right, B1 steps back onto the 4). In the run this context occurs for the first time at steps 4,192,172,636-638: cell 714 = 2, cell 715 = 1 (on the tape since step 4,178,013,744). Before that, B read a 2 about 465 million times with right neighbour 0 (7,724 times), 2 (67,205), 3 (232,428,166) or 5 (232,905,040), never 1.

## Reproduce
    python3 03_proofs/holdout14_proof_check.py --fastsim 04_tools_code/fastsim/fastsim [--with-naive]
    # or only fastsim:  fastsim "1RB3LA1RA1LA0LA0LA_2LA5LB4RB2RB---0RB" -n 5e9
Build fastsim with `gcc -O2 -o fastsim 04_tools_code/fastsim/fastsim.c`. The checker also works without fastsim (it compiles its own C simulator with gcc), and `--quick` runs only the 2e6-step Python/C comparison.

## Caveats
Not formalised in Rocq/Lean; the trust base is the simulation software (four independent implementations agree) and the machine string as read from the holdout list line 14.
