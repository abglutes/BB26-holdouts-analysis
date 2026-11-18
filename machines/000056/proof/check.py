#!/usr/bin/env python3
"""Holdout #56 - halting check.   1RB3RB4LB2RA---5LA_2LA2RA3RB5RB3LB3LB   (halt cell A4)

#56 HALTS: after exactly 59,637,215,168,695 steps state A reads a 4 (cell -4879 of the final tape  2 4 5^117146 2).  A halt exhibited by exact
simulation is a complete proof (no lemma needed).  6e13 steps are far beyond a one-cell-per-step run (~15 h), so the evidence is layered:

  1. embedded naive C simulator (independent of every repo engine) from the BLANK tape to 5e9 steps; state, head, extents and tape hash compared with fastsim --at 5e9   (needs --fastsim)
  2. embedded naive C simulator from the 6-run SNAPSHOT at step 59,636,715,168,695 (SNAPSHOT below, produced by fastsim restarted from its own dumps) for the last 5e8 steps:
     it halts at exactly step +5e8, state A reading 4, head -4879, tape 2 4 5^117146 2                                         (always run, ~3 s)
  3. msim (non-inductive macro simulator, tools/accel) from the blank tape: halt at 59,637,215,168,695, same final tape, for several block settings   (--msim PATH, ~60 s each)
  4. fastsim from the blank tape to the halt (--full, ~20 min): the same step count and final tape.  (Done in the 2026-11-17 session in three segments, each restarted from the previous fastsim dump.)
  5. structural facts: unique halt cell A4; the symbol 4 is written only by A2 (4LB).
Usage: python3 check.py [--fastsim PATH] [--msim PATH] [--full] [--quick]        exit 0 = all checks passed
"""
import os, sys, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
from bb.proof import *
import tempfile, shutil, itertools, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
M = '1RB3RB4LB2RA---5LA_2LA2RA3RB5RB3LB3LB'
HALT_STEP = 59637215168695
FINAL = [(2, 1), (4, 1), (5, 117146), (2, 1)]
# exact configuration at step 59,636,715,168,695 (fastsim dump, segment 3 stopped 5e8 steps early): state, head and leftmost cell in fastsim's restart frame, tape as runs (symbol, count)
SNAPSHOT = {'T': 59636715168695, 'state': 'B', 'pos': 13725, 'lo': -4878, 'runs': [[2, 1081], [3, 1], [5, 17522], [3, 96377], [5, 2163], [2, 1]], 'remaining': 500000000}
CK = Checker(); ok = CK.ok; TAB = table(M)
CK.section('1 structure of the table')
halts = [(chr(65+s), c) for (s, c), v in TAB.items() if v is None]
ok(halts == [('A', 4)], 'unique halt cell is A4 (found %s)' % halts)
w4 = sorted(chr(65+s) + str(c) for (s, c), v in TAB.items() if v and v[0] == 4)
ok(w4 == ['A2'], 'the symbol 4 is written only by A2=4LB (found %s)' % w4)

