import unittest
import random
from fractions import Fraction as F
from src.model import Item, sequence_probability
from src.constrained_oracle import Problem, optimize, verify, price, evaluate, ALARM, QUIT
from src.restoration_structure import (counterfactual, gap_interval, rho_only_delta, probability_box,
    endpoint_vector, robust_primal, robust_dual, witness_problem)
from itertools import permutations


def independent_price(p, lam, eta, mode):
    """Independent prefix likelihoods using Phase 1, no Phase 5 mass update."""
    def visit(path, answers, rest, schedule):
        t=len(path); chosen=tuple(p.items[i] for i in path)
        best=F(0)
        if t:
            best=max(best,-lam*sequence_probability(chosen,answers)+sum((eta[nu-1]*sequence_probability(chosen,answers,nu) for nu in range(1,p.J+1) if nu<=t<nu+p.m),F(0)))
        if t<p.K:
            for i in rest if schedule is None else (schedule[t],):
                nxt=tuple(j for j in rest if j!=i)
                best=max(best,sum((visit(path+(i,),answers+(y,),nxt,schedule) for y in (0,1)),F(0)))
        return best
    ids=tuple(range(len(p.items)))
    return visit((),(),ids,None) if mode=='adaptive' else max(visit((),(),ids,s) for s in permutations(ids,p.K))


class StructureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=witness_problem();cls.results={}
        for name in ('original','zero','mean','one'):
            p=counterfactual(cls.p,name)
            ad,fx=optimize(p),optimize(p,'fixed')
            verify(p,ad);verify(p,fx);cls.results[name]=(p,ad,fx)

    def test_exact_counterfactual(self):
        expected={'original':(F(1007,1350),F(2135843,3096900)), 'zero':(F(209,260),)*2, 'mean':(F(44367,69320),)*2, 'one':(F(13,48),)*2}
        for name,(p,a,b) in self.results.items():
            self.assertEqual((a['lower'],b['lower']),expected[name]);self.assertEqual(a['gap']+b['gap'],0)
        self.assertEqual(gap_interval(*self.results['original'][1:]),(F(34843,619380),)*2)

    def test_independent_dual(self):
        for p,a,b in self.results.values():
            for r in (a,b):
                lam,eta,score=r['dual'];self.assertEqual(independent_price(p,lam,eta,r['mode']),score)

    def test_zero_radius(self):
        for p,a,b in self.results.values():
            box=probability_box(p,0)
            for r in (a,b):
                self.assertEqual(robust_primal(p,box,r)['lower'],r['lower']);self.assertEqual(robust_dual(p,box,r),r['upper'])

    def test_robust_separation_and_amplification(self):
        p,a,b=self.results['original'];q,c,d=self.results['mean'];e=F(1,1000)
        lo=robust_primal(p,probability_box(p,e),a)['lower']-robust_dual(p,probability_box(p,e),b)
        hi=robust_dual(q,probability_box(q,e),c)-robust_primal(q,probability_box(q,e),d)['lower']
        self.assertGreater(lo,F(3,100));self.assertGreater(lo-hi,F(1,100))

    def test_endpoint_and_box_bounds(self):
        p,a,b=self.results['original'];e=F(1,1000);box=probability_box(p,e);rng=random.Random(610)
        lo=robust_primal(p,box,a);up=robust_dual(p,box,b)
        for _ in range(24):
            q=Problem(tuple(Item(i.item_id,*(rng.choice(bounds) for bounds in row)) for i,row in zip(p.items,box)),p.K,p.m,p.alpha)
            for r in (a,b):
                for w,t in r['mixture']:
                    v=evaluate(q,t);l=endpoint_vector(p,box,t,False);h=endpoint_vector(p,box,t,True)
                    self.assertTrue(all(x<=y<=z for x,y,z in zip(l,v,h)))
            self.assertLessEqual(lo['scale']*sum(w*evaluate(q,t)[0] for w,t in a['mixture']),p.alpha)
            self.assertGreaterEqual(lo['scale']*min(sum(w*evaluate(q,t)[j] for w,t in a['mixture']) for j in range(1,q.J+1)),lo['lower'])
            # Exact dual upper on the perturbed fixed model, no LP needed.
            lam,eta,_=b['dual'];score,_=price(q,lam,eta,'fixed');self.assertLessEqual(min(F(1),lam*q.alpha+score),up)

    def test_rho_sensitivity(self):
        p,a,b=self.results['original']
        for name,(q,c,d) in self.results.items():
            delta=rho_only_delta(p,q)
            for x,y in ((a,c),(b,d)):
                self.assertLessEqual(abs(x['lower']-y['lower']),delta)
                for w,t in x['mixture']:
                    v=evaluate(p,t);z=evaluate(q,t);self.assertEqual(v[0],z[0]);self.assertTrue(all(abs(i-j)<=delta for i,j in zip(v[1:],z[1:])))

    def test_m1_restoration_irrelevance(self):
        p=Problem(self.p.items,3,1,F(1,20));q=counterfactual(p,'zero');self.assertEqual(rho_only_delta(p,q),0)
        for mode in ('adaptive','fixed'):
            a=optimize(p,mode);b=optimize(q,mode);verify(p,a);verify(q,b)
            self.assertLessEqual(a['lower'],b['upper']);self.assertLessEqual(b['lower'],a['upper'])
            for w,t in a['mixture']:self.assertEqual(evaluate(p,t),evaluate(q,t))

    def test_rho_long_window(self):
        p=Problem(self.p.items,3,3,F(1,20));q=counterfactual(p,'zero');delta=rho_only_delta(p,q);self.assertEqual(delta,F(16,25))
        r=optimize(p);s=optimize(q);self.assertLessEqual(r['lower']-s['upper'],delta);self.assertLessEqual(s['lower']-r['upper'],delta)

if __name__=='__main__':unittest.main()
