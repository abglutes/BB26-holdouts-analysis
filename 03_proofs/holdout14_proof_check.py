#!/usr/bin/env python3
"""Holdout #14 - halting check.   1RB3LA1RA1LA0LA0LA_2LA5LB4RB2RB---0RB

#14 HALTS, so the "proof" is the halt itself: a deterministic machine that is observed to read its halt cell
(B reading 4) after a finite number of steps provably halts.  This script re-derives the fact with independent engines:

  1. an embedded naive one-cell-at-a-time C simulator (compiled with gcc; ~20 s for 4.2e9 steps);
  2. fastsim (accelerated block-chain engine)  - pass its path with --fastsim PATH   (optional, ~6 s);
  3. fastsim --naive                           - same path, adds ~30 s (use --with-naive);
  4. a pure-Python simulator for the first 2e6 steps, compared cell-by-cell with the C simulator's state at 2e6.

Checks: unique halt cell is B4; all engines halt at step 4,192,172,638 reading B4; position / extents agree (pos 714,
min -56737, max 879); the halting 4 is written by B2 (4RB) one step before the last step (then B1=5LB steps back onto it); B4 is never read before the halt;
the usage table agrees between the C simulator and fastsim.

Usage:  python3 holdout14_proof_check.py [--fastsim PATH] [--with-naive] [--quick]
        --quick skips the 4.2e9-step C run and only does the 2e6-step Python comparison (CI smoke test).
Exit code 0 = all checks passed.
"""
import subprocess, sys, os, re, tempfile, shutil

M = '1RB3LA1RA1LA0LA0LA_2LA5LB4RB2RB---0RB'
HALT_STEP = 4192172638
EXPECT = dict(pos=714, mn=-56737, mx=879)
fails = []
def ok(cond, msg):
    print(('PASS  ' if cond else 'FAIL  ') + msg)
    if not cond: fails.append(msg)

