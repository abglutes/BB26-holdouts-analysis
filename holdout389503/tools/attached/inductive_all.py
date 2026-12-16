#!/usr/bin/env python3
"""Unified inductive Turing-machine deciders, consolidated 2026-12-15.

One source file; Python 3 + SymPy; C++ compiler (g++ by default) for frontier.
Default BB(2,6) cascade: affine -> nested (.075s) -> frontier (2M steps).
Other recovered implementations are explicitly selectable, with experimental
unverified formats gated from N/H output. BB(3,4) affine pilot also included.
Examples:
  python inductive_all.py --list remaining.txt --out results.jsonl
  python inductive_all.py --list remaining.txt.gz --out results.jsonl --method all
  python inductive_all.py --list sample.txt --out research.jsonl --method box
  python inductive_all.py --verify certificates.jsonl
  python inductive_all.py --list bb34.txt --out results34.jsonl --class 34
  python inductive_all.py --help
Normal Python only (not -O). U means undecided. C is never emitted as a decision;
unverified candidates are nested inside U records. Soft CPU budgets are not hard
wall-clock limits. Source modules are reproduced in isolated namespaces below,
with their old standalone entry points removed; no external project files needed.
No new optimisation or formal proof of implementation correctness is claimed.
"""
import argparse, gzip, json, pathlib, subprocess, sys, tempfile, types, time, collections

if not __debug__:
    raise RuntimeError('Do not disable assertions: they are proof obligations.')

# Preserve independent module globals, including the separate checking engines.
def _load(name, source):
    m = types.ModuleType(name)
    m.__file__ = __file__ + ':' + name
    sys.modules[name] = m
    exec(compile(source, m.__file__, 'exec'), m.__dict__)
    return m


# ---- affine_far_pilot.py (original research source) ----
affine_far_pilot = _load('affine_far_pilot', r'''
import gzip,random,time,json,sys
TARGET='1RB3RA4LB4LA0RB3LA_2LA---3LB5RB3RB2LA'
def parse(c):
 return [None if c[i:i+3]=='---' else (int(c[i]),1 if c[i+1]=='R' else -1,ord(c[i+2])-65) for c in [c.replace('_','')] for i in range(0,36,3)]
def records(code,steps=200000,width=512,limit=100):
 m=parse(code); t={};p=q=0;lo=hi=0; rec=[]
 for i in range(steps):
  if (p==lo or p==hi) and not t.get(p,0):
   # only new frontier arrivals, not repeated visits
   side=-1 if p==lo else 1
   if not rec or (side,p)!=(rec[-1][1],rec[-1][2]):
    if not t or p<min(t) or p>max(t):
     seq=[t.get(x,0) for x in range(p+1,max(t,default=p)+1)] if side==-1 else [t.get(x,0) for x in range(p-1,min(t,default=p)-1,-1)]
     runs=[]
     for s in seq:
      if runs and runs[-1][0]==s:runs[-1][1]+=1
      else:runs.append([s,1])
     rec.append((i,side,p,q,tuple(s for s,n in runs),tuple(n for s,n in runs)))
     if len(rec)>=limit:break
  tr=m[q*6+t.get(p,0)]
  if tr is None:return rec,i,True
  w,d,q=tr
  if w:t[p]=w
  else:t.pop(p,None)
  p+=d;lo=min(lo,p);hi=max(hi,p)
  if hi-lo>width:break
 return rec,i+1,False
# Affine expressions c+a*n+b*k. Domains n>=0, 0<=k<K(n).
Z=(0,0,0); O=(1,0,0)
def add(x,y):return tuple(a+b for a,b in zip(x,y))
def sub(x,y):return tuple(a-b for a,b in zip(x,y))
def mul(x,c):return tuple(a*c for a in x)
def positive(x,K=None):
 c,a,b=x
 if K is None:return b==0 and c>0 and a>=0
 # endpoints k=0 and k=K(n)-1
 return c>0 and a>=0 and c+b*(K[0]-1)>0 and a+b*K[1]>=0
class Refuse(Exception):pass
def push(stack,s,l,K):
 if l==Z:return stack
 if not positive(l,K):raise Refuse()
 if not stack and s==0:return stack
 if stack and stack[0][0]==s:return ((s,add(stack[0][1],l)),)+stack[1:]
 return ((s,l),)+stack
def pop(stack,K):
 if not stack:return 0,stack
 s,l=stack[0];v=sub(l,O)
 if v==Z:return s,stack[1:]
 if not positive(v,K):raise Refuse()
 return s,((s,v),)+stack[1:]
def advance(m,C,K=None):
 q,s,L,R=C;tr=m[q*6+s]
 if tr is None:raise Refuse()
 w,d,q2=tr; A,B=(L,R) if d==1 else (R,L)
 length=O
 if q==q2 and B and B[0][0]==s:
  length=add(O,B[0][1]);B=B[1:]
 if q==q2 and not B and s==0: # blank sweep is infinite if starting on unbounded blank, but if consumed finite run? still infinite
  raise Refuse()
 A=push(A,w,length,K);s2,B=pop(B,K)
 return (q2,s2,A,B) if d==1 else (q2,s2,B,A)
def shape(C):return C[:2]+tuple(tuple(s for s,l in a) for a in C[2:])
def lengths(C):return tuple(l for a in C[2:] for s,l in a)
def replace(C,ls):
 it=iter(ls);return C[:2]+tuple(tuple((s,next(it)) for s,l in a) for a in C[2:])
def cfg(rec,delta):
 _,side,_,q,sy,ls=rec;A=tuple((s,(l,d,0)) for s,l,d in zip(sy,ls,delta));return (q,0,(),A) if side==-1 else (q,0,A,())
def certify(m,C,D,maxmacro=1500):
 # Each accepted jump is an induction over an exact symbolic segment.
 hist={};jumps=[];i=0
 while i<maxmacro:
  if C==D:return (i,jumps) if (i or jumps) else None
  sh=shape(C);ls=lengths(C)
  if sh in hist:
   old,j=hist[sh];ds=[sub(x,y) for x,y in zip(ls,old)];period=i-j
   if all(x[1:]==(0,0) for x in ds) and 0<period<=100:
    candidates=set()
    for l,d in zip(ls,ds):
     if d[0]<0 and l[1]>0 and l[1]%(-d[0])==0:
      for leave in range(0,6):
       K=(l[0]//(-d[0])-leave,l[1]//(-d[0]),0)
       if positive(K):candidates.add(K)
    for K in sorted(candidates,reverse=True):
     E=replace(C,[add(l,(0,0,d[0])) for l,d in zip(ls,ds)])
     if not all(positive(l,K) for l in lengths(E)):continue
     try:
      F=E
      for z in range(period):F=advance(m,F,K)
      expected=replace(E,[add(l,d) for l,d in zip(lengths(E),ds)])
      if F!=expected:continue
      G=replace(C,[add(l,mul(K,d[0])) for l,d in zip(ls,ds)])
      if not all(positive(l) for l in lengths(G)):continue
      jumps.append((i,period,K,tuple(d[0] for d in ds)));C=G;hist={};break
     except Refuse:pass
    else:pass
    if not hist:continue
  hist[sh]=(ls,i)
  try:C=advance(m,C)
  except Refuse:return None
  i+=1
  if len(lengths(C))>100:return None
 return None
def infer(rs,maxperiod=12):
 for side in [-1,1]:
  r=[x for x in rs if x[1]==side]
  for p in range(1,maxperiod+1):
   if len(r)<3*p:continue
   # three consecutive blocks agree; choose the latest blocks to avoid zero-length boundary cases
   b=r[-3*p:];ds=[]
   for i in range(p):
    x,y,z=b[i],b[i+p],b[i+2*p]
    if x[3:5]!=y[3:5] or y[3:5]!=z[3:5]:break
    d=tuple(v-u for u,v in zip(x[5],y[5]));e=tuple(v-u for u,v in zip(y[5],z[5]))
    if d!=e or min(d,default=0)<0:break
    ds.append(d)
   if len(ds)==p:
    yield b[-p:],ds

def decide(code,steps=200000,limit=80):
 start=time.process_time();rs,t,h=records(code,steps,512,limit)
 if h:return dict(status='H',steps=t,cpu=time.process_time()-start)
 tried=0
 for b,ds in infer(rs):
  tried+=1;C=[cfg(r,d) for r,d in zip(b,ds)];D=replace(C[0],[add(l,(l[1],0,0)) for l in lengths(C[0])]);proof=[]
  for x,y in zip(C,C[1:]+[D]):
   res=certify(parse(code),x,y)
   if res is None:break
   proof.append(res)
  if len(proof)==len(C):return dict(status='N',steps=t,cpu=time.process_time()-start,base=b,delta=ds,proof=proof,tried=tried)
 return dict(status='U',steps=t,cpu=time.process_time()-start,records=len(rs),tried=tried)


''')

# ---- iterative_affine.py (original research source) ----
iterative_affine = _load('iterative_affine', r'''
"""Iterative arithmetic rule acceleration. Exact integer arithmetic; no fitted jumps."""
from affine_far_pilot import *
import argparse

def const(C): return all(l[1:]==(0,0) for l in lengths(C))
def cost(m,C):
 q,s,L,R=C; w,d,Q=m[6*q+s]; B=R if d==1 else L
 return add(O,B[0][1]) if q==Q and B and B[0][0]==s else O

def rule(m,C,ds,period,K):
 # K=None: unbounded k represented by n; finite: k bounded by K.
 E=replace(C,[add(l,(0,d,0) if K is None else (0,0,d)) for l,d in zip(lengths(C),ds)])
 domain=None if K is None else (K,0,0)
 if not all(positive(l,domain) for l in lengths(E)):return None
 F=E; total=Z
 try:
  for _ in range(period):
   total=add(total,cost(m,F));F=advance(m,F,domain)
 except (Refuse,TypeError):return None
 G=replace(E,[add(l,(d,0,0)) for l,d in zip(lengths(E),ds)])
 if F!=G or not all(positive(l,domain) for l in lengths(G)):return None
 return total

def run(code, budget=.15, maxmacro=30000, maxsteps=10**30, trace=False):
 start=time.process_time();m=parse(code);C=(0,0,(),());hist={}; rules={}; events=[];steps=0;macro=0;jumps=0;skipped=0;ordinary=0;maxjump=0
 def result(status,reason):
  return dict(code=code,status=status,reason=reason,steps=steps,macro=macro,jumps=jumps,skipped=skipped,maxjump=maxjump,cpu=time.process_time()-start,events=events+([['step',ordinary]] if ordinary else []) if trace or status in ('H','N') else None,final=C if trace else None)
 def flush():
  nonlocal ordinary
  if ordinary:events.append(['step',ordinary]);ordinary=0
 while macro<maxmacro and steps<maxsteps and time.process_time()-start<budget:
  q,s,L,R=C;tr=m[6*q+s]
  if tr is None:return result('H','halt instruction')
  B=R if tr[1]==1 else L
  if tr[2]==q and s==0 and not B:
   flush();events.append(['blank']);return result('N','infinite blank sweep')
  sh=shape(C);ls=lengths(C);old=hist.get(sh); candidates=list(rules.get(sh,[]))
  if old:
   prev,at=old; period=macro-at
   if 0<period<=80:
    ds=tuple(l[0]-v[0] for l,v in zip(ls,prev))
    if (period,ds) not in candidates:candidates.append((period,ds))
  jumped=False
  for period,ds in candidates:
   if all(d>=0 for d in ds):
    if rule(m,C,ds,period,None) is not None:
     flush();events.append(['infinite',period,ds]);return result('N','unbounded inductive rule')
   else:
    K=min((l[0]-1)//(-d) for l,d in zip(ls,ds) if d<0)
    # Halve if some intermediate guard imposes a tighter bound.
    for _ in range(5):
     if K<2:break
     total=rule(m,C,ds,period,K)
     if total is not None:
      G=replace(C,[add(l,(K*d,0,0)) for l,d in zip(ls,ds)])
      if not all(positive(l) for l in lengths(G)):break
      jump=K*total[0]+total[2]*K*(K-1)//2
      flush();events.append(['jump',period,ds,K]);C=G;steps+=jump;skipped+=jump;maxjump=max(maxjump,jump);jumps+=1;hist.clear();jumped=True
      if (period,ds) not in rules.get(sh,[]):rules.setdefault(sh,[]).append((period,ds))
      break
     K//=2
   if jumped:break
  if jumped:continue
  hist[sh]=(ls,macro)
  try:
   v=cost(m,C)[0];C=advance(m,C)
  except Refuse:return result('U','unsupported sweep')
  steps+=v;macro+=1;ordinary+=1
  if len(lengths(C))>200:return result('U','run limit')
 return result('U','budget or limit')

''')

