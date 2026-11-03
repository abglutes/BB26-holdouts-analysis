# #37 `1RB4RB0RB1LA3RB0LB_2LB3RA2LB1LA5LA---` — exact law and partial induction (verified-law)

Halt cell B5 (B reads 5). 5 is written only by B4 (`5LA`). Checker: `check.py` (271 checks).

## Family and macro rule
`F(n)` = head in A on a blank cell, then `1^n 2 2` to its right (right end frozen at cell 2; the tape grows only leftwards).
**Rule.** For n ≥ 1 the head returns to a new left extreme two cells further left as `F(n+2)`, after
`T(n) = 46·2^(n/2) − 22` steps (n even ≥ 2) or `62·2^((n−1)/2) − 22` (n odd), so `T(n+2) = 2T(n) + 22`.
Checked naive for n ≤ 24 (even), n ≤ 11 (odd).
**Orbit.** The orbit is `F(2)` at t = 26. Hence left record −n (n even ≥ 2) is first reached at `t(n) = 46·2^(n/2) − 11n − 44` with tape `[A:0] 1^n 2 2`; the right side never exceeds cell 2 (2 right records). Checked against fastsim for n = 2..50 (t up to 1.5e9) — exact.
If the rule holds for every even n the orbit never leaves the family. B5 reads a 5 written by B4 (`5LA`), and 5 does occur transiently (B4 and A5 are used ~2.5e8 times in 1.6e10 steps), so non-halting needs the invariant that B never reads that 5 -- it holds in all runs, but is not proved.

## What is proved (proof-draft level for the Pass lemma only)
Split `F(n)`: phase 1 (`a(n) = 16·2^(n/2) − 11` steps) arrives at cell −1 in A on `1^(n+2) 2 2`; then three passes (leftmost cell 1 → 4 → 3), each `P(n+1)` steps, then one step (`A3 = 1LA`). `T = a + 3P(n+1) + 1`.
**Pass lemma (m odd).** Head in A on cell 0 with `c 1^m 2 2 ρ` (ρ arbitrary): for c = 1 the head returns to cell 0 in A after `P(m) = 10·2^((m−1)/2) − 4` steps with `c → 4`, interior and ρ unchanged; c = 4 → 3 likewise; c = 3: one step, writes 1, moves left.
*Induction:* m = 1 direct (6 steps). For m ≥ 3 the run is a constant 5-event skeleton at cells 0..2 plus exactly two sub-passes at cell 2 with interior `m−2` (c = 1 then 4), so `P(m) = 2P(m−2) + 4`. The checker replays this with the sub-passes replaced by the lemma (macro jump) and matches the naive run for m ≤ 31. Even m does not restore the interior (negative check), and the odd parity is what the orbit supplies (m = n+1).

## Not established
* Phase 1 (`a(n+2) = 2a(n) + 11`, verified n ≤ 20) is **not abstracted**: its first ~a(n) steps are explicit and grow; a sub-lemma family for the right-end interplay with `2 2` is missing.
* Hence closure `F(n) → F(n+2)` for all n, and B5-never-read, are verified-law, not proved.
