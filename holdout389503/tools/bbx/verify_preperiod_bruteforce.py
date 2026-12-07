import sys,collections
lines=[l.strip() for l in open('rnd1.txt')]
def parse(t):
    T={}
    for s,row in enumerate(t.split('_')):
        for a in range(6):
            c=row[a*3:a*3+3]; T[(s,a)]=None if c[0]=='-' else (int(c[0]),1 if c[1]=='R' else -1,'AB'.index(c[2]))
    return T
def sim_to(T,n):
    tape=collections.defaultdict(int); s=0;p=0
    for _ in range(n):
        w,d,ns=T[(s,tape[p])]; tape[p]=w;p+=d;s=ns
    return tape,s,p
def rel(T,t0,P,D):
    tape,s,p=sim_to(T,t0); A=dict(tape); sA,pA=s,p
    m=p;M=p
    for _ in range(P):
        w,d,ns=T[(s,tape[p])]; tape[p]=w;p+=d;s=ns; m=min(m,p);M=max(M,p)
    if s!=sA or p-pA!=D: return False
    ks=set(k for k,v in A.items() if v)|set(k-D for k,v in tape.items() if v)
    if D>0: rng=[k for k in ks if k>=m]
    elif D<0: rng=[k for k in ks if k<=M]
    else: rng=list(ks)
    return all(A.get(x,0)==tape.get(x+D,0) for x in rng)
bad=0;n=0;shown=0
for l in open('smallN_pre.tsv'):
    x=l.rstrip('\n').split('\t'); i=int(x[0]); P=int(x[2]); D=int(x[3]); pre=int(x[4]); T=parse(lines[i])
    ok=rel(T,pre,P,D) and (pre==0 or not rel(T,pre-1,P,D))
    # no smaller period at pre+something: divisors q of P with D%(P/q)==0
    for q in range(1,P):
        if P%q==0 and (D*q)%P==0:
            if rel(T,pre+max(P,1000),q,D*q//P): ok=False
    n+=1; bad+=(not ok)
    if shown<3: print(x[:6]); shown+=1
print('checked',n,'bad',bad)
