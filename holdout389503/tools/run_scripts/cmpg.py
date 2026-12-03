import sys,glob
def load(d):
    r={}
    for p in glob.glob(d+'/p*.tsv'):
        for l in open(p):
            if l.rstrip('\n').endswith('$'):
                x=l.rstrip('\n').split('\t'); r[int(x[0])]=x
    return r
o=load('sweeps/'+__import__('os').environ.get('BASE','G1_k6_2500')); o={k:v for k,v in o.items() if v[1]!='U'}
cell=lambda x:[t for t in x[4].split() if t.startswith('u=')]
for n in sys.argv[1:]:
    v=load('sweeps/'+n); ok=bad=un=0
    for i,x in o.items():
        y=v.get(i)
        if not y or y[1]=='U': un+=1; continue
        if y[1]==x[1] and y[2]==x[2] and cell(y)==cell(x): ok+=1
        else: bad+=1; print('BAD',i,x[1:3],cell(x),y[1:3],cell(y))
    print(n,'agree',ok,'disagree',bad,'unverified',un)
