"""Independent implementation check, not an independent human proof review.
No imports from previous src modules, LP solvers, or certificate verifiers.
Path probabilities marginalize the first restoration index directly.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import permutations, product
from math import prod
from pathlib import Path
import argparse, json


def require(condition, message):
    if not condition:
        raise ValueError(message)


class Experiment:
    def __init__(self, parameters, K, m):
        self.items = tuple(tuple(map(F, row[1:])) for row in parameters)
        self.K, self.m, self.J = K, m, K-m+1
        self.N = len(self.items)
        require(1 <= m <= K <= self.N, 'invalid horizon')
        require(all(0 < p < 1 and 0 <= g <= 1 and 0 <= r <= 1 for p,g,r in self.items), 'invalid parameters')

    @lru_cache(None)
    def law(self, path, nu):
        # nu=0 represents null; a final restoration coin is immaterial.
        t = len(path)
        def emit(k, lost):
            i,y = path[k-1]
            p,g,_ = self.items[i]
            x = g if lost else p
            return x if y else 1-x
        if nu == 0 or nu > t:
            return prod((emit(k,False) for k in range(1,t+1)), start=F(1))
        result = F(0)
        for last in range(nu,t+1):
            hazard = prod((1-self.items[path[k-1][0]][2] for k in range(nu,last)), start=F(1))
            if last < t:
                hazard *= self.items[path[last-1][0]][2]
            result += hazard * prod((emit(k,nu<=k<=last) for k in range(1,t+1)), start=F(1))
        return result

    @lru_cache(None)
    def vector(self,path):
        t=len(path)
        return (self.law(path,0),)+tuple(self.law(path,nu) if nu<=t<nu+self.m else F(0) for nu in range(1,self.J+1))

    def paths(self):
        for t in range(1,self.K+1):
            for seq in permutations(range(self.N),t):
                for ys in product((0,1),repeat=t):
                    yield tuple(zip(seq,ys))

    def mixture(self, mixture, mode):
        totals=[F(0)]*(self.J+1); weight=F(0)
        for w,tree in mixture:
            w=F(w); require(w>=0,'negative mixture weight'); weight+=w
            levels={}
            def visit(node,path):
                if node=='quit': return
                if node=='alarm':
                    require(bool(path),'alarm before probe')
                    for j,v in enumerate(self.vector(path)): totals[j]+=w*v
                    return
                require(isinstance(node,list) and len(node)==3 and len(path)<self.K,'invalid tree')
                i,l,r=node; t=len(path)
                require(isinstance(i,int) and 0<=i<self.N and i not in [j for j,y in path],'invalid/reused item')
                if mode=='fixed':
                    require(levels.setdefault(t,i)==i,'not a fixed schedule')
                visit(l,path+((i,0),));visit(r,path+((i,1),))
            visit(tree,())
        require(weight==1,'weights do not sum to 1')
        return tuple(totals)

    def price(self, mode, reward):
        def solve(seq):
            def recurse(path):
                t=len(path); best=max(F(0),reward(self.vector(path))) if t else F(0)
                if t<self.K:
                    rest=[i for i in range(self.N) if i not in [j for j,y in path]] if seq is None else [seq[t]]
                    for i in rest:
                        best=max(best,recurse(path+((i,0),))+recurse(path+((i,1),)))
                return best
            return recurse(())
        require(mode in ('fixed','adaptive'),'unknown mode')
        return solve(None) if mode=='adaptive' else max(solve(seq) for seq in permutations(range(self.N),self.K))


def dot(x,y):
    return sum((a*b for a,b in zip(x,y)),F(0))


def simplex(x,J):
    require(len(x)==J and min(x)>=0 and sum(x)==1,'invalid simplex')


def check_optimum(e,mode,o,alpha):
    a,*b=e.mixture(o['mixture'],mode)
    require((a,*b)==tuple(map(F,o['metrics'])),'metric mismatch')
    lam,eta,claimed=o['dual'];lam=F(lam);eta=tuple(map(F,eta));simplex(eta,e.J)
    require(lam>=0,'negative multiplier')
    h=e.price(mode,lambda v: dot(eta,v[1:])-lam*v[0])
    require(h==F(claimed),'global dual price mismatch')
    val=min(b);require(a<=alpha and val==F(o['lower'])==F(o['upper'])==h+lam*alpha,'nonclosing optimum')
    return val


def check_phase9(w):
    e=Experiment(w['parameters'],w['K'],w['m']);S=F(w['slope']['lower']);eta=tuple(map(F,w['eta']));simplex(eta,e.J)
    count=0;maximum=F(0)
    for path in e.paths():
        a,*b=e.vector(path);require(a>0,'nonpositive null mass')
        maximum=max(maximum,dot(eta,b)/a);count+=1
    require(maximum==S==F(w['slope']['upper']),'slope dual mismatch')
    endpoints={}
    for mode,o in w['results'].items():
        a,*b=e.mixture(o['mixture'],mode);mu=tuple(map(F,o['mu']))
        require(len(mu)==e.J and min(mu)>=0,'invalid face multiplier')
        require((a,*b)==tuple(map(F,o['metrics'])) and min(b)==S*a,'endpoint primal mismatch')
        def reward(v):
            a,*b=v
            return a+dot(mu,tuple(x-S*a for x in b)) if dot(eta,b)==S*a else F(0)
        h=e.price(mode,reward)
        require(h==F(o['price'])==a==F(o['lower'])==F(o['upper']),'endpoint dual mismatch')
        endpoints[mode]=a
    require(endpoints['adaptive']>endpoints['fixed'],'no endpoint separation')
    print('Phase 9 full-path slope:',S,'paths:',count)
    print('Phase 9 fixed/adaptive endpoints:',endpoints['fixed'],endpoints['adaptive'])
    print('Phase 9 endpoint extension:',endpoints['adaptive']-endpoints['fixed'])
    # Stored full-optimum comparison at adaptive endpoint, if present.
    checked=0
    for c in w['checks']:
        if F(c['alpha'])==endpoints['adaptive']:
            value=check_optimum(e,c['mode'],c['oracle'],F(c['alpha']))
            print('Phase 9 endpoint power',c['mode'],value);checked+=1
    require(checked==2,'missing endpoint comparisons')
    print('PASS: independent full-path endpoint and slope certificates')


def main():
    ap=argparse.ArgumentParser();ap.add_argument('witnesses',nargs='?',type=Path,default=Path('reference_phase12/selected_witnesses.json'));args=ap.parse_args()
    data=json.loads(args.witnesses.read_text())
    gaps={}
    for condition,w in data['phase6'].items():
        e=Experiment(w['parameters'],3,2)
        a=check_optimum(e,'adaptive',w['adaptive'],F(1,20));f=check_optimum(e,'fixed',w['fixed'],F(1,20))
        gaps[condition]=a-f;print('Phase 6',condition,'adaptive:',a,'fixed:',f,'gap:',a-f)
    require(gaps['original']>0 and all(gaps[c]==0 for c in ('zero','mean','one')),'counterfactual mismatch')
    check_phase9(data['phase9'])
    print('PASS: 8 Phase 6 global certificates, 2 Phase 9 endpoint certificates, 2 Phase 9 global certificates, full-path slope bound')

if __name__=='__main__':main()
