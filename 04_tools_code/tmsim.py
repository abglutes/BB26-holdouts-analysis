"""Tiny exact naive simulator used by the lemma checkers (machine given as a BB(2,6)-style string).
Configuration = (L, st, R): L = cells left of the head, st = state letter, R = head cell followed by the cells to its right.
Blank (0) cells beyond the written region are implicit; canon() strips them."""
def parse(M):
    T={}
    for s,part in enumerate(M.split('_')):
        for c in range(len(part)//3):
            e=part[3*c:3*c+3]
            T[(s,c)]=None if e=='---' else (int(e[0]),1 if e[1]=='R' else -1,ord(e[2])-65)
    return T
def canon(L,st,R):
    R=R or '0'
    return (L.lstrip('0'),st,R[0]+R[1:].rstrip('0'))
class Sim:
    def __init__(s,M): s.T=parse(M)
    def start(s,L,st,R):
        s.left=[c for c in L];s.right=[c for c in R[1:][::-1]];s.cur=R[0];s.q='ABCDEFG'.index(st);s.steps=0
    def cfg(s):
        return canon(''.join(s.left),'ABCDEFG'[s.q],s.cur+''.join(reversed(s.right)))
    def step(s):
        tr=s.T[(s.q,int(s.cur))]
        if tr is None: return False
        w,d,ns=tr
        if d>0:
            s.left.append(str(w)); s.cur=s.right.pop() if s.right else '0'
        else:
            s.right.append(str(w)); s.cur=s.left.pop() if s.left else '0'
        s.q=ns;s.steps+=1;return True
    def run_until(s,L,st,R,target,limit=10**7):
        """steps until canon(config)==canon(target), ('HALT',steps), or None if the limit is hit"""
        s.start(L,st,R);tg=canon(*target)
        while s.steps<=limit:
            if s.cfg()==tg: return s.steps
            if not s.step(): return ('HALT',s.steps)
        return None
    def run_n(s,L,st,R,n):
        s.start(L,st,R)
        for _ in range(n):
            if not s.step(): return ('HALT',s.steps)
        return s.cfg()
