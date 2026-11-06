# The project site

`generate/site.py` builds a static website from the repository: an overview with a filterable table of every machine, a zoology section (families, side-profile map, measurements, record regularity, tag index, picture gallery), one page per machine with its full notes and proof, and the docs and reports as a reference section. It has no dependencies beyond Python 3 and is rebuilt by every `python3 -m bb cat build` (so by `bb add`, `bb cat horizon`, `make publish`) into `generated/site/`.

```
make site          # strict build (fails on a broken link or anchor) -> generated/site/index.html
make serve         # build and serve on http://localhost:8000
python3 -m bb site [--strict] [--out DIR]
```

## What feeds it (nothing needs registering)
| source | appears as |
|---|---|
| `machines/NNNNNN/meta.json` | machine page header, claims, difficulty, horizon log, tables, charts, search |
| `machines/NNNNNN/notes.md`, `proof/proof.md` | the **Notes** and **Proof** sections, in full |
| `analysis/` notes in the machine folder | extra sections **More analysis: <title>** (use for a later, deeper look at an existing machine; the first `# ` line is the title) |
| `zoo_*` fields of the record | family chip, side profile, record regularity, zoology pages |
| `data/zoology/index.json`, one markdown file per family code in `data/zoology/` | family names, definitions and write-ups (prose per family) |
| `data/site.json` | title, repository, tag groups (an unlisted tag lands in "Other") |
| `docs/*.md`, `archive/*.md` | the Reference section |
| `docs/CHANGELOG.md` | the changelog digest on the overview |
| git history | "recently touched" list and last change per machine |

## Zoology fields
`python3 -m bb stage zoo N` measures the side profile, width exponent and record regularity with fastsim and writes `zoo_sideL`, `zoo_sideR`, `zoo_width_exp`, `zoo_qp_left/right`, `zoo_records`, `zoo_horizon` into the record, plus an **automatic** `zoo_family_code` when none exists (dashed chip on the site, a WARN in `bb lint`). Curate it: `python3 -m bb cat set N zoo_family_code=XX zoo_reason="why"`. Families: C1 C2 C3 CT counters, BC bounce-counter, B2 two-sided bouncer, CU cubic bouncer, IR irregular; add a family by adding a row to `data/zoology/index.json` and a markdown write-up named after the code.

## Pictures
`generate/spacetime.py` simulates each machine with a plain Python stepper (first 700 steps one row per step; 260 snapshots at geometric times to 120,000 steps) and writes cached PNGs. They show the shape of the growth law and the structure inside it; they are illustrations, not evidence.

## Publishing
`.github/workflows/site.yml` builds with `--strict` on every push and pull request and attaches the result as the workflow artifact **site** (Actions tab > the run > Artifacts; unzip and open `index.html`). GitHub Pages deploy is optional because Pages needs a public repository or a paid plan: enable Settings > Pages > Source: GitHub Actions and set the repository variable `PAGES_DEPLOY` to `true`. Any static host works too (Cloudflare Pages or Netlify: build command `python3 -m generate.site --out _site`, publish directory `_site`). Nothing is committed: `generated/` stays git-ignored.
