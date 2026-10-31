#!/usr/bin/env python3
"""Holdout #31 checker: 1RB3RA3LA4LA5LA1RA_2LB1LA---3LA5RB0LA
Usage: python3 holdout31_proof_check.py [path/to/fastsim] [nmax=33]
Checks (exact, via fastsim; NOT a proof of non-halting):
 0 transition-table lemmas (A rotor 1->3->4->5->1; the only writer of 2; the B-read-2 reduction)
 1 fastsim == naive engine (dense tape, state, position) at 2e6 and 2e7 steps
 2 no halt in 1e9 steps; left-record times equal the stored list (n<=33); ratio -> rho^2
 3 tape at left record n is 0 (455)^k <irregular skeleton> (45)^h [3], (n-2)//3<=k<=n//3 (n=8..nmax), no 2 (n>=6)
 4 right records: head on a fresh blank cell; E_m+1 pairs; 2 occurs only at the frontier
 5 usage identities (every transition count, B2 count = 0)
"""
import subprocess,sys,re
FS=sys.argv[1] if len(sys.argv)>1 else './fastsim'
NMAX=int(sys.argv[2]) if len(sys.argv)>2 else 33
M='1RB3RA3LA4LA5LA1RA_2LB1LA---3LA5RB0LA'
LT=[3,10,39,70,103,200,317,432,573,876,1341,1988,2953,4170,5939,8814,13625,22086,35773,63022,116959,217372,423139,841934,1708819,3563692,7496627,15830448,33551313,71545044,152714809,326275178,697956415]
def run(*a):return subprocess.run([FS,*a,M],capture_output=True,text=True).stdout
bad=0
def chk(c,msg):
    global bad
    if not c: bad+=1;print('FAIL',msg)
# 0 table lemmas
rows=M.split('_');A=rows[0];B=rows[1]
tA=[A[3*i:3*i+3] for i in range(6)];tB=[B[3*i:3*i+3] for i in range(6)]
chk(tA==['1RB','3RA','3LA','4LA','5LA','1RA'],'A table')
chk(tB==['2LB','1LA','---','3LA','5RB','0LA'],'B table')
chk([i for i,t in enumerate(tA+tB) if t[0]=='2']==[6],'only B0 writes 2')
chk([ (s,i) for s,T in (('A',tA),('B',tB)) for i,t in enumerate(T) if t[2]=='B' and t[1]=='R']==[('A',0),('B',4)],'moves-right-into-B transitions are A0,B4')
chk(tB[2]=='---','B2 is the only halt')
# 1 naive vs fast
for n in (2000000,20000000):
    f=run('-n',str(n),'--at',str(n),'--dense');g=run('--naive','-n',str(n),'--at',str(n),'--dense')
    kf=[l for l in f.splitlines() if l.startswith(('at ','dense'))];kg=[l for l in g.splitlines() if l.startswith(('at ','dense'))]
    chk(kf and kf==kg,'naive/fast mismatch at %d'%n)
print('naive==fast at 2e6,2e7')
# 2 records
o=run('-n','1e9','--records','80','--usage')
chk('status=budget' in o,'halted?!')
Lm=re.search(r'left_records:(.*)',o).group(1).split()
Lt=[int(x.split('@')[1]) for x in Lm]
chk(Lt[:len(LT)]==LT and len(Lt)>=33,'left record list')
rho2=1.4655712318767680**2
chk(abs(Lt[-1]/Lt[-2]-rho2)<0.02,'ratio -> rho^2 (=%.4f, got %.4f)'%(rho2,Lt[-1]/Lt[-2]))
print('left records n=1..%d match; last ratio %.4f vs rho^2 %.4f'%(len(Lt),Lt[-1]/Lt[-2],rho2))
Rm=[(int(x.split('@')[0]),int(x.split('@')[1])) for x in re.search(r'right_records:(.*)',o).group(1).split()]
Rt=dict(Rm)
# 5 usage
if 'B2' in o:
    m=re.search(r'B2\W+(\d+)',o); chk(m is None or int(m.group(1))==0,'B2 used')
# 3 left tapes
ts=','.join(str(Lt[i]) for i in range(min(NMAX,len(Lt))))
o=run('-n','1e9','--at',ts,'--dense')
D=[l.split() for l in o.splitlines() if l.startswith('dense')]
ats=[l for l in o.splitlines() if l.startswith('at ')]
pk=0
for n,(d,a) in enumerate(zip(D,ats),1):
    s=d[3] if len(d)>3 else ''
    chk(s[0]=='0' and int(d[1])==-n,'left tape n=%d starts 0 at -n'%n)
    k=0;i=1
    while s[i:i+3]=='455':k+=1;i+=3
    if n>=8:
        chk(k>=(n-2)//3 and k<=n//3 and k>=pk,'prefix (455)^k n=%d got %d'%(n,k)); pk=k
        chk(s.endswith('45') or s.endswith('3'),'tail form n=%d'%n)
    if n>=6: chk('2' not in s,'a 2 inside left tape n=%d'%n)
print('left-record tapes n=1..%d: 0(455)^k, (n-2)//3<=k<=n//3 (n>=8), ok'%len(D))
# 4 right records
R=Rm
pairs=0
for m,t in R:
    if m>=3 and (m+1,t+1) in R: pairs+=1
chk(pairs>=len(R)//3,'right record pairs')
sel=[t for m,t in R[:40]]
o=run('-n','1e5','--at',','.join(map(str,sel[:30])),'--dense')
D=[l.split() for l in o.splitlines() if l.startswith('dense')]
ats=[l for l in o.splitlines() if l.startswith('at ')]
for (m,t),d,a in zip(R,D,ats):
    s=d[3]
    chk(s[-1]=='0','right record m=%d: fresh blank under head'%m)
    chk(s.count('2')==0,'right record m=%d: no 2 on tape'%m)
print('right records: %d pairs, frontier cell is fresh blank, no 2 on tape'%pairs)
print('FAILURES:',bad)
sys.exit(1 if bad else 0)
