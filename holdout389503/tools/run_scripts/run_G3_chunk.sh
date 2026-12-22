#!/bin/bash
# G3 (k=6 off=0, 2.2e8 iterations). usage: run_G3_chunk.sh NN [WORKDIR]   (NN = 00..37; resumable)
# then verify the halts:  bbx macro --k=6 --off=2 --ms=3e9 --tms=40000 --list=LIST --ids=<halt ids> --out=WORKDIR/vNN.tsv
# and fold in:            python3 -I build_G3.py WORKDIR holdout389503
set -e
H="$(cd "$(dirname "$0")/../.." && pwd)"; W=${2:-/home/claude/g3}; mkdir -p "$W"; D="$H/sweeps/G3_k6_2p2e8"
[ -s "$W/list.txt" ] || zcat "$H/lists/holdout_389503.txt.gz" > "$W/list.txt"
[ -s "$W/chunk00.ids" ] || zcat "$D/order.ids.gz" | split -l 5000 -d -a 2 --additional-suffix=.ids - "$W/chunk"
for f in "$D"/results_chunk*.tsv.gz; do n=${f##*chunk}; n=${n%%.*}; [ -s "$W/c${n}_p0.tsv" ] || zcat "$f" > "$W/c${n}_p0.tsv"; done
for f in "$D"/verify_chunk*.tsv.gz; do n=${f##*chunk}; n=${n%%.*}; [ -s "$W/v$n.tsv" ] || zcat "$f" > "$W/v$n.tsv"; done
[ -x "$W/fmk" ] || g++ -O3 -march=native -DLANES=2 -I"$H/tools/bbx" "$H/tools/audit/fastmacro.cpp" -o "$W/fmk"
grep -qs '\$$' "$W/c$1_p0.tsv" && [ "$(cat "$W"/c$1_p*.tsv | wc -l)" -ge "$(wc -l < "$W/chunk$1.ids")" ] && { echo "chunk $1 already done"; exit 0; }
# a finished id in any part file is skipped: hand each worker only the unfinished ids
cat "$W"/c$1_p*.tsv 2>/dev/null | grep '\$$' | cut -f1 > "$W/done$1.ids" || true
grep -vxFf "$W/done$1.ids" "$W/chunk$1.ids" > "$W/todo$1.ids"
for p in 0 1; do
  nohup setsid "$W/fmk" --list="$W/list.txt" --ids="$W/todo$1.ids" --out="$W/c$1_p$p.tsv" --cap=2.2e8 --part=$p --nparts=2 >> "$W/c$1_$p.log" 2>&1 &
done
