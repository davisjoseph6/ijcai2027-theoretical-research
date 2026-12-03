"""Synthetic research tools for the proposed coupling lower bound.
No external libraries, application dependencies or deployment operations.
The exact adaptive oracle concerns a known loss immediately before probe 1;
it is not the unknown-onset, globally constrained stopping oracle.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import permutations
from .model import Item, validate, distribution, total_variation
from .mixture import probability


def _bank(items, k):
    bank = tuple(items)
    if any(not isinstance(i, Item) for i in bank):
        raise TypeError('Expected Item objects')
    validate(bank, None)
    if type(k) is not int or not 0 <= k <= len(bank):
        raise ValueError('Require integer 0 <= k <= bank size')
    return bank


def affine(item):
    q = 1 - abs(F(item.p) - F(item.g))
    return q * item.rho, q * (1 - item.rho)


def fixed_bound(items):
    bank = tuple(items)
    _bank(bank, len(bank))
    v = F(1)
    for i in reversed(bank):
        a, b = affine(i)
        v = a + b * v
    return v


def coupling_bound(items, k):
    """Exponential reference: minimizes the common-mass certificate."""
    bank = _bank(items, k)
    @lru_cache(None)
    def dp(rest, steps):
        if steps == 0:
            return F(1)
        return min(a + b * dp(rest[:j] + rest[j+1:], steps-1)
                   for j in range(len(rest))
                   for a, b in [affine(bank[rest[j]])])
    return dp(tuple(range(len(bank))), k)


def polynomial_bound(items, k):
    """Minimize affine composition using ordering + subset DP.
    O(N log N + Nk) arithmetic operations; rational bit cost excluded.
    Returns value and a witnessing fixed sequence of item IDs.
    This optimizes the certificate, not actual detection performance.
    """
    bank = _bank(items, k)
    def key(i):
        a, b = affine(i)
        # b=1 implies a=0 (identity); position immaterial.
        return (a / (1-b) if b != 1 else F(0), i.item_id)
    bank = sorted(bank, key=key)
    n = len(bank)
    table = [[None]*(k+1) for _ in range(n+1)]
    take = [[False]*(k+1) for _ in range(n)]
    for j in range(n+1):
        table[j][0] = F(1)
    for j in range(n-1, -1, -1):
        a, b = affine(bank[j])
        for s in range(1, min(k,n-j)+1):
            v = a + b * table[j+1][s-1]
            skip = table[j+1][s]
            if skip is None or v <= skip:
                table[j][s] = v
                take[j][s] = True
            else:
                table[j][s] = skip
    seq=[]; left=k
    for j in range(n):
        if left and take[j][left]:
            seq.append(bank[j].item_id); left-=1
    assert left == 0
    return table[0][k], tuple(seq)


def exact_adaptive_overlap(items, k, *, null_weight=F(1)):
    """Exact min sum min(w*P0(history), P1(history)) over adaptive trees.
    A forced loss occurs just before the first probe. Known probabilities,
    common nonanticipating policy, at most one loss, no item reuse.
    Full k-step observation; early stopping cannot improve TV since padding
    and ignoring future data reproduces the stopped decision. Randomizing
    probe choices cannot reduce the optimum when the random seed is observed.
    w=1 gives 1 - max TV. w>=0 supports weighted-overlap experiments.
    """
    bank = _bank(items,k)
    if isinstance(null_weight,bool) or not isinstance(null_weight,(int,F)) or null_weight<0:
        raise ValueError('Expected nonnegative rational null weight')
    @lru_cache(None)
    def dp(rest, steps, a, u, r):
        if steps == 0:
            return min(a,u+r)
        # If both alternatives now emit identically, further probing adds no separation.
        if u == 0:
            return min(a,r)
        values=[]
        for j,index in enumerate(rest):
            i=bank[index]; next_rest=rest[:j]+rest[j+1:]
            value=F(0)
            for y in (0,1):
                x=F(i.p) if y else 1-F(i.p)
                z=F(i.g) if y else 1-F(i.g)
                value += dp(next_rest,steps-1,a*x,u*z*(1-i.rho),r*x+u*z*i.rho)
            values.append(value)
        return min(values)
    return dp(tuple(range(len(bank))),k,F(null_weight),F(1),F(0))


def best_fixed_overlap(items,k):
    bank=_bank(items,k)
    return min(1-total_variation(distribution(seq), distribution(seq,nu=1))
               for seq in permutations(bank,k))


def miss_lower_bound(items,k,alpha):
    return max(F(0),polynomial_bound(items,k)[0]-probability(alpha))


def disjoint_window_bound(items,K,m,alpha):
    """Worst-onset failure lower bound, choosing floor(K/m) disjoint windows.
    This uses full-bank B as a uniform lower bound for all remaining banks.
    Not a claim that the bound is sharp or that a policy attains it.
    """
    bank=_bank(items,K)
    if type(m) is not int or not 1<=m<=K:
        raise ValueError('Require 1 <= m <= K')
    j=K//m
    return max(F(0),polynomial_bound(bank,m)[0]-probability(alpha)/j)


def main():
    bank=tuple(Item(str(i),F(9,10),F(1,5),F(1,2)) for i in range(6))
    alpha=F(1,20)
    b,seq=polynomial_bound(bank,2)
    assert b==F(39,200)
    assert b==coupling_bound(bank,2)
    oracle=exact_adaptive_overlap(bank[:2],2)
    assert oracle==F(3,10)
    print('Coupling lower bound B:',b)
    print('Exact minimum adaptive overlap:',oracle)
    print('One-window failure lower bound:',miss_lower_bound(bank,2,alpha))
    print('Three disjoint windows: worst-onset failure lower bound:',disjoint_window_bound(bank,6,2,alpha))
    tight=(Item('x',F(1),F(1,5),F(1,2)),Item('y',F(1),F(1,5),F(1,2)))
    assert coupling_bound(tight,2)==exact_adaptive_overlap(tight,2)==F(3,25)
    print('Boundary tightness example:',F(3,25))
    # Full-support, known-onset, equal-prior separation, not T3 at matched alpha.
    hetero=(Item('A',F(3,10),F(1,10),F(3,5)),
            Item('B',F(9,10),F(3,5),F(3,5)),
            Item('C',F(3,5),F(3,10),F(1,5)))
    assert exact_adaptive_overlap(hetero,2)==F(159,250)
    assert best_fixed_overlap(hetero,2)==F(329,500)
    print('Heterogeneous bank: adaptive / fixed overlap:',F(159,250),F(329,500))
    w=F(44,9)
    weighted=exact_adaptive_overlap(bank[:2],2,null_weight=w)-w*alpha
    assert weighted==F(4,9)
    print('Weighted known-onset failure certificate:',weighted)
    print('PASS: coupling, affine DP and adaptive overlap benchmarks')

if __name__=='__main__':
    main()
