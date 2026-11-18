# Holdout #56 — halting proof

Machine `1RB3RB4LB2RA---5LA_2LA2RA3RB5RB3LB3LB` (A0=1RB A1=3RB A2=4LB A3=2RA A4=--- A5=5LA; B0=2LA B1=2RA B2=3RB B3=5RB B4=3LB B5=3LB).

## Theorem
Started on the blank tape in state A the machine halts: after exactly **59,637,215,168,695** steps state A reads a 4 (halt cell A4); the final tape is `2 4 5^117146 2`.

## Proof
Deterministic machine, blank start: the trajectory is a single sequence of configurations; a finite exact simulation that reaches a configuration with no applicable rule is a complete proof of halting. The simulation is reproduced by independent computations:

| computation | result |
|---|---|
| fastsim from the blank tape, 3 segments each restarted from the previous exact dump (2e13 + 2e13 + 1.9637e13 steps) | status=halt, total 59,637,215,168,695, A reads 4, tape `2 4 5^117146 2` |
| msim (non-inductive macro simulator, tools/accel), block settings (4,2) (3,1) (5,2) (2,1) (6,3) | halt at 59,637,215,168,695, same tape |
| naive one-cell C simulator (embedded in check.py): blank tape to 5e9 steps | state, head, extents and tape hash equal fastsim --at 5e9 |
| naive C simulator from the exact 6-run snapshot at step 59,636,715,168,695 (embedded in check.py: `2^1081 3 5^17522 3^96377 5^2163 2`, head B) | halts after exactly 5e8 steps, A reads 4, same final tape |

The snapshot comes from fastsim's own dump (segment 3 stopped 5e8 steps early); the check.py section 3 pins snapshot step + 5e8 = the halt step.

## Reproduce
    python3 machines/000056/proof/check.py --fastsim tools/fastsim/fastsim --msim tools/accel/msim      # ~1.5 min
    python3 machines/000056/proof/check.py --full ...                                                    # + msim x3 and a 20-min fastsim run
    python3 tools/accel/accel.py ... ; tools/accel/msim --k 4 --off 2 -n 1e30 -t 150 "1RB3RB4LB2RA---5LA_2LA2RA3RB5RB3LB3LB"

## Caveats
Not formalised in Rocq/Lean; the trust base is the simulators (fastsim, msim, the embedded C) and the machine string read from the holdout list. The whole 6e13-step run was not done cell by cell.
