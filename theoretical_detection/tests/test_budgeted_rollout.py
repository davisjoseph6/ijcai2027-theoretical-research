import random,unittest
from fractions import Fraction as F
from src.model import Item
from src.budgeted_rollout import Planner,Point,hull,budget_point,likelihood_cap,upper_bound,sharp_block_witness
from src.constrained_oracle import Problem,optimize,price
from src.achievability import evaluate_fixed


def bank(params):
    return tuple(Item(str(i),F(p,10),F(g,10),F(r,10)) for i,(p,g,r) in enumerate(params))


def independent(planner,nu):
    """Direct forced-onset hidden-state tree, not LR-weighted null traversal."""
    def rec(state,plan,a,u):
        t=state[0]; out=F(0)
        for w,node in planner.actions(state,planner.improve(state,plan)):
            if node[0]=='quit': continue
            if node[0]=='wait':
                if nu is None or nu<=t<nu+planner.m: out+=w*(a+u)
                continue
            i,l,r=node[1:]; item=planner.items[i]; A,U=(F(0),a+u) if t+1==nu else (a,u)
            for y,child in ((0,l),(1,r)):
                x=item.p if y else 1-item.p; z=item.g if y else 1-item.g
                _,s=planner.advance(state,i,y)
                out+=w*rec(s,child,A*x+U*z*item.rho,U*z*(1-item.rho))
        return out
    return rec(planner.initial,planner.root().plan,F(1),F(0))

