# Adding deciders and pipeline stages

Plug-ins are discovered automatically: any non-underscore `.py` in `bb/deciders/` or `bb/stages/`. Copy `_template.py`. List with `python3 -m bb deciders` / `stages`.

## Decider (`bb/deciders/NAME.py`)
```python
NAME = "my_decider"; COST = 2          # 1 seconds, 2 minutes, 3 expensive
DOC = "one line"
def applies(M): return True            # optional pre-filter; M = parsed machine
def run(M, ctx):                       # ctx: budget, secs, machine number, helpers
    return core.Result(verdict, level, detail, data)
```
- verdict: `halts` | `nonhalting` | `unknown`
- level: `proven` (rigorous, mechanical) | `proof-draft` (checked but paper-proof incomplete) | `evidence`
- `bb decide N` runs cheapest first and stops at the first `proven` verdict. `--record` writes status + evidence + a proven claim to `machines/NNNNNN/meta.json` (never done for lower levels).
- Rules: a budget/timeout is `unknown`; a halt is `proven` only if confirmed by a second engine; certificates must be re-checkable by code in the repo.

## Stage (`bb/stages/NAME.py`)
`NAME`, `COST`, `HELP`, `run(argv)`. Run with `bb stage NAME N`. Write outputs to `work/NNNNNN/`.

## Candidates (not implemented)
Closed-position-set / FAR, WFAR, NGramCPS, RepWL, CTL, finned-style certificates, translated-cycler via macro rules. Each fits as a cost-2/3 decider returning `nonhalting` at level `proven` with a verifiable certificate saved in `machines/NNNNNN/`.

## Per-machine deliverables
`machines/NNNNNN/meta.json` + the observations block of `notes.md` (via `bb add N`; free-form analysis goes below the block), `proof/proof.md` + `proof/check.py` (built on `bb/proof.py`, exits 0; register quick args in `data/verify.json`; `bb lint` enforces the pair), then `bb add N`, `make publish`.
