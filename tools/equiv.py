#!/usr/bin/env python3
"""Cross-machine halting-equivalence search over the analysed BB(2,6) holdouts.
Tests: (A) canonical form under mirror + nonblank symbol permutation, (B) static symbol-quotient
simulation phi (M1 run maps onto M2 run; halt cell -> halt cell), (C) lockstep trace prefix,
(D) Hamming-<=2 neighbours in the list excerpt, (E) halt-cell completions/restrictions."""
import json,glob,itertools,sys,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def parse(s):
    out=[]
    for st in s.split('_'):
        out.append([None if st[3*i:3*i+3]=='---' else (int(st[3*i]),st[3*i+1],'AB'.index(st[3*i+2])) for i in range(6)])
    return out
def fmt(T): return '_'.join(''.join('---' if c is None else f"{c[0]}{c[1]}{'AB'[c[2]]}" for c in st) for st in T)
M={}
for p in sorted(glob.glob(R+'/machines/*/meta.json')):
    m=json.load(open(p)); M[m['index']]=parse(m['machine'])
mir={'L':'R','R':'L'}
def apply(T,phi,mirror):
    return [[None if c is None else (phi[c[0]],mir[c[1]] if mirror else c[1],c[2]) for c in st] for st in T]
def canon(T):
    best=None
    for mirror in (0,1):
        for perm in itertools.permutations(range(1,6)):
            phi=(0,)+perm
            # transform: new cell (s, phi[a]) = phi-image of old (s,a)
            N=[[None]*6 for _ in range(2)]
            for s in range(2):
                for a in range(6):
                    c=T[s][a]
                    N[s][phi[a]]=None if c is None else (phi[c[0]],mir[c[1]] if mirror else c[1],c[2])
            f=fmt(N)
            if best is None or f<best: best=f
    return best
def quotient_maps(T1,T2,mirror):
    """all phi:{0..5}->{0..5}, phi(0)=0 with: T1(s,a)=(w,d,n) => T2(s,phi a)=(phi w, d', n); T1 undef => T2 undef."""
    res=[]
    for rest in itertools.product(range(6),repeat=5):
        phi=(0,)+rest; ok=True
        for s in range(2):
            for a in range(6):
                c=T1[s][a]; d=T2[s][phi[a]]
                if c is None:
                    if d is not None: ok=False;break
                else:
                    if d is None or d[0]!=phi[c[0]] or d[2]!=c[2] or d[1]!=(mir[c[1]] if mirror else c[1]): ok=False;break
            if not ok:break
        if ok: res.append(phi)
    return res
def trace(T,n):
    tape={};h=0;s=0;out=bytearray()
    for _ in range(n):
        a=tape.get(h,0);c=T[s][a]
        if c is None: out.append(255);break
        out.append(s*2+(c[1]=='R'));tape[h]=c[0];h+=1 if c[1]=='R' else -1;s=c[2]
    return bytes(out)
def main():
    ids=sorted(M)
    print("== A. canonical forms (mirror + nonblank symbol permutation)")
    cl={}
    for i in ids: cl.setdefault(canon(M[i]),[]).append(i)
    d=[v for v in cl.values() if len(v)>1]; print("isomorphic classes of size>1:",d or "none")
    print("== B. static symbol-quotient simulations phi (M1 -> M2), identity-map self excluded")
    found=0
    for i in ids:
        for j in ids:
            for mirror in (0,1):
                if i==j and not mirror: 
                    ms=[p for p in quotient_maps(M[i],M[j],0) if p!=tuple(range(6))]
                else: ms=quotient_maps(M[i],M[j],mirror)
                for p in ms: print(f"  #{i} -> #{j} mirror={mirror} phi={p}");found+=1
    print("  total:",found)
    print("== C. lockstep (state,dir) trace common prefix, N=300000 steps; top pairs")
    N=300000;tr={i:trace(M[i],N) for i in ids};rows=[]
    for a,b in itertools.combinations(ids,2):
        x,y=tr[a],tr[b];k=0;L=min(len(x),len(y))
        while k<L and x[k]==y[k]:k+=1
        rows.append((k,a,b))
    rows.sort(reverse=True)
    print("  max common prefix:",rows[:8], " (ran steps:",{i:len(tr[i]) for i in ids if len(tr[i])<N},")")
    print("== D. Hamming neighbours in list excerpt (distance counted in cells, '---' a value)")
    lines=[l.strip() for l in open(R+'/data/lists/'+[f for f in os.listdir(R+'/data/lists')][0]) if l.strip() and not l.startswith('#')]
    L=[(l,[c for st in parse(l) for c in st]) for l in lines]
    for i in ids:
        a=[c for st in M[i] for c in st];nb=[]
        for idx,(l,b) in enumerate(L):
            k=sum(x!=y for x,y in zip(a,b))
            if 0<k<=1: nb.append((idx+1,k,l))
        print(f"  #{i}: dist-1 neighbours in excerpt:",[(n[0]) for n in nb] or "none",
              "| analysed:",[j for j in ids if j!=i and sum(x!=y for x,y in zip(a,[c for st in M[j] for c in st]))<=1] )
    print("== E. halt-cell completions: machine with k halt cells; sub/super relations among analysed")
    for i in ids:
        for j in ids:
            if i!=j:
                a=[c for st in M[i] for c in st];b=[c for st in M[j] for c in st]
                diff=[k for k in range(12) if a[k]!=b[k]]
                if diff and all(a[k] is None or b[k] is None for k in diff): print(f"  #{i} vs #{j}: differ only where one is undefined at cells {diff}")
if __name__=='__main__': main()