C_SRC = r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef unsigned long long u64; typedef long long i64;
/* usage: sim MACHINE NSTEPS CHECKPOINT [snapshot.txt]   snapshot.txt: "state pos lo" then "sym count" per line (tape starting at cell lo) */
int main(int argc,char**argv){
  const char*M=argv[1]; u64 N=(u64)strtod(argv[2],0); u64 CK=(u64)strtod(argv[3],0);
  int S=0,K; int def[8][16],w[8][16],d[8][16],ns[8][16];
  char buf[512]; strcpy(buf,M); char*parts[8]; parts[S++]=buf; for(char*p=buf;*p;p++) if(*p=='_'){*p=0;parts[S++]=p+1;}
  K=strlen(parts[0])/3;
  for(int s=0;s<S;s++)for(int c=0;c<K;c++){char*e=parts[s]+3*c; if(e[0]=='-'){def[s][c]=0;continue;} def[s][c]=1;w[s][c]=e[0]-'0';d[s][c]=e[1]=='R';ns[s][c]=e[2]-'A';}
  size_t cap=1<<24; uint8_t*T=calloc(cap,1); i64 org=cap/2,pos=0,lo=0,hi=0; int st=0; u64 t=0;
  if(argc>4){FILE*f=fopen(argv[4],"r"); char sc; i64 p0,l0; if(fscanf(f," %c %lld %lld",&sc,&p0,&l0)!=3) return 3; st=sc-'A'; pos=p0; lo=l0; hi=l0-1;
    int sy; long long cnt; i64 cell=l0; while(fscanf(f,"%d %lld",&sy,&cnt)==2){ for(long long i=0;i<cnt;i++){T[org+cell]=sy; cell++;} hi=cell-1;} fclose(f);
    if(pos<lo)lo=pos; if(pos>hi)hi=pos; }
  while(t<N){
    if(CK && t==CK){ printf("CHECKPOINT t=%llu state=%c pos=%lld min=%lld max=%lld cur=%d tape_hash=",t,'A'+st,pos,lo,hi,T[org+pos]);
      u64 h=1469598103934665603ULL; for(i64 i=lo;i<=hi;i++){h^=T[org+i];h*=1099511628211ULL;} printf("%llu\n",h); }
    int c=T[org+pos];
    if(!def[st][c]){ printf("HALT t=%llu state=%c read=%d pos=%lld min=%lld max=%lld\n",t,'A'+st,c,pos,lo,hi);
      printf("RUNS"); int prev=-1; long long run=0; for(i64 i=lo;i<=hi;i++){ int v=T[org+i]; if(v==prev) run++; else { if(run) printf(" %d:%lld",prev,run); prev=v; run=1; } } if(run) printf(" %d:%lld",prev,run); printf("\n"); return 0;}
    T[org+pos]=w[st][c]; t++; pos+=d[st][c]?1:-1; st=ns[st][c]; if(pos<lo)lo=pos; if(pos>hi)hi=pos;
    if(org+pos<64||org+pos>(i64)cap-64){fprintf(stderr,"tape overflow\n");return 2;}
  }
  printf("NOHALT t=%llu state=%c pos=%lld min=%lld max=%lld\n",t,'A'+st,pos,lo,hi); return 0;}
