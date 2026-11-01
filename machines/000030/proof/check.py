#!/usr/bin/env python3
"""Holdout #30 checker: 1RB3LA4RA1RB5LA0LA_2LA5RB4RB3RA---0LB
Usage: python3 check.py [path/to/fastsim] [kmax=20]
Checks (all exact, via fastsim; NOT a proof of non-halting):
 1 left-record law t_n = 34F_n+22F_{n-1}-9n-22 (n=1..39 here; 47 verified to 1.4e11 offline)
 2 right records E_m = t_m+3m at cell 2m, cell 2m+1 at E_m+1
 3 rule F(k)->F(k+1) in 34F_{k-1}+22F_{k-2}-9 steps from a synthetic tape
 4 negative test: 0 3^k (23)^j 2 0232 halts for every j != k-3
"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..'))
from bb.proof import *
FS=sys.argv[1] if len(sys.argv)>1 else './fastsim'
KMAX=int(sys.argv[2]) if len(sys.argv)>2 else 20
M='1RB3LA4RA1RB5LA0LA_2LA5RB4RB3RA---0LB'
F=[0,1]
for _ in range(100):F.append(F[-1]+F[-2])
def run(*a):return fs(FS,M,a)
def spec(s):
    t=[];i=0
    while i<len(s):
        j=i
        while j<len(s) and s[j]==s[i]:j+=1
        t.append('%sx%d'%(s[i],j-i));i=j
    return ','.join(t)
def fam(k):return '0'+'3'*k+'23'*(k-3)+'2'+'0232'
C=Checker(quiet=True)
# 1,2 records (run to 1.5e11 is ~ seconds with fastsim)
out=run('-n','1e10','--records','80')
L,R=parse_records(out)
Lt=dict(L);Rt=dict(R)
nl=0
Lt={-k:v for k,v in Lt.items()}
for n in sorted(Lt):
    if n>39:break
    nl+=1
    C.ok(Lt[n]==34*F[n]+22*F[n-1]-9*n-22,'left record %d'%n)
nr=0
for m in range(1,30):
    if 2*m in Rt and 2*m+1 in Rt:
        nr+=1
        C.ok(Rt[2*m]==Lt[m]+3*m and Rt[2*m+1]==Rt[2*m]+1,'right pair %d'%m)
print('left records checked:',nl,' right pairs checked:',nr)
# 3 rule
for k in range(3,KMAX+1):
    dl=34*F[k-1]+22*F[k-2]-9
    o=run('-n',str(dl),'--at',str(dl),'--dense','--records','1','--tape',spec(fam(k)),'--head','0','--state','A')
    d=[l for l in o.splitlines() if l.startswith('dense')][0].split()
    at=[l for l in o.splitlines() if l.startswith('at ')][0]
    lf=[l for l in o.splitlines() if l.startswith('left_records')][0]
    C.ok(d[3]==fam(k+1) and int(d[1])==-1 and 'state=A' in at and '-1@%d'%dl in lf,'rule F(%d)->F(%d)'%(k,k+1))
print('rule F(k)->F(k+1) checked k=3..%d'%KMAX)
# 4 negative
nh=0;tot=0
for k in range(3,7):
    for j in range(0,10):
        s='0'+'3'*k+'23'*j+'2'+'0232'
        o=run('-n','3e6','--tape',spec(s),'--head','0','--state','A')
        st=[l for l in o.splitlines() if l.startswith('status')][0]
        halted='halt' in st
        tot+=1
        C.ok(halted==(j!=k-3),'negative test k=%d j=%d: halts iff j != k-3'%(k,j))
        nh+=halted
print('negative test: %d tapes, %d halt, expected all but the family j=k-3'%(tot,nh))
sys.exit(C.summary())
