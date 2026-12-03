"""Private AI-assisted Phase 20. Exact low-alpha suffix compression.
No external dependencies or operational quiz imports. Run without -O.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import permutations, product
from heapq import nlargest
from math import factorial, perm
from pathlib import Path
from random import Random
import argparse
import json
from phase19_reference import Item, path_mass, packing_simplex, random_bank

@dataclass(frozen=True)
class Suffix:
    ids: tuple
    c: tuple
    q: F


def parameters(items):
    z = [i.z() for i in items]
    q = [i.mass(i.favorable(), True) for i in items]
    a = [v*i.rho for i,v in zip(items,z)]
    b = [v*(1-i.rho) for i,v in zip(items,z)]
    return a,b,q


def make_suffix(ids, pars):
    a,b,q = pars
    value, mass = F(1), F(1)
    c = []
    for i in reversed(ids):
        value = a[i] + b[i]*value
        c.append(value)
        mass *= q[i]
    return Suffix(tuple(ids), tuple(reversed(c)), mass)


def compress(items, m):
    """Right-to-left branching: keep top r maps at each depth."""
    if not 1 <= m <= len(items):
        raise ValueError('invalid window')
    a,b,q = parameters(items)
    leaves = []
    scans = 0
    def visit(ids, c, mass, value, r):
        nonlocal scans
        if r == 0:
            leaves.append(Suffix(ids,c,mass))
            return
        used = set(ids)
        def scores():
            nonlocal scans
            for i in range(len(items)):
                if i not in used:
                    scans += 1
                    yield (a[i]+b[i]*value, -i)
        for v, neg_i in nlargest(r, scores()):
            i = -neg_i
            visit((i,)+ids, (v,)+c, mass*q[i], v, r-1)
    visit((), (), F(1), F(1), m)
    assert len(leaves) == factorial(m)
    unique = {}
    for s in leaves:
        if s.c not in unique or s.q > unique[s.c].q:
            unique[s.c] = s
    return tuple(unique.values()), len(leaves), scans


def column(j, s, J):
    return (j,s,tuple(s.c[r-j] if 0<=r-j<len(s.c) else F(0) for r in range(J)))


def score(j,s,y):
    return sum((u*v for u,v in zip(s.c,y[j:])),F(0))


def solve(suffixes,J):
    """Exact constraint generation; finite, not claimed polynomial-time."""
    initial = max(range(len(suffixes)),key=lambda i:suffixes[i].c[0])
    active = {(j,initial) for j in range(J)}
    rounds = 0
    while True:
        ordered = sorted(active)
        cols = [column(j,suffixes[i],J) for j,i in ordered]
        x,y,Z,_ = packing_simplex(cols,J)
        added = set()
        for j in range(J):
            val,i = max((score(j,s,y),i) for i,s in enumerate(suffixes))
            if val > 1:
                assert (j,i) not in active
                added.add((j,i))
        rounds += 1
        if not added:
            assert all(score(j,s,y)<=1 for j in range(J) for s in suffixes)
            return cols,x,y,Z,rounds
        active.update(added)


def verify_mixture(items,K,m,cols,x,Z):
    J=K-m+1
    w = [v/Z for v in x]
    alpha0 = 1/sum((v/s.q for v,(_,s,_) in zip(w,cols)),F(0))
    mix = [alpha0*v/s.q for v,(_,s,_) in zip(w,cols)]
    assert sum(mix,F(0)) == 1
    a = F(0); b = [F(0)]*J
    for lam,(j,s,c) in zip(mix,cols):
        if not lam: continue
        used=set(s.ids)
        fillers=[]
        for i in range(len(items)):
            if len(fillers)==j: break
            if i not in used: fillers.append(i)
        assert len(fillers)==j and j+m<=K
        ans = tuple(items[i].favorable() for i in s.ids)
        q = path_mass(items,s.ids,ans)
        assert q==s.q
        a += lam*q
        for r in range(j,min(j+m,J)):
            actual=path_mass(items,s.ids,ans,r-j+1)
            assert actual==q*c[r]
            b[r]+=lam*actual
    assert a==alpha0 and min(b)==alpha0/Z and max(b)<=1
    return alpha0


def check_paths(items,K,m,y):
    J=K-m+1; count=0
    for t in range(1,K+1):
        for ids in permutations(range(len(items)),t):
            for ans in product((0,1),repeat=t):
                q=path_mass(items,ids,ans)
                v=sum((y[nu-1]*path_mass(items,ids,ans,nu)/q
                    for nu in range(max(1,t-m+1),min(J,t)+1)),F(0))
                assert v<=1
                count+=1
    return count


def evaluate(items,K,m,full=False,paths=False,label='random'):
    N=len(items); J=K-m+1
    assert 1<=m<=K<=N
    reduced,leaves,scans=compress(items,m)
    cols,x,y,Z,rounds=solve(reduced,J)
    alpha0=verify_mixture(items,K,m,cols,x,Z)
    dominance=0
    if full:
        pars=parameters(items)
        all_s=tuple(make_suffix(ids,pars) for ids in permutations(range(N),m))
        for s in all_s:
            assert any(all(a>=b for a,b in zip(u.c,s.c)) for u in reduced)
            dominance+=1
        _,_,_,Zfull,_=solve(all_s,J)
        assert Zfull==Z
        assert all(score(j,s,y)<=1 for j in range(J) for s in all_s)
    npaths=check_paths(items,K,m,y) if paths else 0
    return dict(label=label,N=N,K=K,m=m,slope=str(1/Z),alpha0=str(alpha0),
        full_columns=J*perm(N,m),reduced_columns=J*len(reduced),
        branch_leaves=leaves,unique_vectors=len(reduced),map_evaluations=scans,
        rounds=rounds,full_lp_checked=full,dominance_checks=dominance,
        alarm_paths_checked=npaths,
        nonmonotone_selected=any(v>0 and any(a<b for a,b in zip(s.c,s.c[1:])) for v,(_,s,_) in zip(x,cols)),
        primal=[dict(start=j+1,ids=list(s.ids),coefficients=list(map(str,s.c)),weight=str(v),q=str(s.q)) for v,(j,s,_) in zip(x,cols) if v],
        dual=list(map(str,y)))


def run(seed,banks,output):
    rng=Random(seed); rows=[]
    bank=[Item(F(9,10),F(1,10),F(1)),Item(F(3,5),F(1,5),F(1)),Item(F(1,2),F(1,2),F(1))]
    r=evaluate(bank,3,2,True,True,'phase19_witness')
    assert r['slope']=='11/2' and r['nonmonotone_selected']; rows.append(r)
    for m in (1,2,3,4):
        r=evaluate([Item(F(1,2),F(1,2),F(1,2))]*4,4,m,True,True,'no_information')
        assert F(r['slope'])==F(1,4//m); rows.append(r)
    r=evaluate([Item(F(9,10),F(1,5),F(1,2))]*12,12,3,False,False,'phase13_homogeneous')
    assert F(r['slope'])==F(19234337489671396,1028920188239325); rows.append(r)
    for m in (3,4,5):
        bank=[Item(F(i+1,i+2),F(0),F(1)) for i in range(m+1)]
        r=evaluate(bank,m+1,m,True,m<=4,'factorial_tight')
        assert r['unique_vectors']==factorial(m)
        vectors,_,_=compress(bank,m)
        assert len({sum(s.c,F(0)) for s in vectors})==1
        rows.append(r)
    for _ in range(banks):
        N=rng.randrange(2,7); K=rng.randrange(2,N+1); m=rng.randrange(1,K+1)
        rows.append(evaluate(random_bank(rng,N),K,m,True,N<=5))
    for N,K,m in [(100,10,3),(1000,20,4),(10000,25,4),(2000,15,5),(200,10,6)]:
        r=evaluate(random_bank(rng,N),K,m,label='scale'); rows.append(r)
        print('Scale:',N,K,m,r['full_columns'],'->',r['reduced_columns'],flush=True)
    summary=dict(seed=seed,random_banks=banks,total_cases=len(rows),
        full_lp_comparisons=sum(r['full_lp_checked'] for r in rows),
        full_suffix_dominance_checks=sum(r['dominance_checks'] for r in rows),
        full_path_cases=sum(r['alarm_paths_checked']>0 for r in rows),
        alarm_paths_checked=sum(r['alarm_paths_checked'] for r in rows),
        nonmonotone_selected_cases=sum(r['nonmonotone_selected'] for r in rows),
        max_N=max(r['N'] for r in rows),max_m=max(r['m'] for r in rows),
        all_certificates_pass=True)
    output.mkdir(parents=True,exist_ok=False)
    for name,value in [('cases.json',rows),('summary.json',summary)]:
        (output/name).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(summary,indent=2)); print('PASS: exact generalized suffix certificates')

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Run without -O')
    p=argparse.ArgumentParser(); p.add_argument('--seed',type=int,default=20261205); p.add_argument('--banks',type=int,default=32); p.add_argument('--output',type=Path,required=True)
    a=p.parse_args(); run(a.seed,a.banks,a.output)