# ---- nested_affine.py (original research source) ----
nested_affine = _load('nested_affine', r'''
from iterative_affine import *
from collections import defaultdict

def replay(m,C,actions):
 for e in actions:
  if e[0]=='s':C=advance(m,C);continue
  _,p,ds,K,idx=e;ls=lengths(C)
  if len(ls)!=len(ds) or ds[idx]>=0 or ls[idx][1]%(-ds[idx]):raise Refuse()
  b=ls[idx][1]//(-ds[idx]);bound=(K,b,0)
  if K<2 or b<0:raise Refuse()
  E=replace(C,[add(l,(0,0,d)) for l,d in zip(ls,ds)])
  if not all(positive(l,bound) for l in lengths(E)):raise Refuse()
  F=E
  for _ in range(p):F=advance(m,F,bound)
  if F!=replace(E,[add(l,(d,0,0)) for l,d in zip(lengths(E),ds)]):raise Refuse()
  C=replace(C,[add(l,mul(bound,d)) for l,d in zip(ls,ds)])
  if not all(positive(l) for l in lengths(C)):raise Refuse()
 return C

def run_nested(code,budget=.15,maxsteps=10**30,trace=False):
 start=time.process_time();m=parse(code);C=(0,0,(),());hist={};outer={};rules=defaultdict(list);actions=[];steps=0;jumps=0;skipped=0;macro=0;attempts=0;maxjump=0
 def result(status,reason):return dict(code=code,status=status,reason=reason,steps=steps,cpu=time.process_time()-start,jumps=jumps,skipped=skipped,maxjump=maxjump,macro=macro,nested_attempts=attempts,events=actions if trace or status!='U' else None)
 while macro<30000 and steps<maxsteps and time.process_time()-start<budget:
  q,s,L,R=C;tr=m[6*q+s]
  if tr is None:return result('H','halt instruction')
  B=R if tr[1]==1 else L
  if tr[2]==q and s==0 and not B:actions.append(('blank',));return result('N','infinite blank sweep')
  sh=shape(C);ls=lengths(C);old=outer.get(sh)
  if old:
   P,at=old;seg=actions[at:];ds=tuple(l[0]-v[0] for l,v in zip(ls,lengths(P)))
   if 0<len(seg)<=160 and any(e[0]=='j' for e in seg) and all(d>=0 for d in ds):
    attempts+=1;E=replace(P,[add(l,(0,d,0)) for l,d in zip(lengths(P),ds)])
    try:
     F=replay(m,E,seg)
     if F==replace(E,[add(l,(d,0,0)) for l,d in zip(lengths(E),ds)]):
      actions.append(('nested',at,ds));return result('N','nested inductive cycle')
    except (Refuse,TypeError,IndexError):pass
  outer[sh]=(C,len(actions));old=hist.get(sh);cand=list(rules[sh])
  if old:
   prev,at=old;p=macro-at
   if 0<p<=80:
    ds=tuple(l[0]-v[0] for l,v in zip(ls,prev));item=(p,ds)
    if item not in cand:cand.append(item)
  jumped=False
  for p,ds in cand:
   if all(d>=0 for d in ds):
    if rule(m,C,ds,p,None) is not None:actions.append(('infinite',p,ds));return result('N','unbounded inductive rule')
   else:
    K,idx=min(((l[0]-1)//(-d),i) for i,(l,d) in enumerate(zip(ls,ds)) if d<0)
    for _ in range(5):
     if K<2:break
     v=rule(m,C,ds,p,K)
     if v is not None:
      G=replace(C,[add(l,(K*d,0,0)) for l,d in zip(ls,ds)])
      if not all(positive(l) for l in lengths(G)):break
      jump=K*v[0]+v[2]*K*(K-1)//2;actions.append(('j',p,ds,K,idx));C=G;steps+=jump;skipped+=jump;maxjump=max(maxjump,jump);jumps+=1;hist.clear();jumped=True
      if (p,ds) not in rules[sh]:rules[sh].append((p,ds))
      break
     K//=2
   if jumped:break
  if jumped:continue
  hist[sh]=(ls,macro)
  try:v=cost(m,C)[0];C=advance(m,C)
  except Refuse:return result('U','unsupported sweep')
  steps+=v;macro+=1;actions.append(('s',))
  if len(lengths(C))>200:return result('U','run limit')
 return result('U','budget or limit')

''')

# ---- verify_affine_certificates.py (original research source) ----
verify_affine_certificates = _load('verify_affine_certificates', r'''
"""Independent checker for affine run-length induction certificates.
Uses left-to-right tape runs and SymPy linear expressions, not the learner's stack code.
Checks blank reachability by ordinary cell simulation and all macro/jump obligations.
"""
import sympy as sp
import json,sys,time
n,k=sp.symbols('n k',integer=True,nonnegative=True)
def require(x):
 if not x:raise ValueError('certificate obligation failed')
def expression(x):return sp.Integer(x[0])+x[1]*n+x[2]*k
def positive(x,K=None):
 x=sp.expand(x)
 require(x.is_polynomial(n,k) and (x==0 or sp.Poly(x,n,k).total_degree()<=1))
 if K is None:
  require(not x.has(k));ends=[x]
 else:
  ends=[x.subs(k,0),x.subs(k,K-1)]
 return all(y.subs(n,0)>0 and sp.diff(y,n)>=0 for y in ends)
def parse(code):
 z=code.split('_');require(len(z)==2 and all(len(t)==18 for t in z))
 table=[]
 for a in ''.join(z)[::3]:pass
 for j in range(0,36,3):
  t=''.join(z)[j:j+3]
  if t=='---':table.append(None)
  else:
   require(t[0] in '012345' and t[1] in 'LR' and t[2] in 'AB');table.append((int(t[0]),1 if t[1]=='R' else -1,ord(t[2])-65))
 return table
# State = (q, scanned symbol, left runs in physical order, right runs in physical order).
def canonical(C,K=None):
 q,s,L,R=C
 require(q in (0,1) and s in range(6))
 for side in (L,R):
  require(all(a in range(6) and positive(b,K) for a,b in side))
  require(all(side[i][0]!=side[i+1][0] for i in range(len(side)-1)))
 require(not L or L[0][0]!=0);require(not R or R[-1][0]!=0)
 return C
def normalize(runs,K):
 out=[]
 for s,l in runs:
  l=sp.expand(l)
  if l==0:continue
  require(positive(l,K))
  if out and out[-1][0]==s:out[-1]=(s,sp.expand(out[-1][1]+l))
  else:out.append((s,l))
 return out
def macro(M,C,K=None):
 q,s,L,R=canonical(C,K);tr=M[6*q+s];require(tr is not None)
 w,d,Q=tr;L=list(L);R=list(R)
 # Mirror only for computing a rightward move; restore physical order afterwards.
 if d==-1:L,R=R[::-1],L[::-1]
 count=sp.Integer(1)
 if q==Q and R and R[0][0]==s:
  count+=R.pop(0)[1]
 require(not(q==Q and not R and s==0))
 L=normalize(L+[(w,count)],K)
 if L and L[0][0]==0:L.pop(0)
 if R:
  S,l=R.pop(0)
  if l!=1:
   require(positive(l-1,K));R.insert(0,(S,sp.expand(l-1)))
 else:S=0
 if d==-1:L,R=R[::-1],L[::-1]
 return canonical((Q,S,tuple(L),tuple(R)),K)
def from_record(r,d):
 t,side,p,q,sy,ls=r;require(side in (-1,1) and len(sy)==len(ls)==len(d));a=tuple((s,sp.Integer(l)+v*n) for s,l,v in zip(sy,ls,d))
 return canonical((q,0,(),a) if side==-1 else (q,0,a[::-1],()))
def modify(C,ds,factor):
 q,s,L,R=C;require(len(ds)==len(L)+len(R));# certificate lengths are nearest-first on both sides
 dl=ds[:len(L)][::-1];dr=ds[len(L):]
 return q,s,tuple((a,sp.expand(b+v*factor)) for (a,b),v in zip(L,dl)),tuple((a,sp.expand(b+v*factor)) for (a,b),v in zip(R,dr))
def substitute(C,v):
 q,s,L,R=C;return q,s,tuple((a,sp.expand(b.subs(n,v))) for a,b in L),tuple((a,sp.expand(b.subs(n,v))) for a,b in R)
def verify(cert):
 M=parse(cert['code']);base=cert['base'];ds=cert['delta'];proof=cert['proof'];require(len(base)==len(ds)==len(proof)>0)
 states=[from_record(r,d) for r,d in zip(base,ds)]
 # Exact initial reachability, checking the entire nonblank tape and head state.
 t,side,p,q,sy,ls=base[0];tape={};pos=state=0
 for _ in range(t):
  tr=M[6*state+tape.get(pos,0)];require(tr is not None);w,d,state=tr
  if w:tape[pos]=w
  else:tape.pop(pos,None)
  pos+=d
 require(pos==p and state==q and tape.get(pos,0)==0)
 expected={};j=p
 for s,l in zip(sy,ls):
  for _ in range(l):
   j-=side
   if s:expected[j]=s
 require(tape==expected)
 destinations=states[1:]+[substitute(states[0],n+1)]
 for C,D,(count,jumps) in zip(states,destinations,proof):
  require(count>=0 and (count>0 or jumps));idx=0
  for i in range(count+1):
   while idx<len(jumps) and jumps[idx][0]==i:
    _,period,Kraw,d=jumps[idx];K=expression(Kraw);require(period>0 and positive(K));require(all(isinstance(x,int) for x in d))
    E=canonical(modify(C,d,k),K);F=E
    for _ in range(period):F=macro(M,F,K)
    require(F==canonical(modify(E,d,1),K))
    C=canonical(modify(C,d,K));idx+=1
   if i<count:C=macro(M,C)
  require(idx==len(jumps) and C==D)
 return True

''')

