import sys,glob,os
def load(d):
    r={}
    for p in glob.glob(d+'/p*.tsv'):
        for l in open(p):
            if l.rstrip('\n').endswith('$'):
                x=l.rstrip('\n').split('\t'); r[int(x[0])]=x
    return r
orig={}
for n in ['F1_k3_400','F2_k4_300','F5_k6_600']:
    for k,v in load('sweeps/'+n).items():
        if v[1]!='U': orig[k]=v
ver={}
for n in sys.argv[1:]: 
    for k,v in load('sweeps/'+n).items():
        if v[1]!='U': ver[k]=v
ok=bad=0; badl=[]
for i,v in ver.items():
    o=orig[i]
    cell=lambda x:[t for t in x[4].split() if t.startswith('u=')]
    if o[1]==v[1] and o[2]==v[2] and cell(o)==cell(v): ok+=1
    else: bad+=1; badl.append((i,o[1:3],cell(o),v[1:3],cell(v)))
und=[i for i in orig if i not in ver]
print('agree',ok,'disagree',bad,'unverified',len(und))
for b in badl[:20]: print(b)
open('unver.ids','w').write('\n'.join(map(str,sorted(und)))+'\n')
