# BB(2,6) holdout project.  Needs: gcc, python3, openpyxl.  Everything else is `python3 -m bb ...` (see `python3 -m bb`).
PY ?= python3
N  ?=

help:
	@$(PY) -m bb

setup: tools/fastsim/fastsim
	$(PY) tools/fastsim/bbfast.py validate -f tools/fastsim/tests_machines.txt -n 2e6
	$(PY) -m bb cat check
	$(PY) -m bb cat build

tools/fastsim/fastsim: tools/fastsim/fastsim.c
	gcc -O3 -march=native -o $@ $< -lm

machine: tools/fastsim/fastsim
	$(PY) -m bb machine $(N)
decide: tools/fastsim/fastsim
	$(PY) -m bb decide $(N)
add:
	$(PY) -m bb add $(N)
	$(PY) -m bb cat check
verify: tools/fastsim/fastsim
	$(PY) -m bb verify
publish:
	$(PY) -m bb cat check
	$(PY) -m bb cat build
pack: publish   # fallback for sessions without GitHub access
	rm -f bb26_bundle.zip; zip -rq bb26_bundle.zip . -x 'work/*' '*/__pycache__/*' 'tools/fastsim/fastsim' 'tools/symlife' 'bb26_bundle.zip' '.git/*'

.PHONY: help setup machine decide add verify publish pack
