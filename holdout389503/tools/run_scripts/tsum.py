import glob,sys,collections
A={}
def load(n):
    r={}
    for p in glob.glob(f'tune3/{n}.p*.tsv'):
        for l in open(p):
            x=l.rstrip('\n').split('\t')
            if x[-1]=='$': r[int(x[0])]=x
    return r
base=load('A_k6'); baseH={i for i,x in base.items() if x[1]=='H'}
allH=set(); 
names=sorted({p.split('/')[-1].rsplit('.p',1)[0] for p in glob.glob('tune3/B_*.p0.tsv')})
for n in names:
    r=load(n); H={i for i,x in r.items() if x[1]=='H'}
    cpu=sum(float(x[3]) for x in r.values())/1000
    print(f'{n:10s} done={len(r):5d} H={len(H):3d} cpu={cpu:7.0f}s  overlapWithA={len(H&baseH)} new_vs_A={len(H-baseH)} newIfUnion={len(H-allH)}')
    allH|=H
print('union H over B:',len(allH),' A_k6(4s):',len(baseH),' union all:',len(allH|baseH))
