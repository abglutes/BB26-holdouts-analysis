import sys
def run(code,steps=3000000,every=1,maxlines=14):
    t=code.replace('_',''); T=[None if t[3*i:3*i+3]=='---' else (int(t[3*i]),1 if t[3*i+1]=='R' else -1,ord(t[3*i+2])-65) for i in range(12)]
    tape={};p=q=0;lo=hi=0;rec=[]
    for n in range(steps):
        tr=T[6*q+tape.get(p,0)]
        if tr is None: break
        tape[p],d,q=tr;p+=d
        if p<lo: lo=p; rec.append((n,'L',q,lo,hi,''.join(str(tape.get(x,0)) for x in range(lo,hi+1))))
        if p>hi: hi=p; rec.append((n,'R',q,lo,hi,''.join(str(tape.get(x,0)) for x in range(lo,hi+1))))
    return rec,n
def rle(s):
    out=[];i=0
    while i<len(s):
        best=(1,1)
        for w in range(1,7):
            c=1
            while s[i+c*w:i+(c+1)*w]==s[i:i+w]: c+=1
            if c>1 and c*w>best[0]*best[1]: best=(w,c)
        w,c=best
        out.append(f'({s[i:i+w]})^{c}' if c>2 else s[i:i+w*c]); i+=w*c
    return ' '.join(out)
for code in sys.argv[1:]:
    rec,n=run(code)
    # sample records where the side flips
    flips=[r for i,r in enumerate(rec) if i==0 or rec[i-1][1]!=r[1]]
    print(code,'steps',n,'flips',len(flips),'width',rec[-1][4]-rec[-1][3])
    side=[r for r in flips if r[1]==flips[-1][1]]
    for r in side[-10:]: print('  ',r[0],r[1],'AB'[r[2]],rle(r[5])[:220])
