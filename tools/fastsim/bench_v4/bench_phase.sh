#!/bin/bash
# usage: bench_phase.sh LINE B P  -> prints line,B,P,steps,secs
L=$1; B=$2; P=$3; M=$(sed -n "${L}p" tests_machines.txt)
./fastsim --engine flat --blk $B --phase $P --no-detect -n 4e8 -t 8 --json "$M" | python3 -c "
import sys,json
d=json.loads(sys.stdin.read()); print($L,$B,$P,d['steps'],d['secs'],d['status'])"