# ---- check_nested_prefix.py (original research source) ----
check_nested_prefix = _load('check_nested_prefix', r'''
"""Separate replay using physical-order RLE and exact affine arithmetic.
A linear length is (constant,slope) in loop index j. No heuristic search.
"""
import json,sys

def check(c, return_state=False):
 m=[];raw=c['code'].replace('_','');assert len(raw)==36
 for i in range(0,36,3):
  t=raw[i:i+3];m.append(None if t=='---' else (int(t[0]),1 if t[1]=='R' else -1,ord(t[2])-65))
 def pos(x,K):return x[0]>0 and (x[1]>=0 if K is None else x[0]+(K-1)*x[1]>0)
 def plus(x,y):return (x[0]+y[0],x[1]+y[1])
 def canon(A,K):
  assert all(pos(v,K) for s,v in A);assert all(A[i][0]!=A[i+1][0] for i in range(len(A)-1))
 def move(C,K=1):
  q,s,L,R=C;canon(L,K);canon(R,K);assert not L or L[0][0]!=0;assert not R or R[-1][0]!=0
  w,d,Q=m[q*6+s];L=list(L);R=list(R)
  if d<0:L,R=R[::-1],L[::-1]
  v=(1,0)
  if Q==q and R and R[0][0]==s:v=plus(v,R.pop(0)[1])
  assert not(Q==q and s==0 and not R)
  if L and L[-1][0]==w:L[-1]=(w,plus(L[-1][1],v))
  elif L or w:L.append((w,v))
  if R:
   S,a=R.pop(0);a=plus(a,(-1,0))
   if a!=(0,0):assert pos(a,K);R.insert(0,(S,a))
  else:S=0
  if d<0:L,R=R[::-1],L[::-1]
  canon(L,K);canon(R,K)
  return (Q,S,tuple(L),tuple(R)),v
 def mod(C,ds,offset,slope=0):
  q,s,L,R=C;assert len(ds)==len(L)+len(R);dl=ds[:len(L)][::-1];dr=ds[len(L):]
  return q,s,tuple((a,plus(v,(d*offset,d*slope))) for (a,v),d in zip(L,dl)),tuple((a,plus(v,(d*offset,d*slope))) for (a,v),d in zip(R,dr))
 C=(0,0,(),());steps=0;ended=False
 for e in c['events']:
  assert not ended
  if e[0]=='step':
   assert e[1]>0
   for _ in range(e[1]):C,v=move(C);steps+=v[0];assert v[1]==0
  elif e[0] in ('jump','infinite'):
   p,ds=e[1:3];K=e[3] if e[0]=='jump' else None;assert p>0 and (K is None or K>=2)
   E=mod(C,ds,0,1);F=E;v=(0,0)
   for _ in range(p):F,a=move(F,K);v=plus(v,a)
   assert F==mod(E,ds,1)
   for side in F[2:]:canon(side,K)
   if K is None:assert c['status']=='N';ended=True
   else:
    C=mod(C,ds,K);steps+=K*v[0]+v[1]*K*(K-1)//2
    for side in C[2:]:canon(side,1)
  elif e[0]=='blank':
   q,s,L,R=C;w,d,Q=m[q*6+s];assert s==0 and Q==q and not(R if d==1 else L);assert c['status']=='N';ended=True
  else:raise ValueError(e)
 if c.get('steps') is not None:assert steps==c['steps']
 if c['status']=='H':assert m[C[0]*6+C[1]] is None
 if c['status']=='N':assert ended
 if c.get('final') is not None:
  q,s,L,R=c['final'];assert C==(q,s,tuple((a,(v[0],v[1])) for a,v in L[::-1]),tuple((a,(v[0],v[1])) for a,v in R))
 return (steps,C) if return_state else steps

''')

# ---- verify_nested.py (original research source) ----
verify_nested = _load('verify_nested', r'''
"""Independent checker: physical-order integer prefix replay; SymPy nested induction.
Run without -O; assertions in prefix checker are proof obligations.
"""
import json,sys,time
import sympy as sp
from check_nested_prefix import check
from verify_affine_certificates import parse,canonical,macro,modify,require,n,k,positive,verify

def prefix(code,events):
 out=[];count=0
 for e in events:
  if e[0]=='s':count+=1;continue
  if count:out.append(['step',count]);count=0
  require(e[0]=='j');out.append(['jump',*e[1:4]])
 if count:out.append(['step',count])
 return check(dict(code=code,status='U',events=out),return_state=True)

def verify_nested(r):
 E=r['events'];require(E and E[-1][0] in ('nested','nested_growth'));_,at,ds,*tail=E[-1];g=tail[0] if tail else 1;require(isinstance(g,int) and g>=0 and 0<=at<len(E)-1)
 elapsed,actual=prefix(r['code'],E[:-1]);require(elapsed==r['steps'])
 _,base=prefix(r['code'],E[:at]);q,s,L,R=base
 require(all(v[1]==0 for A in (L,R) for a,v in A))
 C=canonical((q,s,tuple((a,sp.Integer(v[0])) for a,v in L),tuple((a,sp.Integer(v[0])) for a,v in R)))
 # Verify recorded actual end is exactly one increment from reachable base.
 require(all(v[1]==0 for A in actual[2:] for a,v in A))
 G=modify(C,ds,1);require(G==(actual[0],actual[1],tuple((a,sp.Integer(v[0])) for a,v in actual[2]),tuple((a,sp.Integer(v[0])) for a,v in actual[3])))
 D=canonical(modify(C,ds,g*n+1));C=canonical(modify(C,ds,n));M=parse(r['code'])
 for e in E[at:-1]:
  if e[0]=='s':C=macro(M,C);continue
  require(e[0]=='j');_,p,d,K,idx=e;require(p>0 and K>=2 and 0<=idx<len(d) and d[idx]<0)
  lens=[v for a,v in C[2][::-1]]+[v for a,v in C[3]];require(len(lens)==len(d))
  b=sp.diff(lens[idx],n)/(-d[idx]);require(b.is_Integer and b>=0)
  K=K+b*n;require(positive(K));F=canonical(modify(C,d,k),K);T=F
  for _ in range(p):T=macro(M,T,K)
  require(T==canonical(modify(F,d,1),K));C=canonical(modify(C,d,K))
 require(C==D);return elapsed


''')

# ---- frontier_search.py (original research source) ----
frontier_search = _load('frontier_search', r'''
import time,json,sys
from affine_far_pilot import *
from concurrent.futures import ProcessPoolExecutor

def work(r):
 start=time.process_time();code=r['code'];m=parse(code);rs=r['records'];attempts=0
 def result(status,**kw):return dict(code=code,status=status,cpu=time.process_time()-start,tried=attempts,**kw)
 # Search several horizons rather than only final 80 frontier observations.
 cand=[]
 for side in [-1,1]:
  a=[x for x in rs if x[1]==side];N=len(a)
  for end in sorted(set([N,min(N,40),min(N,80),min(N,160),min(N,320)]),reverse=True):
   for p in range(1,min(32,end//2)+1):
    b=a[end-p:end];prev=a[end-2*p:end-p];ds=[];repeat=True
    for j,(x,y) in enumerate(zip(prev,b)):
     if x[3:5]!=y[3:5]:break
     d=tuple(v-u for u,v in zip(x[5],y[5]));
     if min(d,default=0)<0:break
     if end>=3*p:
      z=a[end-3*p+j];repeat &= z[3:5]==x[3:5] and tuple(v-u for u,v in zip(z[5],x[5]))==d
     else:repeat=False
     ds.append(d)
    if len(ds)==p:cand.append((not repeat,p,-end,b,ds))
 seen=set()
 for _,p,ne,b,ds in sorted(cand,key=lambda x:x[:3]):
  key=str([(x[3:5],y) for x,y in zip(b,ds)])
  if key in seen:continue
  seen.add(key)
  if attempts>=16 or time.process_time()-start>.12:break
  attempts+=1;C=[cfg(x,d) for x,d in zip(b,ds)];D=replace(C[0],[add(l,(l[1],0,0)) for l in lengths(C[0])]);proof=[]
  for x,y in zip(C,C[1:]+[D]):
   res=certify(m,x,y,1000)
   if res is None:break
   proof.append(res)
  if len(proof)==len(C):return result('N',base=b,delta=ds,proof=proof)
 return result('U')

''')

# ---- deep_search.py (original research source) ----
deep_search = _load('deep_search', r'''
import time,json,sys
from affine_far_pilot import *
from concurrent.futures import ProcessPoolExecutor

def work(r):
 start=time.process_time();code=r['code'];m=parse(code);rs=r['records'];attempts=0
 def result(status,**kw):return dict(code=code,status=status,cpu=time.process_time()-start,tried=attempts,**kw)
 # Search several horizons rather than only final 80 frontier observations.
 cand=[]
 for side in [-1,1]:
  a=[x for x in rs if x[1]==side];N=len(a)
  for end in sorted(set([N,min(N,40),min(N,80),min(N,160),min(N,320),min(N,640),min(N,960)]),reverse=True):
   for p in range(1,min(64,end//2)+1):
    b=a[end-p:end];prev=a[end-2*p:end-p];ds=[];repeat=True
    for j,(x,y) in enumerate(zip(prev,b)):
     if x[3:5]!=y[3:5]:break
     d=tuple(v-u for u,v in zip(x[5],y[5]));
     if min(d,default=0)<0:break
     if end>=3*p:
      z=a[end-3*p+j];repeat &= z[3:5]==x[3:5] and tuple(v-u for u,v in zip(z[5],x[5]))==d
     else:repeat=False
     ds.append(d)
    if len(ds)==p:cand.append((not repeat,p,-end,b,ds))
 seen=set()
 for _,p,ne,b,ds in sorted(cand,key=lambda x:x[:3]):
  key=str([(x[3:5],x[5],y) for x,y in zip(b,ds)])
  if key in seen:continue
  seen.add(key)
  if attempts>=24 or time.process_time()-start>.15:break
  attempts+=1;C=[cfg(x,d) for x,d in zip(b,ds)];D=replace(C[0],[add(l,(l[1],0,0)) for l in lengths(C[0])]);proof=[]
  for x,y in zip(C,C[1:]+[D]):
   res=certify(m,x,y,1000)
   if res is None:break
   proof.append(res)
  if len(proof)==len(C):return result('N',base=b,delta=ds,proof=proof)
 return result('U')

''')

# ---- block_model.py (original research source) ----
block_model = _load('block_model', r'''
"""Aligned block machine: state (original state, head offset); each transition runs until block exit."""
from functools import lru_cache
from affine_far_pilot import parse
class Block:
 def __init__(self,code,b):self.raw=parse(code);self.b=b;self.K=6**b;self.cache={}
 def __getitem__(self,i):
  if i in self.cache:return self.cache[i][0]
  q,a=divmod(i,self.K);q,p=divmod(q,self.b);t=[]
  for _ in range(self.b):t.append(a%6);a//=6
  seen=set();n=0
  while 0<=p<self.b:
   key=(q,p,tuple(t));tr=self.raw[q*6+t[p]]
   if key in seen or tr is None:self.cache[i]=(None,n);return None
   seen.add(key);t[p],d,q=tr;p+=d;n+=1
  w=sum(a*6**j for j,a in enumerate(t));d=1 if p==self.b else -1;res=(w,d,q*self.b+(0 if d==1 else self.b-1));self.cache[i]=(res,n);return res
 def cost(self,i):self[i];return self.cache[i][1]

''')

# ---- block_ops.py (original research source) ----
block_ops = _load('block_ops', r'''
import time,json,sys
Z=(0,0,0); O=(1,0,0)
def add(x,y):return tuple(a+b for a,b in zip(x,y))
def sub(x,y):return tuple(a-b for a,b in zip(x,y))
def mul(x,c):return tuple(a*c for a in x)
def positive(x,K=None):
 c,a,b=x
 if K is None:return b==0 and c>0 and a>=0
 # endpoints k=0 and k=K(n)-1
 return c>0 and a>=0 and c+b*(K[0]-1)>0 and a+b*K[1]>=0
class Refuse(Exception):pass
def push(stack,s,l,K):
 if l==Z:return stack
 if not positive(l,K):raise Refuse()
 if not stack and s==0:return stack
 if stack and stack[0][0]==s:return ((s,add(stack[0][1],l)),)+stack[1:]
 return ((s,l),)+stack
def pop(stack,K):
 if not stack:return 0,stack
 s,l=stack[0];v=sub(l,O)
 if v==Z:return s,stack[1:]
 if not positive(v,K):raise Refuse()
 return s,((s,v),)+stack[1:]
def advance(m,C,K=None):
 q,s,L,R=C;tr=m[q*m.K+s]
 if tr is None:raise Refuse()
 w,d,q2=tr; A,B=(L,R) if d==1 else (R,L)
 length=O
 if q==q2 and B and B[0][0]==s:
  length=add(O,B[0][1]);B=B[1:]
 if q==q2 and not B and s==0: # blank sweep is infinite if starting on unbounded blank, but if consumed finite run? still infinite
  raise Refuse()
 A=push(A,w,length,K);s2,B=pop(B,K)
 return (q2,s2,A,B) if d==1 else (q2,s2,B,A)
def shape(C):return C[:2]+tuple(tuple(s for s,l in a) for a in C[2:])
def lengths(C):return tuple(l for a in C[2:] for s,l in a)
def replace(C,ls):
 it=iter(ls);return C[:2]+tuple(tuple((s,next(it)) for s,l in a) for a in C[2:])

''')

