import math, collections, sys
def ld(fn):
    r={}
    for l in open(fn):
        x=l.rstrip('\n').split('\t')
        if x[-1]=='$': r[int(x[0])]=x
    return r
h=ld(sys.argv[1]); m=ld(sys.argv[2]); ids=[i for i in m if i in h]
def lg(x):
    s=x[2]
    if s.startswith('>=2^'): return int(s[4:])*math.log10(2)
    return math.log10(int(s)) if s.isdigit() and int(s)>0 else 0
print('n',len(ids),'macro decided:',sum(m[i][1]!='U' for i in ids),' hash decided:',sum(h[i][1]!='U' for i in ids))
print('macro stop reasons',dict(collections.Counter(dict(t.split('=',1) for t in m[i][4].split() if '=' in t).get('reason','decided') for i in ids)))
d=sorted(lg(h[i])-lg(m[i]) for i in ids)
hr=sorted(lg(h[i]) for i in ids); mr=sorted(lg(m[i]) for i in ids)
q=lambda a,p:a[int(p*(len(a)-1))]
print('reach log10 at 3 s  hash: p10 %.1f median %.1f p90 %.1f | macro k6: p10 %.1f median %.1f p90 %.1f'%(q(hr,.1),q(hr,.5),q(hr,.9),q(mr,.1),q(mr,.5),q(mr,.9)))
print('hash reach > macro: %d of %d (%.1f%%); >10x: %d; >1000x: %d; macro >10x hash: %d'%(sum(x>0 for x in d),len(d),100*sum(x>0 for x in d)/len(d),sum(x>1 for x in d),sum(x>3 for x in d),sum(x<-1 for x in d)))
