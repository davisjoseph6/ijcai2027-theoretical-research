"""Private research prototype: slope sandwich and monotone-suffix recurrence.
Exact Fractions; no LP dependency in this module. Fixed m enumeration is
combinatorial in m; homogeneous shortcut avoids permutation enumeration.
"""
from fractions import Fraction as F
from dataclasses import dataclass
from math import prod
from .low_alpha import check_problem, favorable

@dataclass(frozen=True)
class Suffix:
    ids: tuple
    coeff: tuple  # c_m,...,c_1 (earliest to latest onset)
    q: tuple      # null favorable response probabilities in temporal order


def make_suffix(items, ids):
    zqr=[(*favorable(items[i])[:2],F(items[i].rho)) for i in ids]
    c=F(1); vals=[]
    for z,q,r in reversed(zqr):
        c=z*(r+(1-r)*c); vals.append(c)
    return Suffix(tuple(ids),tuple(reversed(vals)),tuple(q for z,q,r in zqr))


def full_suffixes(items,K,m,limit=200000):
    items=check_problem(items,K,m)
    params=[(*favorable(i)[:2],F(i.rho)) for i in items]
    # All identical likelihood maps: choose m largest favorable null masses.
    if len({(z,r) for z,q,r in params})==1:
        return (make_suffix(items,sorted(range(len(items)),key=lambda i:params[i][1],reverse=True)[:m]),)
    out=[]
    def visit(rest,seq):
        if len(seq)==m:
            if len(out)>=limit: raise ValueError('suffix limit exceeded')
            out.append(make_suffix(items,seq));return
        seen=set()
        for i in rest:
            if params[i] in seen:continue
            seen.add(params[i]);visit(tuple(j for j in rest if j!=i),seq+(i,))
    visit(tuple(range(len(items))),())
    return tuple(out)


def uniform_certificate(items,K,m):
    """Max column-sum sandwich, constructive fixed mixture; alpha0 harmonic.
    Choice among ties maximizes full favorable suffix null mass.
    """
    ss=full_suffixes(items,K,m); J=K-m+1
    best=max(ss,key=lambda s:(sum(s.coeff),prod(s.q)))
    C=sum(best.coeff); qs=tuple(prod(best.q[-min(t,m):]) for t in range(1,K+1))
    return dict(C=C,lower=C/K,upper=C/J,alpha0=F(K)/sum(1/q for q in qs),suffix=best,qs=qs,count=len(ss))


def monotone(s):return all(a>=b for a,b in zip(s.coeff,s.coeff[1:]))


def recurrence(items,K,m):
    """Exact primal/dual covering certificate when every full suffix is monotone.
    Reject nonmonotone case rather than silently giving an invalid answer.
    """
    ss=full_suffixes(items,K,m); J=K-m+1
    if not all(map(monotone,ss)): raise ValueError('nonmonotone suffix: exact recurrence not applicable')
    y=[F(0)]*J; chosen=[None]*J
    for j in reversed(range(J)):
        def residual(s):
            return (1-sum(s.coeff[d]*y[j+d] for d in range(1,min(m,J-j))))/s.coeff[0]
        v,s=min(((residual(s),s) for s in ss),key=lambda p:(p[0],-prod(p[1].q),p[1].ids))
        if v<0: raise ArithmeticError('negative dual')
        y[j]=v;chosen[j]=s
    x=[F(0)]*J
    for j in range(J):
        x[j]=(1-sum(x[j-d]*chosen[j-d].coeff[d] for d in range(1,min(m,j+1))))/chosen[j].coeff[0]
        if x[j]<0:raise ArithmeticError('negative primal')
    # Exact feasibility over every full column and all onsets. Short columns
    # dominated by padding at end (requires monotone maps, z>=1, not suffix monotonicity).
    for j in range(J):
        if sum(x[j-d]*chosen[j-d].coeff[d] for d in range(min(m,j+1)))!=1: raise ArithmeticError('primal')
        if any(sum(s.coeff[d]*y[j+d] for d in range(min(m,J-j)))>1 for s in ss):raise ArithmeticError('dual')
    if sum(x)!=sum(y):raise ArithmeticError('nonclosing certificate')
    Z=sum(x); weights=tuple(v/Z for v in x);eta=tuple(v/Z for v in y)
    alpha0=1/sum(w/prod(s.q) for w,s in zip(weights,chosen))
    return dict(slope=1/Z,weights=weights,eta=eta,chosen=tuple(chosen),alpha0=alpha0,count=len(ss))


def main():
    from .model import Item
    items=tuple(Item(str(i),F(9,10),F(1,5),F(1,2)) for i in range(12))
    b=uniform_certificate(items,12,3);r=recurrence(items,12,3)
    print('Homogeneous K=12 m=3: uniform slope bounds',b['lower'],b['upper'])
    print('Exact recurrence slope',r['slope'],'alpha0',r['alpha0'])
    print('PASS: suffix-sum and monotone recurrence certificates')
if __name__=='__main__':main()
