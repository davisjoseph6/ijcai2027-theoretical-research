"""Private AI-assisted theory reference. Exact m=2 reduction; no quiz code."""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import permutations, product
from random import Random
import argparse
import json
from pathlib import Path


@dataclass(frozen=True)
class Item:
    p: F
    g: F
    rho: F

    def __post_init__(self):
        if not (0 < self.p < 1 and 0 <= self.g <= 1 and 0 <= self.rho <= 1):
            raise ValueError('invalid item')

    def mass(self, y, mastered):
        v = self.p if mastered else self.g
        return v if y else 1-v

    def favorable(self):
        return max((0, 1), key=lambda y: (self.mass(y, False)/self.mass(y, True), self.mass(y, True)))

    def z(self):
        y = self.favorable()
        return self.mass(y, False)/self.mass(y, True)


@dataclass(frozen=True)
class Pair:
    i: int
    k: int
    a: F
    b: F
    q: F


def make_pair(items, i, k, z=None):
    if i == k:
        raise ValueError('repeated item')
    u, v = items[i], items[k]
    zi, zk = (u.z(), v.z()) if z is None else (z[i], z[k])
    return Pair(i, k, zi*(u.rho+(1-u.rho)*zk), zk,
                u.mass(u.favorable(), True)*v.mass(v.favorable(), True))


def reduce_pairs(items):
    """At most two dominating pair types in O(N) rational operations."""
    if len(items) < 2:
        raise ValueError('need two items')
    z = [i.z() for i in items]
    h = max(range(len(z)), key=z.__getitem__)
    r = max((i for i in range(len(z)) if i != h), key=z.__getitem__)
    # First item h: best available final item r.
    a = make_pair(items, h, r, z)
    # First item not h: final item h dominates every other choice.
    i = max((i for i in range(len(z)) if i != h),
            key=lambda i: z[i]*(items[i].rho+(1-items[i].rho)*z[h]))
    b = make_pair(items, i, h, z)
    return a, b


def matrix(pairs, J):
    # One column for each (start j, pair). Last column may be truncated.
    return [(j, p, tuple(p.a if r == j else p.b if r == j+1 else F(0)
                         for r in range(J)))
            for j in range(J) for p in pairs]


def packing_simplex(cols, J):
    """Solve max sum y, A^T y <= 1, y>=0; exact Bland simplex.
    This verifier is not itself a polynomial-time LP algorithm.
    """
    n = len(cols)
    rows = [list(c) + [F(i == k) for k in range(n)] + [F(1)]
            for i, (_, _, c) in enumerate(cols)]
    obj = [F(-1)]*J + [F(0)]*(n+1)
    rows.append(obj)
    basic = list(range(J, J+n))
    pivots = 0
    while True:
        entering = next((k for k, v in enumerate(rows[-1][:-1]) if v < 0), None)
        if entering is None:
            break
        candidates = [(row[-1]/row[entering], basic[i], i)
                      for i, row in enumerate(rows[:-1]) if row[entering] > 0]
        if not candidates:
            raise RuntimeError('unbounded')
        _, _, r = min(candidates)
        pivot = rows[r][entering]
        rows[r] = [v/pivot for v in rows[r]]
        for i in range(n+1):
            if i != r and rows[i][entering]:
                scale = rows[i][entering]
                rows[i] = [v-scale*w for v,w in zip(rows[i], rows[r])]
        basic[r] = entering
        pivots += 1
        if pivots > 10000:
            raise RuntimeError('pivot limit exceeded')
    y = [F(0)]*J
    for i,k in enumerate(basic):
        if k < J:
            y[k] = rows[i][-1]
    x = rows[-1][J:J+n]
    Z = sum(x, F(0))
    verify(cols, J, x, y, Z)
    return x, y, Z, pivots


def verify(cols, J, x, y, Z):
    assert len(x) == len(cols) and len(y) == J
    assert min(x) >= 0 and min(y) >= 0 and Z > 0
    assert sum(x, F(0)) == sum(y, F(0)) == Z
    assert all(sum((u*c[r] for u,(_,_,c) in zip(x,cols)), F(0)) >= 1 for r in range(J))
    assert all(sum((v*w for v,w in zip(c,y)), F(0)) <= 1 for _,_,c in cols)


def path_mass(items, ids, answers, nu=None):
    """Independent latent-mass recursion, no favorable-map computation."""
    M,U = F(1),F(0)
    for t,(i,a) in enumerate(zip(ids, answers),1):
        item = items[i]
        if t == nu:
            M,U = F(0),M+U
        pm = M*item.mass(a,True)
        pu = U*item.mass(a,False)
        M,U = pm+pu*item.rho, pu*(1-item.rho)
    return M+U


def check_paths(items,K,y):
    """Check every complete observed alarm history, including short ones."""
    J=K-1
    count=0
    for t in range(1,K+1):
        for ids in permutations(range(len(items)),t):
            for ans in product((0,1),repeat=t):
                q=path_mass(items,ids,ans)
                score=sum((y[nu-1]*path_mass(items,ids,ans,nu)/q
                           for nu in range(max(1,t-1),min(J,t)+1)),F(0))
                assert score <= 1
                count+=1
    return count


