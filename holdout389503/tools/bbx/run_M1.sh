#!/bin/bash
# run_M1.sh -- run or reproduce sweep M1_fmc_tcyc on any Linux (or WSL) machine with g++, python3 and git push access.
# usage:   bash holdout389503/tools/bbx/run_M1.sh      (the finished sweep's per-chunk files are on branch claude/s14-checkpoints)
# Uses every core (override with NP=n). Safe to stop (Ctrl-C) and start again; finished chunks are skipped.
S="$(cd "$(dirname "$0")/../.." && pwd)"; W=${W:-$HOME/m1_run}; NP=${NP:-$(nproc)}; export NP
C="$S/sweeps/M1_fmc_tcyc"; mkdir -p "$W"
[ -x "$W/bbx" ] || g++ -O3 -march=native -w -DHAVE_MACRO -DHAVE_HASH -o "$W/bbx" "$S/tools/bbx/bbx.cpp" || exit 1
export BBX="$W/bbx"
[ -s "$W/list.txt" ] || gzip -dc "$S/lists/holdout_389503.txt.gz" > "$W/list.txt"
[ -s "$W/order.ids" ] || gzip -dc "$C/order.ids.gz" > "$W/order.ids"
cp "$S/tools/bbx/verify_halts.py" "$W/"
[ -s "$W/setting.env" ] || printf 'ARGS="--k=8 --off=0 --cap=3.5e8 --det=0.75 --win=4096"\nTRAILER=""\n' > "$W/setting.env"
echo "running in $W on $NP cores; progress below (also in $W/drive.log)"
bash "$S/tools/bbx/drive_M1.sh" "$W" "$S" 2>&1 | tee -a "$W/drive.log"
