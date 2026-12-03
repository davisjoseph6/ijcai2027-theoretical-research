"""AI-assisted supplementary exact check of the four archived Phase 6 cases.
No external dependencies. Does not verify human review or scientific novelty.
Input JSON is extracted unchanged from the researcher's earlier Phase 6 log.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import permutations
from pathlib import Path
from math import prod
import json
import sys

K, M, J, ALPHA = 3, 2, 2, F(1,20)

def check(ok, message):
    if not ok:
        raise ValueError(message)

class Experiment:
    def __init__(self, rows):
        self.items = tuple(tuple(map(F, row[1:])) for row in rows)
        check(len(self.items)==3, 'expected three items')

    @lru_cache(None)
    def law(self, path, nu):
        # Sum over the last unmastered response; no final restoration coin.
        t = len(path)
        def emit(k, lost):
            i, y = path[k-1]
            p,g,_ = self.items[i]
            v = g if lost else p
            return v if y else 1-v
        if nu == 0 or nu > t:
            return prod((emit(k,False) for k in range(1,t+1)), start=F(1))
        total = F(0)
        for last in range(nu,t+1):
            w = prod((1-self.items[path[k-1][0]][2] for k in range(nu,last)), start=F(1))
            if last < t:
                w *= self.items[path[last-1][0]][2]
            total += w*prod((emit(k,nu<=k<=last) for k in range(1,t+1)),start=F(1))
        return total

    @lru_cache(None)
    def vector(self,path):
        t = len(path)
        return (self.law(path,0),) + tuple(self.law(path,nu) if nu<=t<nu+M else F(0) for nu in range(1,J+1))

    def evaluate(self, mixture, mode):
        total = [F(0)]*(J+1)
        mass = F(0)
        for w, tree in mixture:
            w = F(w)
            check(w>=0, 'negative mixture weight'); mass += w
            levels = {}
            def visit(node,path):
                if node == 'quit': return
                if node == 'alarm':
                    check(bool(path),'alarm before response')
                    for j,v in enumerate(self.vector(path)): total[j] += w*v
                    return
                check(isinstance(node,list) and len(node)==3 and len(path)<K,'invalid node')
                i,l,r = node
                check(type(i)==int and 0<=i<3 and i not in [a for a,y in path],'invalid or reused probe')
                if mode == 'fixed':
                    check(levels.setdefault(len(path),i)==i,'not a fixed order')
                visit(l,path+((i,0),)); visit(r,path+((i,1),))
            visit(tree,())
        check(mass==1,'weights do not sum to one')
        return tuple(total)

    def price(self, mode, lam, eta):
        def fixed_or_adaptive(order):
            @lru_cache(None)
            def walk(path):
                t = len(path)
                a,*b = self.vector(path)
                best = max(F(0),sum(v*w for v,w in zip(b,eta))-lam*a) if t else F(0)
                if t<K:
                    unused = [i for i in range(3) if i not in [j for j,y in path]]
                    options = unused if order is None else [order[t]]
                    for i in options:
                        best = max(best,walk(path+((i,0),))+walk(path+((i,1),)))
                return best
            return walk(())
        return fixed_or_adaptive(None) if mode=='adaptive' else max(fixed_or_adaptive(o) for o in permutations(range(3)))

    def verify(self,cert,mode):
        a,*b = self.evaluate(cert['mixture'],mode)
        check((a,*b)==tuple(map(F,cert['metrics'])),'metric mismatch')
        lam,eta,H = cert['dual']; lam,H = F(lam),F(H); eta=tuple(map(F,eta))
        check(lam>=0 and len(eta)==J and min(eta)>=0 and sum(eta)==1,'dual infeasible')
        actual = self.price(mode,lam,eta)
        check(actual==H,'global pricing mismatch')
        check(a<=ALPHA and min(b)==F(cert['lower'])==F(cert['upper'])==H+lam*ALPHA,'optimality interval does not close')
        return min(b)

def main():
    source=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('phase6_witnesses.json')
    data=json.loads(source.read_text()); gaps={}
    for key in ('original','zero','mean','one'):
        d=data[key]; e=Experiment(d['parameters'])
        a=e.verify(d['adaptive'],'adaptive'); f=e.verify(d['fixed'],'fixed'); gaps[key]=a-f
        check(gaps[key]==F(d['gap_lower'])==F(d['gap_upper']),'gap mismatch')
        print(f'{key}: adaptive={a} fixed={f} gap={a-f}')
    check(gaps['original']==F(34843,619380) and all(gaps[k]==0 for k in ('zero','mean','one')),'counterfactual mismatch')
    eps=F(1,10000); E=(2*K-1)*eps+K*eps/(ALPHA+K*eps)
    print('Conservative continuity modulus:',E)
    print('Original gap lower:',gaps['original']-2*E)
    print('Amplification lower:',gaps['original']-4*E)
    check(gaps['original']-4*E>0,'nonpositive amplification certificate')
    print('PASS: eight exact Phase 6 certificates; continuity arithmetic')

if __name__=='__main__':
    main()
