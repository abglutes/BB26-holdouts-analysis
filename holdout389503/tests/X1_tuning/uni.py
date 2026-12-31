import glob,sys
S={}
names=sys.argv[1:]
for n in names:
    S[n]={int(l.split('\t')[0]):l.split('\t')[1] for f in glob.glob(n+'.p?.tsv') for l in open(f) if l.endswith('$\n') and l.split('\t')[1]!='U'}
U=set().union(*S.values())
print('union',len(U))
for n in names: print(n,len(S[n]),'unique',len(set(S[n])-set().union(*[set(S[m]) for m in names if m!=n])), sorted(set(S[n])-set(S.get('base',{}))))
