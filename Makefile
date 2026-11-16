# BB(2,6) holdout project.  Needs: gcc, python3, openpyxl.  Everything else is `python3 -m bb ...` (see `python3 -m bb`).
PY ?= python3
N  ?=

help:
	@$(PY) -m bb

setup: tools/fastsim/fastsim
	$(PY) -m bb lint
	$(PY) tools/fastsim/bbfast.py validate -f tools/fastsim/tests_machines.txt -n 2e6
	$(PY) -m bb cat check
	$(PY) -m bb cat build

tools/fastsim/fastsim: tools/fastsim/fastsim.c
	gcc -O3 -march=native -o $@ $< -lm

accel:   # build the accelerator toolkit (hl, cas, msim)
	$(PY) tools/accel/accel.py build

machine: tools/fastsim/fastsim
	$(PY) -m bb machine $(N)
decide: tools/fastsim/fastsim
	$(PY) -m bb decide $(N)
add:
	$(PY) -m bb add $(N)
	$(PY) -m bb cat check
lint:
	$(PY) -m bb lint
verify: tools/fastsim/fastsim
	$(PY) -m bb verify
horizon:   # N=machine STEPS=1e12 SECS=200 NOTE="what was run"; ladder, per-rung log work/NNNNNN/horizon.log, recorded by default
	$(PY) -m bb stage horizon $(N) --steps $(or $(STEPS),1e12) --secs $(or $(SECS),200) $(if $(NOTE),--note "$(NOTE)")
project-summary:   # N="36 37" -> generated/project_summary.md (one short summary per session for the claude.ai project)
	$(PY) -m bb project-summary $(N)
publish:
	$(PY) -m bb cat check
	$(PY) -m bb cat build
site:   # the project website -> generated/site/index.html (strict: fails on broken links). CI publishes the same build to GitHub Pages.
	$(PY) -m generate.site --strict
serve: site
	cd generated/site && $(PY) -m http.server 8000
pack: publish   # fallback for sessions without GitHub access
	rm -f bb26_bundle.zip; zip -rq bb26_bundle.zip . -x 'work/*' '*/__pycache__/*' 'tools/fastsim/fastsim' 'tools/symlife' 'bb26_bundle.zip' '.git/*'

.PHONY: accel site serve project-summary help setup machine decide add verify horizon lint publish pack
