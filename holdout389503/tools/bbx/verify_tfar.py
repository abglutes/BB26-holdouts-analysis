#!/usr/bin/env python3
"""Independent check of tfar certificates.  usage: verify_tfar.py LIST RESULTS.tsv [...]   (prints: id OK|FAIL nL nR)

Certificate = (machine, DL, DR): two total DFAs (n x 6 transition tables, start state 0, delta[0][0]=0).
DL reads the tape LEFT of the head from the far left; DR reads the tape RIGHT of the head (head cell excluded) from the far right
towards the head.  Abstract configuration (a, q, s, b): DL-state a of the left tape, head state q, head symbol s, DR-state b.
Abstract step (over-approximates every real step):
  (q,s) -> write w, move R, state q2 :  (a,q,s,b) -> (DL[a][w], q2, s', b0)   for every (b0,s') with DR[b0][s'] = b
  (q,s) -> write w, move L, state q2 :  (a,q,s,b) -> (a0, q2, c, DR[b][w])    for every (a0,c)  with DL[a0][c]  = a
Start (0, A, 0, 0).  The machine never halts if the closure from the start contains no halting cell (q,s) (undefined transition).
Soundness: alpha(config) = (DL(u), q, s, DR(reverse v)) maps real steps into abstract steps (a real step right: v = s'v', DR(rev v)=DR[DR(rev v')][s'];
left: u = u'c, DL(u)=DL[DL(u')][c]); blanks beyond the written tape are consistent because delta[0][0]=0 and the start abstracts to state 0.
This checker shares no code with tfar.cpp: plain sets, preimages computed by brute force over (state, symbol)."""
import sys

def check(machine, dl, dr):
    TM = {}
    for q, row in enumerate(machine.split('_')):
        for s in range(6):
            c = row[3*s:3*s+3]
            if c != '---':
                TM[q, s] = (int(c[0]), c[1] == 'R', 'AB'.index(c[2]))
    for D in (dl, dr):
        assert all(len(r) == 6 and all(0 <= x < len(D) for x in r) for r in D), 'malformed DFA'
        assert D[0][0] == 0, 'delta[0][0] must be 0'
    start = (0, 0, 0, 0)
    seen = {start}; todo = [start]
    while todo:
        a, q, s, b = todo.pop()
        if (q, s) not in TM:
            return False                      # halting cell reachable in the abstraction
        w, right, q2 = TM[q, s]
        if right:
            a2 = dl[a][w]
            for b0 in range(len(dr)):
                for s2 in range(6):
                    if dr[b0][s2] == b:
                        t = (a2, q2, s2, b0)
                        if t not in seen: seen.add(t); todo.append(t)
        else:
            b2 = dr[b][w]
            for a0 in range(len(dl)):
                for c in range(6):
                    if dl[a0][c] == a:
                        t = (a0, q2, c, b2)
                        if t not in seen: seen.add(t); todo.append(t)
    return True

def parse(info):
    kv = dict(t.split('=', 1) for t in info.split() if '=' in t)
    f = lambda k: [[int(x) for x in row.split('.')] for row in kv[k].split('|')]
    return f('dfaL'), f('dfaR')

if __name__ == '__main__':
    M = [l.strip() for l in open(sys.argv[1]) if l.strip()]
    bad = tot = 0
    for fn in sys.argv[2:]:
        for line in open(fn):
            x = line.rstrip('\n').split('\t')
            if not line.rstrip('\n').endswith('$') or x[1] != 'N': continue
            dl, dr = parse(x[4]); ok = check(M[int(x[0])], dl, dr)
            tot += 1; bad += not ok
            print(f'{x[0]}\t{"OK" if ok else "FAIL"}\t{len(dl)}\t{len(dr)}')
    print(f'# checked {tot}, failed {bad}', file=sys.stderr)
    sys.exit(1 if bad else 0)
