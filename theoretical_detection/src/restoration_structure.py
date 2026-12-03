"""Exact sensitivity certificates for finite-inventory historical-loss detection.
Synthetic research only. No operational quiz imports. All bounds use Fraction.
"""
from fractions import Fraction as F
from itertools import permutations
from .model import Item
from .constrained_oracle import Problem, ALARM, QUIT, evaluate, verify


def counterfactual(p, mode):
    mean = sum((F(i.rho) for i in p.items), F(0)) / len(p.items)
    choices = {'zero': F(0), 'mean': mean, 'one': F(1)}
    if mode == 'original':
        return p
    if mode not in choices:
        raise ValueError('unknown counterfactual')
    return Problem(tuple(Item(i.item_id, i.p, i.g, choices[mode]) for i in p.items), p.K, p.m, p.alpha)


def gap_interval(ad, fx):
    """Adaptive class contains fixed class."""
    return max(F(0), ad['lower'] - fx['upper']), ad['upper'] - fx['lower']


def rho_only_delta(p, q):
    """Uniform timely-event TV bound when only restoration changes.
    For m=2, exploit exact second-answer Bernoulli mixture, not hidden-state TV.
    For general m, couple transition draws over first m-1 post-loss probes.
    """
    if (p.K, p.m, p.alpha) != (q.K, q.m, q.alpha) or len(p.items) != len(q.items):
        raise ValueError('different problem')
    if any((i.item_id, i.p, i.g) != (j.item_id, j.p, j.g) for i,j in zip(p.items,q.items)):
        raise ValueError('only restoration may vary')
    diffs = [abs(F(i.rho)-F(j.rho)) for i,j in zip(p.items,q.items)]
    if p.m == 1:
        return F(0)
    if p.m == 2:
        return max(diffs[i]*abs(F(b.p)-F(b.g)) for i in range(len(diffs)) for j,b in enumerate(p.items) if i!=j)
    survival = F(1)
    for d in sorted(diffs, reverse=True)[:p.m-1]:
        survival *= 1-d
    return 1-survival


def probability_box(p, eps, restoration_only=False):
    """Coordinate intervals, clipped to [0,1], same IDs and horizon."""
    eps = F(eps)
    if not 0 <= eps <= 1:
        raise ValueError('invalid radius')
    def interval(x, e):
        return max(F(0),F(x)-e), min(F(1),F(x)+e)
    return tuple(tuple(interval(v, eps if j==2 or not restoration_only else F(0)) for j,v in enumerate((i.p,i.g,i.rho))) for i in p.items)


def advance_endpoint(masses, item_box, y, t, hi):
    """Componentwise mass bound; all products and sums are nonnegative.
    Not a probability distribution: interval envelopes need not normalize.
    """
    (pl,ph),(gl,gh),(rl,rh)=item_box
    x=(ph if hi else pl) if y else (1-pl if hi else 1-ph)
    z=(gh if hi else gl) if y else (1-gl if hi else 1-gh)
    restore=rh if hi else rl
    persist=1-rl if hi else 1-rh
    out=[]
    for nu,(a,u) in enumerate(masses):
        if nu==t:
            a,u=F(0),a+u
        out.append((a*x+u*z*restore,u*z*persist))
    return tuple(out)


def _sumvec(a,b):
    return tuple(x+y for x,y in zip(a,b))


def endpoint_vector(p, box, tree, hi):
    # The caller verifies the exact nominal tree through Phase 5 verify().
    def rec(node, masses, t):
        if node==QUIT:
            return (F(0),)*(p.J+1)
        if node==ALARM:
            return p.alarm_vector(masses,t)
        i,l,r=node
        return _sumvec(rec(l,advance_endpoint(masses,box[i],0,t+1,hi),t+1),rec(r,advance_endpoint(masses,box[i],1,t+1,hi),t+1))
    return rec(tree,p.initial(),0)


def robust_primal(p, box, result):
    """One common executable mixture valid for every model in the box.
    Scale with a never-alarm policy against the worst null envelope.
    """
    mix=result['mixture']
    vectors=[(w,endpoint_vector(p,box,t,False),endpoint_vector(p,box,t,True)) for w,t in mix]
    fa=sum((w*hi[0] for w,lo,hi in vectors),F(0))
    powers=tuple(sum((w*lo[j] for w,lo,hi in vectors),F(0)) for j in range(1,p.J+1))
    scale=min(F(1),p.alpha/fa) if fa else F(1)
    return dict(lower=scale*min(powers),scale=scale,false_alarm_upper=scale*fa,timely_lower=tuple(scale*x for x in powers))


def robust_dual(p, box, result):
    """Uniform upper bound on optimum using nominal nonnegative dual weights.
    Upper alternative masses, lower null masses; one common decision tree.
    Fixed mode enumerates all schedules, adaptive mode all remaining choices.
    """
    lam,eta,_=result['dual']; mode=result['mode']
    if lam<0 or min(eta)<0 or sum(eta)!=1 or len(eta)!=p.J:
        raise ValueError('invalid dual')
    def solve(seq):
        def rec(rest,lo,hi,t):
            best=F(0)
            if t:
                av=p.alarm_vector(hi,t); nv=p.alarm_vector(lo,t)
                best=max(best,sum((w*b for w,b in zip(eta,av[1:])),F(0))-lam*nv[0])
            if t<p.K:
                for i in rest if seq is None else (seq[t],):
                    nxt=tuple(j for j in rest if j!=i)
                    val=sum((rec(nxt,advance_endpoint(lo,box[i],y,t+1,False),advance_endpoint(hi,box[i],y,t+1,True),t+1) for y in (0,1)),F(0))
                    best=max(best,val)
            return best
        return rec(tuple(range(len(p.items))),p.initial(),p.initial(),0)
    if mode=='fixed':
        score=max(solve(s) for s in permutations(range(len(p.items)),p.K))
    elif mode=='adaptive':
        score=solve(None)
    else:
        raise ValueError('unknown mode')
    return min(F(1),lam*p.alpha+score)


def robust_interval(p, box, result):
    a=robust_primal(p,box,result)
    upper=robust_dual(p,box,result)
    assert a['lower']<=upper
    return a['lower'],upper


def witness_problem():
    return Problem(tuple(Item(i,F(p),F(g),F(r)) for i,p,g,r in (
        ('A','3/5','1/10','1/10'),('B','9/10','1/10','3/5'),('C','9/10','1/5','1/10'))),3,2,F(1,20))
