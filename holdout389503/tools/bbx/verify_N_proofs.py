import sys,collections
lines=[l.strip() for l in open(sys.argv[1])]
res=[l.rstrip('\n').split('\t') for l in open(sys.argv[2]) if l.rstrip().endswith('$')]
def parse(t):
    T={}
    for s,row in enumerate(t.split('_')):
        for a in range(6):
            c=row[a*3:a*3+3]
            T[(s,a)]=None if c[0]=='-' else (int(c[0]),1 if c[1]=='R' else -1,'AB'.index(c[2]))
    return T
ok=bad=0; kinds=collections.Counter(); fails=[]
for x in res:
    if x[1]!='N': continue
    i=int(x[0]); kv=dict(t.split('=') for t in x[4].split())
    P=int(kv['period']); D=int(kv['shift']); t1=int(kv['t1']); t2=int(kv['t2']); typ=kv['type']
    T=parse(lines[i]); tape=collections.defaultdict(int); s=0;p=0;step=0
    def run(n):
        global s,p,step
        for _ in range(n):
            r=T[(s,tape[p])]
            if r is None: return False
            w,d,ns=r; tape[p]=w; p+=d; s=ns; step+=1
        return True
    good=run(t1)
    if good:
        s1,p1=s,p; C1=dict((k,v) for k,v in tape.items() if v); m=p; M=p
        for _ in range(t2-t1):
            r=T[(s,tape[p])]
            if r is None: good=False;break
            w,d,ns=r; tape[p]=w;p+=d;s=ns;step+=1; m=min(m,p); M=max(M,p)
    if good:
        good=(s==s1 and p-p1==D)
    if good:
        C2={k:v for k,v in tape.items() if v}
        if D>0: good=all(C1.get(xx,0)==C2.get(xx+D,0) for xx in set(range(m,max(list(C1)+[m])+1))|{k-D for k in C2 if k-D>=m})
        elif D<0: good=all(C1.get(xx,0)==C2.get(xx+D,0) for xx in set(range(min(list(C1)+[M]),M+1))|{k-D for k in C2 if k-D<=M})
        else: good=(C1==C2)
    if good: good=run(3*P)   # keeps running (no halt) 3 more periods
    if good and D!=0 and 'tcyc' in typ:
        pass
    ok+=good; bad+=(not good); kinds[typ]+=1
    if not good: fails.append((i,x[4]))
print('verified',ok,'failed',bad,dict(kinds)); print(fails[:5])
