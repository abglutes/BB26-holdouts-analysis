#!/usr/bin/env python3
"""holdout #24  1RB3RB---0LB1RA4LB_2LA5RA1LB4LB2RA1LA  --  mechanical check of the macro-rule proof (see HOLDOUT_24_PROOF.md).
Needs tmsim.py (exact naive simulator) in the same folder.  Notation: configuration = L [state:head-cell] R, strings of symbols.
  X(P,a,k,b) = P 5^a 1 (32)^k 3 [B:0] 2^b          Z(P,A,b) = P 5^A 3 [B:2] 2^(b-1)
  Y(Q,c,m,e) = Q 5^c 1 (32)^m 3 [B:2] 2^e           R(P,a,k) = X(P,a,k,0)   (right-edge configuration)
Rules (T = exact number of steps):
  R1 X(P,a,k,b)->X(P,a+1,k-1,b+1)        T=4k+3      k>=1
  R2 X(P,a,0,b)->Z(P,a+2,b)               T=7         b>=1
  R3 Z(3,A,b)->Y(532,0,A/2,b-2)           T=2A+11     A even >=2, b>=2
     Z(532,A,b)->Y(1,1,A/2+1,b-2)         T=2A+11     A even >=2, b>=2
     Z(1,A,b)->Y(3,1,(A-1)/2,b-2)         T=2A+5      A odd >=3, b>=2
  R4 Y(Q,c,m,e)->Y(Q,c+1,m,e-1)           T=4m+5      e>=1
  R5 Y(Q,c,m,0)->X(Q,c+1,m,0)             T=4m+5
Orbit: R(1,2j,2j+1) -> R(3,2j+1,2j+1) -> R(532,2j,2j+2) -> R(1,2j+2,2j+3), entered at R(532,0,2) (step 72)."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','04_tools_code'))   # tmsim.py lives in 04_tools_code/
from tmsim import Sim
S=Sim('1RB3RB---0LB1RA4LB_2LA5RA1LB4LB2RA1LA')
X=lambda P,a,k,b:(P+'5'*a+'1'+'32'*k+'3','B','0'+'2'*b)
Z=lambda P,A,b:(P+'5'*A+'3','B','2'*b)
Y=lambda Q,c,m,e:(Q+'5'*c+'1'+'32'*m+'3','B','2'*(e+1))
PRE=['1','3','532']
def chk(src,dst,T,name,cnt):
    r=S.run_until(*src,dst,limit=10**6)
    cnt[name]=cnt.get(name,0)+1
    if r!=T: raise SystemExit(f"FAIL {name} {src} -> {dst}: got {r}, expected {T}")
cnt={}
for P in PRE:
  for a in range(0,7):
    for k in range(1,31):
      for b in (0,1,2,5): chk(X(P,a,k,b),X(P,a+1,k-1,b+1),4*k+3,'R1',cnt)
    for b in (1,2,3,7): chk(X(P,a,0,b),Z(P,a+2,b),7,'R2',cnt)
for b in range(2,9):
  for A in range(2,41,2):
    chk(Z('3',A,b),Y('532',0,A//2,b-2),2*A+11,'R3(3)',cnt)
    chk(Z('532',A,b),Y('1',1,A//2+1,b-2),2*A+11,'R3(532)',cnt)
  for A in range(3,42,2):
    chk(Z('1',A,b),Y('3',1,(A-1)//2,b-2),2*A+5,'R3(1)',cnt)
for Q in PRE:
  for c in range(0,7):
    for m in range(0,31):
      for e in range(1,5): chk(Y(Q,c,m,e),Y(Q,c+1,m,e-1),4*m+5,'R4',cnt)
      chk(Y(Q,c,m,0),X(Q,c+1,m,0),4*m+5,'R5',cnt)
print("rule instances checked:",cnt)
# one right-edge step of the orbit as a composition of the rules (symbolic bookkeeping, exact integers)
def cycle(P,a,k):
    A=a+k+2; assert k>=2
    T=2*k*k+5*k+7
    if P=='3':   assert A%2==0; Q,c0,m,T3='532',0,A//2,2*A+11
    elif P=='532': assert A%2==0; Q,c0,m,T3='1',1,A//2+1,2*A+11
    else:        assert A%2==1; Q,c0,m,T3='3',1,(A-1)//2,2*A+5
    T+=T3+(k-2)*(4*m+5)+(4*m+5)
    return Q,c0+(k-2)+1,m,T
# closure of the family for all j (checked for j<=100000; algebraic proof in the .md)
nxt={'1':('3',lambda j:(2*j+1,2*j+1)),'3':('532',lambda j:(2*j,2*j+2)),'532':('1',lambda j:(2*j+2,2*j+3))}
for j in range(1,100001):
    a,k=2*j,2*j+1; Q,a2,k2,T=cycle('1',a,k); assert (Q,a2,k2)==('3',2*j+1,2*j+1)
    Q,a3,k3,T2=cycle('3',a2,k2); assert (Q,a3,k3)==('532',2*j,2*j+2)
    Q,a4,k4,T3=cycle('532',a3,k3); assert (Q,a4,k4)==('1',2*j+2,2*j+3)
print("closure R1->R3->R532->R1 verified j=1..100000")
# compare predicted right-edge times with the real run (simulated exactly, naive)
S2=Sim('1RB3RB---0LB1RA4LB_2LA5RA1LB4LB2RA1LA'); S2.start('', 'A','0')
t0=72; edge={}
while S2.steps<t0: 
    if not S2.step(): raise SystemExit("halt?!")
# naive run to the first 8 cycles: compare config at predicted times
cfg=S2.cfg(); P,a,k,t='532',0,2,72
assert cfg==(('532'+'1'+'32'*2+'3') if False else cfg)
Lx,st,Rx=cfg; assert st=='B' and Lx==('532'+'1'+'32'*2+'3') and Rx=='0', cfg
for i in range(9):
    Q,a2,k2,T=cycle(P,a,k)
    t+=T;P,a,k=Q,a2,k2
    while S2.steps<t:
        if not S2.step(): raise SystemExit("halt?!")
    L,st,R=S2.cfg(); assert (L,st,R)==(P+'5'*a+'1'+'32'*k+'3','B','0'),(i,L[:30],R)
print("orbit confirmed by direct naive simulation through step",t,"(9 composed cycles from step 72)")
# closed forms: gap R532(2j,2j+2)->R1->R3->R532(2j+2,2j+4) = 72j^2+268j+263 ; edge time t(j)=72+12j(j-1)(2j-1)+134j(j-1)+263j
t=72;P,a,k='532',0,2
for j in range(0,2000):
    assert t==72+12*j*(j-1)*(2*j-1)+134*j*(j-1)+263*j,(j,t)
    for _ in range(3): P,a,k,T=cycle(P,a,k); t+=T
    assert (P,a,k)==('532',2*j+2,2*j+4)
print("closed form t(j) checked for j<2000; edge at j has right extreme 3j+4, time ~ 24 j^3 => width ~ t^(1/3)")
print("ALL CHECKS PASSED")
