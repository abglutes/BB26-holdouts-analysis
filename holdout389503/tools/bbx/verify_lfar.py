#!/usr/bin/env python3
"""Independent check of lfar certificates.  usage: verify_lfar.py LIST RESULTS.tsv [...]   (prints one line per N row: id OK|FAIL n)

A certificate is (machine, mirror, DFA delta with n states x 6 symbols, start state 0).  With mirror=1 the TM is reflected first.
The DFA reads the tape left of the head from the far left.  This checker builds, by worklist saturation, the least set of NFA
transitions (source (d,q), symbol s, target) over states (dfa state, head state) + HALT such that
  halt cell (q,s):          (d,q) -s-> HALT, and HALT -any-> HALT
  (q,s)->(w,R,q'):          (d,q) -s-> (delta(d,w), q')
  (q,s)->(w,L,q'):          for every delta(d0,b)=d :  (d,q) -s-> every state reached from (d0,q') reading b then w
and then checks that the blank start configuration (state (0,A), only zeros) cannot reach HALT.  Every halting configuration
is then accepted, acceptance is closed under TM predecessors, and the start is not accepted: the machine never halts."""
import sys
def check(machine, mirror, delta, n):
    TM = {}
    for q, row in enumerate(machine.split('_')):
        for s in range(6):
            c = row[3*s:3*s+3]
            if c != '---':
                right = (c[1] == 'R') != bool(mirror)
                TM[q, s] = (int(c[0]), right, 'AB'.index(c[2]))
    assert len(delta) == n and all(len(r) == 6 and all(0 <= x < n for x in r) for r in delta), 'malformed DFA'
    assert delta[0][0] == 0, 'DFA must ignore leading blanks'
    H = 2*n
    R = [[0]*(2*n+1) for _ in range(6)]                    # R[s][i] = bitmask of successors
    for s in range(6): R[s][H] = 1 << H
    pre = [[(d0, b) for d0 in range(n) for b in range(6) if delta[d0][b] == d] for d in range(n)]
    left = []
    for d in range(n):
        for q in range(2):
            for s in range(6):
                if (q, s) not in TM: R[s][2*d+q] |= 1 << H
                else:
                    w, right, q2 = TM[q, s]
                    if right: R[s][2*d+q] |= 1 << (2*delta[d][w] + q2)
                    else: left.append((d, q, s, w, q2))
    def step(mask, s):
        out = 0
        while mask:
            low = mask & -mask; out |= R[s][low.bit_length()-1]; mask ^= low
        return out
    changed = True
    while changed:
        changed = False
        for d, q, s, w, q2 in left:
            new = R[s][2*d+q]
            for d0, b in pre[d]: new |= step(R[b][2*d0+q2], w)
            if new != R[s][2*d+q]: R[s][2*d+q] = new; changed = True
    # blank-only reachability of HALT from the start state
    seen = front = 1 << 0
    while front:
        front = step(front, 0) & ~seen; seen |= front
    return not (seen >> H) & 1

def parse_info(info):
    kv = dict(t.split('=', 1) for t in info.split() if '=' in t)
    delta = [[int(x) for x in row.split('.')] for row in kv['dfa'].split('|')]
    return int(kv['mirror']), delta, int(kv['n'])

if __name__ == '__main__':
    M = [l.strip() for l in open(sys.argv[1]) if l.strip()]
    bad = tot = 0
    for f in sys.argv[2:]:
        for line in open(f):
            x = line.rstrip('\n').split('\t')
            if not line.rstrip('\n').endswith('$') or x[1] != 'N': continue
            mir, delta, n = parse_info(x[4]); ok = check(M[int(x[0])], mir, delta, n)
            tot += 1; bad += not ok
            print(f'{x[0]}\t{"OK" if ok else "FAIL"}\t{n}')
    print(f'# checked {tot}, failed {bad}', file=sys.stderr)
    sys.exit(1 if bad else 0)
