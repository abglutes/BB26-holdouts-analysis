exec(open('verify_rulex.py').read().split("if __name__ == '__main__':")[0])
MAXBITS=64
def ev(t,pw):
    o=next(t)
    if o=='+': a=ev(t,pw); return a+ev(t,pw)
    if o=='*': a=ev(t,pw); return a*ev(t,pw)
    if o=='^': a=ev(t,pw); b=ev(t,pw); return pw(a,b)
    if o=='/':
        a=ev(t,pw); g=ev(t,pw); return (a-a%g)//g
    return int(o)
import collections
c=collections.Counter()
for i,l in enumerate(open('nt.txt')):
    if i%7: continue
    w=l.split()
    if w[0]=='T':
        M,r,m,m2,K,k=map(int,w[1:]); 
        try: c['T', power(m,power(m2,K)+k)%M==r]+=1
        except Bad as e: c['T',str(e)]+=1
        continue
    e=w[3:] if w[0]=='M' else w[2:]
    try:
        x=ev(iter(e),power)
        if w[0]=='M': c['M', x%int(w[1])==int(w[2])]+=1
        else:
            s=(x>0)-(x<0) if type(x) is int else x.sign()
            c['S', s==int(w[1])]+=1
    except Bad as ex: c[w[0],str(ex)]+=1
print(c)
