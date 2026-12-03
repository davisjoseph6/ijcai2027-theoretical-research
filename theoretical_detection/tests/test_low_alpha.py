import unittest
from fractions import Fraction as F
from itertools import permutations, product
from random import Random
from src.model import Item,sequence_probability
from src.low_alpha import columns, optimize_slope, certificate, policy_mixture, fixed_tree
from src.constrained_oracle import Problem,evaluate,optimize,verify


def bank():
    return tuple(Item(str(i),F(p),F(g),F(r)) for i,(p,g,r) in enumerate([('0.6','0.1','0.1'),('0.9','0.1','0.6'),('0.9','0.2','0.1')]))


def direct_ratios(items,c,K,m):
    J=K-m+1; seq=tuple(items[i] for i in c.suffix); q=sequence_probability(seq,c.answers)
    lo=c.time-len(seq)+1
    ratios=tuple(sequence_probability(seq,c.answers,nu-lo+1)/q if nu<=c.time<nu+m else F(0) for nu in range(1,J+1))
    return q,ratios


class LowAlphaTests(unittest.TestCase):
    def test_column_laws_and_realization(self):
        for K in (2,3):
            for m in range(1,K+1):
                p=Problem(bank(),K,m,F(1))
                for c in columns(p.items,K,m):
                    q,r=direct_ratios(p.items,c,K,m)
                    self.assertEqual((q,r),(c.q,c.ratios))
                    self.assertEqual(evaluate(p,fixed_tree(p.items,c)),(q,)+tuple(q*x for x in r))
    def test_dominates_every_suffix_outcome(self):
        items=bank()
        for m in (1,2,3):
            for c in columns(items,3,m):
                seq=tuple(items[i] for i in c.suffix);lo=c.time-len(seq)+1
                for y in product((0,1),repeat=len(seq)):
                    q=sequence_probability(seq,y)
                    for nu in range(lo,min(c.time,4-m)+1):
                        self.assertLessEqual(sequence_probability(seq,y,nu-lo+1)/q,c.ratios[nu-1])
    def test_witness(self):
        items=bank();cols,w,eta,s=optimize_slope(items,3,2)
        self.assertEqual((s['lower'],s['upper'],s['alpha_star']),(F(107584,3055),F(107584,3055),F(1,100)))
        for alpha in (F(0),F(1,1000),F(1,100),F(1,50)):
            p=Problem(items,3,2,alpha)
            mix=policy_mixture(items,cols,w,alpha)
            v=tuple(sum((weight*evaluate(p,tree)[j] for weight,tree in mix),F(0)) for j in range(p.J+1))
            self.assertEqual(sum(weight for weight,tree in mix),1)
            self.assertEqual(v[0],min(alpha,s['alpha_star']))
            self.assertEqual(min(v[1:]),s['lower']*v[0])
    def test_no_adaptivity_low_alpha(self):
        rng=Random(81)
        for n in (2,3,4):
            for m in (1,2):
                items=tuple(Item(str(i),*(F(rng.randrange(1,10),10) for _ in range(3))) for i in range(n))
                cols,w,eta,s=optimize_slope(items,n,m)
                self.assertEqual(s['gap'],0)
                alpha=s['alpha_star']/2
                p=Problem(items,n,m,alpha)
                for mode in ('adaptive','fixed'):
                    result=optimize(p,mode);verify(p,result)
                    self.assertLessEqual(result['lower'],alpha*s['lower'])
                    self.assertGreaterEqual(result['upper'],alpha*s['upper'])
                    self.assertLess(result['upper']-result['lower'],F(1,10**8))
    def test_m1_heterogeneous(self):
        cols,w,eta,s=optimize_slope(bank(),3,1)
        self.assertEqual(s['lower'],F(3))
        self.assertEqual(s['upper'],F(3))
        self.assertEqual(s['alpha_star'],F(1,10))
    def test_homogeneous_interior(self):
        items=tuple(Item(str(i),F(9,10),F(1,5),F(1,2)) for i in range(6))
        cols,w,eta,s=optimize_slope(items,6,2)
        self.assertEqual(len(cols),6);self.assertEqual(s['gap'],0)
        self.assertEqual(certificate(cols,w,eta),s)
    def test_no_information(self):
        items=tuple(Item(str(i),F(1,2),F(1,2),F(i,3)) for i in range(3))
        for m,expected in [(1,F(1,3)),(2,F(1)),(3,F(1))]:
            _,_,_,s=optimize_slope(items,3,m)
            self.assertEqual(s['lower'],expected);self.assertEqual(s['gap'],0)
    def test_invalid_inputs(self):
        with self.assertRaises(ValueError): tuple(columns((Item('a',F(1),F(1,2),F(0)),),1,1))
        with self.assertRaises(ValueError): tuple(columns(bank(),4,1))
        with self.assertRaises(ValueError): tuple(columns(bank(),3,2,1))
        c=tuple(columns(bank(),3,2))
        with self.assertRaises(ValueError): certificate(c,{0:F(2)},(F(1,2),)*2)
