# Holdout #46 — `1RB3LB---4LA5LB3LA_2LA3LB4RB0RB0RA5LA`

Halt cell **A2** (A reads 2). Table: A0=1RB A1=3LB A2=--- A3=4LA A4=5LB A5=3LA; B0=2LA B1=3LB B2=4RB B3=0RB B4=0RA B5=5LA. List line 46 = file line 49. A2 is written only by B0 (`2LA`).
Status **undecided, validated-simulation**. Session 2026-11-09.

## Observations
* fastsim == naive at 2e7. No halt to 1e11 steps: width 288096, left/right records 288078/17 (right side frozen at cell 17), width exponent 0.504.
* t/w^2 at left records: 1.238 (w=11266), 1.222, 1.216, 1.213 ... 1.2064 (w=146446): converging slowly, no exact law found.
* Left record tapes are `[A:0] 2 w` with w a nested word over {2,3,5} (repeats of `352`, `3332`, ... e.g. at t=2154: `333233233233355233323325233325235552`); decode finds no number reading (tails use >2 symbols).
* Records come in consecutive pairs (-13@281,-14@282, ...).

## Not established
Everything: no macro rules, no exact record times, no proof. Class BC tentative.

## Next
Turning-point trace of the nested word; try differencing t(w) against a quadratic with periodic correction; tower check on the frozen side before trusting the exponent.
