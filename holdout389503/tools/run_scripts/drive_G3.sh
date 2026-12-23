#!/bin/bash
# Run every remaining G3 chunk: sweep, verify halts, fold in, commit, push. Resumable.
# usage: nohup setsid drive_G3.sh [WORKDIR] > WORKDIR/drive.log 2>&1 &
H="$(cd "$(dirname "$0")/../.." && pwd)"; W=${1:-/home/claude/g3}; D="$H/sweeps/G3_k6_2p2e8"; BBX=/home/claude/bbx/bbx
TRAILER=${G3_TRAILER:-}
say(){ echo "$(date '+%F %T') $*"; }
for i in $(seq 0 37); do
  n=$(printf %02d $i)
  [ -s "$D/verify_chunk$n.tsv.gz" ] && continue
  tries=0
  while :; do
    bash "$H/tools/run_scripts/run_G3_chunk.sh" $n "$W" >/dev/null
    sleep 5; while pgrep -x fmk >/dev/null; do sleep 15; done
    have=$(cat "$W"/c${n}_p*.tsv | grep '\$$' | cut -f1 | sort -u | wc -l); want=$(wc -l < "$W/chunk$n.ids")
    [ "$have" -ge "$want" ] && break
    tries=$((tries+1)); say "chunk $n short $have/$want (try $tries)"; [ $tries -ge 5 ] && { say "STOP: chunk $n"; exit 1; }
  done
  cat "$W"/c${n}_p*.tsv | awk -F'\t' '$2=="H"{print $1}' > "$W/h$n.ids"
  # second configuration for every halt; further configurations only for those not yet reproduced
  j=0
  for cfg in "macro --k=6 --off=2 --ms=3e9 --tms=40000" "macro --k=6 --off=4 --ms=4e9 --tms=60000" "macro --k=4 --off=1 --ms=6e9 --tms=90000" "hash --base=2 --nodes=8e6 --tms=60000"; do
    cat "$W"/v$n*.tsv 2>/dev/null | awk -F'\t' '$2=="H"{print $1}' > "$W/ok$n.ids"
    grep -vxFf "$W/ok$n.ids" "$W/h$n.ids" > "$W/need$n.ids"
    [ -s "$W/need$n.ids" ] || break
    $BBX $cfg --list="$W/list.txt" --ids="$W/need$n.ids" --out="$W/v${n}_$j.tsv" 2>>"$W/verify.log"; j=$((j+1))
  done
  cat "$W"/c${n}_p*.tsv | gzip -9n > "$D/results_chunk$n.tsv.gz"
  out=$(python3 -I "$H/tools/run_scripts/build_G3.py" "$W" "$H" 2>&1) || { say "STOP: build failed: $out"; exit 1; }
  say "$out"
  if echo "$out" | grep -q "not folding .*chunk$n\.ids"; then rm "$D/results_chunk$n.tsv.gz"; say "chunk $n has unverified halts, left out"; continue; fi
  cat "$W"/v$n*.tsv 2>/dev/null | gzip -9n > "$D/verify_chunk$n.tsv.gz"
  nh=$(wc -l < "$W/h$n.ids"); rem=$(python3 -c "import json;print(f\"{json.load(open('$H/STATUS.json'))['remaining']:,}\")")
  ( cd "$H/.." && git add -A && git commit -qm "G3 chunk $n of 38: $nh new halts, re-verified in a second configuration; $rem remain

$TRAILER" && timeout 300 git -c push.negotiate=true push -q origin main ) >>"$W/push.log" 2>&1 || say "WARNING: commit/push failed for chunk $n"
  say "DONE chunk $n halts=$nh remaining=$rem"
done
say "ALL DONE"
