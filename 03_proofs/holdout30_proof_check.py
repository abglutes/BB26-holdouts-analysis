#!/usr/bin/env python3
"""Holdout #30 checker: 1RB3LA4RA1RB5LA0LA_2LA5RB4RB3RA---0LB
Usage: python3 holdout30_proof_check.py [path/to/fastsim] [kmax=20]
Checks (all exact, via fastsim; NOT a proof of non-halting):
 1 left-record law t_n = 34F_n+22F_{n-1}-9n-22 (n=1..39 here; 47 verified to 1.4e11 offline)
 2 right records E_m = t_m+3m at cell 2m, cell 2m+1 at E_m+1
 3 rule F(k)->F(k+1) in 34F_{k-1}+22F_{k-2}-9 steps from a synthetic tape
 4 negative test: 0 3^k (23)^j 2 0232 halts for every j != k-3
"""
import subprocess,sys
FS=sys.argv[1] if len(sys.argv)>1 else './fastsim'
KMAX=int(sys.argv[2]) if len(sys.argv)>2 else 20
M='1RB3LA4RA1RB5LA0LA_2LA5RB4RB3RA---0LB'
F=[0,1]
for _ in range(100):F.append(F[-1]+F[-2])
def run(*a):return subprocess.run([FS,*a,M],capture_output=True,text=True).stdout
def spec(s):
    t=[];i=0
    while i<len(s):
        j=i
        while j<len(s) and s[j]==s[i]:j+=1
        t.append('%sx%d'%(s[i],j-i));i=j
    return ','.join(t)
def fam(k):return '0'+'3'*k+'23'*(k-3)+'2'+'0232'
bad=0
# 1,2 records (run to 1.5e11 is ~ seconds with fastsim)
out=run('-n','1e10','--records','80')
L=[l for l in out.splitlines() if l.startswith('left_records:')][0].split()[1:]
R=[l for l in out.splitlines() if l.startswith('right_records:')][0].split()[1:]
Lt={int(x.split('@')[0]):int(x.split('@')[1]) for x in L}
Rt={int(x.split('@')[0]):int(x.split('@')[1]) for x in R}
nl=0
for n in range(1,40):
    if n in [-k for k in Lt]: pass
Lt={-k:v for k,v in Lt.items()}
for n in sorted(Lt):
    if n>39:break
    nl+=1
    if Lt[n]!=34*F[n]+22*F[n-1]-9*n-22:bad+=1;print('LEFT FAIL',n)
nr=0
for m in range(1,30):
    if 2*m in Rt and 2*m+1 in Rt:
        nr+=1
        if Rt[2*m]!=Lt[m]+3*m or Rt[2*m+1]!=Rt[2*m]+1:bad+=1;print('RIGHT FAIL',m)
print('left records checked:',nl,' right pairs checked:',nr)
# 3 rule
for k in range(3,KMAX+1):
    dl=34*F[k-1]+22*F[k-2]-9
    o=run('-n',str(dl),'--at',str(dl),'--dense','--records','1','--tape',spec(fam(k)),'--head','0','--state','A')
    d=[l for l in o.splitlines() if l.startswith('dense')][0].split()
    at=[l for l in o.splitlines() if l.startswith('at ')][0]
    lf=[l for l in o.splitlines() if l.startswith('left_records')][0]
    if not(d[3]==fam(k+1) and int(d[1])==-1 and 'state=A' in at and '-1@%d'%dl in lf):
        bad+=1;print('RULE FAIL',k)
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
        if j!=k-3 and not halted:bad+=1;print('NEG FAIL',k,j)
        if j==k-3 and halted:bad+=1;print('FAMILY HALTS',k)
        nh+=halted
print('negative test: %d tapes, %d halt, expected all but the family j=k-3'%(tot,nh))
print('FAILURES:',bad)
sys.exit(1 if bad else 0)
