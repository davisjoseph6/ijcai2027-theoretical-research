from fractions import Fraction as F
from itertools import product
import random, unittest
from src.model import Item
from src.low_alpha import optimize_slope, columns, certificate, Column, policy_mixture
from src.suffix_structure import uniform_certificate, recurrence, full_suffixes, monotone


def bank(params):return tuple(Item(str(i),*map(F,row)) for i,row in enumerate(params))

class SuffixTests(unittest.TestCase):
    def test_sandwich(self):
        rng=random.Random(20261219)
        for _ in range(30):
            items=bank([(F(rng.randint(1,9),10),F(rng.randint(0,10),10),F(rng.randint(0,10),10)) for i in range(4)])
            K=4;m=rng.randint(1,4);b=uniform_certificate(items,K,m)
            cols,w,eta,c=optimize_slope(items,K,m)
            self.assertLessEqual(b['lower'],c['lower']);self.assertLessEqual(c['upper'],b['upper'])
            self.assertEqual(b['lower']/b['upper'],F(K-m+1,K))
            self.assertGreaterEqual(b['alpha0'],__import__('math').prod(b['suffix'].q))
    def test_monotone(self):
        rng=random.Random(20261220)
        for _ in range(30):
            # p>=.8,g<=.2,rho<=.3 ensures z*(1-rho)>=1
            items=bank([(F(rng.randint(8,9),10),F(rng.randint(0,2),10),F(rng.randint(0,3),10)) for i in range(4)])
            K=4;m=rng.randint(1,4);r=recurrence(items,K,m);cols,w,eta,c=optimize_slope(items,K,m)
            self.assertLessEqual(c['lower'],r['slope']);self.assertLessEqual(r['slope'],c['upper'])
            self.assertEqual(max(sum(a*b for a,b in zip(col.ratios,r['eta'])) for col in cols),r['slope'])
    def test_homogeneous(self):
        for p,g,rho in [(F(9,10),F(1,5),F(1,2)),(F(4,5),F(1,5),F(1)),(F(1,2),F(1,2),F(1,3)),(F(1,5),F(4,5),F(0))]:
            items=bank([(p,g,rho)]*8)
            for m in range(1,9):
                r=recurrence(items,8,m);cols,w,eta,c=optimize_slope(items,8,m)
                self.assertEqual(c['gap'],0);self.assertEqual(r['slope'],c['lower']);self.assertEqual(r['count'],1)
    def test_constant(self):
        items=bank([(F(9,10),F(1,5),F(1))]*10)
        for m in range(1,11): self.assertEqual(recurrence(items,10,m)['slope'],F(8,10//m))
    def test_nonmonotone_rejected(self):
        items=bank([(F(1,2),F(1,2),F(1)),(F(9,10),F(1,5),F(0)),(F(9,10),F(1,5),F(0))])
        self.assertTrue(any(not monotone(s) for s in full_suffixes(items,3,2)))
        with self.assertRaises(ValueError):recurrence(items,3,2)
        self.assertGreater(uniform_certificate(items,3,2)['lower'],0)
    def test_same_maps_different_null_mass(self):
        items=bank([(F(4,5),F(3,5),F(1,3)),(F(9,10),F(4,5),F(1,3)),(F(7,10),F(2,5),F(1,3))])
        # all z=2; highest favorable null masses .3 and .2
        r=recurrence(items,3,2);self.assertEqual(r['count'],1);self.assertEqual(set(r['chosen'][0].ids),{0,2})
    def test_uniform_realization(self):
        from src.low_alpha import favorable
        from experiments.verify_core_witnesses_independent import Experiment
        items=bank([(F(4,5),F(1,5),F(1,3)),(F(9,10),F(1,5),F(4,5)),(F(7,10),F(2,5),F(1,2)),(F(3,5),F(1,5),F(0))])
        K=4;m=3;b=uniform_certificate(items,K,m);alpha=b['alpha0']/2;s=b['suffix'];e=Experiment([(i.item_id,i.p,i.g,i.rho) for i in items],K,m)
        mix=[]
        for t,q in enumerate(b['qs'],1):
            seq=s.ids[-min(t,m):];pre=tuple(i for i in range(len(items)) if i not in seq)[:t-len(seq)];tree='alarm'
            for i in reversed(seq):tree=[i,tree,'quit'] if favorable(items[i])[2]==0 else [i,'quit',tree]
            for i in reversed(pre):tree=[i,tree,tree]
            mix.append((alpha/K/q,tree))
        mix.append((1-sum(w for w,t in mix),'quit'))
        a,*powers=e.mixture(mix,'fixed');self.assertEqual(a,alpha);self.assertEqual(powers,[alpha*b['lower']]*(K-m+1))
if __name__=='__main__':unittest.main()
