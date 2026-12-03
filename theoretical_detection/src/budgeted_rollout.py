"""Synthetic finite-window detector. Exact rational conditional-risk rollout.
No live quiz dependencies. Small lookahead, explicit incumbent, null-budget safety.
"""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from .model import Item, validate
from .impossibility import disjoint_window_bound
from .achievability import envelope, choose_certificate, hit, append

Q=('quit',)
def wait(t): return ('wait',t)
def probe(i,l,r): return ('probe',i,l,r)
def mix(w,a,b):
    if w==1 or a==b: return a
    if w==0: return b
    return ('mix',w,a,b)

@dataclass(frozen=True)
class Point:
    cost: F
    reward: F
    plan: tuple

def hull(points):
    """Upper, nondominated concave hull, exact arithmetic."""
    best={}
    for p in points:
        if p.cost not in best or p.reward>best[p.cost].reward: best[p.cost]=p
    out=[]
    for p in sorted(best.values(),key=lambda z:z.cost):
        if out and p.reward<=out[-1].reward: continue
        while len(out)>=2:
            a,b=out[-2:]
            if (b.reward-a.reward)*(p.cost-b.cost)>(p.reward-b.reward)*(b.cost-a.cost): break
            out.pop()
        out.append(p)
    return tuple(out)

def budget_point(frontier,budget):
    if not 0<=budget<=1: raise ValueError('invalid budget')
    for a,b in zip(frontier,frontier[1:]):
        if a.cost<=budget<b.cost:
            w=(b.cost-budget)/(b.cost-a.cost)
            return Point(budget,w*a.reward+(1-w)*b.reward,mix(w,a.plan,b.plan))
    return frontier[-1]

