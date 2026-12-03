import unittest
from fractions import Fraction as F
from itertools import product
from src.model import Item
from src.constrained_oracle import Problem, optimize, evaluate
from src.robust_detection import (Box, bet, WindowBet, all_trees, matrix, verify_lp,
    robust_optimize, box_metrics, scale_to_budget, mixture_metrics)
from src.achievability import choose_certificate, evaluate_fixed


def bank(): return tuple(Item(str(i),F(9,10),F(1,5),F(1,2)) for i in range(2))


class RobustTests(unittest.TestCase):
    def test_bet(self):
        for lo,hi in [(F(1,10),F(3,10)),(F(4,5),F(9,10))]:
            for q in map(lambda i:F(i,20),range(21)):
                for p in (lo,(lo+hi)/2,hi):
                    self.assertLessEqual(p*bet(q,lo,hi,1)+(1-p)*bet(q,lo,hi,0),1)
                if lo<=q<=hi: self.assertEqual((bet(q,lo,hi,0),bet(q,lo,hi,1)),(1,1))
    def test_multiaffinity(self):
        b=Box.radius(bank(),F(1,20)); trees=all_trees(2,2)
        corners=tuple(b.vertices()); self.assertEqual(len(corners),64)
        # Midpoint is the uniform multilinear interpolation of corners.
        for t in trees:
            vals=[evaluate(Problem(v,2,1,F(1)),t) for v in corners]
            avg=tuple(sum(v[j] for v in vals)/len(vals) for j in range(3))
            self.assertEqual(avg,evaluate(Problem(b.center,2,1,F(1)),t))
    def test_arbitrary_interior(self):
        b=Box.radius(bank(),F(1,20)); r=robust_optimize(b,2,1,F(1,20)); bounds=box_metrics(b,2,1,r['mixture'])
        for q in (F(1,7),F(2,3),F(4,5)):
            items=tuple(Item(i.item_id,*(lo+q*(hi-lo) for lo,hi in row)) for i,row in zip(b.center,b.intervals))
            v=mixture_metrics(Problem(items,2,1,F(1)),r['mixture'])
            self.assertLessEqual(v[0],bounds[0]); self.assertTrue(all(x>=y for x,y in zip(v[1:],bounds[1:])))
    def test_robust_benchmark(self):
        b=Box.radius(bank(),F(1,20)); a=F(1,20); r=robust_optimize(b,2,2,a)
        self.assertEqual((r['lower'],r['upper'],r['risk']),(F(32,85),F(32,85),a))
        p=Problem(b.center,2,2,a); n=optimize(p); v=box_metrics(b,2,2,n['mixture'])
        self.assertEqual(v,(F(19,240),F(233,480)))
        mix=scale_to_budget(n['mixture'],v[0],a)
        w=box_metrics(b,2,2,mix); self.assertEqual(w[0],a); self.assertGreater(r['lower'],min(w[1:]))
    def test_zero_radius(self):
        b=Box.radius(bank(),F(0)); a=F(1,20)
        for m in (1,2):
            r=robust_optimize(b,2,m,a); n=optimize(Problem(b.center,2,m,a))
            self.assertLessEqual(r['lower'],n['upper']); self.assertGreaterEqual(r['upper'],n['lower'])
            self.assertEqual(r['gap'],0)
    def test_e_detector(self):
        b=Box.radius(bank(),F(1,20)); a=F(1,20)
        for m in (1,2):
            for selector in ('fixed','adaptive','low_restore'):
                tree=WindowBet(b,2,m,a).tree(selector)
                self.assertLessEqual(box_metrics(b,2,m,((F(1),tree),))[0],a)
        # Nontrivial safe bet under a narrower box.
        b=Box.radius(bank(),F(1,100)); t=WindowBet(b,2,2,a).tree()
        v=box_metrics(b,2,2,((F(1),t),)); self.assertGreater(v[1],0); self.assertLessEqual(v[0],a)
    def test_scan_envelope(self):
        b=Box.radius(tuple(Item(str(i),F(97,100),F(1,10),F(1,50)) for i in range(12)),F(1,100))
        c=choose_certificate(12,5,b.envelope(),F(1,20),'exact'); self.assertIsNotNone(c)
        self.assertLessEqual(c.false_alarm_upper,F(1,20)); self.assertGreater(c.timely_lower,F(9,10))
    def test_invalid(self):
        with self.assertRaises(ValueError): Box.radius(bank(),F(1,5))
        with self.assertRaises(ValueError): all_trees(4,2)
        with self.assertRaises(ValueError): bet(F(1,2),F(0),F(1),1)
        b=Box.radius(bank(),F(0)); t,A,B=matrix(b,2,2,'adaptive'); r=robust_optimize(b,2,2,F(1,20))
        with self.assertRaises(ValueError): verify_lp(t,A,B,F(1,20),r['weights'],r['lam'],tuple(F(0) for _ in B))
