import sys,glob,collections,re
for n in sys.argv[1:]:
    st=collections.Counter(); ms=0; ev=collections.Counter(); rs=collections.Counter(); hits=[]
    for f in glob.glob(n+'.p[0-9].tsv'):
        for l in open(f):
            if not l.rstrip().endswith('$'): continue
            x=l.split('\t'); st[x[1]]+=1; ms+=float(x[3])
            r=re.search(r'reason=(\S+)',l).group(1)
            if x[1]=='U': rs.update(r.split('/'))
            else: hits.append((int(x[0]),x[1],float(x[3]),x[4]))
    tot=sum(st.values()); dec=st['H']+st['N']
    print(n,dict(st),'core_s=%.0f ms/m=%.0f'%(ms/1000,ms/max(tot,1)),'dec/core-h=%.1f'%(dec/(ms/3.6e6)) if ms else '')
    print('   ',rs.most_common(8))
    if '-v' in sys.argv or 1:
        for h in hits[:40]: print('    ',h)
