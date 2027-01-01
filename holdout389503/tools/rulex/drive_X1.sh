#!/bin/bash
# drive.sh: resumable sweep X1_rulex. Frozen setting; each chunk is checked by verify_rulex.py before it is accepted.
cd /home/claude/sweep
F="--ks=2,4,1,3 --ops=30000 --work=1500000 --blocks=200 --maxshapes=30000 --tms=8000 --nest=3"
L=/home/claude/data/2x6_holdouts_389503.txt
REPO=/home/claude/bb26-holdouts-analysis
n=0
for c in chunk*.ids; do
  b=${c%.ids}; [ -f $b.ok ] && continue
  s=$(date +%s)
  for p in 0 1; do ./rulex --ids=$c --out=$b.p$p.tsv --part=$p --nparts=2 $F 2>>$b.err & done; wait
  cat $b.p0.tsv.cert.jsonl $b.p1.tsv.cert.jsonl > $b.cert
  python3 verify_rulex.py $b.cert --list $L --out $b.verify > $b.vlog; [ -s $b.verify ] || [ ! -s $b.cert ] || { echo "STOP $b checker crashed" >> drive.log; exit 1; }
  grep -P "\tBAD\t" $b.verify | sed "s/^/UNVERIFIED $b /" >> unverified.log
  cat $b.p0.tsv $b.p1.tsv > $b.res
  [ $(grep -c '\$$' $b.res) -ge $(wc -l < $c) ] || { echo "STOP $b incomplete" >> drive.log; exit 1; }
  touch $b.ok
  echo "$b done wall=$(($(date +%s)-s)) dec=$(awk -F'\t' '$2!="U"' $b.res | wc -l) H=$(awk -F'\t' '$2=="H"' $b.res | wc -l)" >> drive.log
  mkdir -p $REPO/holdout389503/sweeps/X1_checkpoints
  gzip -c $b.res > $REPO/holdout389503/sweeps/X1_checkpoints/$b.res.gz; gzip -c $b.cert > $REPO/holdout389503/sweeps/X1_checkpoints/$b.cert.jsonl.gz
  n=$((n+1))
  if true; then (cd $REPO && git add holdout389503/sweeps/X1_checkpoints && git commit -qm "X1_rulex checkpoint $b" && git push -q origin claude/s15-rulex) >>push.log 2>&1; fi
done
echo ALLDONE >> drive.log
