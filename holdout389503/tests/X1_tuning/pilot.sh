#!/bin/bash
# pilot.sh NAME IDS args...
N=$1; I=$2; shift 2
rm -f $N.p*.tsv*; s=$(date +%s)
for p in 0 1; do ${BIN:-/home/claude/pil/rulex_p} --ids=$I --out=$N.p$p.tsv --part=$p --nparts=2 "$@" 2>$N.p$p.err & done; wait
echo "DONE $N wall=$(($(date +%s)-s))s args=$*" >> prun.log
