import unittest
from fractions import Fraction as F
from itertools import product
from src.model import Item, distribution, sequence_probability, terminal_test
from src.mixture import (onset_weights, hazard_masses, mixture_probability,
                         likelihood_ratio, first_crossing, detection_metrics)


class MixtureTests(unittest.TestCase):
    def setUp(self):
        self.items = tuple(Item(str(i), F(9,10), F(1,5), F(1,2)) for i in (1,2))
        self.f = F(1,10)
        self.alpha = F(1,20)

    def test_onset_prior(self):
        self.assertEqual(onset_weights(2, self.f), {1:F(10,19), 2:F(9,19)})
        self.assertEqual(onset_weights(2,self.f,conditional=False), {1:F(1,10),2:F(9,100),None:F(81,100)})
        for K in range(1,9):
            for f in (F(0),F(1,10),F(1,2),F(1)):
                self.assertEqual(sum(onset_weights(K,f,conditional=False).values()),1)
                if f: self.assertEqual(sum(onset_weights(K,f).values()),1)
        with self.assertRaises(ValueError): onset_weights(2,F(0))

    def test_benchmark(self):
        P0=distribution(self.items)
        Q={y:mixture_probability(self.items,y,2,self.f) for y in P0}
        self.assertEqual(list(Q.values()), [F(108,475),F(229,950),F(369,950),F(68,475)])
        _,fa,power=terminal_test(P0,Q,self.alpha)
        self.assertEqual((fa,power),(self.alpha,F(2,5)))

    def test_independent_hazard_recursion(self):
        # Cross-check a forward recursion against explicit loss-time marginalization.
        cases=0
        vals=(F(0),F(1,3),F(2,3),F(1))
        for p,g,r in product(vals, repeat=3):
            bank=(Item('a',p,g,r),Item('b',F(3,4),F(1,4),1-r))
            for f in vals:
                for y in product((0,1),repeat=2):
                    masses=hazard_masses(bank,y,f)
                    q=mixture_probability(bank,y,3,f,conditional=False)
                    self.assertEqual(sum(masses),q)
                    self.assertEqual(masses[0],(1-f)**2*sequence_probability(bank,y))
                    cases+=1
        self.assertEqual(cases,1024)

    def test_prefix_consistency(self):
        for t in range(2):
            for y in product((0,1),repeat=t):
                for conditional in (True,False):
                    parent=mixture_probability(self.items[:t],y,2,self.f,conditional=conditional)
                    children=sum(mixture_probability(self.items[:t+1],y+(z,),2,self.f,conditional=conditional) for z in (0,1))
                    self.assertEqual(parent,children)

    def test_martingale(self):
        bank=self.items+(Item('3',F(3,4),F(1,4),F(1,3)),)
        for f in (F(1,10),F(1,2),F(1)):
            for conditional in (True,False):
                self.assertEqual(likelihood_ratio((),(),3,f,conditional=conditional),1)
                for t in range(3):
                    for y in product((0,1),repeat=t):
                        p=bank[t].p
                        expected=sum((p if z else 1-p)*likelihood_ratio(bank[:t+1],y+(z,),3,f,conditional=conditional) for z in (0,1))
                        self.assertEqual(expected,likelihood_ratio(bank[:t],y,3,f,conditional=conditional))

    def test_sequential_benchmark(self):
        self.assertEqual(first_crossing(self.items,(0,0),self.f,self.alpha),2)
        fa,r=detection_metrics(self.items,self.f,self.alpha,2)
        self.assertEqual(fa,F(1,100))
        self.assertEqual(r[1]['timely'],F(9,25))
        self.assertEqual(r[2]['timely'],F(2,25))
        for row in r.values(): self.assertEqual(sum(row.values()),1)

    def test_false_alarm_grid(self):
        for p,g,r in product((F(1,4),F(1,2),F(3,4)),(F(0),F(1,4),F(3,4)),(F(0),F(1,2),F(1))):
            bank=(Item('a',p,g,r),Item('b',F(4,5),F(1,5),1-r),Item('c',F(3,4),F(1,4),r))
            for f,alpha in product((F(1,10),F(1,2)),(F(1,20),F(1,5))):
                fa,rates=detection_metrics(bank,f,alpha,2)
                self.assertLessEqual(fa,alpha)
                for row in rates.values():self.assertEqual(sum(row.values()),1)

    def test_no_information(self):
        bank=(Item('a',F(1,2),F(1,2),F(0)),Item('b',F(3,4),F(3,4),F(1)))
        for y in product((0,1),repeat=2):self.assertEqual(likelihood_ratio(bank,y,2,self.f),1)

    def test_rejections(self):
        with self.assertRaises(ValueError): likelihood_ratio((Item('a',F(1),F(0),F(0)),),(1,),1,self.f)
        with self.assertRaises(ValueError): mixture_probability(self.items,(0,1),1,self.f)
        with self.assertRaises(ValueError): mixture_probability((self.items[0],)*2,(0,1),2,self.f)
        with self.assertRaises(ValueError): first_crossing(self.items,(0,2),self.f,self.alpha)
        with self.assertRaises(TypeError): onset_weights(2,0.1)


if __name__ == '__main__':
    unittest.main()
