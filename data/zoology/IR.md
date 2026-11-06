## What it is
**Irregular, chaotic, potential cryptid.** The dynamics is governed by a return map that looks like a piecewise-affine, history-dependent map (the `x' = 9x/4 + 4` branch of #1, the two-parameter map of #22, the chaotic tail of #7, #9). Some of these were once candidates for Collatz-like hardness; #14 was one and halted at step 4,192,172,638.

## How the zoo recognises it
* Any width exponent (cuberoot for #1, #22; sqrt for #7, #9, #14); record times with **no** quasi-polynomial law.
* Extreme transition concentration for the cubic ones (one transition carries more than 99.8% of the steps) is not a discriminator by itself.
* An IR label with regular records is flagged: reconsider.

## What a proof looks like
Do not aim for one. Derive the return map, iterate it to 1e7 or more returns in C, test whether halting lines of the map are ever hit, run bimodal synthetic-tape tests, and document the machine honestly as a potential cryptid. If the two-parameter map has an invariant domain (as parity did for #29) the machine is not chaotic after all and drops to CU.

## Caveats
A random-orbit model predicts about one hit of a halting line in 17k returns, so zero hits is expected and is *not* evidence. The decisive tests are the synthetic-start experiments recorded in the horizon log.