# ---- block_rules.py (original research source) ----
block_rules = _load('block_rules', r'''
from block_ops import *
def const(C): return all(l[1:]==(0,0) for l in lengths(C))
def cost(m,C):
 q,s,L,R=C; w,d,Q=m[m.K*q+s]; B=R if d==1 else L
 return mul(add(O,B[0][1]) if q==Q and B and B[0][0]==s else O,m.cost(m.K*q+s))

def rule(m,C,ds,period,K):
 # K=None: unbounded k represented by n; finite: k bounded by K.
 E=replace(C,[add(l,(0,d,0) if K is None else (0,0,d)) for l,d in zip(lengths(C),ds)])
 domain=None if K is None else (K,0,0)
 if not all(positive(l,domain) for l in lengths(E)):return None
 F=E; total=Z
 try:
  for _ in range(period):
   total=add(total,cost(m,F));F=advance(m,F,domain)
 except (Refuse,TypeError):return None
 G=replace(E,[add(l,(d,0,0)) for l,d in zip(lengths(E),ds)])
 if F!=G or not all(positive(l,domain) for l in lengths(G)):return None
 return total


''')

# ---- block_nested.py (original research source) ----
block_nested = _load('block_nested', r'''
from block_rules import *
from block_model import Block
from collections import defaultdict

def replay(m,C,actions):
 for e in actions:
  if e[0]=='s':C=advance(m,C);continue
  _,p,ds,K,idx=e;ls=lengths(C)
  if len(ls)!=len(ds) or ds[idx]>=0 or ls[idx][1]%(-ds[idx]):raise Refuse()
  b=ls[idx][1]//(-ds[idx]);bound=(K,b,0)
  if K<2 or b<0:raise Refuse()
  E=replace(C,[add(l,(0,0,d)) for l,d in zip(ls,ds)])
  if not all(positive(l,bound) for l in lengths(E)):raise Refuse()
  F=E
  for _ in range(p):F=advance(m,F,bound)
  if F!=replace(E,[add(l,(d,0,0)) for l,d in zip(lengths(E),ds)]):raise Refuse()
  C=replace(C,[add(l,mul(bound,d)) for l,d in zip(ls,ds)])
  if not all(positive(l) for l in lengths(C)):raise Refuse()
 return C

def run_nested(code,budget=.15,maxsteps=10**30,trace=False,b=2,offset=0):
 start=time.process_time();m=Block(code,b);C=(offset,0,(),());hist={};outer={};rules=defaultdict(list);actions=[];steps=0;jumps=0;skipped=0;macro=0;attempts=0;maxjump=0
 def result(status,reason):return dict(code=code,block=b,offset=offset,status=status,reason=reason,steps=steps,cpu=time.process_time()-start,jumps=jumps,skipped=skipped,maxjump=maxjump,macro=macro,nested_attempts=attempts,events=actions if trace or status!='U' else None)
 while macro<30000 and steps<maxsteps and time.process_time()-start<budget:
  q,s,L,R=C;tr=m[m.K*q+s]
  if tr is None:return result('U','block halt or local cycle')
  B=R if tr[1]==1 else L
  if tr[2]==q and s==0 and not B:actions.append(('blank',));return result('N','infinite blank sweep')
  sh=shape(C);ls=lengths(C);old=outer.get(sh)
  if old:
   P,at=old;seg=actions[at:];ds=tuple(l[0]-v[0] for l,v in zip(ls,lengths(P)))
   if 0<len(seg)<=160 and any(e[0]=='j' for e in seg) and all(d>=0 for d in ds):
    attempts+=1;E=replace(P,[add(l,(0,d,0)) for l,d in zip(lengths(P),ds)])
    try:
     F=replay(m,E,seg)
     if F==replace(E,[add(l,(d,0,0)) for l,d in zip(lengths(E),ds)]):
      actions.append(('nested',at,ds));return result('N','nested inductive cycle')
    except (Refuse,TypeError,IndexError):pass
  outer[sh]=(C,len(actions));old=hist.get(sh);cand=list(rules[sh])
  if old:
   prev,at=old;p=macro-at
   if 0<p<=80:
    ds=tuple(l[0]-v[0] for l,v in zip(ls,prev));item=(p,ds)
    if item not in cand:cand.append(item)
  jumped=False
  for p,ds in cand:
   if all(d>=0 for d in ds):
    if rule(m,C,ds,p,None) is not None:actions.append(('infinite',p,ds));return result('N','unbounded inductive rule')
   else:
    K,idx=min(((l[0]-1)//(-d),i) for i,(l,d) in enumerate(zip(ls,ds)) if d<0)
    for _ in range(5):
     if K<2:break
     v=rule(m,C,ds,p,K)
     if v is not None:
      G=replace(C,[add(l,(K*d,0,0)) for l,d in zip(ls,ds)])
      if not all(positive(l) for l in lengths(G)):break
      jump=K*v[0]+v[2]*K*(K-1)//2;actions.append(('j',p,ds,K,idx));C=G;steps+=jump;skipped+=jump;maxjump=max(maxjump,jump);jumps+=1;hist.clear();jumped=True
      if (p,ds) not in rules[sh]:rules[sh].append((p,ds))
      break
     K//=2
   if jumped:break
  if jumped:continue
  hist[sh]=(ls,macro)
  try:v=cost(m,C)[0];C=advance(m,C)
  except Refuse:return result('U','unsupported sweep')
  steps+=v;macro+=1;actions.append(('s',))
  if len(lengths(C))>200:return result('U','run limit')
 return result('U','budget or limit')

''')

# ---- box_induction.py (original research source) ----
box_induction = _load('box_induction', r'''
"""Orthant induction: an arbitrary nonnegative increment for each selected run.
A trace of finite inner rules is replayed on a multivariate affine domain.
The image need only be contained in the original orthant, not equal a fixed translation.
"""
from nested_affine import *
from collections import deque

def boxcheck(m,P,ds,seg):
 active=[i for i,d in enumerate(ds) if d>0];D=len(active)+2
 if not active or len(active)>10:return False
 zero=(0,)*D;one=(1,)+(0,)*(D-1)
 def a(x,y):return tuple(u+v for u,v in zip(x,y))
 def mulv(x,c):return tuple(u*c for u in x)
 def pos(x,K=None):
  if K is None:return x[-1]==0 and x[0]>0 and min(x[1:-1],default=0)>=0
  return pos(x[:-1]+(0,)) and pos(a(x[:-1]+(0,),mulv(a(K,mulv(one,-1)),x[-1])))
 def step(C,K=None):
  q,s,L,R=C;tr=m[q*6+s]
  if tr is None:raise Refuse()
  w,d,Q=tr;A,B=(L,R) if d==1 else (R,L);v=one
  if q==Q and B and B[0][0]==s:v=a(v,B[0][1]);B=B[1:]
  if q==Q and not B and s==0:raise Refuse()
  if A and A[0][0]==w:A=((w,a(A[0][1],v)),)+A[1:]
  elif A or w:A=((w,v),)+A
  if B:
   s,l=B[0];l=a(l,mulv(one,-1));B=B[1:] if l==zero else ((s,l),)+B[1:]
  else:s=0
  C=(Q,s,A,B) if d==1 else (Q,s,B,A)
  if not all(pos(l,K) for l in lengths(C)):raise Refuse()
  return C
 lens=[]
 for i,l in enumerate(lengths(P)):
  x=[l[0]]+[0]*(D-1)
  if i in active:x[active.index(i)+1]=1
  lens.append(tuple(x))
 C=replace(P,lens);E=C
 try:
  for ev in seg:
   if ev[0]=='s':C=step(C);continue
   _,p,delta,K0,idx=ev;ls=lengths(C);div=-delta[idx]
   if div<=0 or len(ls)!=len(delta) or any(x%div for x in ls[idx][1:-1]):raise Refuse()
   K=(K0,)+tuple(x//div for x in ls[idx][1:-1])+(0,)
   if K0<2 or not pos(K):raise Refuse()
   F=replace(C,[l[:-1]+(d,) for l,d in zip(ls,delta)]);G=F
   if not all(pos(l,K) for l in lengths(F)):raise Refuse()
   for _ in range(p):G=step(G,K)
   if G!=replace(F,[a(l,mulv(one,d)) for l,d in zip(lengths(F),delta)]):raise Refuse()
   C=replace(C,[a(l,mulv(K,d)) for l,d in zip(ls,delta)])
   if not all(pos(l) for l in lengths(C)):raise Refuse()
  if shape(C)!=shape(E):return False
  for i,(l,v) in enumerate(zip(lengths(C),lengths(E))):
   if i in active:
    if l[0]<v[0] or min(l[1:],default=0)<0:return False
   elif l!=v:return False
  return True
 except (Refuse,IndexError,TypeError):return False

''')

# ---- phase_nested.py (original research source) ----
phase_nested = _load('phase_nested', r'''
from iterative_affine import *
from box_induction import boxcheck
from collections import deque
from collections import defaultdict

def replay(m,C,actions):
 for e in actions:
  if e[0]=='s':C=advance(m,C);continue
  _,p,ds,K,idx=e;ls=lengths(C)
  if len(ls)!=len(ds) or ds[idx]>=0 or ls[idx][1]%(-ds[idx]):raise Refuse()
  b=ls[idx][1]//(-ds[idx]);bound=(K,b,0)
  if K<2 or b<0:raise Refuse()
  E=replace(C,[add(l,(0,0,d)) for l,d in zip(ls,ds)])
  if not all(positive(l,bound) for l in lengths(E)):raise Refuse()
  F=E
  for _ in range(p):F=advance(m,F,bound)
  if F!=replace(E,[add(l,(d,0,0)) for l,d in zip(lengths(E),ds)]):raise Refuse()
  C=replace(C,[add(l,mul(bound,d)) for l,d in zip(ls,ds)])
  if not all(positive(l) for l in lengths(C)):raise Refuse()
 return C

def run_nested(code,budget=.15,maxsteps=10**30,trace=False,variant=1):
 start=time.process_time();m=parse(code);C=(0,0,(),());hist={};outer=defaultdict(lambda:deque(maxlen=4));rules=defaultdict(list);actions=[];steps=0;jumps=0;skipped=0;macro=0;attempts=0;maxjump=0
 def result(status,reason):return dict(code=code,status=status,reason=reason,steps=steps,cpu=time.process_time()-start,jumps=jumps,skipped=skipped,maxjump=maxjump,macro=macro,nested_attempts=attempts,events=actions if trace or status!='U' else None)
 while macro<30000 and steps<maxsteps and time.process_time()-start<budget:
  q,s,L,R=C;tr=m[6*q+s]
  if tr is None:return result('H','halt instruction')
  B=R if tr[1]==1 else L
  if tr[2]==q and s==0 and not B:actions.append(('blank',));return result('N','infinite blank sweep')
  sh=shape(C);ls=lengths(C)
  # Only test longer history when the immediately previous recurrence was not enough.
  for P,at in reversed(outer[sh]):
   if len(actions)-at>240:continue
   seg=actions[at:];ds=tuple(l[0]-v[0] for l,v in zip(ls,lengths(P)))
   if not (0<len(seg)<=240 and all(d>=0 for d in ds)):continue
   if len(seg)>80 and not any(e[0]=='j' for e in seg):continue
   if not any(ds) and not seg:continue
   attempts+=1;E=replace(P,[add(l,(0,d,0)) for l,d in zip(lengths(P),ds)])
   try:
    F=replay(m,E,seg)
    if F==replace(E,[add(l,(d,0,0)) for l,d in zip(lengths(E),ds)]):
     actions.append(('nested',at,ds));return result('N','longer phase induction')
   except (Refuse,TypeError,IndexError):pass
   if variant>=2 and sum(d>0 for d in ds)>=2 and boxcheck(m,P,ds,seg):
    actions.append(('box',at,ds));return result('N','independent parameter orthant')
  outer[sh].append((C,len(actions)));old=hist.get(sh);cand=list(rules[sh])
  if old:
   prev,at=old;p=macro-at
   if 0<p<=80:
    ds=tuple(l[0]-v[0] for l,v in zip(ls,prev));item=(p,ds)
    if item not in cand:cand.append(item)
  jumped=False
  for p,ds in cand:
   if all(d>=0 for d in ds):
    if rule(m,C,ds,p,None) is not None:actions.append(('infinite',p,ds));return result('N','unbounded inductive rule')
   else:
    K,idx=min(((l[0]-1)//(-d),i) for i,(l,d) in enumerate(zip(ls,ds)) if d<0)
    for _ in range(5):
     if K<2:break
     v=rule(m,C,ds,p,K)
     if v is not None:
      G=replace(C,[add(l,(K*d,0,0)) for l,d in zip(ls,ds)])
      if not all(positive(l) for l in lengths(G)):break
      jump=K*v[0]+v[2]*K*(K-1)//2;actions.append(('j',p,ds,K,idx));C=G;steps+=jump;skipped+=jump;maxjump=max(maxjump,jump);jumps+=1;hist.clear();jumped=True
      if (p,ds) not in rules[sh]:rules[sh].append((p,ds))
      break
     K//=2
   if jumped:break
  if jumped:continue
  hist[sh]=(ls,macro)
  try:v=cost(m,C)[0];C=advance(m,C)
  except Refuse:return result('U','unsupported sweep')
  steps+=v;macro+=1;actions.append(('s',))
  if len(lengths(C))>200:return result('U','run limit')
 return result('U','budget or limit')

''')

