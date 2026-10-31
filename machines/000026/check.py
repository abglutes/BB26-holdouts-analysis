#!/usr/bin/env python3
"""holdout #26  1RB3LB5LB4LA1LB1RB_2LA4RA3RB2LB2RA---  --  mechanical check of the macro-rule proof (see holdout26_PROOF.md).
Self-contained exact naive simulator (no tmsim dependency).  Optional: ./fastsim/fastsim (or argv[1]) for large-parameter and record-list cross-checks.
Halt cell: B5 (state B reading 5).  Notation (tape = whole written region, blank elsewhere, head on blank cell just right of it, state B):
  X(a,b) = 2^a 1 3^b [B:0]            Y(a,b) = 2^a 1 3^b 2 1 [B:0]
Rules (T = exact steps from the config to the first arrival of the head at a new right-edge cell):
  R0  X(a,b)  b=0 (mod 3) -> X(b/3+1-a, 2b/3+2a+2)                     T0 = 13+20b/3-2a^2+4ab/3+2b^2/9
  R2  X(a,b)  b=2 (mod 3) -> Y(a'', b'')  a''=(b+1)/3-a, b''=(2b+2)/3+2a   T2 = 77/9-8a/3+52b/9-2a^2+4ab/3+2b^2/9
  R1  X(a,b)  b=1 (mod 3) -> HALT (reads B5) after H1 = 86/9-4a/3+56b/9-2a^2+4ab/3+2b^2/9 steps
  RY  Y(a,b)  (any b)     -> X(a+1,b+2)                                  TY = 2b+11
  domain of R0/R2/R1: 1 <= a <= floor(b/3)+1 ; RY: a>=1,b>=1.
Orbit: X(a,6a) -R0-> X(a+1,6a+2) -R2-> Y(a,6a+4) -RY-> X(a+1,6a+6); entered at X(1,6) at step 52.
"""
import sys,os,subprocess,re
from fractions import Fraction as F
M='1RB3LB5LB4LA1LB1RB_2LA4RA3RB2LB2RA---'
TT={}
for s,part in enumerate(M.split('_')):
    for c in range(len(part)//3):
        e=part[3*c:3*c+3]; TT[(s,c)]=None if e=='---' else (int(e[0]),1 if e[1]=='R' else -1,ord(e[2])-65)
def arrive(left,right,limit=10**8):
    """tape = left+right cells (strings of digits); head on the first blank cell right of 'left'.  Returns ('ARR',steps,tapestring)
    at the first step where the head moves onto a never-visited right cell, or ('HALT',steps).  State B."""
    tape=dict(enumerate(int(ch) for ch in left)); pos=len(left); q=1; mx=pos; steps=0
    while steps<limit:
        tr=TT[(q,tape.get(pos,0))]
        if tr is None: return ('HALT',steps)
        w,d,nq=tr; tape[pos]=w; pos+=d; q=nq; steps+=1
        if pos>mx:
            lo=min(tape); s=''.join(str(tape.get(k,0)) for k in range(lo,pos+1))
            return ('ARR',steps,s.lstrip('0'),q)
    raise SystemExit('limit')
def Xs(a,b): return '2'*a+'1'+'3'*b
def Ys(a,b): return '2'*a+'1'+'3'*b+'21'
def T0(a,b): return 13+F(20*b,3)-2*a*a+F(4*a*b,3)+F(2*b*b,9)
def T2(a,b): return F(77,9)-F(8*a,3)+F(52*b,9)-2*a*a+F(4*a*b,3)+F(2*b*b,9)
def H1(a,b): return F(86,9)-F(4*a,3)+F(56*b,9)-2*a*a+F(4*a*b,3)+F(2*b*b,9)
def TY(b): return 2*b+11
def amax(b): return b//3+1
cnt={'R0':0,'R2':0,'R1':0,'RY':0}
BMAX=int(os.environ.get('BMAX','45'))
for b in range(3,BMAX+1):
    for a in range(1,amax(b)+1):
        r=arrive(Xs(a,b),'')
        if b%3==0:
            t=T0(a,b); a2,b2=b//3+1-a,2*b//3+2*a+2
            assert r[0]=='ARR' and r[1]==t and r[2]==(Xs(a2,b2)+'0').lstrip('0') and r[3]==1,('R0',a,b,r[:2]); cnt['R0']+=1
        elif b%3==2:
            t=T2(a,b); a2,b2=(b+1)//3-a,(2*b+2)//3+2*a
            assert r[0]=='ARR' and r[1]==t and r[2]==(Ys(a2,b2)+'0').lstrip('0') and r[3]==1,('R2',a,b,r[:2]); cnt['R2']+=1
        else:
            assert r==('HALT',H1(a,b)),('R1',a,b,r); cnt['R1']+=1
    for a in range(1,12):
        r=arrive(Ys(a,b),'')
        assert r[0]=='ARR' and r[1]==TY(b) and r[2]==(Xs(a+1,b+2)+'0').lstrip('0') and r[3]==1,('RY',a,b,r[:2]); cnt['RY']+=1
print('naive rule instances checked (b<=%d):'%BMAX,cnt)
# negative direction: the rules really need the domain bound / the tail (they fail outside)
neg=0
for b in (12,15,18,14,17):
    a=amax(b)+1; r=arrive(Xs(a,b),'')
    pred=T0(a,b) if b%3==0 else T2(a,b)
    assert not (r[0]=='ARR' and r[1]==pred); neg+=1
print('negative checks (a just above domain bound: rule T formula is wrong):',neg)
# 2. cycle algebra: polynomial identities (all <= quadratic in a, so many exact points suffice); here j=1..200000
for a in range(1,200001):
    b=6*a
    assert b//3+1-a==a+1 and 2*b//3+2*a+2==6*a+2                       # R0 lands on X(a+1,6a+2)
    assert ((6*a+2)+1)//3-(a+1)==a and (2*(6*a+2)+2)//3+2*(a+1)==6*a+4  # R2 (from X(a+1,6a+2)) lands on Y(a,6a+4)
    assert (6*a+4)+2==6*(a+1)-0 and a+1==a+1                           # RY lands on X(a+1,6a+6)=X(a',6a')
    assert 1<=a+1<=amax(6*a+2) and 1<=a<=amax(6*a) and (6*a+2)%3==2 and (6*a)%3==0   # inside rule domains, residues avoid b=1 mod 3 tailless
    assert T0(a,6*a)==14*a*a+40*a+13 and T2(a+1,6*a+2)==14*a*a+44*a+19 and TY(6*a+4)==12*a+19
    assert 14*a*a+40*a+13+14*a*a+44*a+19+12*a+19==28*a*a+96*a+51
print('cycle algebra X(a,6a)->X(a+1,6a+2)->Y(a,6a+4)->X(a+1,6a+6) closed, cost 28a^2+96a+51, checked a<=200000')
# 3. entry from the blank tape
tape={};pos=0;q=0;st=0
for _ in range(52):
    w,d,nq=TT[(q,tape.get(pos,0))];tape[pos]=w;pos+=d;q=nq
lo=min(tape);hi=max(tape);cfg=''.join(str(tape.get(k,0)) for k in range(lo,hi+1))
assert q==1 and pos==hi+1 and cfg==Xs(1,6),(q,pos,cfg)
print('entry: blank tape -> X(1,6)=2 1 3^6 [B:0] after exactly 52 steps (state B, head on new right cell)')
# 4. closed form for X-start times and right-edge events
def tau(a): return 52+F(14,3)*(a-1)*a*(2*a-1)+48*a*(a-1)+51*(a-1)
t=52
for a in range(1,200001):
    if a<=5000: assert t==tau(a)
    t+=28*a*a+96*a+51
print('tau(a)=52+(14/3)(a-1)a(2a-1)+48a(a-1)+51(a-1) checked a<=5000 ; right-edge events of cycle a: tau+14a^2+40a+13, tau+28a^2+84a+32, tau(a+1)')
# 5. direct naive simulation of the orbit for the first cycles (independent of the rules)
def naive_snapshots(times):
    tape={};pos=0;q=0;t=0;out={}
    for T in sorted(times):
        while t<T:
            w,d,nq=TT[(q,tape.get(pos,0))];tape[pos]=w;pos+=d;q=nq;t+=1
        lo=min(tape);hi=max(tape);out[T]=(q,''.join(str(tape.get(k,0)) for k in range(lo,max(hi,pos)+1)).strip('0'),pos-lo)
    return out
A=20; times=[]
for a in range(1,A):
    ta=int(tau(a)); times+= [ta,ta+14*a*a+40*a+13,ta+28*a*a+84*a+32]
sn=naive_snapshots(times)
for a in range(1,A):
    ta=int(tau(a))
    assert sn[ta][0]==1 and sn[ta][1]==Xs(a,6*a)
    assert sn[ta+14*a*a+40*a+13][1]==Xs(a+1,6*a+2)
    assert sn[ta+28*a*a+84*a+32][1]==Ys(a,6*a+4)
print('direct naive simulation confirms the orbit tapes at all predicted event times, a<20 (t up to %d)'%times[-1])
# 5b. left-record law (new minimum positions): in cycle a the two R0 / R2 excursions each push the left end two cells further
#     R0 offset 4a^2+5a+b-4 and R2 offset 4a^2+5a+b-4 (b = parameter of the config the rule starts from); derived by exact fit on a naive grid (204 cases each)
def left_events(T):
    tape={};pos=0;q=0;mn=0;ev=[]
    for t in range(1,T+1):
        w,d,nq=TT[(q,tape.get(pos,0))];tape[pos]=w;pos+=d;q=nq
        if pos<mn: mn=pos;ev.append((t,pos))
    return ev
tlast=int(tau(A))   # all events of cycles a<A-1 are before tau(A)
ev=dict((p,t) for t,p in left_events(tlast))
pred={}
for a in range(1,A):
    ta=int(tau(a)); t1=ta+4*a*a+11*a-4; t2=ta+14*a*a+40*a+13+4*(a+1)**2+5*(a+1)+(6*a+2)-4
    pred[-(4*a+1)]=t1; pred[-(4*a+2)]=t1+1; pred[-(4*a+3)]=t2; pred[-(4*a+4)]=t2+1
for p,t in pred.items():
    if -p<=4*(A-1)+2 or True:
        if p in ev: assert ev[p]==t,(p,ev[p],t)
assert all(ev[p]==pred[p] for p in pred if p in ev) and sum(1 for p in pred if p in ev)>=4*(A-2)
print('left-record law: new left minima -(4a+1),-(4a+2) at tau(a)+4a^2+11a-4 (+1); -(4a+3),-(4a+4) at tau(a)+18a^2+59a+20 (+1); naive-checked for a<%d (%d records); left extreme at tau(a) is -4a, right extreme 3a+1'%(A-1,sum(1 for p in pred if p in ev)))
# 6. optional fastsim cross-checks
fs=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','tools','fastsim','fastsim')
if os.path.exists(fs):
    import random
    random.seed(26); bad=0;n=0
    def run(a,b,tail,lim):
        left=[('2',a),('1',1),('3',b)]+([('2',1),('1',1)] if tail else [])
        spec=','.join('%sx%d'%(p,k) for p,k in left)+',0x1'; H=a+1+b+(2 if tail else 0)
        o=subprocess.run([fs,'-n',str(int(lim)),'--engine','block','--records','1','--tape',spec,'--head',str(H),'--state','B',M],capture_output=True,text=True).stdout
        m=re.search(r'right_records: (-?\d+)@(\d+)',o); st=re.search(r'status=(\w+) steps=(\d+)',o)
        return (int(m.group(2)) if m else None),st.group(1),int(st.group(2))
    for b in range(3,151):
        for a in range(1,amax(b)+1):
            T,s,steps=run(a,b,False,(H1(a,b) if b%3==1 else (T0(a,b) if b%3==0 else T2(a,b)))+5); n+=1
            if b%3==1: ok=(s=='halt' and steps==H1(a,b))
            else: ok=(T==(T0(a,b) if b%3==0 else T2(a,b)))
            bad+=not ok
        T,s,steps=run(2,b,True,TY(b)+5); n+=1; bad+=not(T==TY(b))
    for _ in range(40):
        a=random.randint(2,3000); 
        for (aa,bb,tail,pred) in ((a,6*a,False,T0(a,6*a)),(a+1,6*a+2,False,T2(a+1,6*a+2)),(a,6*a+4,True,TY(6*a+4))):
            T,s,steps=run(aa,bb,tail,pred+5); n+=1; bad+=not(T==pred)
    print('fastsim grid b<=150 (all a in domain) + 40 random large cycle states a<=3000: %d runs, %d mismatches'%(n,bad)); assert bad==0
else: print('(fastsim binary not found; optional cross-check skipped)')
print('ALL CHECKS PASSED')