class RolloutTests(unittest.TestCase):
    def test_hull(self):
        pts=[Point(F(0),F(0),('a',)),Point(F(1,2),F(3,4),('b',)),Point(F(1,4),F(1,4),('c',)),Point(F(1),F(1),('d',))]
        h=hull(pts);self.assertEqual([x.cost for x in h],[0,F(1,2),1]);self.assertEqual(budget_point(h,F(1,4)).reward,F(3,8))
    def test_independent_laws(self):
        b=bank(((6,1,1),(9,1,6),(9,2,1)))
        for seed in ('local','blind','scan'):
            for pareto in (False,True):
                p=Planner(b,3,2,F(1,20),seed=seed,pareto=pareto,selector='all')
                self.assertEqual(p.exact(),tuple(independent(p,n) for n in (None,1,2)))
    def test_full_depth_scalar_optimal(self):
        # Maximize uniform-onset average, not minimax. Compare exact support
        # values of local hull against unrestricted Phase 5 Bellman pricing.
        b=bank(((7,2,3),(8,1,6),(9,3,1)))
        for m in (1,2):
            p=Planner(b,2,m,F(1,20),selector='all',depth=2); problem=Problem(b,2,m,F(1,20))
            for lam in (F(0),F(1),F(3),F(10),F(20)):
                local=max(v.reward-lam*v.cost for v in p.frontier(p.initial,2))
                self.assertEqual(local,price(problem,lam,p.eta)[0])
    def test_root_preservation(self):
        rng=random.Random(137)
        for _ in range(10):
            b=bank(tuple((rng.randrange(5,10),rng.randrange(1,5),rng.randrange(1,10)) for i in range(4)))
            p=Planner(b,4,2,F(1,20),selector='all');v=p.exact();root=p.vector(p.initial,p.root().plan)
            self.assertLessEqual(v[0],root[0]);self.assertGreaterEqual(sum(v[1:]),sum(root[1:]))
            q=Planner(b,4,2,F(1,20),seed='blind',pareto=True)
            z=q.exact();self.assertGreaterEqual(min(z[1:]),F(1,40))
    def test_scan_preservation(self):
        b=tuple(Item(str(i),F(97,100),F(1,10),F(1,50)) for i in range(6))
        p=Planner(b,6,3,F(1,20),seed='scan',pareto=True);c=p.scan_certificate;self.assertIsNotNone(c)
        v=p.exact();self.assertLessEqual(v[0],F(1,20))
        base=[evaluate_fixed(b,6,3,c.ell,c.h,n)['timely'] for n in range(1,5)]
        self.assertTrue(all(x>=y for x,y in zip(v[1:],base)))
        self.assertGreaterEqual(min(v[1:]),c.timely_lower)
    def test_no_replan_exact_vector(self):
        b=bank(((6,1,1),(9,1,6),(9,2,1),(8,2,5)))
        for seed in ('local','blind'):
            p=Planner(b,4,2,F(1,20),seed=seed,replan=False)
            self.assertEqual(p.exact(),p.vector(p.initial,p.root().plan))
    def test_caps_and_oracle(self):
        rng=random.Random(71)
        for _ in range(10):
            b=bank(tuple((rng.randrange(1,10),rng.randrange(1,10),rng.randrange(0,11)) for i in range(3)))
            for m in (1,2,3):
                p=Problem(b,3,m,F(1,20));o=optimize(p);u=upper_bound(b,3,m,p.alpha)
                self.assertLessEqual(o['lower'],u)
                q=Planner(b,3,m,p.alpha,selector='all');v=q.exact()
                self.assertLessEqual(min(v[1:]),o['upper'])
                self.assertLessEqual(min(v[1:]),u)
    def test_exact_cap_exhaustive(self):
        from itertools import permutations, product
        from src.model import sequence_probability
        rng=random.Random(425)
        for _ in range(25):
            b=bank(tuple((rng.randrange(1,10),rng.randrange(0,11),rng.randrange(0,11)) for i in range(4)))
            for k in (1,2,3):
                brute=max(sequence_probability(s,y,1)/sequence_probability(s,y) for s in permutations(b,k) for y in product((0,1),repeat=k))
                self.assertEqual(likelihood_cap(b,k),brute)
    def test_lr_cap_restore(self):
        b=bank(((9,1,10),(8,2,10),(7,3,10)))
        self.assertEqual(likelihood_cap(b,3),9)
        self.assertEqual(likelihood_cap(b,1),9)
    def test_sharp_block(self):
        from src.model import distribution
        for K,m,r in ((3,1,F(1,2)),(4,2,F(1)),(5,2,F(1)),(6,3,F(1))):
            b=tuple(Item(str(i),F(9,10),F(1,5),r) for i in range(K));alpha=F(1,1000);w=sharp_block_witness(b,K,m,alpha)
            self.assertIsNotNone(w)
            rates=[]
            for nu in [None]+list(range(1,K-m+2)):
                val=F(0)
                for ys,mass in distribution(b,nu).items():
                    survive=F(1)
                    for end,c in zip(w['block_ends'],w['coins']):
                        if all(y==w['answer'] for y in ys[end-m:end]):
                            if nu is None or nu<=end<nu+m:val+=mass*survive*c
                            survive*=1-c
                rates.append(val)
            self.assertEqual(rates[0],alpha);self.assertEqual(min(rates[1:]),w['worst_timely']);self.assertEqual(upper_bound(b,K,m,alpha),w['upper'])
        self.assertIsNone(sharp_block_witness(b,K,m,F(1,2)))
        reverse=tuple(Item(str(i),F(1,5),F(4,5),F(1)) for i in range(5))
        w=sharp_block_witness(reverse,5,2,F(1,100));self.assertEqual(w['answer'],1)
        q=sharp_block_witness(reverse,5,2,w['alpha_max']);self.assertEqual(q['coins'][-1],1)
        self.assertEqual(q['upper'],upper_bound(reverse,5,2,w['alpha_max']))
    def test_edge(self):
        b=bank(((6,6,5),(6,6,5),(6,6,5)))
        for a in (F(0),F(1,20),F(1)):
            p=Planner(b,3,1,a,seed='blind',pareto=True);v=p.exact()
            self.assertEqual(v[0],a);self.assertEqual(min(v[1:]),a/3)
        with self.assertRaises(ValueError): Planner(bank(((10,2,1),)),1,1,F(1,20))

if __name__=='__main__':unittest.main()
