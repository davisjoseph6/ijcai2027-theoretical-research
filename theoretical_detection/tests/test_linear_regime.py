import unittest
from fractions import Fraction as F
from src.model import Item
from src.constrained_oracle import Problem, evaluate, optimize, verify
from src.low_alpha import optimize_slope
from src.linear_regime import endpoint, verify_endpoint, supporting_line, power_upper, face_price, fixed_check


def bank(params):
    return tuple(Item(str(i),*map(F,x)) for i,x in enumerate(params))


def all_trees(rest,k,root=True):
    yield 'quit'
    if not root: yield 'alarm'
    if k:
        for i in rest:
            sub=list(all_trees(tuple(j for j in rest if i!=j),k-1,False))
            for l in sub:
                for r in sub: yield (i,l,r)


class LinearRegimeTests(unittest.TestCase):
    def solve(self,b,K,m,mode='adaptive'):
        p=Problem(b,K,m,F(1)); _,w,e,c=optimize_slope(b,K,m)
        r=endpoint(p,w,e,mode);self.assertTrue(verify_endpoint(p,w,e,r));self.assertTrue(r['exact'])
        l=supporting_line(p,w,e,r);return p,c,r,l

    def test_witness(self):
        b=bank([('0.6','0.1','0.1'),('0.9','0.1','0.6'),('0.9','0.2','0.1')])
        for mode in ('adaptive','fixed'):
            p,c,r,l=self.solve(b,3,2,mode)
            self.assertEqual(r['lower'],F(1,100));self.assertEqual(c['lower'],F(107584,3055))
            self.assertLess(power_upper(F(1,50),c['lower'],l),F(1,50)*c['lower'])

    def test_known_onset(self):
        b=bank([('0.9','0.2','0.5')]*2)
        p,c,r,l=self.solve(b,2,2)
        self.assertEqual(r['lower'],F(1,100));self.assertEqual(c['lower'],36)

    def test_homogeneous_one_step(self):
        b=bank([('0.8','0.2','0.5')]*4)
        p,c,r,l=self.solve(b,4,1,'fixed')
        self.assertEqual(c['alpha_star'],F(1,5));self.assertEqual(r['lower'],F(1,2))

    def test_unique_best_item(self):
        b=bank([('0.9','0.1','0.5'),('0.8','0.2','0.6'),('0.6','0.4','0.8')])
        p,c,r,l=self.solve(b,3,1)
        self.assertEqual(r['lower'],F(1,10));self.assertEqual(c['lower'],3)

    def test_no_information(self):
        b=bank([('0.8','0.8','0.5'),('0.6','0.6','0.4')])
        p,c,r,l=self.solve(b,2,1)
        self.assertEqual(c['lower'],F(1,2));self.assertEqual(r['lower'],1)

    def test_pricing_exhaustive(self):
        b=bank([('0.8','0.2','0.5'),('0.8','0.2','0.4'),('0.4','0.8','0.5')]);p=Problem(b,2,1,F(1))
        _,w,e,c=optimize_slope(b,2,1);S=c['lower']
        for mode in ('adaptive','fixed'):
            vals=[evaluate(p,t) for t in all_trees(tuple(range(3)),2) if mode=='adaptive' or fixed_check(t)]
            for mu in ((F(0),F(0)),(F(1,3),F(2)),(F(2),F(0))):
                brute=max(v[0]+sum(u*(x-S*v[0]) for u,x in zip(mu,v[1:])) for v in vals if sum(u*x for u,x in zip(e,v[1:]))==S*v[0])
                self.assertEqual(face_price(p,S,e,mu,mode)[0],brute)

    def test_full_oracle_checks(self):
        b=bank([('0.7','0.1','0.3'),('0.8','0.3','0.5'),('0.6','0.2','0.1')])
        for mode in ('adaptive','fixed'):
            p,c,r,l=self.solve(b,3,2,mode)
            for a in (r['lower']/2,r['lower'],min(F(1),r['upper']+F(1,50))):
                p=Problem(b,3,2,a);o=optimize(p,mode);verify(p,o)
                self.assertLessEqual(o['lower'],power_upper(a,c['lower'],l))
                if a<=r['lower']: self.assertLessEqual(o['lower'],c['lower']*a);self.assertGreaterEqual(o['upper'],c['lower']*a)
                if a>r['upper']: self.assertLess(power_upper(a,c['lower'],l),c['lower']*a)

    def test_strict_endpoint_separation(self):
        b=bank([('0.7','0.2','0.4'),('0.9','0.1','0.4'),('0.6','0.1','0.6'),('0.7','0.2','0.6')])
        p,c,a,la=self.solve(b,4,2,'adaptive');_,_,f,lf=self.solve(b,4,2,'fixed')
        self.assertEqual(a['lower'],F(129559,2961000));self.assertEqual(f['upper'],F(388677,11122600))
        self.assertGreater(a['lower'],f['upper'])
        self.assertLess(power_upper(a['lower'],c['lower'],lf),a['lower']*c['lower'])

    def test_tampering(self):
        b=bank([('0.8','0.2','0.5')]*2);p=Problem(b,2,1,F(1));_,w,e,c=optimize_slope(b,2,1);r=endpoint(p,w,e)
        with self.assertRaises(ValueError):verify_endpoint(p,w,e,dict(r,lower=F(0)))

if __name__=='__main__':unittest.main()
