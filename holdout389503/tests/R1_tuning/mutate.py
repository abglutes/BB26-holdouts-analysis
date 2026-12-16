"""mutation test of verify_rulep: corrupted certificates must be rejected."""
import json,random,collections,verify_rulep as V
random.seed(3)
certs=[json.loads(l) for l in open('p/V.cert.jsonl')]
def ok(c):
    try: V.verify(c); return True
    except Exception: return False
def mut(c,kind):
    c=json.loads(json.dumps(c))
    R=c['rules']; cl=c.get('closure')
    blocks=[(i,n,j) for i,r in enumerate(R) for n in 'LR' for j in range(len(r[n]))]
    if kind=='other_machine':
        c['code']=random.choice(certs)['code']
    elif kind=='flip_table':
        t=list(c['code']); ix=[i for i,ch in enumerate(t) if ch in 'LR']; i=random.choice(ix); t[i]='R' if t[i]=='L' else 'L'; c['code']=''.join(t)
    elif kind in('rule_delta','rule_min'):
        if not blocks: return None
        i,n,j=random.choice([b for b in blocks if R[b[0]][b[1]][b[2]][1]] or blocks)
        if kind=='rule_delta': R[i][n][j][3]+=random.choice((1,-1)); R[i][n][j][1]=1
        else:
            if R[i][n][j][2]<2: return None
            R[i][n][j][2]-=1
    elif kind=='closure_g':
        if not cl: return None
        ix=[i for i,v in enumerate(cl['var']) if v>=0]
        if not ix: return None
        cl['g'][random.choice(ix)]+=1
    elif kind=='closure_base':
        if not cl: return None
        i=random.randrange(len(cl['base'])); cl['base'][i]+=random.choice((1,-1))
    elif kind=='drop_closure_op':
        if not cl or not cl['ops']: return None
        cl['ops']=cl['ops'][:-1]
    return c
base=[c for c in certs if ok(c)]; print('valid originals',len(base),'of',len(certs))
for kind in ('other_machine','flip_table','rule_delta','rule_min','closure_g','closure_base','drop_closure_op'):
    n=rej=0
    for c in base:
        m=mut(c,kind)
        if m is None or m==c: continue
        n+=1; rej+=not ok(m)
    print(f'{kind:16s} mutants {n:4d} rejected {rej:4d} ({100*rej/max(n,1):.1f}%)')
