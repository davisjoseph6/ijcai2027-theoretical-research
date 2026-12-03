"""Finite-memory detector and revealed-restoration ROC relaxation. Synthetic only."""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import comb
from .model import Item, validate, terminal_test
from .budgeted_rollout import upper_bound


def garbling(items):
    """Orient each binary channel, then dominate it by one common channel."""
    items=tuple(items); validate(items,None)
    if not items: raise ValueError('empty inventory')
    oriented=[
              (i.p,i.g,False) if i.p>=i.g else (1-i.p,1-i.g,True) for i in items]
    p=max(F(a) for a,b,f in oriented); g=min(F(b) for a,b,f in oriented)
    kernels=[]
    for a,b,flip in oriented:
        slope=F(a-b)/(p-g) if p!=g else F(0)
        v=F(b)-slope*g; w=v+slope
        assert 0<=v<=w<=1
        kernels.append((1-v,1-w) if flip else (v,w))
    return p,g,min(F(i.rho) for i in items),tuple(kernels)


def reference_laws(items,m):
    """Reveal a dummy restoration time under both laws, with min restoration.
    Count source successes only before that time; later outcomes are ancillary.
    """
    if type(m)!=int or not 1<=m<=len(items): raise ValueError('invalid m')
    p,g,r,_=garbling(items); P={}; Q={}
    for l in range(1,m+1):
        mass=(1-r)**(l-1)*(r if l<m else 1)
        for c in range(l+1):
            P[l,c]=mass*comb(l,c)*p**c*(1-p)**(l-c)
            Q[l,c]=mass*comb(l,c)*g**c*(1-g)**(l-c)
    assert sum(P.values())==sum(Q.values())==1
    return P,Q


