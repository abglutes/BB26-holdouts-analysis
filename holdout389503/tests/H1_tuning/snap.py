import sys, collections
rows=[]
for fn in sys.argv[1:]:
    for l in open(fn):
        x=l.rstrip('\n').split('\t')
        if x[-1]!='$': continue
        kv=dict(t.split('=',1) for t in x[4].split() if '=' in t)
        rows.append((int(x[0]),x[1],float(x[3]),kv))
cp='cp500'
have=[r for r in rows if cp in r[3]]
print('machines with',cp,'snapshot:',len(have))
later=[r for r in have if r[1] in 'HN']
for r in later: print('  decided', r[0], r[1], f'{r[2]:.0f}ms', r[3][cp], 'final lev', r[3].get('lev'))
# distribution of cp500 level and reach
lev=collections.Counter(); 
for r in have:
    L,R,Nn=r[3][cp].split(':'); lev[int(L)]+=1
print('cp500 level distribution (all):',sorted(lev.items()))
