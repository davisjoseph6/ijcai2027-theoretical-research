#!/usr/bin/env python3
"""Private AI-assisted replay of the previously reported Phase 6 T3 witness."""
from fractions import Fraction as F
from itertools import permutations
from functools import lru_cache

ITEMS=[(F(3,5),F(1,10),F(1,10)),(F(9,10),F(1,10),F(3,5)),(F(9,10),F(1,5),F(1,10))]
ALPHA=F(1,20)
ADAPTIVE=[(F(11,216),(0,(1,'alarm','quit'),(1,'alarm','quit'))),
          (F(25,27),(0,(1,'alarm','quit'),(2,(1,'alarm','quit'),'quit'))),
          (F(5,216),(1,(0,'alarm','alarm'),'quit'))]
FIXED=[(F(2,27),(0,(1,'alarm','quit'),(1,'alarm','quit'))),
       (F(20800,30969),(0,(2,'alarm','quit'),(2,(1,'alarm','quit'),'quit'))),
       (F(875,3441),(0,(1,'alarm','quit'),(1,(2,'alarm','quit'),'quit')))]
CERT=[('adaptive',ADAPTIVE,F(2416,1485),(F(10,11),F(1,11)),F(9869,14850),F(1007,1350)),
      ('fixed',FIXED,F(98219,30969),(F(742,1147),F(405,1147)),F(411187,774225),F(2135843,3096900))]

def check(ok,msg):
    if not ok: raise ValueError(msg)

@lru_cache(None)
def mass(path,nu):
    # Direct sum over unmastered dwell length, rather than latent-state filtering.
    n=len(path)
    def emit(length):
        q=F(1)
        for t,(i,y) in enumerate(path,1):
            p,g,_=ITEMS[i]; b=g if nu is not None and nu<=t<nu+length else p
            q*=b if y else 1-b
        return q
    if nu is None or nu>n: return emit(0)
    survive=F(1); result=F(0)
    for t in range(nu,n+1):
        length=t-nu+1
        if t==n: result+=survive*emit(length)
        else:
            rho=ITEMS[path[t-1][0]][2]
            result+=survive*rho*emit(length)
            survive*=1-rho
    return result

def tree_vector(tree):
    a=F(0); b=[F(0),F(0)]; paths=[]
    def visit(node,path):
        nonlocal a
        if node=='quit': return
        if node=='alarm':
            check(bool(path),'alarm before observation')
            a+=mass(path,None)
            for nu in (1,2):
                if nu<=len(path)<nu+2: b[nu-1]+=mass(path,nu)
            return
        i,l,r=node
        ids=tuple(x for x,_ in path)
        check(i not in ids and len(ids)<3,'invalid tree')
        paths.append(ids+(i,))
        visit(l,path+((i,0),));visit(r,path+((i,1),))
    visit(tree,())
    return (a,*b),paths

def support(lam,w,order=None):
    @lru_cache(None)
    def best(path):
        t=len(path)
        val=F(0)
        if t:
            val=max(val,sum((w[nu-1]*mass(path,nu) for nu in (1,2) if nu<=t<nu+2),F(0))-lam*mass(path,None))
        if t<3:
            ids={i for i,_ in path}
            choices=[order[t]] if order is not None else [i for i in range(3) if i not in ids]
            for i in choices:
                val=max(val,best(path+((i,0),))+best(path+((i,1),)))
        return val
    return best(())

def main():
    for mode,mix,lam,w,eta,V in CERT:
        check(sum(x for x,_ in mix)==1 and min(x for x,_ in mix)>=0,'invalid mixture')
        vals=[]
        for x,t in mix:
            v,paths=tree_vector(t)
            if mode=='fixed':
                check(any(all(o[:len(p)]==p for p in paths) for o in permutations(range(3))), 'nonfixed tree')
            vals.append((x,v))
        a,b,c=(sum(x*v[j] for x,v in vals) for j in range(3))
        check(a==ALPHA and b==c==V,'primal mismatch')
        check(lam>=0 and min(w)>=0 and sum(w)==1,'dual sign mismatch')
        upper=support(lam,w) if mode=='adaptive' else max(support(lam,w,o) for o in permutations(range(3)))
        check(upper==eta and eta+lam*ALPHA==V,'global dual mismatch')
        print(mode,'false alarm',a,'timely',b,c,'support',upper,'value',V)
    gap=CERT[0][-1]-CERT[1][-1]
    check(gap==F(34843,619380),'wrong gap')
    print('Exact adaptive gap:',gap)
    print('PASS: replay of original exact T3 certificates, including all policy classes')

if __name__=='__main__':main()
