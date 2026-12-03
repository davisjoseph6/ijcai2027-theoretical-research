import unittest
from fractions import Fraction as F
from itertools import product, permutations
from random import Random
from src.model import Item, distribution, total_variation, terminal_test
from src.mixture import detection_metrics, likelihood_ratio
from src.impossibility import (coupling_bound, polynomial_bound, fixed_bound,
    exact_adaptive_overlap, best_fixed_overlap, miss_lower_bound, disjoint_window_bound)


def tree_distributions(bank):
    """Independent explicit depth-2 policy enumeration via fixed path likelihoods."""
    from src.model import sequence_probability
    for first in bank:
        rest=[i for i in bank if i!=first]
        for zero,one in product(rest,repeat=2):
            P={}; Q={}
            for y,z in product((0,1),repeat=2):
                seq=(first,one if y else zero)
                P[y,z]=sequence_probability(seq,(y,z))
                Q[y,z]=sequence_probability(seq,(y,z),nu=1)
            assert sum(P.values())==sum(Q.values())==1
            yield P,Q


class ImpossibilityTests(unittest.TestCase):
    def test_benchmark(self):
        bank=tuple(Item(str(i),F(9,10),F(1,5),F(1,2)) for i in range(6))
        self.assertEqual(coupling_bound(bank,2),F(39,200))
        self.assertEqual(miss_lower_bound(bank,2,F(1,20)),F(29,200))
        self.assertEqual(disjoint_window_bound(bank,6,2,F(1,20)),F(107,600))
        self.assertEqual(exact_adaptive_overlap(bank[:2],2),F(3,10))

    def test_affine_order_dp(self):
        rng=Random(20261203); grid=[F(i,4) for i in range(5)]
        for n in range(1,7):
            for _ in range(20):
                bank=tuple(Item(str(j),*(rng.choice(grid) for _ in range(3))) for j in range(n))
                by_id={i.item_id:i for i in bank}
                for k in range(n+1):
                    value,seq=polynomial_bound(bank,k)
                    self.assertEqual(value,coupling_bound(bank,k))
                    self.assertEqual(value,min(map(fixed_bound,permutations(bank,k))))
                    self.assertEqual(len(set(seq)),k)
                    self.assertEqual(value,fixed_bound(by_id[i] for i in seq))

    def test_adaptive_oracle_independent_trees(self):
        rng=Random(17); grid=[F(i,4) for i in range(5)]
        for _ in range(100):
            bank=tuple(Item(str(j),*(rng.choice(grid) for _ in range(3))) for j in range(3))
            trees=list(tree_distributions(bank))
            actual=min(1-total_variation(P,Q) for P,Q in trees)
            self.assertEqual(exact_adaptive_overlap(bank,2),actual)
            self.assertLessEqual(coupling_bound(bank,2),actual)
            self.assertLessEqual(actual,best_fixed_overlap(bank,2))
            for P,Q in trees:
                for alpha in (F(0),F(1,20),F(1,2)):
                    _,fa,power=terminal_test(P,Q,alpha)
                    self.assertLessEqual(fa,alpha)
                    self.assertGreaterEqual(1-power,miss_lower_bound(bank,2,alpha))

    def test_larger_banks(self):
        rng=Random(21); grid=[F(i,5) for i in range(6)]
        for _ in range(20):
            bank=tuple(Item(str(j),*(rng.choice(grid) for _ in range(3))) for j in range(4))
            for k in (0,1,2,3):
                self.assertLessEqual(coupling_bound(bank,k),exact_adaptive_overlap(bank,k))
                self.assertLessEqual(exact_adaptive_overlap(bank,k),best_fixed_overlap(bank,k))

    def test_disjoint_windows(self):
        rng=Random(42); grid=[F(i,5) for i in range(1,5)]
        for _ in range(20):
            bank=tuple(Item(str(j),*(rng.choice(grid) for _ in range(3))) for j in range(4))
            alpha=F(1,5); fa,metrics=detection_metrics(bank,F(1,5),alpha,m=2)
            self.assertLessEqual(fa,alpha)
            failure=max(1-metrics[nu]['timely'] for nu in (1,3))
            self.assertGreaterEqual(failure,disjoint_window_bound(bank,4,2,alpha))

    def test_adaptive_disjoint_windows(self):
        from src.model import sequence_probability
        rng=Random(81); grid=[F(i,5) for i in range(1,5)]
        for _ in range(20):
            bank=tuple(Item(str(j),*(rng.choice(grid) for _ in range(3))) for j in range(4))
            alpha=F(1,5); K=4
            # Construct a single shared nonanticipating deterministic policy.
            policy={}
            def build(prefix,rest,seq):
                if not rest:return
                i=rng.choice(rest); policy[prefix]=i
                for y in (0,1):build(prefix+(y,),tuple(j for j in rest if j!=i),seq+(i,))
            build((),bank,())
            null=F(0); fail={1:F(1),3:F(1)}; totals={None:F(0),1:F(0),3:F(0)}
            for y in product((0,1),repeat=K):
                seq=tuple(policy[y[:t]] for t in range(K))
                tau=next((t for t in range(1,K+1) if likelihood_ratio(seq[:t],y[:t],K,F(1,5))>=1/alpha),None)
                for nu in totals:
                    p=sequence_probability(seq,y,nu); totals[nu]+=p
                    if nu is None and tau is not None:null+=p
                    if nu is not None and tau is not None and nu<=tau<nu+2:fail[nu]-=p
            self.assertTrue(all(v==1 for v in totals.values()))
            self.assertLessEqual(null,alpha)
            self.assertGreaterEqual(max(fail.values()),disjoint_window_bound(bank,K,2,alpha))

    def test_weighted_certificate(self):
        bank=tuple(Item(str(j),F(9,10),F(1,5),F(1,2)) for j in range(2))
        w=F(44,9); alpha=F(1,20)
        self.assertEqual(exact_adaptive_overlap(bank,2,null_weight=w)-w*alpha,F(4,9))
        for P,Q in tree_distributions(bank):
            self.assertGreaterEqual(sum(min(w*P[y],Q[y]) for y in P),exact_adaptive_overlap(bank,2,null_weight=w))

    def test_strict_adaptive_separation(self):
        bank=(Item('A',F(3,10),F(1,10),F(3,5)),Item('B',F(9,10),F(3,5),F(3,5)),Item('C',F(3,5),F(3,10),F(1,5)))
        self.assertEqual(exact_adaptive_overlap(bank,2),F(159,250))
        self.assertEqual(best_fixed_overlap(bank,2),F(329,500))
        self.assertLess(exact_adaptive_overlap(bank,2),best_fixed_overlap(bank,2))

    def test_tight_boundary(self):
        bank=tuple(Item(str(i),F(1),F(1,5),F(1,2)) for i in range(3))
        for k in range(4):
            self.assertEqual(coupling_bound(bank,k),exact_adaptive_overlap(bank,k))

    def test_edge_cases(self):
        i=Item('a',F(1,2),F(1,2),F(0))
        j=Item('b',F(9,10),F(1,5),F(1))
        self.assertEqual(coupling_bound([],0),1)
        self.assertEqual(polynomial_bound([i,j],2)[0],F(3,10))
        self.assertEqual(exact_adaptive_overlap([i],1),1)
        self.assertEqual(exact_adaptive_overlap([j],1),F(3,10))
        for bank,k in (([i,i],1),([i],2),([i],-1),([i],True)):
            with self.assertRaises(ValueError): polynomial_bound(bank,k)

if __name__=='__main__':unittest.main()