# ---- interior.py (original research source) ----
interior = _load('interior', r'''
"""Interior phase induction. Exact concrete macros anchor an inferred symbolic cycle.
Optional residue partition proves a sequence of m symbolic phase transitions.
"""
from iterative_affine import *
from collections import defaultdict,deque

def run(code,budget=.08,moduli=(1,2,3),maxmac=4000):
 t=time.process_time();m=parse(code);C=(0,0,(),());hist=defaultdict(lambda:deque(maxlen=4));attempts=0;rejected=set();steps=0
 def out(s,**kw):return dict(code=code,status=s,cpu=time.process_time()-t,attempts=attempts,steps=steps,**kw)
 for i in range(maxmac):
  if time.process_time()-t>budget:break
  q,s,L,R=C;tr=m[q*6+s]
  if tr is None:return out('U',reason='halt candidate not emitted')
  B=R if tr[1]==1 else L
  if tr[2]==q and s==0 and not B:return out('N',anchor=i,blank=True)
  sh=shape(C);ls=lengths(C);prev=hist[sh]
  # Candidate based on two equal shapes. Prefer growth at a tape boundary or sustained shape recurrence.
  for P,j in reversed(prev):
   ds=tuple(a[0]-b[0] for a,b in zip(ls,lengths(P)))
   if min(ds,default=0)<0 or i-j>1000:continue
   if not (not L or not R or len(prev)>=3):continue
   key=(sh,ds,tuple(min(l[0],8) for l in ls))
   if key in rejected:continue
   rejected.add(key)
   if attempts>=32 or time.process_time()-t>budget:break
   for mod in moduli:
    if time.process_time()-t>budget:break
    # Rebase at current reachable configuration; partition the outer index modulo mod.
    base=replace(C,[(l[0],mod*d,0) for l,d in zip(ls,ds)]);cur=base;proofs=[];attempts+=1
    for r in range(mod):
     nxt=replace(cur,[add(l,(d,0,0)) for l,d in zip(lengths(cur),ds)])
     proof=certify(m,cur,nxt,maxmacro=min(350,max(40,2*(i-j)+20)))
     if proof is None:break
     proofs.append(proof);cur=nxt
    if len(proofs)==mod:return out('N',anchor=i,base=C,delta=ds,mod=mod,proof=proofs)
   if attempts>=32:break
  prev.append((C,i))
  try:steps+=cost(m,C)[0];C=advance(m,C)
  except Refuse:break
  if len(lengths(C))>120:break
 return out('U')

''')

# ---- transfer_affine.py (original research source) ----
transfer_affine = _load('transfer_affine', r'''
"""Generalise affine certificates over unused instructions. Only exact independently checked proofs emitted."""
import gzip,json,sys,time,collections
import verify_affine_certificates as v

def collect(c):
 orig=v.parse;used=set()
 class Track(list):
  def __getitem__(self,i):used.add(i);return super().__getitem__(i)
 try:
  v.parse=lambda code:Track(orig(code));v.verify(c)
 finally:v.parse=orig
 return tuple(sorted(used))

def main():
 certs=[]
 for p in ['','validation/']:
  for x in map(json.loads,open(p+'baseline.jsonl')):
   if x['original']['status']=='N':certs.append(dict(code=x['code'],**x['original']))
  for x in map(json.loads,open(p+'frontier_results.jsonl')):
   if x['status']=='N':certs.append(x)
 bank=collections.defaultdict(dict)
 for c in certs:
  used=collect(c);a=c['code'].replace('_','');key=tuple(a[i*3:i*3+3] for i in used);bank[used][key]=c
 print('seed count',len(certs),'mask sizes',collections.Counter(map(len,[collect(c) for c in certs])))
 old={c['code'] for c in certs};found=set();t=time.process_time()
 with open('transfer_hits.jsonl','w') as out:
  for i,c in enumerate(gzip.open('../2x6_holdouts_389503.txt(1).gz','rt')):
   c=c.strip();a=c.replace('_','')
   for used,lookup in bank.items():
    key=tuple(a[j*3:j*3+3] for j in used);seed=lookup.get(key)
    if seed and c not in old and c not in found:
     x=dict(seed,code=c,seed_code=seed['code'],id=i);v.verify(x);found.add(c);out.write(json.dumps(x)+'\n');out.flush()
 print('new transfer matches',len(found),'cpu',time.process_time()-t)

''')

# ---- nested_affine_growth.py (original research source) ----
nested_affine_growth = _load('nested_affine_growth', r'''
from iterative_affine import *
from collections import defaultdict

def replay(m,C,actions):
 for e in actions:
  if e[0]=='s':C=advance(m,C);continue
  _,p,ds,K,idx=e;ls=lengths(C)
  if len(ls)!=len(ds) or ds[idx]>=0 or ls[idx][1]%(-ds[idx]):raise Refuse()
  b=ls[idx][1]//(-ds[idx]);bound=(K,b,0)
  if K<2 or b<0:raise Refuse()
  E=replace(C,[add(l,(0,0,d)) for l,d in zip(ls,ds)])
  if not all(positive(l,bound) for l in lengths(E)):raise Refuse()
  F=E
  for _ in range(p):F=advance(m,F,bound)
  if F!=replace(E,[add(l,(d,0,0)) for l,d in zip(lengths(E),ds)]):raise Refuse()
  C=replace(C,[add(l,mul(bound,d)) for l,d in zip(ls,ds)])
  if not all(positive(l) for l in lengths(C)):raise Refuse()
 return C

def run_nested(code,budget=.15,maxsteps=10**30,trace=False):
 start=time.process_time();m=parse(code);C=(0,0,(),());hist={};outer={};rules=defaultdict(list);actions=[];steps=0;jumps=0;skipped=0;macro=0;attempts=0;maxjump=0
 def result(status,reason):return dict(code=code,status=status,reason=reason,steps=steps,cpu=time.process_time()-start,jumps=jumps,skipped=skipped,maxjump=maxjump,macro=macro,nested_attempts=attempts,events=actions if trace or status!='U' else None)
 while macro<30000 and steps<maxsteps and time.process_time()-start<budget:
  q,s,L,R=C;tr=m[6*q+s]
  if tr is None:return result('H','halt instruction')
  B=R if tr[1]==1 else L
  if tr[2]==q and s==0 and not B:actions.append(('blank',));return result('N','infinite blank sweep')
  sh=shape(C);ls=lengths(C);old=outer.get(sh)
  if old:
   P,at=old;seg=actions[at:];ds=tuple(l[0]-v[0] for l,v in zip(ls,lengths(P)))
   if 0<len(seg)<=160 and any(e[0]=='j' for e in seg) and all(d>=0 for d in ds):
    attempts+=1;E=replace(P,[add(l,(0,d,0)) for l,d in zip(lengths(P),ds)])
    try:
     F=replay(m,E,seg)
     # C(n) = P + n*d. Permit C(n) -> C(g*n+1) for any nonnegative integer g.
     # Infer g from the exact symbolic endpoint, not from sampled step counts.
     fl=lengths(F);el=lengths(E);nz=next((i for i,d in enumerate(ds) if d),None)
     g=1 if nz is None else fl[nz][1]//ds[nz] if len(fl)==len(ds) else -1
     if g>=0 and F==replace(E,[(l[0]+d,g*d,0) for l,d in zip(el,ds)]):
      actions.append(('nested_growth',at,ds,g));return result('N','nested affine parameter map')
    except (Refuse,TypeError,IndexError):pass
  outer[sh]=(C,len(actions));old=hist.get(sh);cand=list(rules[sh])
  if old:
   prev,at=old;p=macro-at
   if 0<p<=80:
    ds=tuple(l[0]-v[0] for l,v in zip(ls,prev));item=(p,ds)
    if item not in cand:cand.append(item)
  jumped=False
  for p,ds in cand:
   if all(d>=0 for d in ds):
    if rule(m,C,ds,p,None) is not None:actions.append(('infinite',p,ds));return result('N','unbounded inductive rule')
   else:
    K,idx=min(((l[0]-1)//(-d),i) for i,(l,d) in enumerate(zip(ls,ds)) if d<0)
    for _ in range(5):
     if K<2:break
     v=rule(m,C,ds,p,K)
     if v is not None:
      G=replace(C,[add(l,(K*d,0,0)) for l,d in zip(ls,ds)])
      if not all(positive(l) for l in lengths(G)):break
      jump=K*v[0]+v[2]*K*(K-1)//2;actions.append(('j',p,ds,K,idx));C=G;steps+=jump;skipped+=jump;maxjump=max(maxjump,jump);jumps+=1;hist.clear();jumped=True
      if (p,ds) not in rules[sh]:rules[sh].append((p,ds))
      break
     K//=2
   if jumped:break
  if jumped:continue
  hist[sh]=(ls,macro)
  try:v=cost(m,C)[0];C=advance(m,C)
  except Refuse:return result('U','unsupported sweep')
  steps+=v;macro+=1;actions.append(('s',))
  if len(lengths(C))>200:return result('U','run limit')
 return result('U','budget or limit')

''')

