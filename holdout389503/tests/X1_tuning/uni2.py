import glob,sys
S={n:{int(l.split('\t')[0]) for f in glob.glob(n+'.p?.tsv') for l in open(f) if l.endswith('$\n') and l.split('\t')[1]!='U'} for n in sys.argv[1:]}
b=S[sys.argv[1]]
for n,v in S.items(): print(n,len(v),'new over',sys.argv[1],len(v-b), 'missed', len(b-v))
print('union',len(set().union(*S.values())))
