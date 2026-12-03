import unittest
from fractions import Fraction as F
from itertools import product
import random
from src.model import Item, distribution
from src.achievability import (Envelope, envelope, qualified_pool, null_bound,
    reference_power, choose_certificate, certify, evaluate_fixed, evaluate_adaptive,
    evaluate_policy, select)
from src.impossibility import disjoint_window_bound

class AchievabilityTests(unittest.TestCase):
    def bank(self,n,p=F(97,100),g=F(1,10),rho=F(1,50)):
        return tuple(Item(str(i),p,g,rho) for i in range(n))

    def test_reference_count_dp(self):
        for q,l,r in product((F(1,2),F(9,10)),(F(0),F(1,5)),(F(0),F(1,3),F(1))):
            env=Envelope(l,l,q,r)
            for k in range(1,5):
                d=distribution(self.bank(k,1-l,1-q,r),nu=1)
                for h in range(1,k+1):
                    self.assertEqual(reference_power(k,h,env),sum(v for y,v in d.items() if y.count(0)>=h))

    def test_null_scan_dp(self):
        for K in range(1,6):
            for ell in range(1,K+1):
                d=distribution(self.bank(K,F(4,5)))
                for h in range(1,ell+1):
                    exact=sum(v for y,v in d.items() if any(y[t:t+ell].count(0)>=h for t in range(K-ell+1)))
                    self.assertEqual(null_bound(K,ell,h,F(1,5),'exact'),exact)
                    self.assertLessEqual(exact,null_bound(K,ell,h,F(1,5),'union'))

    def test_fixed_dp_against_enumeration(self):
        bank=tuple(Item(str(i),F(8+i%2,10),F(2+i%3,10),F(i,5)) for i in range(5))
        for nu in (None,1,2,4,5):
            d=distribution(bank,nu)
            for ell,h in ((1,1),(3,2),(4,4)):
                m=3; out=evaluate_fixed(bank,5,m,ell,h,nu)
                mass={}
                for y,v in d.items():
                    t=next((t for t in range(ell,6) if y[t-ell:t].count(0)>=h),None)
                    mass[t]=mass.get(t,F(0))+v
                self.assertEqual(out['no_alarm'],mass.get(None,F(0)))
                if nu is None:self.assertEqual(out['false_alarm'],1-mass.get(None,F(0)))
                else:
                    self.assertEqual(out['timely'],sum(v for t,v in mass.items() if t is not None and nu<=t<nu+m))
                    self.assertEqual(out['early'],sum(v for t,v in mass.items() if t is not None and t<nu))

    def test_fixed_and_adaptive_same_policy(self):
        bank=self.bank(5)
        for nu in (None,1,2,3):
            self.assertEqual(evaluate_fixed(bank,5,3,3,2,nu),evaluate_adaptive(bank,5,3,3,2,nu,selector='fixed'))

    def test_nonempty_full_support(self):
        bank=self.bank(12);env=envelope(bank);c=choose_certificate(12,5,env,F(1,20))
        self.assertEqual((c.ell,c.h),(4,2))
        self.assertGreater(c.timely_lower,F(95,100))
        fa,r=evaluate_policy(bank,c,env,selector='fixed')
        self.assertGreater(min(v['timely'] for v in r.values()),F(96,100))
        self.assertLessEqual(fa,F(1,20))

    def test_adaptive_envelope_grid(self):
        rng=random.Random(301)
        for _ in range(24):
            bank=tuple(Item(str(i),F(rng.choice((94,96,98)),100),F(rng.choice((10,20,30)),100),F(rng.choice((1,5,15)),100)) for i in range(5))
            env=envelope(bank)
            for method in ('union','exact'):
                c=choose_certificate(4,3,env,F(1,20),method)
                if c:
                    fa,r=evaluate_policy(bank,c,env,f=F(1,5),selector='lookahead')
                    self.assertLessEqual(disjoint_window_bound(bank,4,3,F(1,20)),1-min(v['timely'] for v in r.values()))

    def test_pool_and_invalid(self):
        bank=self.bank(4);env=envelope(bank)
        bad=Item('bad',F(1,2),F(1,10),F(1,2))
        self.assertEqual(qualified_pool(bank+(bad,),4,env),bank)
        with self.assertRaises(ValueError):qualified_pool(bank+(bad,),5,env)
        with self.assertRaises(ValueError):qualified_pool(bank+(bank[0],),4,env)
        with self.assertRaises(ValueError):Envelope(F(1,2),F(1,3),F(1,2),F(1,2))
        with self.assertRaises(ValueError):certify(4,3,4,2,env,F(1,20))
        self.assertIsNone(choose_certificate(4,1,env,F(1,10000)))

    def test_boundary_and_monotonicity(self):
        for h in range(1,5):
            self.assertGreaterEqual(reference_power(4,h,Envelope(F(1,10),F(1,10),F(4,5),F(1,10))),reference_power(4,h,Envelope(F(1,10),F(1,10),F(4,5),F(9,10))))
        self.assertEqual(reference_power(3,2,Envelope(F(0),F(0),F(1),F(1))),0)
        self.assertEqual(reference_power(3,1,Envelope(F(0),F(0),F(1),F(1))),1)

    def test_lookahead_really_adaptive(self):
        bank=(Item('A',F(9,10),F(1,5),F(4,5)),Item('B',F(4,5),F(1,4),F(1,10)),Item('C',F(95,100),F(1,2),F(1,10)))
        # policy chooses only from available items; value depends on belief,
        # test the action for two different valid historical beliefs.
        opts=[select(bank,b,F(1,10),2,'lookahead').item_id for b in ((F(1),F(0),F(0)),(F(1,2),F(1,2),F(0)))]
        self.assertTrue(all(x in 'ABC' for x in opts))
        self.assertNotEqual(opts[0],opts[1])

    def test_all_depth_two_adaptive_trees(self):
        from src.model import sequence_probability
        bank=(Item('A',F(98,100),F(1,10),F(1,20)),Item('B',F(97,100),F(1,5),F(1,10)),Item('C',F(96,100),F(3,10),F(1,5)))
        env=envelope(bank);c=certify(2,2,2,1,env,F(1,10),'exact')
        self.assertLessEqual(c.false_alarm_upper,c.alpha)
        for first in bank:
            rest=tuple(i for i in bank if i!=first)
            for i0,i1 in product(rest,repeat=2):
                for nu in (None,1):
                    mass=F(0);alarm=F(0)
                    for y in product((0,1),repeat=2):
                        seq=(first,i1 if y[0] else i0)
                        v=sequence_probability(seq,y,nu)
                        mass+=v
                        if y.count(0)>=1:alarm+=v
                    self.assertEqual(mass,1)
                    if nu is None:self.assertLessEqual(alarm,c.false_alarm_upper)
                    else:self.assertGreaterEqual(alarm,c.timely_lower)

    def test_run_family_matched_false_alarm(self):
        from experiments.t2_achievability_study import separation_example, run_mixture_upper
        v,mix=run_mixture_upper([dict(run=1,fa=F(1,2),mean_timely=F(9,10)),dict(run=2,fa=F(0),mean_timely=F(1,5))],F(1,4))
        self.assertEqual(v,F(11,20))
        self.assertEqual(dict(mix),{1:F(1,2),2:F(1,2)})
        result=separation_example(F(1,20))
        self.assertGreater(result['strict_gap'],F(4,1000))
        self.assertLessEqual(result['scan_fa'],F(1,20))

if __name__=='__main__':unittest.main()
