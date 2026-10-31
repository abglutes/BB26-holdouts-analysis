# BB(2,6) holdout project - one entry point.  Needs: gcc, python3, openpyxl.
PY ?= python3
N  ?=

help:
	@echo "make setup            build fastsim, self-test, regenerate catalogue (run once per session)"
	@echo "make machine N=36     locate machine N, validate fastsim on it, triage, scaffold work/NNNNNN/meta.json"
	@echo "make add N=36         add/replace machine N in machines.json from work/NNNNNN/meta.json and rebuild generated/"
	@echo "make horizon N=9 STEPS=1e12 NOTE='text'   record a longer no-halt run"
	@echo "make verify           run the fast proof checkers (bundle integrity check)"
	@echo "make publish          catalogue check + build generated/{CATALOGUE.md,html,xlsx}"
	@echo "make pack             write bb26_bundle.zip (everything needed to start the next session)"

fastsim: 04_tools_code/fastsim/fastsim
04_tools_code/fastsim/fastsim: 04_tools_code/fastsim/fastsim.c
	gcc -O3 -march=native -o $@ $< -lm

setup: fastsim
	$(PY) 04_tools_code/fastsim/bbfast.py validate -f 04_tools_code/fastsim/tests_machines.txt -n 2e6
	$(PY) bb26_catalogue/catalogue.py check
	$(PY) bb26_catalogue/catalogue.py build

machine: fastsim
	@test -n "$(N)" || (echo "usage: make machine N=<list line>"; exit 1)
	$(PY) 04_tools_code/machine.py $(N)

add:
	@test -f work/$(shell printf '%06d' $(N))/meta.json || (echo "no work/NNNNNN/meta.json for N=$(N)"; exit 1)
	$(PY) bb26_catalogue/catalogue.py add work/$(shell printf '%06d' $(N))/meta.json
	$(PY) bb26_catalogue/catalogue.py check

horizon:
	$(PY) bb26_catalogue/catalogue.py horizon $(N) $(STEPS) "$(NOTE)"

verify: fastsim
	$(PY) 03_proofs/holdout14_proof_check.py --quick
	$(PY) 03_proofs/holdout17_verify_counter.py 6 300000
	$(PY) 03_proofs/holdout24_proof_check.py
	BMAX=24 $(PY) 03_proofs/holdout26_proof_check.py 04_tools_code/fastsim/fastsim
	$(PY) 03_proofs/holdout28_proof_check.py
	$(PY) 03_proofs/holdout33_proof_check.py --quick
	$(PY) 03_proofs/holdout34_proof_check.py --fast --fastsim=04_tools_code/fastsim/fastsim
	$(PY) 03_proofs/holdout35_proof_check.py --fast --fastsim=04_tools_code/fastsim/fastsim

publish:
	$(PY) bb26_catalogue/catalogue.py check
	$(PY) bb26_catalogue/catalogue.py build

pack: publish
	rm -f bb26_bundle.zip; zip -rq bb26_bundle.zip . -x 'work/*' '*/__pycache__/*' '04_tools_code/fastsim/fastsim' 'bb26_bundle.zip' '.git/*'
	@ls -l bb26_bundle.zip

.PHONY: help fastsim setup machine add horizon verify publish pack
