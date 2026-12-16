# Attached inductive deciders (supplied by the user, session 8)

`inductive_all.py` is kept byte-for-byte as supplied. It bundles ~15 research variants of run-length affine
induction with separate checkers, plus a small embedded C++ frontier sampler.

## Running it here
It needs SymPy, which the session container could not install. `sympy_shim/sympy.py` is a **stand-in, not SymPy**:
only exact polynomials in the two symbols its checkers use. With real SymPy installed, do not use the shim.

    PYTHONPATH=sympy_shim python3 inductive_all.py --list sample.txt --out out.jsonl --method default

## Measured here (300 / 2,000 random holdouts left after P1)
| run | decided | time |
|---|---|---|
| `default` (affine, nested, frontier), 300 | 7 | 35 s |
| `all`, 300 | 8 | 254 s |
| `default`, 2,000 | 42 (2.1%) | 238 s |
| `tools/bbx/rulep.cpp`, frozen R1 setting, same 2,000 | 81 (4.05%) | ~107 CPU-s |

On those 2,000, every machine `default` decided was also decided by `rulep`.

## What is in it, and what has been taken over
| module(s) | idea | status in `rulep.cpp` |
|---|---|---|
| affine_far_pilot, affine34, frontier_search, deep_search | frontier records -> periodic affine phases, inner jumps | subsumed by rules + closure; frontier anchoring adopted (`--front=1`) |
| iterative_affine, nested_affine, nested_affine_growth, affine_extended, phase_nested | online rule acceleration, nested / finite nested induction | generalised: rules may use earlier rules to any depth. Growth maps `n -> g*n+h` covered by multi-variable closure |
| box_induction | orthant closure | adopted (closure certificate) |
| block_model / block_ops / block_rules / block_nested | aligned 2- and 3-block machines (no checker, "experimental") | adopted for k = 1..12, with a checker |
| interior | residue classes of the phase index (moduli 1,2,3) | only partly: a repair loop was tried and gained nothing |
| transfer_affine / make_transfer_bank | reuse a proof on machines that differ only in unread instructions | adopted: `tools/bbx/transfer_rulep.py` |

## Still worth mining
* `transfer` applied to the **L1 (FAR) and P1 (SIP) certificates**, not only the R1 ones.
* `interior.py`'s explicit residue partition with *m* chained phase proofs (not the same as coarsening a step).
* Its `halt_check` / replay checkers are useful as a second, unrelated check for affine-style certificates.