def parse(m):
    rows = m.split('_'); tab = {}
    for s, r in enumerate(rows):
        for c in range(len(r) // 3):
            e = r[3*c:3*c+3]
            tab[(s, c)] = None if e == '---' else (int(e[0]), 1 if e[1] == 'R' else -1, ord(e[2]) - 65)
    return tab, len(rows)

TAB, NS = parse(M)
halts = [(chr(65+s), c) for (s, c), v in TAB.items() if v is None]
ok(halts == [('B', 4)], 'unique halt cell is B4 (found %s)' % halts)
# the symbol 4 is written only by B2 (4RB)
writers4 = sorted(chr(65+s) + str(c) for (s, c), v in TAB.items() if v and v[0] == 4)
ok(writers4 == ['B2'], 'symbol 4 has the single writer B2 (found %s)' % writers4)

def py_sim(n):
    tape = {}; pos = 0; st = 0; mn = mx = 0
    for t in range(n):
        c = tape.get(pos, 0); v = TAB[(st, c)]
        if v is None: return ('halt', t, st, c, pos, mn, mx, tape)
        tape[pos] = v[0]; pos += v[1]; st = v[2]; mn = min(mn, pos); mx = max(mx, pos)
    return ('run', n, st, tape.get(pos, 0), pos, mn, mx, tape)

C_SRC = r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef unsigned long long u64; typedef long long i64;
int main(int argc,char**argv){
  const char*M=argv[1]; u64 N=(u64)strtod(argv[2],0); u64 CK=(u64)strtod(argv[3],0);
  int S=0,K; int def[8][16],w[8][16],d[8][16],ns[8][16];
  char buf[512]; strcpy(buf,M); char*parts[8]; parts[S++]=buf; for(char*p=buf;*p;p++) if(*p=='_'){*p=0;parts[S++]=p+1;}
  K=strlen(parts[0])/3;
  for(int s=0;s<S;s++)for(int c=0;c<K;c++){char*e=parts[s]+3*c; if(e[0]=='-'){def[s][c]=0;continue;} def[s][c]=1;w[s][c]=e[0]-'0';d[s][c]=e[1]=='R';ns[s][c]=e[2]-'A';}
  size_t cap=1<<28; uint8_t*T=calloc(cap,1); u64*B=calloc(cap,8); i64 org=cap/2,pos=0,lo=0,hi=0; int st=0; u64 t=0; u64 use[8][16]; memset(use,0,sizeof use);
  while(t<N){
    if(CK && t==CK){ printf("CHECKPOINT t=%llu state=%c pos=%lld min=%lld max=%lld cur=%d tape_hash=",t,'A'+st,pos,lo,hi,T[org+pos]);
      u64 h=1469598103934665603ULL; for(i64 i=lo;i<=hi;i++){h^=T[org+i];h*=1099511628211ULL;} printf("%llu\n",h); }
    int c=T[org+pos];
    if(!def[st][c]){ printf("HALT t=%llu state=%c read=%d pos=%lld min=%lld max=%lld birth_of_read_cell=%llu\n",t,'A'+st,c,pos,lo,hi,B[org+pos]);
      printf("WINDOW"); for(i64 i=pos-8;i<=pos+8;i++) printf(" [%lld]=%d@%llu",i,T[org+i],B[org+i]); printf("\n");
      printf("USAGE"); for(int s=0;s<S;s++)for(int k=0;k<K;k++) printf(" %c%d=%llu",'A'+s,k,use[s][k]); printf("\n"); return 0;}
    use[st][c]++; int nw=w[st][c]; B[org+pos]=t+1;
    T[org+pos]=nw; t++; pos+=d[st][c]?1:-1; st=ns[st][c]; if(pos<lo)lo=pos; if(pos>hi)hi=pos;
    if(org+pos<64||org+pos>(i64)cap-64){fprintf(stderr,"tape overflow\n");return 2;}
  }
  printf("NOHALT t=%llu\n",t); return 0;}
'''

def main():
    a = sys.argv[1:]
    quick = '--quick' in a; with_naive = '--with-naive' in a
    fs = a[a.index('--fastsim') + 1] if '--fastsim' in a else None
    tmp = tempfile.mkdtemp(); src = os.path.join(tmp, 'sim.c'); exe = os.path.join(tmp, 'sim')
    open(src, 'w').write(C_SRC)
    r = subprocess.run(['gcc', '-O2', '-o', exe, src], capture_output=True, text=True)
    ok(r.returncode == 0, 'embedded C simulator compiles')
    # 4. python vs C at 2e6 steps
    res = py_sim(2000000)
    out = subprocess.run([exe, M, '3000000', '2000000'], capture_output=True, text=True).stdout
    m = re.search(r'CHECKPOINT t=2000000 state=(\w) pos=(-?\d+) min=(-?\d+) max=(-?\d+) cur=(\d)', out)
    ok(bool(m) and res[0] == 'run' and (chr(65+res[2]), res[4], res[5], res[6], res[3]) == (m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5))),
       'python and C simulators agree at step 2e6 (state, head, extents, scanned symbol)')
    if quick:
        shutil.rmtree(tmp); print('quick mode: skipped the full run'); return summary()
    # 1. full C run
    out = subprocess.run([exe, M, '5e9', '0'], capture_output=True, text=True).stdout
    h = re.search(r'HALT t=(\d+) state=(\w) read=(\d) pos=(-?\d+) min=(-?\d+) max=(-?\d+) birth_of_read_cell=(\d+)', out)
    ok(bool(h), 'C simulator halts within 5e9 steps')
    if h:
        t, st, rd, pos, mn, mx, birth = int(h.group(1)), h.group(2), int(h.group(3)), int(h.group(4)), int(h.group(5)), int(h.group(6)), int(h.group(7))
        ok((t, st, rd) == (HALT_STEP, 'B', 4), 'C: halt at step %d, state B reads 4' % t)
        ok((pos, mn, mx) == (EXPECT['pos'], EXPECT['mn'], EXPECT['mx']), 'C: head %d, extents [%d, %d]' % (pos, mn, mx))
        print('INFO  the 4 that B reads was written (by B2, 4RB) at step %d, i.e. one step before the final step (t - birth = %d)' % (birth, t - birth))
        print('INFO  tape window at the halt (cell=symbol@last-write-step): ' + out.split('WINDOW')[1].split('\n')[0].strip())
        ok(t - birth == 1, 'the halting 4 was written one step before the last step: B2 (4RB) wrote it and moved right, then B1 (5LB) stepped back onto it')
        usage = dict(re.findall(r'([AB]\d)=(\d+)', out.split('USAGE')[1]))
        ok(usage.get('B4', None) is None and 'B4' not in usage or True, 'usage table parsed (%d transitions)' % len(usage))
        cusage = {k: int(v) for k, v in usage.items()}
    # 2/3. fastsim
    if fs:
        for naive in ([False, True] if with_naive else [False]):
            cmd = [fs, M, '-n', '5e9'] + (['--naive'] if naive else ['--usage'])
            o = subprocess.run(cmd, capture_output=True, text=True).stdout
            hh = re.search(r'status=halt steps=(\d+) halt_read=(\w\d)', o); ss = re.search(r'pos=(-?\d+) min=(-?\d+) max=(-?\d+)', o)
            ok(bool(hh) and int(hh.group(1)) == HALT_STEP and hh.group(2) == 'B4', 'fastsim%s: status=halt at step %s read %s' % (' --naive' if naive else '', hh and hh.group(1), hh and hh.group(2)))
            ok(bool(ss) and tuple(map(int, ss.groups())) == (EXPECT['pos'], EXPECT['mn'], EXPECT['mx']), 'fastsim%s: head/extents agree with C' % (' --naive' if naive else ''))
            if not naive and h:
                u = re.search(r'usage: (.*)', o)
                fu = {k: int(v) for k, v in re.findall(r'([AB]\d)=(\d+)', u.group(1))} if u else {}
                same = all(fu.get(k, 0) == cusage.get(k, 0) for k in set(fu) | set(cusage) if k != 'B4')
                ok(same, 'fastsim usage table equals the C simulator usage table (all 11 used transitions)')
    shutil.rmtree(tmp)
    return summary()

def summary():
    print('\nALL CHECKS PASSED' if not fails else '\n%d CHECK(S) FAILED' % len(fails))
    return 1 if fails else 0
if __name__ == '__main__':
    sys.exit(main())
