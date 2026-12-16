import glob,sys,re
def L(n): return {int(r.split('\t')[0]):r.strip().split('\t') for f in glob.glob(f'p/{n}.?.tsv') for r in open(f)}
names=sys.argv[1:]; R={n:L(n) for n in names}
D={n:{i for i,r in R[n].items() if r[1]!='U'} for n in names}
T={n:sum(float(r[3]) for r in R[n].values())/1000 for n in names}
got=set(); left=list(names); cum=0
while left:
    best=max(left,key=lambda n:(len(D[n]-got)/T[n], len(D[n]-got)))
    if not D[best]-got: break
    cum+=T[best]; print(f'{best}: +{len(D[best]-got)} total {len(got|D[best])}  cpu {T[best]:.0f}s cum {cum:.0f}s'); got|=D[best]; left.remove(best)