# ---- affine_extended.py (original research source) ----
affine_extended = _load('affine_extended', r'''
"""Finite nested induction and multi-phase history."""
from iterative_affine import *
from collections import defaultdict,deque

def pos(x,N,K=None):
 c,a,b=x
 if K is None:return b==0 and c>0 and (a>=0 if N is None else c+a*(N-1)>0)
 return pos((c,a,0),N) and pos((c+b*(K[0]-1),a+b*K[1],0),N)
def valid(C,N,K=None):return all(pos(l,N,K) for l in lengths(C))
def step(m,C,N,K=None):
 q,s,L,R=C;tr=m[6*q+s]
 if tr is None:raise Refuse()
 w,d,Q=tr;A,B=(L,R) if d==1 else (R,L);v=O
 if q==Q and B and B[0][0]==s:v=add(v,B[0][1]);B=B[1:]
 if q==Q and s==0 and not B:raise Refuse()
 if not pos(v,N,K):raise Refuse()
 if A and A[0][0]==w:A=((w,add(A[0][1],v)),)+A[1:]
 elif A or w:A=((w,v),)+A
 if B:
  S,l=B[0];l=sub(l,O);B=B[1:] if l==Z else ((S,l),)+B[1:]
  if l!=Z and not pos(l,N,K):raise Refuse()
 else:S=0
 return ((Q,S,A,B) if d==1 else (Q,S,B,A)),v

def replay_outer(m,C,seg,N):
 total=[0,0,0] # twice the cost polynomial
 for e in seg:
  if e[0]=='s':
   C,v=step(m,C,N);total[0]+=2*v[0];total[1]+=2*v[1];continue
  if e[0]!='j':raise Refuse()
  _,p,ds,K,idx=e;ls=lengths(C)
  if len(ls)!=len(ds) or not 0<=idx<len(ds) or ds[idx]>=0 or ls[idx][1]%(-ds[idx]):raise Refuse()
  b=ls[idx][1]//(-ds[idx]);bound=(K,b,0)
  if not pos((K-1,b,0),N):raise Refuse()
  E=replace(C,[add(l,(0,0,d)) for l,d in zip(ls,ds)])
  if not valid(E,N,bound):raise Refuse()
  F=E;v=Z
  for _ in range(p):F,u=step(m,F,N,bound);v=add(v,u)
  G=replace(E,[add(l,(d,0,0)) for l,d in zip(lengths(E),ds)])
  if F!=G or not valid(G,N,bound):raise Refuse()
  C=replace(C,[add(l,mul(bound,d)) for l,d in zip(ls,ds)])
  if not valid(C,N):raise Refuse()
  a,h,k=v;total[0]+=2*K*a+k*K*(K-1);total[1]+=2*(K*h+b*a)+k*b*(2*K-1);total[2]+=2*b*h+k*b*b
 return C,total
def run_extended(code,budget=.15,maxsteps=10**30,trace=False):
 start=time.process_time();m=parse(code);C=(0,0,(),());hist={};outer=defaultdict(lambda:deque(maxlen=4));rules=defaultdict(list);actions=[];steps=0;jumps=0;skipped=0;macro=0;attempts=0;maxjump=0;outerj=0
 def result(status,reason):return dict(code=code,status=status,reason=reason,steps=steps,cpu=time.process_time()-start,jumps=jumps,outer_jumps=outerj,skipped=skipped,maxjump=maxjump,macro=macro,nested_attempts=attempts,events=actions if trace or status!='U' else None)
 while macro<30000 and steps<maxsteps and time.process_time()-start<budget:
  q,s,L,R=C;tr=m[6*q+s]
  if tr is None:return result('H','halt instruction')
  B=R if tr[1]==1 else L
  if tr[2]==q and s==0 and not B:actions.append(('blank',));return result('N','infinite blank sweep')
  sh=shape(C);ls=lengths(C);jumped=False
  for P,at in reversed(outer[sh]):
   if len(actions)-at>160:break
   seg=actions[at:];ds=tuple(l[0]-v[0] for l,v in zip(ls,lengths(P)))
   if not seg or not any(e[0]=='j' for e in seg) or any(e[0]=='J' for e in seg):continue
   attempts+=1
   if all(d>=0 for d in ds):
    E=replace(P,[add(l,(0,d,0)) for l,d in zip(lengths(P),ds)])
    try:
     F,_=replay_outer(m,E,seg,None)
     if F==replace(E,[add(l,(d,0,0)) for l,d in zip(lengths(E),ds)]):actions.append(('nested',at,ds));return result('N','nested inductive cycle')
    except (Refuse,TypeError,IndexError):pass
   else:
    K=min((l[0]-1)//(-d) for l,d in zip(ls,ds) if d<0)
    for _ in range(3):
     if K<2:break
     E=replace(C,[add(l,(0,d,0)) for l,d in zip(ls,ds)])
     try:
      if not valid(E,K):raise Refuse()
      F,poly=replay_outer(m,E,seg,K)
      if F!=replace(E,[add(l,(d,0,0)) for l,d in zip(lengths(E),ds)]) or not valid(F,K):raise Refuse()
      G=replace(C,[add(l,(K*d,0,0)) for l,d in zip(ls,ds)])
      if not valid(G,1):raise Refuse()
      a,b,c=poly;v=a*K+b*K*(K-1)//2+c*K*(K-1)*(2*K-1)//6
      if v%2 or v<=0:raise Refuse()
      v//=2;actions.append(('J',seg,ds,K));C=G;steps+=v;skipped+=v;maxjump=max(maxjump,v);outerj+=1;jumps+=1;hist.clear();outer.clear();jumped=True;break
     except (Refuse,TypeError,IndexError):K//=2
    if jumped:break
  if jumped:continue
  outer[sh].append((C,len(actions)));old=hist.get(sh);cand=list(rules[sh])
  if old:
   prev,at=old;p=macro-at
   if 0<p<=80:
    ds=tuple(l[0]-v[0] for l,v in zip(ls,prev));item=(p,ds)
    if item not in cand:cand.append(item)
  jumped=False
  for p,ds in cand:
   if all(d>=0 for d in ds):
    if rule(m,C,ds,p,None) is not None:actions.append(('infinite',p,ds));return result('N','unbounded inductive rule')
   else:
    K,idx=min(((l[0]-1)//(-d),i) for i,(l,d) in enumerate(zip(ls,ds)) if d<0)
    for _ in range(5):
     if K<2:break
     v=rule(m,C,ds,p,K)
     if v is not None:
      G=replace(C,[add(l,(K*d,0,0)) for l,d in zip(ls,ds)])
      if not all(positive(l) for l in lengths(G)):break
      jump=K*v[0]+v[2]*K*(K-1)//2;actions.append(('j',p,ds,K,idx));C=G;steps+=jump;skipped+=jump;maxjump=max(maxjump,jump);jumps+=1;hist.clear();jumped=True
      if (p,ds) not in rules[sh]:rules[sh].append((p,ds))
      break
     K//=2
   if jumped:break
  if jumped:continue
  hist[sh]=(ls,macro)
  try:v=cost(m,C)[0];C=advance(m,C)
  except Refuse:return result('U','unsupported sweep')
  steps+=v;macro+=1;actions.append(('s',))
  if len(lengths(C))>200:return result('U','run limit')
 return result('U','budget or limit')

''')

# ---- verify_extended_finite.py (original research source) ----
verify_extended_finite = _load('verify_extended_finite', r'''
"""Independent finite trace checker. Physical-order tape, SymPy cost sums.
Run without -O. Handles finite J events; no discovery code imported."""
import json,sys,time
import sympy as sp
import verify_affine_certificates as V
from verify_affine_certificates import n,k,require,modify,macro,canonical,parse

def check(row):
 M=parse(row['code']);C=(0,0,(),());steps=0;original=V.positive;N=None
 def positive(x,K=None):
  x=sp.expand(x);require(x.is_polynomial(n,k) and (x==0 or sp.Poly(x,n,k).total_degree()<=1))
  if K is None:require(not x.has(k));ends=[x]
  else:ends=[x.subs(k,0),x.subs(k,K-1)]
  for y in ends:
   require(y.subs(n,0)>0)
   require(sp.diff(y,n)>=0 if N is None else y.subs(n,N-1)>0)
  return True
 V.positive=positive
 def mv(C,K=None):
  q,s,L,R=C;w,d,Q=M[6*q+s];B=R if d==1 else L[::-1];v=1+(B[0][1] if q==Q and B and B[0][0]==s else 0)
  return macro(M,C,K),v
 def segment(C,events,outer=False):
  nonlocal N
  total=sp.Integer(0)
  for e in events:
   if e[0]=='s':C,v=mv(C);total+=v;continue
   if e[0]=='j':
    _,p,ds,K,idx=e;require(p>0 and K>=2)
    if outer:
     lens=[v for a,v in C[2][::-1]]+[v for a,v in C[3]];require(0<=idx<len(ds) and ds[idx]<0)
     b=sp.diff(lens[idx],n)/(-ds[idx]);require(b.is_Integer);K=K+b*n
    require(positive(K-1));E=canonical(modify(C,ds,k),K);F=E;v=sp.Integer(0)
    for _ in range(p):F,z=mv(F,K);v+=z
    require(F==canonical(modify(E,ds,1),K));C=canonical(modify(C,ds,K));total+=sp.expand(v.subs(k,0)*K+sp.diff(v,k)*K*(K-1)/2);continue
   if e[0]=='J':
    require(not outer);_,seg,ds,K=e;require(K>=2 and len(seg)>0);old=N;N=K
    E=canonical(modify(C,ds,n));F,v=segment(E,seg,True);require(F==canonical(modify(E,ds,1)));N=old
    C=canonical(modify(C,ds,K));v=sp.Poly(sp.expand(v),n);require(v.degree()<=2);total+=v.nth(0)*K+v.nth(1)*K*(K-1)/2+v.nth(2)*K*(K-1)*(2*K-1)/6;continue
   raise ValueError(e[0])
  return C,sp.expand(total)
 try:
  C,steps=segment(C,row['events']);require(steps==row['steps']);return int(steps)
 finally:V.positive=original

''')

