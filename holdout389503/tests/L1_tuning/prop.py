# property test: for sampled certificates, no configuration actually reached by the machine may be accepted by the closed NFA
import sys,gzip,random,collections
sys.path.insert(0,'/home/claude/bb26-holdouts-analysis/holdout389503/tools/bbx')
from verify_lfar import parse_info
M=[l.strip() for l in open('/home/claude/data/2x6_holdouts_389503.txt') if l.strip()]
rows=[l.split('\t') for l in gzip.open('/home/claude/bb26-holdouts-analysis/holdout389503/sweeps/L1_lfar/certificates.tsv.gz','rt')][1:]
def closure(mach,mir,delta,n):
    TM={}
    for q,row in enumerate(mach.split('_')):
        for s in range(6):
            c=row[3*s:3*s+3]
            if c!='---': TM[q,s]=(int(c[0]),(c[1]=='R')!=bool(mir),'AB'.index(c[2]))
    H=2*n; R=[[0]*(H+1) for _ in range(6)]
    for s in range(6): R[s][H]=1<<H
    pre=[[(d0,b) for d0 in range(n) for b in range(6) if delta[d0][b]==d] for d in range(n)]
    def step(m,s):
        o=0
        while m:
            l=m&-m; o|=R[s][l.bit_length()-1]; m^=l
        return o
    left=[]
    for d in range(n):
        for q in range(2):
            for s in range(6):
                if (q,s) not in TM: R[s][2*d+q]|=1<<H
                else:
                    w,right,q2=TM[q,s]
                    if right: R[s][2*d+q]|=1<<(2*delta[d][w]+q2)
                    else: left.append((d,q,s,w,q2))
    ch=True
    while ch:
        ch=False
        for d,q,s,w,q2 in left:
            new=R[s][2*d+q]
            for d0,b in pre[d]: new|=step(R[b][2*d0+q2],w)
            if new!=R[s][2*d+q]: R[s][2*d+q]=new; ch=True
    a=1<<H; ch=True
    while ch:
        ch=False
        for i in range(H):
            if not a>>i&1 and R[0][i]&a: a|=1<<i; ch=True
    return TM,step,a
random.seed(11); bad=tested=0
for r in random.sample(rows,1000):
    mir,delta,n=parse_info(r[4]); TM,step,a=closure(M[int(r[0])],mir,delta,n)
    tape=collections.defaultdict(int); p=q=lo=hi=0
    for t in range(60000):
        if t<200 or t%499==0:
            d=0
            for i in range(lo,p): d=delta[d][tape[i]]
            m=1<<(2*d+q)
            for i in range(p,hi+1): m=step(m,tape[i])
            tested+=1; bad+=bool(m&a)
        if (q,tape[p]) not in TM: bad+=1; break
        w,right,q=TM[q,tape[p]]; tape[p]=w; p+=1 if right else -1; lo=min(lo,p); hi=max(hi,p)
print('machines 1000, reached configurations tested',tested,'wrongly accepted',bad)
