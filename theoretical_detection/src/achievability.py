"""T2 research reference: certified rolling wrong-answer detector.
Exact rational arithmetic; synthetic only; no quiz/deployment dependencies.
The certificate applies to any common nonanticipating selector from the
qualified pool. The two-step selector is a heuristic, not a proven optimum.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from math import comb
from collections import defaultdict
from .model import Item, validate
from .mixture import probability


def integer(x, lo, hi):
    if type(x) is not int or not lo <= x <= hi:
        raise ValueError(f'expected integer in [{lo}, {hi}]')
    return x


@dataclass(frozen=True)
class Envelope:
    slip_max: F
    slip_min: F
    wrong_u_min: F
    restore_max: F

    def __post_init__(self):
        for name in ('slip_max','slip_min','wrong_u_min','restore_max'):
            object.__setattr__(self, name, probability(getattr(self,name)))
        if not self.slip_min <= self.slip_max < self.wrong_u_min:
            raise ValueError('require slip_min <= slip_max < wrong_u_min')

    def accepts(self, i):
        return (self.slip_min <= 1-i.p <= self.slip_max and
                1-i.g >= self.wrong_u_min and i.rho <= self.restore_max)


def envelope(items):
    items=tuple(items)
    if not items: raise ValueError('empty bank')
    validate(items,None)
    return Envelope(max(1-i.p for i in items), min(1-i.p for i in items),
                    min(1-i.g for i in items), max(i.rho for i in items))


def qualified_pool(items, K, env):
    items=tuple(items); validate(items,None)
    integer(K,1,len(items))
    pool=tuple(i for i in items if env.accepts(i))
    if len(pool)<K: raise ValueError('insufficient qualified inventory for full horizon')
    return pool


@lru_cache(maxsize=4096)
def binomial_tail(n,h,q):
    q=probability(q)
    return sum((F(comb(n,j))*q**j*(1-q)**(n-j) for j in range(h,n+1)),F(0))


def hit(suffix, wrong, ell, h):
    full=suffix+(wrong,)
    return len(full)>=ell and sum(full[-ell:])>=h


def append(suffix,wrong,ell,h=None):
    # For a run detector only the length of the current wrong streak matters.
    if h==ell and not wrong: return ()
    return (suffix+(wrong,))[-(ell-1):] if ell>1 else ()


@lru_cache(maxsize=4096)
def null_bound(K,ell,h,s,method='union'):
    """Upper bound for all predictable selectors with conditional slip <=s.
    exact = exact iid Bernoulli dominating scan (not necessarily actual FA).
    union = polynomial arithmetic count, no exponential suffix state.
    """
    integer(K,0,10**6); integer(ell,1,10**6); integer(h,1,ell)
    s=probability(s)
    if method not in ('union','exact'): raise ValueError('invalid calibration method')
    if K<ell: return F(0)
    if method=='union': return min(F(1),(K-ell+1)*binomial_tail(ell,h,s))
    if ell>16: raise ValueError('exact suffix DP capped at ell=16; use union')
    states={():F(1)}
    for _ in range(K):
        nxt=defaultdict(F)
        for suffix,mass in states.items():
            for wrong,prob in ((0,1-s),(1,s)):
                if not hit(suffix,wrong,ell,h):
                    nxt[append(suffix,wrong,ell,h)]+=mass*prob
        states=nxt
    return 1-sum(states.values(),F(0))


@lru_cache(maxsize=4096)
def reference_power(ell,h,env):
    """P(at least h wrong in ell observations from forced loss) in lower
    envelope: U wrong=q, R wrong=l, U->R after response with rate r.
    Count DP O(ell*h) arithmetic; absorb successes at h.
    """
    integer(ell,1,10**6); integer(h,1,ell)
    q,l,r=env.wrong_u_min,env.slip_min,env.restore_max
    # vU[c],vR[c] = probability of reaching h from count c with n slots left.
    u=[F(0)]*h+[F(1)]; z=u.copy()
    for _ in range(ell):
        U=[F(0)]*(h+1); R=U.copy(); U[h]=R[h]=F(1)
        for c in range(h):
            R[c]=(1-l)*z[c]+l*z[c+1]
            U[c]=(1-q)*((1-r)*u[c]+r*z[c])+q*((1-r)*u[c+1]+r*z[c+1])
        u,z=U,R
    return u[0]


@dataclass(frozen=True)
class Certificate:
    K: int
    m: int
    ell: int
    h: int
    alpha: F
    method: str
    false_alarm_upper: F
    pre_onset_survival_lower: F
    post_loss_power_lower: F
    timely_lower: F


def certify(K,m,ell,h,env,alpha,method='union'):
    integer(K,1,10**6); integer(m,1,K); integer(ell,1,m); integer(h,1,ell)
    alpha=probability(alpha)
    upper=null_bound(K,ell,h,env.slip_max,method)
    survive=1-null_bound(K-m,ell,h,env.slip_max,method)
    power=reference_power(ell,h,env)
    return Certificate(K,m,ell,h,alpha,method,upper,survive,power,survive*power)


def choose_certificate(K,m,env,alpha,method='union'):
    """Precommitted choice maximizing a proven uniform lower bound.
    Returns None if no nontrivial scan in this family meets the budget.
    No data-dependent tuning using the evaluated trajectories.
    """
    integer(K,1,10**6); integer(m,1,K)
    alpha=probability(alpha)
    candidates=[]
    for ell in range(1,m+1):
        for h in range(1,ell+1):
            c=certify(K,m,ell,h,env,alpha,method)
            if c.false_alarm_upper<=alpha: candidates.append(c)
    return max(candidates,key=lambda c:(c.timely_lower,-c.ell,-c.h)) if candidates else None


def update(belief,item,y,f):
    """Unnormalized design-prior masses, unconditional geometric loss clock."""
    M,U,R=belief
    M,U=M*(1-f),U+M*f
    a=item.p if y else 1-item.p
    b=item.g if y else 1-item.g
    u=U*b
    return M*a,u*(1-item.rho),R*a+u*item.rho


def risk(b):
    return min(b[0],b[1]+b[2])


def select(items,belief,f,remaining,selector):
    """Common selector; no hidden-state/onset access.
    Two-step expected terminal historical-event Bayes risk, same horizon
    for competing actions. No false-alarm/stop cost in this heuristic.
    Distinct IDs with equal parameters are interchangeable in this objective.
    """
    if selector=='fixed': return items[0]
    if selector=='low_restore': return min(items,key=lambda i:(i.rho,-abs(i.p-i.g),i.item_id))
    if selector=='max_gap': return min(items,key=lambda i:(-abs(i.p-i.g),i.rho,i.item_id))
    if selector!='lookahead': raise ValueError('unknown selector')
    def reps(bank):
        d={}
        for i in bank: d.setdefault((i.p,i.g,i.rho),i)
        return tuple(d.values())
    def value(i):
        rest=tuple(x for x in items if x.item_id!=i.item_id)
        v=F(0)
        for y in (0,1):
            b=update(belief,i,y,f)
            if remaining==1: v+=risk(b)
            else: v+=min(sum((risk(update(b,j,z,f)) for z in (0,1)),F(0)) for j in reps(rest))
        return v
    return min(reps(items),key=lambda i:(value(i),i.rho,-abs(i.p-i.g),i.item_id))


def _metrics(alarms, K,m,nu):
    early=sum((v for t,v in alarms.items() if t is not None and nu is not None and t<nu),F(0))
    timely=sum((v for t,v in alarms.items() if t is not None and nu is not None and nu<=t<nu+m),F(0))
    late=sum((v for t,v in alarms.items() if t is not None and nu is not None and t>=nu+m),F(0))
    none=alarms.get(None,F(0))
    assert sum(alarms.values(),F(0))==1
    if nu is not None: assert early+timely+late+none==1
    delay=sum(((t-nu+1)*v for t,v in alarms.items() if t is not None and nu is not None and nu<=t<nu+m),F(0))
    burden=sum(((t if t is not None else K)*v for t,v in alarms.items()),F(0))
    return {'false_alarm':1-none if nu is None else None,'early':early,'timely':timely,'late':late,'no_alarm':none,'mean_timely_delay':delay/timely if timely else None,'mean_probes':burden}


def evaluate_fixed(items,K,m,ell,h,nu=None):
    """Exact first-alarm distribution for predetermined sequence; scalable
    suffix/state DP, not full answer enumeration. ell=h is run detector.
    """
    items=tuple(items); validate(items,nu); integer(K,1,len(items)); integer(m,1,K); integer(ell,1,K); integer(h,1,ell)
    if ell>16: raise ValueError('suffix DP capped at ell=16')
    states={ ((),False):F(1)} # bool means currently unmastered
    alarms=defaultdict(F)
    for t,i in enumerate(items[:K],1):
        nxt=defaultdict(F)
        for (suffix,was_u),mass in states.items():
            u=was_u or t==nu
            q=1-i.g if u else 1-i.p
            for wrong,prob in ((0,1-q),(1,q)):
                v=mass*prob
                if hit(suffix,wrong,ell,h): alarms[t]+=v; continue
                s=append(suffix,wrong,ell,h)
                if u:
                    nxt[(s,True)]+=v*(1-i.rho); nxt[(s,False)]+=v*i.rho
                else: nxt[(s,False)]+=v
        states=nxt
    alarms[None]=sum(states.values(),F(0))
    return _metrics(alarms,K,m,nu)


def evaluate_adaptive(items,K,m,ell,h,nu=None,*,f=F(1,10),selector='lookahead'):
    """Exact observation-tree evaluator. Forced-onset law separate from design
    prior. Early alarm stops immediately; no peeking at actual hidden state.
    Intended small-bank oracle for a GIVEN policy, not optimal control.
    """
    items=tuple(items); validate(items,nu); integer(K,1,min(len(items),12)); integer(m,1,K); integer(ell,1,K); integer(h,1,ell)
    f=probability(f); alarms=defaultdict(F)
    def visit(rest,t,suffix,belief,a,u):
        # a = actual mastered mass, u = actual unmastered mass
        if not a+u: return
        if t>K: alarms[None]+=a+u; return
        i=select(rest,belief,f,K-t+1,selector)
        future=tuple(x for x in rest if x.item_id!=i.item_id)
        if t==nu: a,u=F(0),u+a
        for y in (0,1):
            x=i.p if y else 1-i.p; z=i.g if y else 1-i.g
            A=a*x+u*z*i.rho; U=u*z*(1-i.rho)
            if hit(suffix,1-y,ell,h): alarms[t]+=A+U
            else: visit(future,t+1,append(suffix,1-y,ell,h),update(belief,i,y,f),A,U)
    visit(items,1,(),(F(1),F(0),F(0)),F(1),F(0))
    return _metrics(alarms,K,m,nu)


def evaluate_policy(items,cert,env,*,f=F(1,10),selector='lookahead'):
    pool=qualified_pool(items,cert.K,env)
    if cert!=certify(cert.K,cert.m,cert.ell,cert.h,env,cert.alpha,cert.method) or cert.false_alarm_upper>cert.alpha:
        raise ValueError('invalid or infeasible certificate')
    K,m,ell,h=cert.K,cert.m,cert.ell,cert.h
    def get(nu):
        if selector in ('fixed','low_restore','max_gap'):
            rest=pool; seq=[]
            for _ in range(K):
                i=select(rest,(F(1),F(0),F(0)),f,K,selector)
                seq.append(i);rest=tuple(x for x in rest if x.item_id!=i.item_id)
            return evaluate_fixed(seq,K,m,ell,h,nu)
        return evaluate_adaptive(pool,K,m,ell,h,nu,f=f,selector=selector)
    fa=get(None)['false_alarm']; rates={nu:get(nu) for nu in range(1,K-m+2)}
    worst=min(v['timely'] for v in rates.values())
    assert fa<=cert.false_alarm_upper<=cert.alpha and worst>=cert.timely_lower
    return fa,rates


def main():
    bank=tuple(Item(str(i),F(97,100),F(1,10),F(1,50)) for i in range(12))
    env=envelope(bank); c=choose_certificate(12,5,env,F(1,20))
    fa,rates=evaluate_policy(bank,c,env,selector='fixed')
    print(f'K={c.K} m={c.m} ell={c.ell} h={c.h}')
    print(f'Certified FA <= {float(c.false_alarm_upper):.8f}; exact FA={float(fa):.8f}')
    print(f'Certified timely >= {float(c.timely_lower):.8f}; exact worst={float(min(x["timely"] for x in rates.values())):.8f}')
    assert c.timely_lower>F(4,5)
    print('PASS: nonempty full-support achievable regime')

if __name__=='__main__': main()
