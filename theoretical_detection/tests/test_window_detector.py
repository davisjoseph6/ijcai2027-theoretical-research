import unittest
from fractions import Fraction as F
from itertools import product
from random import Random
from src.model import Item,sequence_probability,terminal_test
from src.window_detector import Window,garbling,reference_laws,roc_bound
from src.constrained_oracle import Problem,optimize


def bank(rows):
    return tuple(Item(str(i),*(F(x) for x in row)) for i,row in enumerate(rows))


def exhaustive(w,threshold,nu=None):
    # Independent full path enumeration, original model probability.
    a=F(0)
    for ys in product((0,1),repeat=w.K):
        seq=[]; suffix=(); alarm=None
        for t,y in enumerate(ys,1):
            i=w.pick(t,ys[t-2] if t>1 else None); seq.append(w.items[i]); suffix=(suffix+((i,y),))[-w.m:]
            if alarm is None and threshold is not None and w.score(t,suffix)>=threshold: alarm=t
        if alarm is not None and (nu is None or nu<=alarm<nu+w.m):
            a+=sequence_probability(seq,ys,nu)
    return a

class WindowTests(unittest.TestCase):
    def test_garbling(self):
        items=bank([('0.8','0.2','0.1'),('0.1','0.7','0.6'),('0.4','0.4','0.2'),('0.2','0.9','0.3')])
        p,g,r,ks=garbling(items)
        for i,(a,b) in zip(items,ks):
            self.assertTrue(0<=a<=1 and 0<=b<=1)
            self.assertEqual((1-p)*a+p*b,i.p); self.assertEqual((1-g)*a+g*b,i.g)
        self.assertEqual(r,F(1,10))
    def test_reference(self):
        for r in (0,F(1,2),1):
            items=bank([(F(9,10),F(1,5),r)]*3); P,Q=reference_laws(items,3)
            self.assertEqual(sum(P.values()),1);self.assertEqual(sum(Q.values()),1)
            if r==1: self.assertEqual(roc_bound(items,3,3,F(1,20)),F(2,5))
        items=bank([(F(1,2),F(1,2),F(1,2))]*4)
        self.assertEqual(roc_bound(items,4,2,F(1,20)),F(1,40))
    def test_full_path_dp(self):
        items=bank([('0.9','0.2','0.8'),('0.7','0.1','0.2'),('0.6','0.1','0.1'),('0.95','0.5','0.1'),('0.8','0.3','0.4'),('0.7','0.2','0.2')])
        for selector in ('aware','gap','low_restore','fixed'):
            for kind in ('restorative','persistent','count','run'):
                w=Window(items,3,2,selector,kind)
                for th in w.levels()+(None,):
                    for nu in (None,1,2): self.assertEqual(w.metrics_one(th,nu),exhaustive(w,th,nu))
                self.assertEqual(w.calibrate(F(1,20))['metrics'][0],F(1,20))
    def test_actual_adaptation(self):
        # Same slot, distinct choices when previous response changes.
        items=bank([('0.8','0.1','0.2'),('0.99','0.5','0.9'),('0.8','0.1','0.2'),('0.8','0.1','0.01')])
        w=Window(items,2,2)
        self.assertNotEqual(w.pick(2,0),w.pick(2,1))
        self.assertTrue(set(w.pools[0]).isdisjoint(w.pools[1]))
    def test_suffix_lr(self):
        items=bank([('0.9','0.2','0.3'),('0.7','0.1','0.2'),('0.8','0.3','0.4')]); w=Window(items,3,2)
        for ys in product((0,1),repeat=3):
            for t in (1,2,3):
                seq=items[max(0,t-2):t]; y=ys[max(0,t-2):t]; suf=tuple(zip(range(max(0,t-2),t),y))
                expected=max(sequence_probability(items[:t],ys[:t],nu)/sequence_probability(items[:t],ys[:t],None) for nu in range(max(1,t-1),min(t,2)+1))
                self.assertEqual(w.score(t,suf),expected)
    def test_upper_vs_global_oracle(self):
        rng=Random(72)
        for j in range(12):
            items=bank([(F(rng.randrange(1,10),10),F(rng.randrange(1,10),10),F(rng.randrange(0,11),10)) for i in range(3)])
            K=3;m=1+j%3;a=F(1,20)
            p=Problem(items,K,m,a); r=optimize(p)
            self.assertLessEqual(r['lower'],roc_bound(items,K,m,a))
            self.assertLessEqual(min(Window(items,K,m).calibrate(a)['metrics'][1:]),r['upper'])
    def test_calibration_endpoints(self):
        items=bank([('0.9','0.2','0.3')]*4);w=Window(items,4,2)
        for a in (F(0),F(1,100),F(1,20),F(1)):
            r=w.calibrate(a); self.assertEqual(r['metrics'][0],a)
            self.assertEqual(sum(x for x,t in r['mixture']),1)
    def test_online_execution(self):
        items=bank([('0.9','0.2','0.3')]*4);w=Window(items,4,2)
        t,h=w.run(((F(1),F(0)),),lambda item: 0,Random(1))
        self.assertEqual((t,len(h)),(1,1))
        self.assertEqual(w.run(((F(1),None),),lambda item: self.fail('unexpected probe'),Random(1)),(None,()))
        with self.assertRaises(ValueError):w.run(((F(1),F(0)),),lambda item: True,Random(1))
    def test_strict_bound(self):
        items=bank([('0.9','0.2','0.5')]*12)
        self.assertEqual(roc_bound(items,12,3,F(1,20)),F(51,125))
        self.assertLess(roc_bound(items,12,3,F(1,20)),F(3333,4000))

if __name__=='__main__': unittest.main()
