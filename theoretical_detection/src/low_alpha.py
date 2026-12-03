"""Finite-window restorative detection: low-alpha exact slope certificates.
Synthetic only. Full-support null. SciPy proposes LP solutions; all bounds
and realizability are verified in rational arithmetic.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import permutations
from math import perm
from .model import Item, validate
from .constrained_oracle import exact_system

@dataclass(frozen=True)
class Column:
    time: int
    suffix: tuple
    answers: tuple
    q: F
    ratios: tuple


def check_problem(items,K,m):
    items=tuple(items); validate(items,None)
    if any(not isinstance(i,Item) or not 0<i.p<1 for i in items):
        raise ValueError('full-support null required')
    if type(K)!=int or type(m)!=int or not 1<=m<=K<=len(items):
        raise ValueError('invalid horizon')
    return items


def favorable(i):
    p,g=F(i.p),F(i.g)
    opts=((g/p,p,1),((1-g)/(1-p),1-p,0))
    return max(opts) # ties: larger null mass, then answer 1


def columns(items,K,m,max_columns=200000):
    items=check_problem(items,K,m); J=K-m+1
    # Homogeneous types have interchangeable IDs; enumerate type sequences
    # through a depth-first unique-type permutation generator.
    typ=[(i.p,i.g,i.rho) for i in items]
    def suffixes(r):
        def rec(rest,prefix):
            if len(prefix)==r:
                yield prefix; return
            seen=set()
            for i in rest:
                if typ[i] in seen: continue
                seen.add(typ[i]); yield from rec(tuple(j for j in rest if j!=i),prefix+(i,))
        yield from rec(tuple(range(len(items))),())
    count=0
    for t in range(1,K+1):
        lo=max(1,t-m+1); hi=min(t,J); r=t-lo+1
        for seq in suffixes(r):
            count+=1
            if count>max_columns: raise ValueError('column limit exceeded; shorten m or use fewer item types')
            v=[F(0)]*J; q=F(1); c=F(1); yy=[]
            for i in seq:
                z,x,y=favorable(items[i]); q*=x; yy.append(y)
            for nu in range(t,lo-1,-1):
                i=seq[nu-lo]; z,_,_=favorable(items[i]); rho=F(items[i].rho)
                c=z*(rho+(1-rho)*c)
                if nu<=hi: v[nu-1]=c
            yield Column(t,seq,tuple(yy),q,tuple(v))


def dot(a,b): return sum((x*y for x,y in zip(a,b)),F(0))


def normalized(vals):
    v=[max(F(0),F(float(x)).limit_denominator(10**8)) for x in vals]
    total=sum(v)
    if not total: raise ValueError('empty LP support')
    return tuple(x/total for x in v)


def independent_solve(rows,n):
    """Find independent active rows; return unique solution if full rank.
    Every proposed solution subsequently receives exact feasibility checks.
    """
    basis={}; chosen=[]
    for coeff,b in rows:
        a=list(map(F,coeff))
        for j,r in sorted(basis.items()):
            if a[j]:
                scale=a[j]; a=[x-scale*y for x,y in zip(a,r)]
        j=next((j for j,x in enumerate(a) if x),None)
        if j is None: continue
        d=a[j]; basis[j]=[x/d for x in a]; chosen.append((coeff,b))
        if len(chosen)==n: return exact_system([r for r,b in chosen],[b for r,b in chosen])
    return None


def certificate(cols,weights,eta):
    """Exact lower and upper slope; alpha_star realizes lower via fixed policies."""
    if not cols: raise ValueError('empty columns')
    J=len(cols[0].ratios)
    if len(eta)!=J or sum(eta)!=1 or min(eta)<0: raise ValueError('invalid dual')
    if not weights or sum(weights.values())!=1 or any(w<0 or type(i)!=int or not 0<=i<len(cols) for i,w in weights.items()):
        raise ValueError('invalid primal')
    powers=tuple(sum((w*cols[i].ratios[j] for i,w in weights.items()),F(0)) for j in range(J))
    lower=min(powers); upper=max(dot(eta,c.ratios) for c in cols)
    a_star=1/sum((w/cols[i].q for i,w in weights.items()),F(0))
    assert lower<=upper and 0<a_star<=1
    return dict(lower=lower,upper=upper,gap=upper-lower,alpha_star=a_star,powers=powers)


def optimize_slope(items,K,m):
    import numpy as np
    from scipy.optimize import linprog
    cols=tuple(columns(items,K,m)); J=K-m+1; n=len(cols)
    R=np.array([list(map(float,c.ratios)) for c in cols]).T
    A=np.column_stack((-R,np.ones(J)))
    sol=linprog([0.]*n+[-1.],A_ub=A,b_ub=np.zeros(J),A_eq=[[1.]*n+[0.]],b_eq=[1.],bounds=(0,None),method='highs')
    if not sol.success: raise RuntimeError(sol.message)
    support=[i for i in range(n) if sol.x[i]>1e-10]
    weights=dict(zip(support,normalized([sol.x[i] for i in support])))
    eta=normalized(-sol.ineqlin.marginals)
    # Recover exact active primal and dual weights where possible.
    tight=sorted(range(J),key=lambda j:abs(sol.ineqlin.residual[j]))
    rows=[([F(1)]*len(support)+[F(0)],F(1))]
    rows += [([cols[i].ratios[j] for i in support]+[-F(1)],F(0)) for j in tight]
    s=independent_solve(rows,len(support)+1)
    if s and min(s[:-1])>=0 and sum(s[:-1])==1:
        candidate=dict(zip(support,s[:-1]))
        if certificate(cols,candidate,eta)['lower']>=certificate(cols,weights,eta)['lower']: weights=candidate
    js=[j for j in range(J) if eta[j]>0]
    active=sorted(range(n),key=lambda i:abs(dot(eta,cols[i].ratios)-F(float(sol.x[-1]))))
    rows=[([F(1)]*len(js)+[F(0)],F(1))]
    rows += [([cols[i].ratios[j] for j in js]+[-F(1)],F(0)) for i in active]
    s=independent_solve(rows,len(js)+1)
    if s and min(s[:-1])>=0 and sum(s[:-1])==1:
        candidate=tuple(s[js.index(j)] if j in js else F(0) for j in range(J))
        if certificate(cols,weights,candidate)['upper']<=certificate(cols,weights,eta)['upper']: eta=candidate
    weights={i:w for i,w in weights.items() if w}
    return cols,weights,eta,certificate(cols,weights,eta)


def fixed_tree(items,c):
    """One fixed schedule, ignore pre-suffix answers, alarm iff suffix matches."""
    pre=tuple(i for i in range(len(items)) if i not in c.suffix)[:c.time-len(c.suffix)]
    tree='alarm'
    for i,y in reversed(tuple(zip(c.suffix,c.answers))):
        tree=(i,tree,'quit') if y==0 else (i,'quit',tree)
    for i in reversed(pre): tree=(i,tree,tree)
    return tree


def policy_mixture(items,cols,weights,alpha):
    alpha=F(alpha)
    if not 0<=alpha<=1: raise ValueError('invalid alpha')
    a_star=1/sum((w/cols[i].q for i,w in weights.items()),F(0))
    used=min(alpha,a_star)
    out=[(used*w/cols[i].q,fixed_tree(items,cols[i])) for i,w in weights.items() if w and used]
    out.append((1-sum(w for w,t in out),'quit'))
    return tuple((w,t) for w,t in out if w)


def main():
    items=tuple(Item(str(i),F(p),F(g),F(r)) for i,(p,g,r) in enumerate([('0.6','0.1','0.1'),('0.9','0.1','0.6'),('0.9','0.2','0.1')]))
    cols,w,eta,c=optimize_slope(items,3,2)
    print('Columns:',len(cols),'slope:',c['lower'],c['upper'],'alpha_star:',c['alpha_star'])
    print('PASS: rational slope certificate' if c['gap']==0 else 'Certified nonzero slope interval')

if __name__=='__main__': main()