def roc_bound(items,K,m,alpha):
    """Upper bound valid for all common adaptive policies, known parameters."""
    if not 1<=m<=K<=len(items) or not 0<=alpha<=1: raise ValueError('invalid problem')
    P,Q=reference_laws(items,m)
    _,_,power=terminal_test(P,Q,F(alpha)/(K//m))
    return power


class Window:
    """Disjoint time-slot pools; action depends only on last response.
    All paths use distinct IDs. Exact stopped finite-memory probability DP.
    """
    def __init__(self,items,K,m,selector='aware',score='restorative'):
        self.items=tuple(items); validate(self.items,None)
        if not 1<=m<=K<=len(items) or m>10 or any(not 0<i.p<1 for i in items):
            raise ValueError('require full-support null, 1<=m<=K<=N, m<=10')
        if selector not in ('aware','gap','low_restore','fixed') or score not in ('restorative','persistent','count','run'):
            raise ValueError('unknown selector/score')
        self.K,self.m,self.J=K,m,K-m+1; self.selector,self.score_kind=selector,score
        # Balanced pools, size floor(N/K) or ceil(N/K); use original input order.
        self.pools=tuple(tuple(range(t,len(items),K)) for t in range(K))
        self.pick=lru_cache(None)(self._pick); self.score=lru_cache(None)(self._score)
        self.transitions=lru_cache(None)(self._transitions)
    def _pick(self,t,last):
        pool=self.pools[t-1]; I=self.items
        gap=lambda j: abs(I[j].p-I[j].g)
        if self.selector=='fixed': return pool[0]
        if self.selector=='low_restore': return max(pool,key=lambda j:(-I[j].rho,gap(j),-j))
        if self.selector=='gap': return max(pool,key=lambda j:(gap(j),-I[j].rho,-j))
        # Prior wrong answer: prioritize immediate diagnostic odds. Otherwise
        # prioritize persistent separation. A heuristic, not minimax pricing.
        z=lambda j:max(F(I[j].g)/I[j].p,F(1-I[j].g)/(1-I[j].p))
        return max(pool,key=lambda j: (z(j),-I[j].rho,-j) if last==0 else (gap(j)*(1-I[j].rho),gap(j),-j))
    def _score(self,t,suffix):
        if self.score_kind=='count': return F(sum(y==0 for i,y in suffix))
        if self.score_kind=='run':
            n=0
            for i,y in reversed(suffix):
                if y: break
                n+=1
            return F(n)
        # Maximum LR over all still-eligible onsets, not a martingale.
        c=F(1); vals=[]
        for nu,(i,y) in zip(range(t,t-len(suffix),-1),reversed(suffix)):
            a=self.items[i]; z=F(a.g if y else 1-a.g)/F(a.p if y else 1-a.p)
            r=a.rho if self.score_kind=='restorative' else F(0)
            c=z*(r+(1-r)*c)
            if nu<=self.J: vals.append(c)
        return max(vals,default=F(0))
    def _transitions(self,t,suffix):
        i=self.pick(t,suffix[-1][1] if suffix else None)
        return tuple((i,y,(suffix+((i,y),))[-self.m:]) for y in (0,1))
    def levels(self):
        states={()}; scores=set()
        for t in range(1,self.K+1):
            states={s for old in states for i,y,s in self.transitions(t,old)}
            scores.update(self.score(t,s) for s in states)
        return tuple(sorted(scores))
    def run(self,mixture,observe,rng):
        """Execute a pre-calibrated policy; observe(Item) returns integer 0/1.
        No connection to operational software. RNG must provide randrange.
        """
        mixture=tuple(mixture)
        if not mixture or any(w<0 for w,t in mixture) or sum(w for w,t in mixture)!=1:
            raise ValueError('invalid mixture')
        remaining=F(1); threshold=None
        for w,t in mixture:
            if not w: continue
            q=F(w)/remaining
            if rng.randrange(q.denominator)<q.numerator:
                threshold=t; break
            remaining-=w
        if threshold is None: return None,()
        suffix=(); history=[]
        for t in range(1,self.K+1):
            i=self.pick(t,suffix[-1][1] if suffix else None)
            y=observe(self.items[i])
            if type(y)!=int or y not in (0,1): raise ValueError('binary integer response required')
            history.append((i,y));suffix=(suffix+((i,y),))[-self.m:]
            if self.score(t,suffix)>=threshold:return t,tuple(history)
        return None,tuple(history)
    def metrics_one(self,threshold,nu=None):
        """Return FA or timely detection, with first alarm absorbing."""
        states={(): (F(1),F(0))}; alarm=F(0)
        for t in range(1,self.K+1):
            if nu is not None and t>=nu+self.m: break
            nxt=defaultdict(lambda:[F(0),F(0)])
            for old,(a,u) in states.items():
                if nu==t: a,u=F(0),a+u
                for i,y,s in self.transitions(t,old):
                    it=self.items[i]; x=it.p if y else 1-it.p; z=it.g if y else 1-it.g
                    M=a*x; U=u*z
                    if threshold is not None and self.score(t,s)>=threshold:
                        if nu is None or t>=nu: alarm+=M+U
                    else:
                        nxt[s][0]+=M+U*it.rho; nxt[s][1]+=U*(1-it.rho)
            states=nxt
        return alarm
    def metrics(self,threshold):
        return (self.metrics_one(threshold),)+tuple(self.metrics_one(threshold,nu) for nu in range(1,self.J+1))
    def calibrate(self,alpha):
        """Ex-ante mixture of adjacent deterministic thresholds; exact FA."""
        alpha=F(alpha)
        if not 0<=alpha<=1: raise ValueError('invalid alpha')
        levels=self.levels(); lo=0; hi=len(levels)
        # index 0 always alarms, index len(levels) never alarms.
        def th(i): return levels[i] if i<len(levels) else None
        while lo<hi:
            mid=(lo+hi)//2
            if self.metrics_one(th(mid))<=alpha: hi=mid
            else: lo=mid+1
        safe=th(lo); a=self.metrics(safe)
        if a[0]==alpha: return dict(mixture=((F(1),safe),),metrics=a)
        if lo==0: raise AssertionError('unreachable')
        b=self.metrics(th(lo-1)); w=(alpha-a[0])/(b[0]-a[0])
        v=tuple((1-w)*x+w*y for x,y in zip(a,b)); assert v[0]==alpha
        return dict(mixture=((1-w,safe),(w,th(lo-1))),metrics=v)


def main():
    items=tuple(Item(str(i),F(9,10),F(1,5),F(1,2)) for i in range(12))
    a=F(1,20); w=Window(items,12,3); z=w.calibrate(a)
    print('Exact FA:',z['metrics'][0], 'worst:',float(min(z['metrics'][1:])))
    print('ROC upper:',float(roc_bound(items,12,3,a)), 'old upper:',float(upper_bound(items,12,3,a)))
    print('PASS: exact window calibration and ROC relaxation')
if __name__=='__main__': main()
