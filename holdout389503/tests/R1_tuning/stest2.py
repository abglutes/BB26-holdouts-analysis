import json,glob,steps_rulep as S, verify_rulep as V
certs=[json.loads(l) for f in ('p/B.cert.jsonl',) for l in open(f)]+[json.loads(l) for l in open('p/h.jsonl')]
n=ok=skip=used=0
for c in certs:
    if not c['rules']: continue
    M=V.Block(c['code'],c['k']); C=S.Costs(M,c['rules'])
    # longest prefix of the top trace costing <= 3e6 steps
    conf=V.start(c); total={}; 
    nr=0
    for o in c['top']:
        ops=[-1]*(-o) if o<0 else [o]; stop=False
        for op in ops:
            keep=(conf.q,conf.d,[list(conf.side[0]),list(conf.side[1])])
            d=C.trace(conf,[op]) if not (op>=0 and not any(b[3]<0 for nm in 'LR' for b in c['rules'][op][nm])) else None
            if d is None or total.get((),0)+d.get((),0)>3000000:
                conf.q,conf.d,conf.side=keep[0],keep[1],keep[2]; stop=True; break
            total=S.padd(total,d); nr+=op>=0
        if stop: break
    steps=int(total.get((),0))+c.get('pre',0)
    if not nr: skip+=1; continue
    # direct simulation for `steps`
    T=V.Block(c['code'],1).t; tape={}; p=q=0
    for _ in range(steps):
        w,mv,q=T[6*q+tape.get(p,0)]; tape[p]=w; p+=mv
    k=c['k']
    def cells(side,x):
        out=[]
        for sym,e in reversed(side):
            blk=[(sym//6**i)%6 for i in range(k)]
            if x==0: blk=blk[::-1]
            out+=blk*e[0]
        while out and out[-1]==0: out.pop()
        return out
    edge = p if conf.d==1 else p+1
    lo=min(tape,default=0); hi=max(tape,default=0)
    R=[tape.get(a,0) for a in range(edge,hi+1)]; Lf=[tape.get(a,0) for a in range(edge-1,lo-1,-1)]
    for l in (R,Lf):
        while l and l[-1]==0: l.pop()
    n+=1; used+=nr
    good = q==conf.q and cells(conf.side[1],1)==R and cells(conf.side[0],0)==Lf
    ok+=good
    if not good: print('MISMATCH',c['id'],steps)
print('certificates tested',n,'matching',ok,'rule applications exercised',used,'skipped',skip)
