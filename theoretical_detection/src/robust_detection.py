"""Synthetic fixed-box robust detection; exact arithmetic certificates.
The policy is fixed before the true bank is chosen and does not observe it.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from functools import lru_cache
from .model import Item, validate
from .constrained_oracle import Problem, evaluate, QUIT, ALARM, exact_system
from .achievability import Envelope, choose_certificate


def prob(x):
    if isinstance(x,bool) or not isinstance(x,(int,F)) or not 0<=x<=1:
        raise ValueError('rational probability required')
    return F(x)


@dataclass(frozen=True)
class Box:
    center: tuple
    intervals: tuple  # one ((p_lo,p_hi),(g_lo,g_hi),(rho_lo,rho_hi)) per item
    def __post_init__(self):
        center=tuple(self.center); validate(center,None)
        if not center or len(center)!=len(self.intervals): raise ValueError('invalid box')
        bounds=[]
        for item, row in zip(center,self.intervals):
            if len(row)!=3: raise ValueError('three intervals required')
            row=tuple(tuple(map(prob,r)) for r in row)
            if any(len(r)!=2 or not r[0]<=v<=r[1] for r,v in zip(row,(item.p,item.g,item.rho))):
                raise ValueError('center outside box')
            if not 0<row[0][0]<=row[0][1]<1: raise ValueError('full-support null box required')
            bounds.append(row)
        object.__setattr__(self,'center',center); object.__setattr__(self,'intervals',tuple(bounds))
    @classmethod
    def radius(cls,items,e):
        e=prob(e); items=tuple(items)
        return cls(items,tuple(tuple((max(F(0),v-e),min(F(1),v+e)) for v in (i.p,i.g,i.rho)) for i in items))
    def vertices(self,limit=4096):
        opts=[tuple(dict.fromkeys(r)) for row in self.intervals for r in row]
        from math import prod
        if prod(map(len,opts))>limit: raise ValueError('vertex limit exceeded')
        for flat in product(*opts):
            yield tuple(Item(i.item_id,*flat[3*j:3*j+3]) for j,i in enumerate(self.center))
    def envelope(self):
        return Envelope(max(1-r[0][0] for r in self.intervals),min(1-r[0][1] for r in self.intervals),
                        min(1-r[1][1] for r in self.intervals),max(r[2][1] for r in self.intervals))


def mixture_metrics(p,mix):
    mix=tuple(mix)
    if sum(w for w,_ in mix)!=1 or any(w<0 or not isinstance(w,(F,int)) for w,_ in mix):
        raise ValueError('invalid rational mixture')
    rows=[(w,evaluate(p,t)) for w,t in mix if w]
    return tuple(sum((w*v[j] for w,v in rows),F(0)) for j in range(p.J+1))


def box_metrics(box,K,m,mix):
    """Exact extrema over continuum, not just empirical corner tests."""
    rows=[mixture_metrics(Problem(v,K,m,F(1)),mix) for v in box.vertices()]
    return (max(v[0] for v in rows),)+tuple(min(v[j] for v in rows) for j in range(1,K-m+2))


def scale_to_budget(mix,fa,alpha):
    alpha=prob(alpha); fa=prob(fa)
    c=min(F(1),alpha/fa) if fa else F(1)
    return tuple((w*c,t) for w,t in mix if w*c)+(((1-c,QUIT),) if c<1 else ())


def bet(q,lo,hi,y):
    """Bernoulli e-factor: projected null denominator, or 1 inside null interval."""
    q,lo,hi=map(prob,(q,lo,hi))
    if not 0<lo<=hi<1 or type(y)!=int or y not in (0,1): raise ValueError('invalid bet')
    d=min(hi,max(lo,q))
    return q/d if y else (1-q)/(1-d)


class WindowBet:
    """Predictable per-onset nominal filters; equal-weight mixture e-process.
    The optional robust flag controls the denominator only. Freeze after m.
    Uses no true parameters. Exact fractions, O(J) state, O(J) per observation.
    """
    def __init__(self,box,K,m,alpha,robust=True):
        if not 1<=m<=K<=len(box.center): raise ValueError('invalid horizon')
        self.box,self.K,self.m,self.alpha,self.robust=box,K,m,prob(alpha),robust
        self.J=K-m+1
    def initial(self): return ((F(1),F(1)),)*self.J # e-value, nominal unmastered belief
    def step(self,state,i,y,t):
        item=self.box.center[i]; lo,hi=self.box.intervals[i][0] if self.robust else (item.p,item.p)
        out=[]
        for nu,(e,u) in enumerate(state,1):
            if nu<=t<nu+self.m:
                q=u*item.g+(1-u)*item.p
                e*=bet(q,lo,hi,y)
                lik=q if y else 1-q
                u=u*(item.g if y else 1-item.g)*(1-item.rho)/lik if lik else F(0)
            out.append((e,u))
        return tuple(out)
    def value(self,state): return sum(e for e,u in state)/self.J
    def alarm(self,state): return self.alpha>0 and self.alpha*self.value(state)>=1
    def pick(self,state,rest,t,selector):
        if selector=='fixed': return rest[0]
        if selector=='low_restore': return min(rest,key=lambda i:(self.box.center[i].rho,i))
        if selector!='adaptive': raise ValueError('unknown selector')
        # Heuristic: active-window evidence-weighted robust diagnostic gap,
        # with a penalty for erasure when future observations remain.
        def score(i):
            it=self.box.center[i]; lo,hi=self.box.intervals[i][0]
            s=F(0)
            for nu,(e,u) in enumerate(state,1):
                if nu<=t<nu+self.m:
                    q=u*it.g+(1-u)*it.p
                    gap=max(F(0),lo-q,q-hi)
                    s+=e*gap*(1-it.rho/2 if t+1<nu+self.m else 1)
            return s
        return max(rest,key=lambda i:(score(i),-i))
    def tree(self,selector='adaptive'):
        if self.K>4 or len(self.box.center)>8: raise ValueError('tree export small instances only')
        def rec(state,rest,t):
            if t and self.alarm(state): return ALARM
            if t==self.K: return QUIT
            i=self.pick(state,rest,t+1,selector); nxt=tuple(j for j in rest if j!=i)
            return (i,rec(self.step(state,i,0,t+1),nxt,t+1),rec(self.step(state,i,1,t+1),nxt,t+1))
        return rec(self.initial(),tuple(range(len(self.box.center))),0)


def all_trees(N,K,mode='adaptive'):
    """Exhaustive oracle only for N<=3,K<=2; fixed = one ex ante schedule."""
    if not 1<=K<=min(N,2) or N>3 or mode not in ('adaptive','fixed'): raise ValueError('tiny oracle: N<=3,K<=2')
    @lru_cache(None)
    def sub(rest,k,root):
        out=[QUIT] if root else [QUIT,ALARM]
        if k:
            for i in rest:
                for a,b in product(sub(tuple(j for j in rest if j!=i),k-1,False),repeat=2): out.append((i,a,b))
        return tuple(out)
    def fixed(t):
        if t in (QUIT,ALARM): return True
        levels={}
        def rec(n,d):
            if n in (QUIT,ALARM): return True
            i,a,b=n
            if d in levels and levels[d]!=i: return False
            levels[d]=i
            return rec(a,d+1) and rec(b,d+1)
        return rec(t,0)
    trees=sub(tuple(range(N)),K,True)
    return tuple(t for t in trees if mode=='adaptive' or fixed(t))


def matrix(box,K,m,mode):
    trees=all_trees(len(box.center),K,mode)
    null=set(); alt=set()
    for items in box.vertices():
        p=Problem(items,K,m,F(1)); v=[evaluate(p,t) for t in trees]
        null.add(tuple(x[0] for x in v))
        alt.update(tuple(x[j] for x in v) for j in range(1,p.J+1))
    return trees,tuple(sorted(null)),tuple(sorted(alt))


def verify_lp(trees,A,B,alpha,w,lam,eta):
    """Exact certificate over exhaustive columns and all vertex constraints."""
    if len(w)!=len(trees) or min(w)<0 or sum(w)!=1 or len(lam)!=len(A) or min(lam)<0 or len(eta)!=len(B) or min(eta)<0 or sum(eta)!=1: raise ValueError('invalid certificate')
    dot=lambda a,b: sum((x*y for x,y in zip(a,b)),F(0))
    risk=max(dot(a,w) for a in A); lower=min(dot(b,w) for b in B)
    if risk>alpha: raise ValueError('infeasible primal')
    upper=min(F(1),alpha*sum(lam)+max(sum(e*b[i] for e,b in zip(eta,B))-sum(l*a[i] for l,a in zip(lam,A)) for i in range(len(trees))))
    if lower>upper: raise ArithmeticError('invalid bounds')
    return dict(lower=lower,upper=upper,gap=upper-lower,risk=risk)


def robust_optimize(box,K,m,alpha,mode='adaptive'):
    import numpy as np
    from scipy.optimize import linprog
    alpha=prob(alpha); trees,A,B=matrix(box,K,m,mode); n=len(trees)
    rows=[list(a)+[F(0)] for a in A]+[[-v for v in b]+[F(1)] for b in B]
    rhs=[alpha]*len(A)+[F(0)]*len(B)
    sol=linprog([0]*n+[-1],A_ub=np.asarray(rows,float),b_ub=np.asarray(rhs,float),A_eq=[[1]*n+[0]],b_eq=[1],bounds=(0,None),method='highs')
    if not sol.success: raise RuntimeError(sol.message)
    rat=lambda x: max(F(0),F(float(x)).limit_denominator(10**9))
    w=list(map(rat,sol.x[:-1])); s=sum(w); w=[x/s for x in w]
    risk=max(sum(x*y for x,y in zip(a,w)) for a in A)
    c=min(F(1),alpha/risk) if risk else F(1); w=[c*x for x in w]; w[0]+=1-c
    dual=list(map(rat,-sol.ineqlin.marginals)); lam=dual[:len(A)]; eta=dual[len(A):]; s=sum(eta)
    eta=[x/s for x in eta] if s else [F(1,len(B))]*len(B)
    result=verify_lp(trees,A,B,alpha,w,lam,eta)
    return dict(**result,mode=mode,weights=tuple(w),lam=tuple(lam),eta=tuple(eta),mixture=tuple((x,t) for x,t in zip(w,trees) if x),columns=n,null_rows=len(A),alternative_rows=len(B))


def main():
    from .constrained_oracle import optimize
    items=tuple(Item(str(i),F('0.9'),F('0.2'),F('0.5')) for i in range(2)); box=Box.radius(items,F(1,20)); alpha=F(1,20)
    p=Problem(items,2,2,alpha); nominal=optimize(p); print('Nominal optimum:',nominal['lower'])
    print('Nominal policy box metrics:',box_metrics(box,2,2,nominal['mixture']))
    r=robust_optimize(box,2,2,alpha); print('Robust optimum interval:',r['lower'],r['upper'],'risk:',r['risk']); print('PASS: robust fixed-box benchmark')

if __name__=='__main__': main()
