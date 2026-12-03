import unittest
from fractions import Fraction as F
from itertools import product
from src.model import Item, sequence_probability
from src.constrained_oracle import Problem, evaluate, price, optimize, verify, QUIT, ALARM
from src.impossibility import disjoint_window_bound, exact_adaptive_overlap


def bank():
    return (Item('0',F(4,5),F(2,5),F(3,10)),Item('1',F(4,5),F(3,10),F(9,10)),Item('2',F(3,5),F(1,10),F(3,10)))


def exhaustive(rest,K,t=0):
    yield QUIT
    if t: yield ALARM
    if t<K:
        for i in rest:
            nxt=tuple(j for j in rest if j!=i)
            for l,r in product(tuple(exhaustive(nxt,K,t+1)),repeat=2): yield (i,l,r)


def independent(p,tree):
    # Use the Phase 1 sequence-probability implementation on alarm paths,
    # rather than the new hidden-mass recursion.
    leaves=[]
    def walk(t,ids,ys):
        if t==ALARM: leaves.append((ids,ys));return
        if t==QUIT:return
        i,l,r=t;walk(l,ids+(i,),ys+(0,));walk(r,ids+(i,),ys+(1,))
    walk(tree,(),())
    return tuple(sum((sequence_probability(tuple(p.items[i] for i in ids),ys,None if nu==0 else nu) for ids,ys in leaves if nu==0 or nu<=len(ys)<nu+p.m),F(0)) for nu in range(p.J+1))

class ConstrainedTests(unittest.TestCase):
    def test_known_onset(self):
        p=Problem(tuple(Item(str(i),F(9,10),F(1,5),F(1,2)) for i in range(2)),2,2,F(1,20));r=optimize(p)
        self.assertTrue(verify(p,r));self.assertEqual((r['lower'],r['upper']),(F(5,9),F(5,9)))
    def test_unknown_onset(self):
        p=Problem(tuple(Item(str(i),F(9,10),F(1,5),F(1,2)) for i in range(2)),2,1,F(1,20));r=optimize(p)
        self.assertTrue(verify(p,r));self.assertEqual((r['lower'],r['upper']),(F(1,5),F(1,5)))
    def test_exhaustive_price_and_masses(self):
        for m in (1,2):
            p=Problem(bank(),2,m,F(1,20)); trees=tuple(exhaustive((0,1,2),2));v=[independent(p,t) for t in trees]
            for t,x in zip(trees,v):self.assertEqual(evaluate(p,t),x)
            for lam in (F(0),F(1),F(7,3),F(10)):
                eta=(F(1,p.J),)*p.J
                self.assertEqual(price(p,lam,eta)[0],max(sum(a*b for a,b in zip(eta,x[1:]))-lam*x[0] for x in v))
    def test_strict_separation(self):
        p=Problem(bank(),3,2,F(1,20));a=optimize(p);b=optimize(p,'fixed')
        self.assertTrue(verify(p,a));self.assertTrue(verify(p,b));self.assertEqual(a['lower'],a['upper']);self.assertEqual(b['lower'],b['upper']);self.assertEqual(a['lower'],F(16797,66560));self.assertEqual(b['upper'],F(10263,41600));self.assertGreater(a['lower'],b['upper'])
    def test_no_information(self):
        p=Problem(tuple(Item(str(i),F(1,2),F(1,2),F(1,3)) for i in range(3)),3,1,F(3,10));r=optimize(p);self.assertEqual((r['lower'],r['upper']),(F(1,10),F(1,10)));verify(p,r)
    def test_boundary_alpha(self):
        for alpha in (F(0),F(1)):
            p=Problem(bank(),2,1,alpha);r=optimize(p);verify(p,r)
            if alpha==0:self.assertEqual(r['upper'],0)
        p=Problem((Item('a',F(1),F(0),F(1)),),1,1,F(0));r=optimize(p);self.assertEqual(r['lower'],1);verify(p,r)
    def test_T1_bounds(self):
        p=Problem(bank(),3,2,F(1,20));r=optimize(p);self.assertLessEqual(r['upper'],1-disjoint_window_bound(p.items,p.K,p.m,p.alpha))
        for w in (F(1),F(2),F(4)):
            self.assertLessEqual(r['upper'],1-max(F(0),exact_adaptive_overlap(p.items,p.m,null_weight=w)-w*p.alpha/(p.K//p.m)))
    def test_invalid_tree(self):
        p=Problem(bank(),2,1,F(1,20))
        for t in (ALARM,(0,(0,ALARM,QUIT),QUIT)):
            with self.assertRaises(ValueError):evaluate(p,t)
    def test_fixed_class(self):
        p=Problem(bank(),3,2,F(1,20));r=optimize(p,'fixed');verify(p,r)
        self.assertTrue(r['exact'])
if __name__=='__main__':unittest.main()