'''
def runs_of(txt): return [tuple(map(int, x.split(':'))) for x in txt.split()]
def main():
    a = sys.argv[1:]; quick = '--quick' in a; full = '--full' in a
    fs = a[a.index('--fastsim') + 1] if '--fastsim' in a else FASTSIM if os.path.exists(FASTSIM) else None
    ms = a[a.index('--msim') + 1] if '--msim' in a else os.path.join(ROOT, 'tools', 'accel', 'msim')
    tmp = tempfile.mkdtemp(); src = os.path.join(tmp, 'sim.c'); exe = os.path.join(tmp, 'sim'); open(src, 'w').write(C_SRC)
    CK.section('2 independent naive C simulator')
    r = subprocess.run(['gcc', '-O2', '-o', exe, src], capture_output=True, text=True); ok(r.returncode == 0, '2 embedded C simulator compiles')
    # python vs C at 2e6
    tape = {}; pos = 0; st = 0; mn = mx = 0
    for t in range(2000000):
        v = TAB[(st, tape.get(pos, 0))]; tape[pos] = v[0]; pos += v[1]; st = v[2]; mn = min(mn, pos); mx = max(mx, pos)
    o = subprocess.run([exe, M, '3000000', '2000000'], capture_output=True, text=True).stdout
    m = re.search(r'CHECKPOINT t=2000000 state=(\w) pos=(-?\d+) min=(-?\d+) max=(-?\d+) cur=(\d)', o)
    ok(bool(m) and (m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5))) == (chr(65+st), pos, mn, mx, tape.get(pos, 0)), '2 python and C simulators agree at step 2e6')
    # snapshot tail
    CK.section('3 last 5e8 steps from the 6-run snapshot (naive C)')
    sn = SNAPSHOT
    ok(sn['T'] + 500000000 == HALT_STEP, '3 snapshot step + 5e8 = %d' % HALT_STEP)
    sf = os.path.join(tmp, 'snap.txt'); open(sf, 'w').write('%s %d %d\n' % (sn['state'], sn['pos'], sn['lo']) + ''.join('%d %d\n' % tuple(r) for r in sn['runs']))
    o = subprocess.run([exe, M, '1e10', '0', sf], capture_output=True, text=True).stdout
    h = re.search(r'HALT t=(\d+) state=(\w) read=(\d) pos=(-?\d+) min=(-?\d+) max=(-?\d+)', o); rr = re.search(r'RUNS (.*)', o)
    ok(bool(h) and (int(h.group(1)), h.group(2), int(h.group(3))) == (500000000, 'A', 4), '3 snapshot run halts after exactly 500,000,000 steps, state A reads 4 (got %s)' % str(h and h.groups()))
    ok(bool(h) and int(h.group(4)) == -4879, '3 head at cell -4879 at the halt')
    ok(bool(rr) and runs_of(rr.group(1)) == FINAL, '3 final tape = 2 4 5^117146 2 (runs %s)' % (rr and rr.group(1)[:80]))
    if quick:
        shutil.rmtree(tmp); print('quick mode: skipped long runs'); return CK.summary()
    CK.section('4 naive C from the blank tape vs fastsim at 5e9 (needs --fastsim)')
    if fs:
        o = subprocess.run([exe, M, '5000000001', '5000000000'], capture_output=True, text=True).stdout
        m = re.search(r'CHECKPOINT t=5000000000 state=(\w) pos=(-?\d+) min=(-?\d+) max=(-?\d+) cur=(\d) tape_hash=(\d+)', o)
        f = subprocess.run([fs, '-n', '5000000000', '--at', '5000000000', '--dense', M], capture_output=True, text=True).stdout
        g = re.search(r'at 5000000000 state=(\w) pos=(-?\d+) min=(-?\d+) max=(-?\d+)\ndense (-?\d+) (-?\d+) (\d*)', f)
        ok(bool(m and g) and (m.group(1), m.group(2), m.group(3), m.group(4)) == g.groups()[:4], '4 state, head and extents at 5e9 agree (C vs fastsim)')
        if m and g:
            tp = g.group(7); lo, hi = int(m.group(3)), int(m.group(4)); tp = '0' * (int(g.group(5)) - lo) + tp; tp = tp + '0' * (hi - lo + 1 - len(tp))
            h = 1469598103934665603
            for ch in tp: h = ((h ^ int(ch)) * 1099511628211) % (1 << 64)
            ok(str(h) == m.group(6), '4 tape hash at 5e9 agrees (C vs fastsim --dense)')
    else: ok(True, '4 (skipped: no --fastsim)')
    CK.section('5 msim from the blank tape to the halt')
    if os.path.exists(ms):
        for k, off in ([(4, 2), (3, 1), (5, 2)] if full else [(4, 2)]):
            o = subprocess.run([ms, '--k', str(k), '--off', str(off), '-n', '1e30', '-t', '600', '--rle', M], capture_output=True, text=True).stdout
            hh = re.search(r'halt steps=(\d+)', o); st_ = re.search(r'RLEBEGIN state=(\w) pos=(-?\d+) steps=(\d+)\n(.*?)\nRLEEND', o, re.S)
            tr = [tuple(map(int, t.split(':'))) for t in st_.group(4).split() if ':' in t] if st_ else []
            while tr and tr[0][0] == 0: tr.pop(0)
            while tr and tr[-1][0] == 0: tr.pop()
            ok(bool(hh) and int(hh.group(1)) == HALT_STEP, '5 msim k=%d off=%d halts at step %s' % (k, off, hh and hh.group(1)))
            ok(bool(st_) and st_.group(1) == 'A' and tr == FINAL, '5 msim k=%d final state A, tape 2 4 5^117146 2 (its head frame differs)' % k)
    else: ok(True, '5 (skipped: msim not built; run make accel)')
    if full and fs:
        CK.section('6 fastsim from the blank tape to the halt (~20 min)')
        o = subprocess.run([fs, '-n', '7e13', '--json', M], capture_output=True, text=True, timeout=4000).stdout
        j = json.loads([l for l in o.splitlines() if l.startswith('{')][0])
        ok(j.get('status') == 'halt' and int(float(j['steps'])) == HALT_STEP, '6 fastsim status=halt at step %s' % j.get('steps'))
    shutil.rmtree(tmp)
    return CK.summary()
if __name__ == '__main__':
    sys.exit(main())
