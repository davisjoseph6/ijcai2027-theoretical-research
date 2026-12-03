"""Small-instance minimax oracle, synthetic only. SciPy proposes LP solutions;
Fraction-valued policy evaluation and global pricing certify both bounds.
A zero rational gap certifies optimality; a nonzero gap is reported as such.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import permutations
from functools import lru_cache
from .model import Item, validate

QUIT = 'quit'
ALARM = 'alarm'

@dataclass(frozen=True)
class Problem:
    items: tuple
    K: int
    m: int
    alpha: F
    def __post_init__(self):
        object.__setattr__(self,'items',tuple(self.items))
        if any(not isinstance(i,Item) for i in self.items): raise TypeError('Item required')
        validate(self.items,None)
        if type(self.K)!=int or type(self.m)!=int or not 1<=self.m<=self.K<=len(self.items): raise ValueError('invalid horizon')
        if len(self.items)>8 or self.K>4: raise ValueError('small-instance oracle: N<=8, K<=4')
        if isinstance(self.alpha,bool) or not isinstance(self.alpha,(int,F)) or not 0<=self.alpha<=1: raise ValueError('rational alpha required')
    @property
    def J(self): return self.K-self.m+1
    def initial(self): return ((F(1),F(0)),)*(self.J+1)
    def advance(self,masses,i,y,t):
        item=self.items[i]; x=F(item.p) if y else 1-F(item.p); z=F(item.g) if y else 1-F(item.g)
        out=[]
        for nu,(a,u) in enumerate(masses):
            if nu==t: a,u=F(0),a+u
            out.append((a*x+u*z*item.rho,u*z*(1-item.rho)))
        return tuple(out)
    def alarm_vector(self,masses,t):
        return tuple(a+u if nu==0 or nu<=t<nu+self.m else F(0) for nu,(a,u) in enumerate(masses))


def evaluate(p,tree):
    """Independent exact traversal of a deterministic stopped policy tree."""
    def rec(node,rest,masses,t):
        if node==QUIT: return (F(0),)*(p.J+1)
        if node==ALARM:
            if not 1<=t<=p.K: raise ValueError('invalid alarm time')
            return p.alarm_vector(masses,t)
        if not isinstance(node,tuple) or len(node)!=3: raise ValueError('invalid tree')
        i,left,right=node
        if i not in rest or t>=p.K: raise ValueError('invalid probe reuse/budget')
        nxt=tuple(j for j in rest if j!=i)
        a=rec(left,nxt,p.advance(masses,i,0,t+1),t+1)
        b=rec(right,nxt,p.advance(masses,i,1,t+1),t+1)
        return tuple(x+y for x,y in zip(a,b))
    return rec(tree,tuple(range(len(p.items))),p.initial(),0)


def price(p,lam,eta,mode='adaptive'):
    """Exact scalar optimization max_pi sum eta_nu*power_nu-lam*FA.
    fixed mode: all schedules selected ex ante, arbitrary adaptive stopping.
    """
    eta=tuple(eta)
    if len(eta)!=p.J or sum(eta)!=1 or min(eta)<0 or lam<0: raise ValueError('invalid dual')
    def solve(schedule):
        @lru_cache(None)
        def rec(rest,masses,t):
            best=(F(0),QUIT)
            if t:
                v=p.alarm_vector(masses,t)
                reward=sum((w*x for w,x in zip(eta,v[1:])),F(0))-lam*v[0]
                if reward>best[0]: best=(reward,ALARM)
            if t<p.K:
                choices=rest if schedule is None else (schedule[t],)
                # Identical probes are interchangeable in adaptive mode.
                seen=set()
                for i in choices:
                    item=p.items[i]; key=(item.p,item.g,item.rho)
                    if schedule is None and key in seen: continue
                    seen.add(key)
                    nxt=tuple(j for j in rest if j!=i)
                    a,l=rec(nxt,p.advance(masses,i,0,t+1),t+1)
                    b,r=rec(nxt,p.advance(masses,i,1,t+1),t+1)
                    if a+b>best[0]: best=(a+b,(i,l,r))
            return best
        return rec(tuple(range(len(p.items))),p.initial(),0)
    if mode=='adaptive': return solve(None)
    if mode=='fixed':
        seen=set(); best=(F(0),QUIT)
        for seq in permutations(range(len(p.items)),p.K):
            key=tuple((p.items[i].p,p.items[i].g,p.items[i].rho) for i in seq)
            if key in seen: continue
            seen.add(key)
            candidate=solve(seq)
            if candidate[0]>best[0]: best=candidate
        return best
    raise ValueError('unknown mode')


def exact_system(A,b):
    """Solve square rational system or return None for singular matrix."""
    n=len(b); a=[list(map(F,row))+[F(x)] for row,x in zip(A,b)]
    for j in range(n):
        pivot=next((k for k in range(j,n) if a[k][j]),None)
        if pivot is None: return None
        a[j],a[pivot]=a[pivot],a[j]; d=a[j][j]; a[j]=[x/d for x in a[j]]
        for k in range(n):
            if k!=j and a[k][j]:
                d=a[k][j]; a[k]=[x-d*y for x,y in zip(a[k],a[j])]
    return [row[-1] for row in a]


def recover_primal(vectors,x,alpha):
    """Rationalize solver support, attempt exact active-set recovery.
    Regardless of numerical accuracy, scale against quit to enforce FA exactly.
    """
    J=len(vectors[0])-1; support=[i for i,v in enumerate(x[:-1]) if v>1e-10]
    if not support: return {0:F(1)}
    q=[F(float(x[i])).limit_denominator(10**9) for i in support]
    total=sum(q); q=[v/total for v in q]
    # Active constraints in variables (support weights, z).
    from itertools import combinations
    rows=[([vectors[i][0] for i in support]+[F(0)],F(alpha))]
    rows += [([-vectors[i][j] for i in support]+[F(1)],F(0)) for j in range(1,J+1)]
    best=None
    def candidate(weights):
        if any(v<0 for v in weights) or sum(weights)!=1: return None
        fa=sum((v*vectors[i][0] for i,v in zip(support,weights)),F(0))
        scale=min(F(1),F(alpha)/fa) if fa else F(1)
        mix={i:v*scale for i,v in zip(support,weights) if v}
        mix[0]=mix.get(0,F(0))+1-scale
        power=min(sum((v*vectors[i][j] for i,v in mix.items()),F(0)) for j in range(1,J+1))
        return power,mix
    best=candidate(q)
    for active in combinations(rows,len(support)):
        sol=exact_system([[F(1)]*len(support)+[F(0)]]+[a for a,b in active],[F(1)]+[b for a,b in active])
        if sol is not None:
            val=candidate(sol[:-1])
            if val is not None and val[0]>best[0]: best=val
    return best[1]


def optimize(p,mode='adaptive',max_iterations=100):
    """Column generation with exact rational primal/dual certificates.
    LP solver used only for candidate weights. Never assert exact optimality
    unless lower==upper. Fixed class includes arbitrary stopped fixed schedules.
    """
    import numpy as np
    from scipy.optimize import linprog
    trees=[QUIT]; vectors=[evaluate(p,QUIT)]; best_low=F(0); best_mix={0:F(1)}; best_up=F(1); best_dual=(F(0),(F(1,p.J),)*p.J,F(1))
    for iteration in range(1,max_iterations+1):
        n=len(trees)
        A=[[float(v[0]) for v in vectors]+[0.]]+[[float(-v[j]) for v in vectors]+[1.] for j in range(1,p.J+1)]
        sol=linprog([0.]*n+[-1.],A_ub=A,b_ub=[float(p.alpha)]+[0.]*p.J,A_eq=[[1.]*n+[0.]],b_eq=[1.],bounds=(0,None),method='highs')
        if not sol.success: raise RuntimeError(sol.message)
        mix=recover_primal(vectors,sol.x,p.alpha)
        metrics=tuple(sum((w*vectors[i][j] for i,w in mix.items()),F(0)) for j in range(p.J+1))
        assert sum(mix.values())==1 and metrics[0]<=p.alpha
        lo=min(metrics[1:]);
        if lo>=best_low: best_low,best_mix=lo,mix
        lam=max(F(0),F(float(-sol.ineqlin.marginals[0])).limit_denominator(10**9))
        eta=tuple(max(F(0),F(float(-x)).limit_denominator(10**9)) for x in sol.ineqlin.marginals[1:]); total=sum(eta)
        eta=tuple(x/total for x in eta) if total else (F(1,p.J),)*p.J
        score,tree=price(p,lam,eta,mode)
        v=evaluate(p,tree); assert score==sum((a*b for a,b in zip(eta,v[1:])),F(0))-lam*v[0]
        up=min(F(1),lam*p.alpha+score)
        if up<=best_up: best_up,best_dual=up,(lam,eta,score)
        assert best_low<=best_up
        if best_low==best_up or best_up-best_low<=F(1,10**9) or v in vectors: break
        trees.append(tree); vectors.append(v)
    metrics=tuple(sum((w*vectors[i][j] for i,w in best_mix.items()),F(0)) for j in range(p.J+1))
    return dict(lower=best_low,upper=best_up,gap=best_up-best_low,exact=best_low==best_up,metrics=metrics,mixture=tuple((w,trees[i]) for i,w in best_mix.items() if w),dual=best_dual,iterations=iteration,columns=len(trees),mode=mode)


def verify(p,result):
    """Recompute witness probabilities and global dual bound exactly."""
    mix=result['mixture']; assert sum(w for w,t in mix)==1 and all(w>=0 for w,t in mix)
    if result['mode']=='fixed':
        for w,tree in mix:
            levels={}
            def check(node,depth=0):
                if node in (QUIT,ALARM): return
                i,l,r=node
                if depth in levels and levels[depth]!=i: raise ValueError('not a fixed schedule')
                levels[depth]=i; check(l,depth+1); check(r,depth+1)
            check(tree)
    vecs=[(w,evaluate(p,t)) for w,t in mix]
    metrics=tuple(sum((w*v[j] for w,v in vecs),F(0)) for j in range(p.J+1))
    assert metrics==result['metrics'] and metrics[0]<=p.alpha and min(metrics[1:])==result['lower']
    lam,eta,s=result['dual']; score,_=price(p,lam,eta,result['mode']); assert s==score
    assert result['upper']==min(F(1),lam*p.alpha+score) and result['lower']<=result['upper']
    return True


def main():
    p=Problem(tuple(Item(str(i),F(9,10),F(1,5),F(1,2)) for i in range(2)),2,2,F(1,20))
    r=optimize(p);verify(p,r);print('Known-onset optimum:',r['lower'],r['upper']);assert r['lower']==r['upper']==F(5,9)
    p=Problem(p.items,2,1,F(1,20));r=optimize(p);verify(p,r);print('Unknown-onset K=2,m=1:',r['lower'],r['upper']);print('PASS: exact rational certificates')
if __name__=='__main__':main()