# ---- affine34.py (original research source) ----
affine34 = _load('affine34', r'''
import gzip,random,time,json,sys
TARGET='1RB3RA4LB4LA0RB3LA_2LA---3LB5RB3RB2LA'
def parse(c):
 return [None if c[i:i+3]=='---' else (int(c[i]),1 if c[i+1]=='R' else -1,ord(c[i+2])-65) for c in [c.replace('_','')] for i in range(0,36,3)]
def records(code,steps=200000,width=512,limit=100):
 m=parse(code); t={};p=q=0;lo=hi=0; rec=[]
 for i in range(steps):
  if (p==lo or p==hi) and not t.get(p,0):
   # only new frontier arrivals, not repeated visits
   side=-1 if p==lo else 1
   if not rec or (side,p)!=(rec[-1][1],rec[-1][2]):
    if not t or p<min(t) or p>max(t):
     seq=[t.get(x,0) for x in range(p+1,max(t,default=p)+1)] if side==-1 else [t.get(x,0) for x in range(p-1,min(t,default=p)-1,-1)]
     runs=[]
     for s in seq:
      if runs and runs[-1][0]==s:runs[-1][1]+=1
      else:runs.append([s,1])
     rec.append((i,side,p,q,tuple(s for s,n in runs),tuple(n for s,n in runs)))
     if len(rec)>=limit:break
  tr=m[q*4+t.get(p,0)]
  if tr is None:return rec,i,True
  w,d,q=tr
  if w:t[p]=w
  else:t.pop(p,None)
  p+=d;lo=min(lo,p);hi=max(hi,p)
  if hi-lo>width:break
 return rec,i+1,False
# Affine expressions c+a*n+b*k. Domains n>=0, 0<=k<K(n).
Z=(0,0,0); O=(1,0,0)
def add(x,y):return tuple(a+b for a,b in zip(x,y))
def sub(x,y):return tuple(a-b for a,b in zip(x,y))
def mul(x,c):return tuple(a*c for a in x)
def positive(x,K=None):
 c,a,b=x
 if K is None:return b==0 and c>0 and a>=0
 # endpoints k=0 and k=K(n)-1
 return c>0 and a>=0 and c+b*(K[0]-1)>0 and a+b*K[1]>=0
class Refuse(Exception):pass
def push(stack,s,l,K):
 if l==Z:return stack
 if not positive(l,K):raise Refuse()
 if not stack and s==0:return stack
 if stack and stack[0][0]==s:return ((s,add(stack[0][1],l)),)+stack[1:]
 return ((s,l),)+stack
def pop(stack,K):
 if not stack:return 0,stack
 s,l=stack[0];v=sub(l,O)
 if v==Z:return s,stack[1:]
 if not positive(v,K):raise Refuse()
 return s,((s,v),)+stack[1:]
def advance(m,C,K=None):
 q,s,L,R=C;tr=m[q*4+s]
 if tr is None:raise Refuse()
 w,d,q2=tr; A,B=(L,R) if d==1 else (R,L)
 length=O
 if q==q2 and B and B[0][0]==s:
  length=add(O,B[0][1]);B=B[1:]
 if q==q2 and not B and s==0: # blank sweep is infinite if starting on unbounded blank, but if consumed finite run? still infinite
  raise Refuse()
 A=push(A,w,length,K);s2,B=pop(B,K)
 return (q2,s2,A,B) if d==1 else (q2,s2,B,A)
def shape(C):return C[:2]+tuple(tuple(s for s,l in a) for a in C[2:])
def lengths(C):return tuple(l for a in C[2:] for s,l in a)
def replace(C,ls):
 it=iter(ls);return C[:2]+tuple(tuple((s,next(it)) for s,l in a) for a in C[2:])
def cfg(rec,delta):
 _,side,_,q,sy,ls=rec;A=tuple((s,(l,d,0)) for s,l,d in zip(sy,ls,delta));return (q,0,(),A) if side==-1 else (q,0,A,())
def certify(m,C,D,maxmacro=1500):
 # Each accepted jump is an induction over an exact symbolic segment.
 hist={};jumps=[];i=0
 while i<maxmacro:
  if C==D:return (i,jumps) if (i or jumps) else None
  sh=shape(C);ls=lengths(C)
  if sh in hist:
   old,j=hist[sh];ds=[sub(x,y) for x,y in zip(ls,old)];period=i-j
   if all(x[1:]==(0,0) for x in ds) and 0<period<=100:
    candidates=set()
    for l,d in zip(ls,ds):
     if d[0]<0 and l[1]>0 and l[1]%(-d[0])==0:
      for leave in range(0,6):
       K=(l[0]//(-d[0])-leave,l[1]//(-d[0]),0)
       if positive(K):candidates.add(K)
    for K in sorted(candidates,reverse=True):
     E=replace(C,[add(l,(0,0,d[0])) for l,d in zip(ls,ds)])
     if not all(positive(l,K) for l in lengths(E)):continue
     try:
      F=E
      for z in range(period):F=advance(m,F,K)
      expected=replace(E,[add(l,d) for l,d in zip(lengths(E),ds)])
      if F!=expected:continue
      G=replace(C,[add(l,mul(K,d[0])) for l,d in zip(ls,ds)])
      if not all(positive(l) for l in lengths(G)):continue
      jumps.append((i,period,K,tuple(d[0] for d in ds)));C=G;hist={};break
     except Refuse:pass
    else:pass
    if not hist:continue
  hist[sh]=(ls,i)
  try:C=advance(m,C)
  except Refuse:return None
  i+=1
  if len(lengths(C))>100:return None
 return None
def infer(rs,maxperiod=12):
 for side in [-1,1]:
  r=[x for x in rs if x[1]==side]
  for p in range(1,maxperiod+1):
   if len(r)<3*p:continue
   # three consecutive blocks agree; choose the latest blocks to avoid zero-length boundary cases
   b=r[-3*p:];ds=[]
   for i in range(p):
    x,y,z=b[i],b[i+p],b[i+2*p]
    if x[3:5]!=y[3:5] or y[3:5]!=z[3:5]:break
    d=tuple(v-u for u,v in zip(x[5],y[5]));e=tuple(v-u for u,v in zip(y[5],z[5]))
    if d!=e or min(d,default=0)<0:break
    ds.append(d)
   if len(ds)==p:
    yield b[-p:],ds

def decide(code,steps=200000,limit=80,width=512,maxperiod=12,maxmacro=1500):
 start=time.process_time();rs,t,h=records(code,steps,width,limit)
 if h:return dict(status='H',steps=t,cpu=time.process_time()-start)
 tried=0
 for b,ds in infer(rs,maxperiod):
  tried+=1;C=[cfg(r,d) for r,d in zip(b,ds)];D=replace(C[0],[add(l,(l[1],0,0)) for l in lengths(C[0])]);proof=[]
  for x,y in zip(C,C[1:]+[D]):
   res=certify(parse(code),x,y,maxmacro)
   if res is None:break
   proof.append(res)
  if len(proof)==len(C):return dict(status='N',steps=t,cpu=time.process_time()-start,base=b,delta=ds,proof=proof,tried=tried)
 return dict(status='U',steps=t,cpu=time.process_time()-start,records=len(rs),tried=tried)


''')

# ---- verify34.py (original research source) ----
verify34 = _load('verify34', r'''
"""Independent checker for affine run-length induction certificates.
Uses left-to-right tape runs and SymPy linear expressions, not the learner's stack code.
Checks blank reachability by ordinary cell simulation and all macro/jump obligations.
"""
import sympy as sp
import json,sys,time
n,k=sp.symbols('n k',integer=True,nonnegative=True)
def require(x):
 if not x:raise ValueError('certificate obligation failed')
def expression(x):return sp.Integer(x[0])+x[1]*n+x[2]*k
def positive(x,K=None):
 x=sp.expand(x)
 require(x.is_polynomial(n,k) and (x==0 or sp.Poly(x,n,k).total_degree()<=1))
 if K is None:
  require(not x.has(k));ends=[x]
 else:
  ends=[x.subs(k,0),x.subs(k,K-1)]
 return all(y.subs(n,0)>0 and sp.diff(y,n)>=0 for y in ends)
def parse(code):
 z=code.split('_');require(len(z)==3 and all(len(t)==12 for t in z))
 table=[]
 for a in ''.join(z)[::3]:pass
 for j in range(0,36,3):
  t=''.join(z)[j:j+3]
  if t=='---':table.append(None)
  else:
   require(t[0] in '0123' and t[1] in 'LR' and t[2] in 'ABC');table.append((int(t[0]),1 if t[1]=='R' else -1,ord(t[2])-65))
 return table
# State = (q, scanned symbol, left runs in physical order, right runs in physical order).
def canonical(C,K=None):
 q,s,L,R=C
 require(q in (0,1,2) and s in range(4))
 for side in (L,R):
  require(all(a in range(4) and positive(b,K) for a,b in side))
  require(all(side[i][0]!=side[i+1][0] for i in range(len(side)-1)))
 require(not L or L[0][0]!=0);require(not R or R[-1][0]!=0)
 return C
def normalize(runs,K):
 out=[]
 for s,l in runs:
  l=sp.expand(l)
  if l==0:continue
  require(positive(l,K))
  if out and out[-1][0]==s:out[-1]=(s,sp.expand(out[-1][1]+l))
  else:out.append((s,l))
 return out
def macro(M,C,K=None):
 q,s,L,R=canonical(C,K);tr=M[4*q+s];require(tr is not None)
 w,d,Q=tr;L=list(L);R=list(R)
 # Mirror only for computing a rightward move; restore physical order afterwards.
 if d==-1:L,R=R[::-1],L[::-1]
 count=sp.Integer(1)
 if q==Q and R and R[0][0]==s:
  count+=R.pop(0)[1]
 require(not(q==Q and not R and s==0))
 L=normalize(L+[(w,count)],K)
 if L and L[0][0]==0:L.pop(0)
 if R:
  S,l=R.pop(0)
  if l!=1:
   require(positive(l-1,K));R.insert(0,(S,sp.expand(l-1)))
 else:S=0
 if d==-1:L,R=R[::-1],L[::-1]
 return canonical((Q,S,tuple(L),tuple(R)),K)
def from_record(r,d):
 t,side,p,q,sy,ls=r;require(side in (-1,1) and len(sy)==len(ls)==len(d));a=tuple((s,sp.Integer(l)+v*n) for s,l,v in zip(sy,ls,d))
 return canonical((q,0,(),a) if side==-1 else (q,0,a[::-1],()))
def modify(C,ds,factor):
 q,s,L,R=C;require(len(ds)==len(L)+len(R));# certificate lengths are nearest-first on both sides
 dl=ds[:len(L)][::-1];dr=ds[len(L):]
 return q,s,tuple((a,sp.expand(b+v*factor)) for (a,b),v in zip(L,dl)),tuple((a,sp.expand(b+v*factor)) for (a,b),v in zip(R,dr))
def substitute(C,v):
 q,s,L,R=C;return q,s,tuple((a,sp.expand(b.subs(n,v))) for a,b in L),tuple((a,sp.expand(b.subs(n,v))) for a,b in R)
def verify(cert):
 M=parse(cert['code']);base=cert['base'];ds=cert['delta'];proof=cert['proof'];require(len(base)==len(ds)==len(proof)>0)
 states=[from_record(r,d) for r,d in zip(base,ds)]
 # Exact initial reachability, checking the entire nonblank tape and head state.
 t,side,p,q,sy,ls=base[0];tape={};pos=state=0
 for _ in range(t):
  tr=M[4*state+tape.get(pos,0)];require(tr is not None);w,d,state=tr
  if w:tape[pos]=w
  else:tape.pop(pos,None)
  pos+=d
 require(pos==p and state==q and tape.get(pos,0)==0)
 expected={};j=p
 for s,l in zip(sy,ls):
  for _ in range(l):
   j-=side
   if s:expected[j]=s
 require(tape==expected)
 destinations=states[1:]+[substitute(states[0],n+1)]
 for C,D,(count,jumps) in zip(states,destinations,proof):
  require(count>=0 and (count>0 or jumps));idx=0
  for i in range(count+1):
   while idx<len(jumps) and jumps[idx][0]==i:
    _,period,Kraw,d=jumps[idx];K=expression(Kraw);require(period>0 and positive(K));require(all(isinstance(x,int) for x in d))
    E=canonical(modify(C,d,k),K);F=E
    for _ in range(period):F=macro(M,F,K)
    require(F==canonical(modify(E,d,1),K))
    C=canonical(modify(C,d,K));idx+=1
   if i<count:C=macro(M,C)
  require(idx==len(jumps) and C==D)
 return True

''')

# ---- Embedded compiled frontier sampler ----
FRONTIER_CPP = r'''
#include <bits/stdc++.h>
using namespace std;
int main(int argc,char**argv){int W=argc>1?stoi(argv[1]):4096,S=argc>2?stoi(argv[2]):2000000,R=argc>3?stoi(argv[3]):512;string c;while(cin>>c){int w[12],d[12],q2[12];for(int i=0;i<12;i++){int j=3*i+(i>=6);w[i]=c[j]-'0';d[i]=c[j+1]=='R'?1:-1;q2[i]=c[j]=='-'?-1:c[j+2]-'A';}vector<int>t(2*W+5);int p=W+2,q=0,lo=p,hi=p,ln=p+1,rn=p-1,last[2]={INT_MAX,INT_MAX},nr=0;cout<<"{\"code\":\""<<c<<"\",\"records\":[";for(int i=0;i<S && hi-lo<W && nr<R;i++){while(ln<=hi&&!t[ln])ln++;while(rn>=lo&&!t[rn])rn--;if((p==lo||p==hi)&&!t[p]&&(p<ln||p>rn)){int side=p==lo?-1:1,si=side==1;if(last[si]!=p){last[si]=p;vector<int>a,l;for(int x=p-side;side==-1?x<=rn:x>=ln;x-=side){if(a.empty()||a.back()!=t[x]){a.push_back(t[x]);l.push_back(1);}else l.back()++;}if(a.size()<=120){if(nr++)cout<<",";cout<<"["<<i<<","<<side<<","<<p-W-2<<","<<q<<",[";for(int j=0;j<(int)a.size();j++)cout<<(j?",":"")<<a[j];cout<<"],[";for(int j=0;j<(int)l.size();j++)cout<<(j?",":"")<<l[j];cout<<"]]";}}}int k=q*6+t[p];if(q2[k]<0)break;t[p]=w[k];if(w[k])ln=min(ln,p),rn=max(rn,p);p+=d[k];q=q2[k];lo=min(lo,p);hi=max(hi,p);}cout<<"]}\n";}}

'''