class Planner:
    """State is null-relative likelihood masses for all eligible onsets.
    Plans may quit, alarm at a fixed future probe, branch, or randomize.
    Replanning never increases incumbent conditional null cost and never
    decreases its conditional eta-weighted timely reward. No minimax claim.
    """
    def __init__(self,items,K,m,alpha,*,depth=2,shortlist=3,eta=None,selector='aware',replan=True,pareto=False,seed='local'):
        self.items=tuple(items); validate(self.items,None)
        if not 1<=m<=K<=len(self.items) or not 1<=depth<=2 or shortlist<1: raise ValueError('invalid horizon/planner')
        if any(not isinstance(i,Item) or not 0<i.p<1 for i in self.items): raise ValueError('full-support null required')
        self.K,self.m,self.J,self.alpha=K,m,K-m+1,F(alpha)
        if not 0<=self.alpha<=1: raise ValueError('invalid alpha')
        self.eta=tuple(map(F,eta)) if eta is not None else (F(1,self.J),)*self.J
        if len(self.eta)!=self.J or min(self.eta)<0 or sum(self.eta)!=1: raise ValueError('invalid weights')
        if selector not in ('aware','gap','low_restore','fixed','all'): raise ValueError('invalid selector')
        self.depth,self.shortlist,self.selector,self.replan=depth,shortlist,selector,replan
        if seed not in ('local','blind','scan'): raise ValueError('invalid seed')
        self.seed,self.pareto=seed,pareto
        self.scan_certificate=None
        if seed=='scan':
            try: self.scan_certificate=choose_certificate(K,m,envelope(self.items),self.alpha)
            except ValueError: pass
        self.vector=lru_cache(maxsize=1024)(self._vector)
        self.initial=(0,tuple(range(len(self.items))),((F(1),F(0)),)*self.J)
        self.frontier=lru_cache(maxsize=2048)(self._frontier)
        self.improve=lru_cache(maxsize=2048)(self._improve)
        self.root=lru_cache(maxsize=1)(self._root)
    def advance(self,state,i,y):
        t,rest,ratios=state; t+=1
        item=self.items[i]; x=F(item.p if y else 1-item.p); z=F(item.g if y else 1-item.g)/x
        nxt=[]
        for nu,(a,u) in enumerate(ratios,1):
            if nu==t: a,u=F(0),a+u
            nxt.append((a+u*z*item.rho,u*z*(1-item.rho)))
        return x,(t,tuple(j for j in rest if j!=i),tuple(nxt))
    def reward(self,state,s):
        return sum((w*(a+u) for nu,(w,(a,u)) in enumerate(zip(self.eta,state[2]),1) if nu<=s<nu+self.m),F(0))
    def choices(self,state):
        t,rest,ratios=state
        if self.selector=='fixed': return rest[:1]
        if self.selector=='all': return rest
        # Preserve different types in the bounded shortlist.
        types={}
        for i in rest:
            x=self.items[i]; types.setdefault((x.p,x.g,x.rho),i)
        reps=tuple(types.values())
        gap=lambda i: abs(self.items[i].p-self.items[i].g)
        rho=lambda i: self.items[i].rho
        if self.selector=='gap': return tuple(sorted(reps,key=lambda i:(-gap(i),i))[:self.shortlist])
        if self.selector=='low_restore': return tuple(sorted(reps,key=lambda i:(rho(i),-gap(i),i))[:self.shortlist])
        # Distinguish immediate separation from persistent diagnostic signal.
        ranks=[sorted(reps,key=lambda i:(-gap(i)*(1-rho(i)),-gap(i),i)),sorted(reps,key=lambda i:(-gap(i),rho(i),i)),sorted(reps,key=lambda i:(rho(i),-gap(i),i))]
        chosen=[]
        for j in range(len(reps)):
            for rank in ranks:
                i=rank[j]
                if i not in chosen: chosen.append(i)
                if len(chosen)==min(len(reps),self.shortlist): return tuple(chosen)
        return tuple(chosen)
    def _frontier(self,state,depth):
        t,rest,_=state
        # Fixed future alarm is an actual feasible continuation, not a heuristic
        # terminal value. Its conditional expected reward uses the LR martingale.
        prefix=[F(0)]
        for w,(a,u) in zip(self.eta,state[2]): prefix.append(prefix[-1]+w*(a+u))
        def later(j): return prefix[min(j,self.J)]-prefix[max(0,j-self.m)]
        s=max(range(max(1,t),self.K+1),key=lambda j:(later(j),-j))
        pts=[Point(F(0),F(0),Q),Point(F(1),later(s),wait(s))]
        if depth and t<self.K:
            for i in self.choices(state):
                x,l=self.advance(state,i,0); y,r=self.advance(state,i,1)
                for a in self.frontier(l,depth-1):
                    for b in self.frontier(r,depth-1):
                        pts.append(Point(x*a.cost+y*b.cost,x*a.reward+y*b.reward,probe(i,a.plan,b.plan)))
        return hull(pts)
    def value(self,state,plan):
        kind=plan[0]
        if kind=='scan':
            v=self.vector(state,plan)
            return v[0],sum(w*x for w,x in zip(self.eta,v[1:]))
        if kind=='quit': return F(0),F(0)
        if kind=='wait': return F(1),self.reward(state,plan[1])
        if kind=='mix':
            w,a,b=plan[1:]; c,r=self.value(state,a); d,s=self.value(state,b)
            return w*c+(1-w)*d,w*r+(1-w)*s
        i,l,r=plan[1:]; x,a=self.advance(state,i,0); y,b=self.advance(state,i,1)
        c,v=self.value(a,l); d,w=self.value(b,r)
        return x*c+y*d,x*v+y*w
    def _vector(self,state,plan):
        t,rest,ratios=state; kind=plan[0]
        if kind=='quit': return (F(0),)*(self.J+1)
        if kind=='wait':
            return (F(1),)+tuple(a+u if nu<=plan[1]<nu+self.m else F(0) for nu,(a,u) in enumerate(ratios,1))
        if kind=='mix':
            w,a,b=plan[1:]; return tuple(w*x+(1-w)*y for x,y in zip(self.vector(state,a),self.vector(state,b)))
        if kind=='probe':
            i,l,r=plan[1:]; x,a=self.advance(state,i,0); y,b=self.advance(state,i,1)
            return tuple(x*u+y*v for u,v in zip(self.vector(a,l),self.vector(b,r)))
        # Fixed-order scan: polynomial in remaining horizon for fixed suffix size.
        _,ell,h,suffix=plan; out=[]
        for nu,(a,u) in enumerate(((F(1),F(0)),)+ratios):
            active={(suffix,False):a,(suffix,True):u}; alarm=F(0)
            for k,i in enumerate(rest[:self.K-t],t+1):
                item=self.items[i]; nxt=defaultdict(F)
                for (s,was_u),mass in active.items():
                    if not mass: continue
                    is_u=was_u or k==nu; wrong=1-(item.g if is_u else item.p)
                    for y,prob in ((1,wrong),(0,1-wrong)):
                        v=mass*prob
                        if hit(s,y,ell,h):
                            if nu==0 or nu<=k<nu+self.m: alarm+=v
                        else:
                            z=append(s,y,ell,h)
                            if is_u:
                                nxt[(z,True)]+=v*(1-item.rho); nxt[(z,False)]+=v*item.rho
                            else: nxt[(z,False)]+=v
                active=nxt
            out.append(alarm)
        return tuple(out)
    def _acceptable(self,state,old,new):
        return not self.pareto or all(a>=b for a,b in zip(self.vector(state,new)[1:],self.vector(state,old)[1:]))
    def _root(self):
        local=budget_point(self.frontier(self.initial,self.depth),self.alpha)
        if self.seed=='local': return local
        if self.seed=='scan' and self.scan_certificate:
            c=self.scan_certificate; old=('scan',c.ell,c.h,())
        else:
            # Blind policy: equally allocate alpha to all disjoint grid alarms.
            # Every length-m eligible window contains exactly one grid time.
            times=list(range(self.m,self.K+1,self.m)); old=Q
            for j,t in enumerate(times,1): old=mix(F(1,j),wait(t),old)
            old=mix(self.alpha,old,Q)
        cost,v=self.value(self.initial,old)
        assert cost<=self.alpha
        if self.replan and local.reward>v and self._acceptable(self.initial,old,local.plan): return local
        return Point(cost,v,old)
    def _improve(self,state,incumbent):
        if not self.replan or state[0]>=self.K: return incumbent
        c,v=self.value(state,incumbent)
        new=budget_point(self.frontier(state,self.depth),c)
        return new.plan if new.reward>v and self._acceptable(state,incumbent,new.plan) else incumbent
    def actions(self,state,plan):
        """Expand randomized action. Defer a coin if its branches share a
        feasible first probe (including a quit or fixed-future alarm branch).
        This preserves cost and reward before subsequent replanning.
        """
        t,rest,_=state; kind=plan[0]
        if kind=='mix':
            w,a,b=plan[1:]
            if t<self.K:
                def first(p): return p[1] if p[0]=='probe' else None
                i=first(a) if first(a) is not None else first(b)
                if i is None: i=rest[0]
                def expand(p):
                    if p[0]=='probe': return p[2:] if p[1]==i else None
                    if p[0]=='quit' or (p[0]=='wait' and p[1]>t): return p,p
                    return None
                aa,bb=expand(a),expand(b)
                # Avoid needless probes when both are already quit.
                if aa is not None and bb is not None and (a!=Q or b!=Q):
                    yield F(1),probe(i,mix(w,aa[0],bb[0]),mix(w,aa[1],bb[1])); return
            for u,p in ((w,a),(1-w,b)):
                for v,q in self.actions(state,p): yield u*v,q
        elif kind=='scan':
            if t==self.K: yield F(1),Q; return
            _,ell,h,s=plan
            def child(wrong): return wait(t+1) if hit(s,wrong,ell,h) else ('scan',ell,h,append(s,wrong,ell,h))
            yield F(1),probe(rest[0],child(1),child(0))
        elif kind=='wait' and t<plan[1]: yield F(1),probe(rest[0],plan,plan)
        else: yield F(1),plan
    def exact(self,root=None):
        """All alarm rates via null-relative masses, exponential in K.
        Evaluation only; online planning never calls this routine."""
        if self.K>9: raise ValueError('exact evaluator restricted to K<=9')
        root=self.root() if root is None else root; n=self.J+1
        def rec(state,plan):
            out=[F(0)]*n; t=state[0]
            for w,a in self.actions(state,self.improve(state,plan)):
                if a[0]=='quit': continue
                if a[0]=='wait':
                    assert t==a[1] and t>=1
                    out[0]+=w
                    for nu,(x,u) in enumerate(state[2],1):
                        if nu<=t<nu+self.m: out[nu]+=w*(x+u)
                else:
                    i,l,r=a[1:]
                    for y,child in ((0,l),(1,r)):
                        x,s=self.advance(state,i,y)
                        for j,z in enumerate(rec(s,child)): out[j]+=w*x*z
            return tuple(out)
        result=rec(self.initial,root.plan)
        assert result[0]<=root.cost<=self.alpha and sum(w*v for w,v in zip(self.eta,result[1:]))>=root.reward
        if self.pareto: assert all(a>=b for a,b in zip(result[1:],self.vector(self.initial,root.plan)[1:]))
        return result
    @staticmethod
    def coin(rng,p): return rng.randrange(p.denominator)<p.numerator
    def trial(self,rng,nu=None):
        state=self.initial; plan=self.root().plan; u=False; probes=0
        while True:
            acts=list(self.actions(state,self.improve(state,plan)))
            left=F(1); action=acts[-1][1]
            for w,a in acts[:-1]:
                if self.coin(rng,w/left): action=a;break
                left-=w
            if action[0]=='quit': return None,probes
            if action[0]=='wait': return state[0],probes
            i,l,r=action[1:]; item=self.items[i]; probes+=1
            if probes==nu: u=True
            y=int(self.coin(rng,F(item.g if u else item.p)))
            if u and self.coin(rng,F(item.rho)): u=False
            _,state=self.advance(state,i,y);plan=r if y else l

