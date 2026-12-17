#!/bin/bash
# run.sh NAME BIN IDS ARGS...
n=$1; b=$2; ids=$3; shift 3
rm -f $n.?.tsv $n.?.tsv.cert.jsonl
L=/home/claude/data/2x6_holdouts_389503.txt
s=$(date +%s.%N)
for i in 0 1; do ./$b --list=$L --ids=$ids --out=$n.$i.tsv --part=$i --nparts=2 "$@" & done; wait
e=$(date +%s.%N)
python3 - $n "$s" "$e" <<'P'
import sys,collections
n=sys.argv[1]; r=[l.split('\t') for i in (0,1) for l in open(f'{n}.{i}.tsv')]
d=[x for x in r if x[1]!='U']; cpu=sum(float(x[3]) for x in r)/1000
why=collections.Counter(w for x in r if x[1]=='U' for w in x[4].split()[0][7:].split('/'))
print(n,'n',len(r),'decided',len(d),'cpu_s %.0f'%cpu,'wall %.0f'%(float(sys.argv[3])-float(sys.argv[2])),'ms/m %.0f'%(1000*cpu/len(r)),dict(why.most_common()))
P