def check_mixture(items, K, cols, x, Z):
    """Realize the optimum at a sufficient positive alpha0; direct laws."""
    weights=[v/Z for v in x]
    alpha0=1/sum((w/p.q for w,(_,p,_) in zip(weights,cols)),F(0))
    masses=[alpha0*w/p.q for w,(_,p,_) in zip(weights,cols)]
    assert sum(masses,F(0)) == 1
    b=[F(0)]*(K-1)
    a=F(0)
    for mass,(j,p,c) in zip(masses,cols):
        if not mass: continue
        ids=(p.i,p.k)
        ans=tuple(items[i].favorable() for i in ids)
        q=path_mass(items,ids,ans)
        assert q == p.q
        a+=mass*q
        # Ignore j filler responses; these precede any compatible onset.
        for r in range(j,min(K-1,j+2)):
            actual=path_mass(items,ids,ans,r-j+1)
            assert actual == q*c[r]
            b[r]+=mass*actual
    assert a==alpha0 and min(b)==alpha0/Z and all(v<=1 for v in b)
    return alpha0


def evaluate(items,K,full=False,paths=False):
    assert 2<=K<=len(items)
    J=K-1
    pairs=reduce_pairs(items)
    cols=matrix(pairs,J)
    x,y,Z,pivots=packing_simplex(cols,J)
    alpha0=check_mixture(items,K,cols,x,Z)
    npaths=check_paths(items,K,y) if paths else 0
    if full:
        all_pairs=[make_pair(items,i,k) for i,k in permutations(range(len(items)),2)]
        assert all(any(p.a>=q.a and p.b>=q.b for p in pairs) for q in all_pairs)
        full_cols=matrix(all_pairs,J)
        _,_,Z_full,_=packing_simplex(full_cols,J)
        assert Z_full==Z
        # Independent check of the reduced dual on all original columns.
        assert all(sum((a*b for a,b in zip(c,y)),F(0)) <= 1 for _,_,c in full_cols)
    return {'N':len(items),'K':K,'slope':str(1/Z),'alpha0':str(alpha0),
            'full_pair_columns':J*len(items)*(len(items)-1),'reduced_columns':len(cols),
            'full_lp_checked':full,'all_paths_checked':npaths,'pivots':pivots,
            'nonmonotone_selected':any(p.a<p.b and w>0 for w,(_,p,_) in zip(x,cols)),
            'pairs':[[p.i,p.k,str(p.a),str(p.b)] for p in pairs]}


def random_bank(rng,n):
    return [Item(F(rng.randrange(1,10),10),F(rng.randrange(0,11),10),
                 F(rng.randrange(0,11),10)) for _ in range(n)]


def run(seed,banks,output):
    rng=Random(seed)
    # Nonmonotone type is necessary: certain restoration, highest z=9.
    witness=[Item(F(9,10),F(1,10),F(1)),Item(F(3,5),F(1,5),F(1)),Item(F(1,2),F(1,2),F(1))]
    row=evaluate(witness,3,full=True,paths=True)
    assert row['slope']=='11/2' and row['nonmonotone_selected']
    mono=[p for i,k in permutations(range(len(witness)),2)
          if (p:=make_pair(witness,i,k)).a>=p.b]
    _,_,Zmono,_=packing_simplex(matrix(mono,2),2)
    assert 1/Zmono==F(81,16)<F(11,2)
    print('Nonmonotone witness: slope',row['slope'],'monotone-only',1/Zmono,'alpha0',row['alpha0'])
    rows=[row]
    # No-information, ties and boundary restoration cases.
    for rho in [F(0),F(1,2),F(1)]:
        items=[Item(F(1,2),F(1,2),rho)]*4
        r=evaluate(items,4,full=True,paths=True)
        assert r['slope']=='1/2'
        rows.append(r)
    for j in range(banks):
        n=rng.randrange(2,7); K=rng.randrange(2,n+1)
        rows.append(evaluate(random_bank(rng,n),K,full=True,paths=n<=5))
    for n,K in [(50,10),(200,20),(2000,25),(10000,25)]:
        rows.append(evaluate(random_bank(rng,n),K))
        print('Scale:',n,K,'pair columns',rows[-1]['full_pair_columns'],'->',rows[-1]['reduced_columns'])
    summary={'seed':seed,'random_small_banks':banks,'total_cases':len(rows),
             'exact_full_lp_comparisons':sum(r['full_lp_checked'] for r in rows),
             'full_path_cases':sum(r['all_paths_checked']>0 for r in rows),
             'full_alarm_paths_checked':sum(r['all_paths_checked'] for r in rows),
             'nonmonotone_used_cases':sum(r['nonmonotone_selected'] for r in rows),
             'max_N':max(r['N'] for r in rows),'all_certificates_pass':True}
    output.mkdir(parents=True,exist_ok=False)
    (output/'cases.json').write_text(json.dumps(rows,indent=2)+'\n')
    (output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2)); print('PASS: all exact certificates')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run without -O: assertions enforce the certificates')
    p=argparse.ArgumentParser(); p.add_argument('--seed',type=int,default=20261203); p.add_argument('--banks',type=int,default=48); p.add_argument('--output',type=Path,required=True)
    args=p.parse_args(); run(args.seed,args.banks,args.output)
