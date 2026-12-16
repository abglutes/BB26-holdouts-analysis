#!/bin/bash
# run.sh NAME IDS ARGS... : run 2-worker pilot, verify, summarise
n=$1; ids=$2; shift 2; rm -f p/$n.*; mkdir -p p
s=$(date +%s.%N)
for i in 0 1; do ./rulep --ids=$ids --out=p/$n.$i.tsv --part=$i --nparts=2 "$@" & done; wait
e=$(date +%s.%N)
python3 -I - "$n" "$s" "$e" <<'P'
import sys,glob,collections
n=sys.argv[1]; R=[l.split('\t') for f in glob.glob(f'p/{n}.?.tsv') for l in open(f)]
d=[r for r in R if r[1]!='U']; cpu=sum(float(r[3]) for r in R)/1000
kv=lambda r:dict(t.split('=',1) for t in r[4].split())
rn=[int(kv(r).get('rules',0)) for r in R]
print(f"{n}: {len(d)}/{len(R)} decided ({100*len(d)/len(R):.2f}%) H={sum(r[1]=='H' for r in d)} cpu={cpu:.0f}s {1000*cpu/len(R):.0f}ms/m wall={float(sys.argv[3])-float(sys.argv[2]):.0f}s dec/core-h={len(d)/cpu*3600:.0f} rules mean={sum(rn)/len(rn):.0f}")
print('  by', dict(collections.Counter(kv(r)['reason']+' k'+kv(r)['k'] for r in d)))
P
cat p/$n.?.tsv.cert.jsonl > p/$n.cert.jsonl; python3 verify_rulep.py p/$n.cert.jsonl --jobs 2