# ---- Unified command line and verification gate ----
DEFAULT = ('affine', 'nested', 'frontier')
ALL = DEFAULT + ('iterative', 'growth', 'phase', 'finite-nested', 'deep',
                 'block2', 'block3', 'box', 'interior')
EXPERIMENTAL = {'block2', 'block3', 'box', 'interior'}


def validate_code(code, cls):
    if cls == '26':
        return verify_affine_certificates.parse(code)
    if cls == '34':
        return verify34.parse(code)
    raise ValueError('Unsupported machine class: ' + cls)


def machine_class(code):
    parts = code.split('_')
    if len(parts) == 2 and all(len(x) == 18 for x in parts): return '26'
    if len(parts) == 3 and all(len(x) == 12 for x in parts): return '34'
    raise ValueError('Unknown machine encoding')


def halt_check(code, steps, cls):
    m = validate_code(code, cls)
    K = 6 if cls == '26' else 4
    if not isinstance(steps, int) or steps < 0: raise ValueError('invalid step count')
    p = q = 0; tape = {}
    for _ in range(steps):
        tr = m[K*q+tape.get(p,0)]
        if tr is None: raise ValueError('premature halt')
        w,d,q = tr
        if w: tape[p] = w
        else: tape.pop(p,None)
        p += d
    if m[K*q+tape.get(p,0)] is not None: raise ValueError('not halted')


def nested_check(r):
    events = r['events']
    if r['status'] == 'H':
        elapsed, state = verify_nested.prefix(r['code'], events)
        m = validate_code(r['code'], '26')
        if elapsed != r['steps'] or m[state[0]*6+state[1]] is not None:
            raise ValueError('bad nested halt')
        return
    typ = events[-1][0]
    if typ in ('nested', 'nested_growth'):
        verify_nested.verify_nested(r)
        return
    if typ not in ('infinite','blank'): raise ValueError('unknown nested proof')
    out=[]; n=0
    for e in events[:-1]:
        if e[0]=='s': n+=1; continue
        if n: out.append(['step',n]); n=0
        if e[0]!='j': raise ValueError('unknown prefix event')
        out.append(['jump',*e[1:4]])
    if n: out.append(['step',n])
    out.append(events[-1])
    check_nested_prefix.check(dict(code=r['code'], events=out, status='N', steps=r['steps']))


def verify_certificate(r):
    """Raise on failed proof obligation or unsupported certificate format."""
    code=r['code']; cls=machine_class(code); validate_code(code,cls)
    status=r['status']; method=r.get('method','')
    if status not in ('N','H'): raise ValueError('no decision to verify')
    if method in EXPERIMENTAL or (r.get('events') and any(e[0] in ('J','box') for e in r['events'])):
        raise ValueError('no complete independent decision checker for this format')
    if 'base' in r and 'delta' in r and 'proof' in r and 'events' not in r and status=='N':
        (verify34 if cls=='34' else verify_affine_certificates).verify(r)
    elif method=='iterative' or (r.get('events') and r['events'][0][0] in ('step','jump')):
        check_nested_prefix.check(r)
    elif 'events' in r and r['events'] is not None:
        nested_check(r)
    elif status=='H':
        halt_check(code,r['steps'],cls)
    else:
        raise ValueError('unrecognised certificate')
    return True


def _checked(raw, code, method):
    r=dict(raw,code=code,method=method,verified=False)
    if r['status']=='U': return r
    if method in EXPERIMENTAL or any(e[0] in ('J','box') for e in (r.get('events') or [])):
        # Preserve candidates but do not present them as independently proved.
        return dict(code=code,method=method,status='U',verified=False,
                    reason='experimental candidate; complete independent checker unavailable',candidate=r)
    try:
        # JSON round-trip gives the independent checker the on-disk certificate representation.
        verify_certificate(json.loads(json.dumps(r)))
    except Exception as exc:
        return dict(code=code,method=method,status='U',verified=False,
                    reason='independent verification failed: '+repr(exc),candidate=r)
    r['verified']=True
    return r


class FrontierSampler:
    def __init__(self, compiler):
        self.temp = tempfile.TemporaryDirectory(prefix='inductive_frontier_')
        root=pathlib.Path(self.temp.name)
        source=root/'frontier.cpp'; source.write_text(FRONTIER_CPP)
        self.exe=str(root/'frontier')
        subprocess.run([compiler,'-O3','-std=c++17',str(source),'-o',self.exe],check=True)
    def sample(self, codes, deep=False):
        settings=('8192','8000000','1024') if deep else ('4096','2000000','512')
        p=subprocess.run([self.exe,*settings],input='\n'.join(codes)+'\n',text=True,capture_output=True,check=True)
        rows=[json.loads(x) for x in p.stdout.splitlines()]
        if [x['code'] for x in rows]!=list(codes): raise RuntimeError('sampler returned mismatched rows')
        return rows
    def close(self): self.temp.cleanup()


def run_one(code, method, args):
    b=args.budget
    if method=='affine': return affine_far_pilot.decide(code)
    if method=='affine34':
        settings=((5000,30,128,6,300),(30000,50,256,12,800),(150000,80,512,12,1500))
        return affine34.decide(code,*settings[args.affine34_level])
    if method=='nested': return nested_affine.run_nested(code,.075 if b is None else b)
    if method=='iterative': return iterative_affine.run(code,.15 if b is None else b)
    if method=='growth': return nested_affine_growth.run_nested(code,.15 if b is None else b)
    if method=='finite-nested': return affine_extended.run_extended(code,.15 if b is None else b)
    if method in ('phase','box'):
        return phase_nested.run_nested(code,.045 if b is None else b,variant=1 if method=='phase' else 2)
    if method in ('block2','block3'):
        return block_nested.run_nested(code,.035 if b is None else b,b=int(method[-1]))
    if method=='interior': return interior.run(code,.08 if b is None else b)
    raise ValueError(method)


def open_text(path):
    return gzip.open(path,'rt') if str(path).endswith('.gz') else open(path,encoding='utf-8')


def iter_codes(path, cls):
    with open_text(path) as f:
        for i,line in enumerate(f,1):
            code=line.strip()
            if not code: continue
            try: validate_code(code,cls)
            except Exception as e: raise ValueError(f'invalid machine on line {i}') from e
            yield code


def iter_json(path):
    with open_text(path) as f:
        for line in f:
            if line.strip(): yield json.loads(line)


def make_transfer_bank(paths):
    """Exact instruction-dependency transfer; no heuristic extrapolation."""
    bank=collections.defaultdict(dict)
    for path in paths:
        for r in iter_json(path):
            if r.get('status')!='N' or 'base' not in r or machine_class(r['code'])!='26': continue
            try: verify_certificate(r); used=transfer_affine.collect(r)
            except Exception: continue
            a=r['code'].replace('_','')
            bank[used][tuple(a[i*3:i*3+3] for i in used)]=r
    return bank


def transfer(code,bank):
    a=code.replace('_','')
    for used,lookup in bank.items():
        seed=lookup.get(tuple(a[i*3:i*3+3] for i in used))
        if seed:
            r=_checked(dict(seed,seed_code=seed['code']),code,'transfer')
            if r['verified']: return r
    return None


def run_batch(codes, methods, args, sampler, bank):
    remaining=list(codes); candidates=collections.defaultdict(list)
    if bank:
        residual=[]
        for c in remaining:
            r=transfer(c,bank)
            if r: yield r
            else: residual.append(c)
        remaining=residual
    for method in methods:
        if not remaining: break
        if method in ('frontier','deep'):
            rows=sampler.sample(remaining,deep=method=='deep')
            work=frontier_search.work if method=='frontier' else deep_search.work
            raw_results=(work(row) for row in rows)
        else:
            raw_results=(run_one(c,method,args) for c in remaining)
        residual=[]
        for c,raw in zip(remaining,raw_results):
            r=_checked(raw,c,method)
            if r['verified']:
                yield r
            else:
                if 'candidate' in r: candidates[c].append(r)
                residual.append(c)
        remaining=residual
    for c in remaining:
        yield dict(code=c,status='U',verified=False,method='cascade' if len(methods)>1 else methods[0],
                   **({'unverified_candidates':candidates[c]} if candidates[c] else {}))


def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--list',help='machine list, plain text or gzip')
    p.add_argument('--out',help='append-only JSONL results, resumable by code')
    p.add_argument('--class',dest='cls',choices=['26','34'],default='26')
    p.add_argument('--method',choices=['default','all','affine34',*ALL],default='default')
    p.add_argument('--budget',type=float,help='override CPU seconds for macro-based methods only')
    p.add_argument('--batch',type=int,default=100)
    p.add_argument('--compiler',default='g++')
    p.add_argument('--affine34-level',type=int,choices=[0,1,2],default=0)
    p.add_argument('--seed-cert',action='append',default=[],help='optional JSONL affine seed certificates for exact transfer (26)')
    p.add_argument('--verify',help='independently check N/H entries in a JSONL file')
    p.add_argument('--verify-finite-trace',help='check steps of finite-nested trace JSONL (NOT a non-halting or halting decision)')
    args=p.parse_args()
    if args.verify or args.verify_finite_trace:
        n=bad=0
        for r in iter_json(args.verify or args.verify_finite_trace):
            if args.verify and r.get('status') not in ('N','H'): continue
            n+=1
            try:
                if args.verify: verify_certificate(r)
                else: verify_extended_finite.check(r)
                print(json.dumps(dict(code=r['code'],result='PASS',scope='decision' if args.verify else 'finite trace only')))
            except Exception as e:
                bad+=1; print(json.dumps(dict(code=r.get('code'),result='FAIL',error=repr(e))))
        print(f'{n-bad}/{n} checks passed',file=sys.stderr)
        return int(bool(bad))
    if not args.list or not args.out: p.error('--list and --out required for search')
    if args.batch<1 or (args.budget is not None and args.budget<=0): p.error('positive batch and budget required')
    if args.cls=='34':
        if args.method not in ('default','all','affine34','affine'): p.error('only affine34 recovered for BB(3,4)')
        methods=('affine34',)
        if args.seed_cert: p.error('transfer bank supports BB(2,6) only')
    else:
        if args.method=='affine34': p.error('use --class 34')
        methods=DEFAULT if args.method=='default' else ALL if args.method=='all' else (args.method,)
    bank=make_transfer_bank(args.seed_cert)
    sampler=FrontierSampler(args.compiler) if any(m in ('frontier','deep') for m in methods) else None
    out=pathlib.Path(args.out); done={r['code'] for r in iter_json(out)} if out.exists() else set()
    counts=collections.Counter(); batch=[]; start=time.monotonic()
    def write(f, codes):
        for r in run_batch(codes,methods,args,sampler,bank):
            f.write(json.dumps(r)+'\n'); f.flush(); counts[r['status']]+=1
    try:
        with out.open('a',encoding='utf-8') as f:
            for c in iter_codes(args.list,args.cls):
                if c in done: continue
                done.add(c); batch.append(c)
                if len(batch)>=args.batch: write(f,batch); batch=[]
            if batch: write(f,batch)
    finally:
        if sampler: sampler.close()
    print(json.dumps(dict(counts=dict(counts),wall_seconds=time.monotonic()-start,methods=methods)),file=sys.stderr)
    return 0


if __name__=='__main__':
    raise SystemExit(main())
