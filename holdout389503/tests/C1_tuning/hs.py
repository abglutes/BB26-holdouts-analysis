import sys,collections,glob
c=collections.Counter(); ms=collections.defaultdict(set)
for f in glob.glob(sys.argv[1]+'/hits_p*.tsv'):
    for l in open(f):
        x=l.split('\t')
        if len(x)<5: continue
        m=[t for t in x[4].split() if t.startswith('mut=')][0][4:]
        k=''.join(ch for ch in m if ch.isalpha() or ch in '012345' and False) 
        k=m.rstrip('0123456789>')[:6] if not m.startswith('perm') else 'perm'
        k='edge' if m.startswith('edge') else k
        c[k]+=1; ms[k].add(x[0])
print(' '.join(f'{k}:{c[k]}({len(ms[k])}m)' for k in sorted(c)), '| distinct machines overall', len(set().union(*ms.values())) if ms else 0)
