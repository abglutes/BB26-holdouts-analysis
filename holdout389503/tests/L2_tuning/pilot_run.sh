#!/bin/bash
# run.sh NAME IDS "ARGS"  -> two parts in parallel, prints yield/time
N=$1; IDS=$2; shift 2
L=/home/claude/data/2x6_holdouts_389503.txt
rm -f $N.p0 $N.p1
/home/claude/bbx/lfar --list=$L --ids=$IDS --out=$N.p0 --part=0 --nparts=2 "$@" 2>/dev/null &
/home/claude/bbx/lfar --list=$L --ids=$IDS --out=$N.p1 --part=1 --nparts=2 "$@" 2>/dev/null &
wait
cat $N.p0 $N.p1 > $N.tsv
awk -F'\t' '{n++; if($2=="N")y++; t+=$4} END{printf "%s: N=%d/%d (%.2f%%) cpu/machine=%.0fms total=%.0fs dec/core-h=%.1f\n","'$N'",y,n,100*y/n,t/n,t/1000,y/(t/3.6e6)}' $N.tsv
