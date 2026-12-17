L=/home/claude/data/2x6_holdouts_389503.txt
for k in 4 5 2 6 3 8 10 12 7 9 11 1; do
  ./run.sh k$k r1 s3k.ids --front=1 --ks=$k --ops=100000 --work=1500000 --blocks=150 --maxrules=400 --tms=60000 >> perk.log
done
echo DONE >> perk.log
