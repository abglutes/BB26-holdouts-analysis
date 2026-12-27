#!/bin/bash
# drive_M1.sh WORKDIR REPO/holdout389503 -- the frozen M1 sweep: block macro with translated-cycler detection.
# Chunk by chunk: run (2 processes, resumable), check every N certificate (verify_tcyc) and re-run every halt
# (verify_halts.py), then commit and push a checkpoint.  Safe to start again after any shutdown.
W=$1; S=$2
NP=${NP:-2}; BBX=${BBX:-/home/claude/bbx/bbx}
. "$W/setting.env"          # ARGS="--k=.. --cap=.. --det=.."  TRAILER=...
cd "$W" || exit 1
say(){ echo "$(date '+%F %T') $*"; }
[ -x fmc_M1 ] || g++ -O3 -std=c++20 -march=native -w -DLANES=4 -I"$S/tools/bbx" -o fmc_M1 "$S/tools/bbx/fmc.cpp" || exit 1
[ -x verify_tcyc ] || g++ -O3 -march=native -std=c++17 -o verify_tcyc "$S/tools/bbx/verify_tcyc.cpp" || exit 1
C="$S/checkpoints/M1_fmc_tcyc"; mkdir -p "$C" chunks
trim(){ python3 -c "
import sys,os
for f in sys.argv[1:]:
    if os.path.exists(f):
        b=open(f,'rb').read(); k=b.rfind(b'\$\n')
        open(f,'wb').write(b[:k+2] if k>=0 else b'')
" "$@"; }
n=$(wc -l < order.ids); SIZE=4000; last=$(( (n-1)/SIZE ))
for i in $(seq 0 $last); do
  c=$(printf %03d $i)
  [ -s "$C/chunk$c.verify.tsv.gz" ] && continue
  sed -n "$((i*SIZE+1)),$(((i+1)*SIZE))p" order.ids > chunks/$c.ids
  want=$(wc -l < chunks/$c.ids); tries=0
  # a chunk already pushed but not yet verified is restored, not re-run
  if [ -s "$C/chunk$c.tsv.gz" ] && [ ! -s chunks/$c.p0 ]; then zcat "$C/chunk$c.tsv.gz" > chunks/$c.p0; fi
  while :; do
    trim chunks/$c.p[0-9]*
    have=$(cat chunks/$c.p[0-9]* 2>/dev/null | cut -f1 | sort -u | wc -l)
    [ "$have" -ge "$want" ] && break
    tries=$((tries+1)); [ $tries -gt 6 ] && { say "STOP chunk $c short $have/$want"; exit 1; }
    cat chunks/$c.p[0-9]* 2>/dev/null | cut -f1 > chunks/$c.done
    grep -vxFf chunks/$c.done chunks/$c.ids > chunks/$c.todo
    for p in $(seq 0 $((NP-1))); do ./fmc_M1 $ARGS --list=list.txt --ids=chunks/$c.todo --out=chunks/$c.p$p --part=$p --nparts=$NP 2>>fmc.err & done; wait
  done
  cat chunks/$c.p[0-9]* > chunks/$c.tsv
  gzip -9nc chunks/$c.tsv > "$C/chunk$c.tsv.gz"
  awk -F'\t' '$2=="N"' chunks/$c.tsv > chunks/$c.N
  : > chunks/$c.ver
  for p in $(seq 0 $((NP-1))); do ./verify_tcyc list.txt chunks/$c.N --part=$p --nparts=$NP > chunks/$c.ver$p 2>>verify.err & done; wait
  cat chunks/$c.ver[0-9]* > chunks/$c.ver
  : > chunks/$c.hver
  python3 verify_halts.py "$BBX" list.txt chunks/$c.tsv chunks/$c.hver >> verify.log 2>&1 || { say "STOP chunk $c: halt check failed (see verify.log)"; exit 1; }
  nn=$(wc -l < chunks/$c.N); ok=$(grep -c $'\tOK\t' chunks/$c.ver); bad=$(grep -c $'\tFAIL\t' chunks/$c.ver)
  nh=$(wc -l < chunks/$c.hver); un=$(grep -c UNVERIFIED chunks/$c.hver)
  [ "$((ok+bad))" -eq "$nn" ] || { say "STOP chunk $c: checker covered $((ok+bad))/$nn"; exit 1; }
  [ "$bad" -eq 0 ] || { say "STOP chunk $c: $bad certificates FAILED"; exit 1; }
  cat chunks/$c.ver chunks/$c.hver | gzip -9n > "$C/chunk$c.verify.tsv.gz"
  ( cd "$S/.." && git add "holdout389503/checkpoints/M1_fmc_tcyc" && git commit -qm "M1 sweep checkpoint: chunk $c of $last ($nh halts, $nn non-halts, checked; totals unchanged until the sweep is complete)

$TRAILER" && timeout 300 git -c push.negotiate=true push -q origin HEAD:claude/s14-checkpoints ) >>push.log 2>&1 || say "WARNING push failed chunk $c"
  say "DONE chunk $c/$last H=$nh (unverified $un) N=$nn"
done
say "ALL DONE"