def likelihood_cap(items,m):
    """EXACT maximal forced-onset path LR over distinct length-m sequences.
    Affine maximum composition, sorted by slope class then decreasing fixed
    point; O(N log N + Nm) arithmetic operations, not bit complexity.
    The bound also covers shorter paths, by extending at the innermost end.
    """
    items=tuple(items);validate(items,None)
    if not 1<=m<=len(items) or any(not 0<i.p<1 for i in items): raise ValueError('invalid cap input')
    maps=[]
    for i in items:
        z=max(F(i.g)/i.p,F(1-i.g)/(1-i.p))
        maps.append((z*i.rho,z*(1-i.rho),i.item_id))
    def key(x):
        a,b,ident=x
        return (0 if b>1 else 1 if b==1 else 2, -a/(1-b) if b!=1 else F(0),ident)
    maps.sort(key=key)
    dp=[F(1)]+[None]*m
    for a,b,_ in reversed(maps):
        for k in range(m,0,-1):
            if dp[k-1] is not None:
                take=a+b*dp[k-1]
                dp[k]=take if dp[k] is None else max(take,dp[k])
    return dp[m]

def upper_bound(items,K,m,alpha):
    """Worst-onset timely power upper bound for every admissible policy."""
    if not 1<=m<=K<=len(items) or not 0<=alpha<=1: raise ValueError('invalid horizon')
    return min(F(1),likelihood_cap(items,m)*F(alpha)/(K//m),1-disjoint_window_bound(items,K,m,F(alpha)))

def sharp_block_witness(items,K,m,alpha):
    """Explicit globally minimax-optimal policy in a restricted regime.
    Homogeneous distinct probes, full support null; either m=1 or rho=1.
    Alarm at block ends only, conditional on all block outputs maximizing LR.
    Return None if alpha exceeds the proved low-budget regime.
    """
    items=tuple(items);validate(items,None);alpha=F(alpha)
    if not 1<=m<=K<=len(items) or not 0<=alpha<=1 or not 0<items[0].p<1: raise ValueError('invalid block problem')
    p,g,r=map(F,(items[0].p,items[0].g,items[0].rho))
    if any((i.p,i.g,i.rho)!=(p,g,r) for i in items) or (m!=1 and r!=1): raise ValueError('restricted homogeneous regime required')
    y=1 if g/p>=(1-g)/(1-p) else 0
    x=p if y else 1-p; L=(g if y else 1-g)/x
    J=K//m; q=x**m; a=alpha/J
    threshold=J*q/(1+(J-1)*q)
    if alpha>threshold:return None
    coins=tuple(a/(q*(1-j*a)) if a else F(0) for j in range(J))
    assert all(0<=c<=1 for c in coins)
    return dict(block_ends=tuple(range(m,J*m+1,m)),answer=y,coins=coins,alpha_max=threshold,false_alarm=alpha,worst_timely=L*a,upper=L*a)

def main():
    bank=tuple(Item(str(i),F(p,10),F(g,10),F(r,10)) for i,(p,g,r) in enumerate(((6,1,1),(9,1,6),(9,2,1))))
    p=Planner(bank,3,2,F(1,20),selector='all');v=p.exact()
    print('Exact rollout FA:',v[0]);print('Exact timely rates:',v[1:]);print('Analytic upper:',upper_bound(bank,3,2,F(1,20)))
    b=tuple(Item(str(i),F(9,10),F(1,5),F(1)) for i in range(6))
    w=sharp_block_witness(b,6,2,F(1,100));print('Sharp block regime:',w['worst_timely'],w['upper'],'FA=',w['false_alarm'])
    print('PASS: conditional-risk budget and weighted rollout guarantee')
if __name__=='__main__': main()
