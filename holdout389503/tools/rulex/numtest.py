import sys
def ev(t):
    o=next(t)
    if o=='+': a=ev(t); return a+ev(t)
    if o=='*': a=ev(t); return a*ev(t)
    if o=='^': a=ev(t); return a**ev(t)
    if o=='/':
        a=ev(t); g=ev(t); return (a-a%g)//g
    return int(o)
bad=n=0
# Euler-free check of towers: period by brute force
for l in open('nt.txt'):
    w=l.split(); n+=1
    if w[0]=='M': ok=ev(iter(w[3:]))%int(w[1])==int(w[2])
    elif w[0]=='S':
        v=ev(iter(w[2:])); ok=(v>0)-(v<0)==int(w[1])
    else:
        M,r,m,m2,K,c=map(int,w[1:]); E=m2**K+c; ok=pow(m,E,M)==r
    bad+=not ok
print(n,'checked',bad,'wrong')
