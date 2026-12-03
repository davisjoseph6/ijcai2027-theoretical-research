#!/usr/bin/env python3
"""AI-assisted private verification; standard library only, no network/quiz.
Checks a sharpness family for universal suffix-vector support, not LP complexity.
"""
from fractions import Fraction as F
from itertools import permutations
from math import factorial, perm
import argparse
import json
from pathlib import Path


def require(c, message):
    if not c:
        raise AssertionError(message)


def scaled_vector(ids, z2, D, Bpowers, m):
    # z=z2/2; rho=1-1/D; integer denominator (2D)^m for all coordinates.
    # For certain restoration use delta=0 separately, by D=None.
    if D is None:
        return tuple(z2[i] for i in ids)
    x, result = 1, []
    for ell,i in enumerate(reversed(ids)):
        x = z2[i]*((D-1)*Bpowers[ell]+x)
        result.append(x*Bpowers[m-ell-1])
    return tuple(reversed(result))


def latent_lr(ids,z2,rho,start):
    # All wrong, g=1/2, p=1-1/(2*z)=1-1/z2. Onset just before start.
    M,U=F(1),F(0)
    null=F(1)
    for j,i in enumerate(ids):
        q=F(1,z2[i])
        null*=q
        if j==start:
            M,U=F(0),M+U
        pm,pu=M*q,U*F(1,2)
        M,U=pm+pu*rho,pu*(1-rho)
    return (M+U)/null


def family(m, interior):
    N=K=2*m-1
    z2=tuple(2*i for i in range(2,m+2))+(3,)*(m-1)
    W=m*(m+1)//2
    D=4*W*(m+1)**m if interior else None
    den=(2*D)**m if interior else 2
    powers=[(2*D)**i for i in range(m+1)] if interior else None
    rho=1-F(1,D) if interior else F(1)
    vectors=[(ids,scaled_vector(ids,z2,D,powers,m)) for ids in permutations(range(N),m)]
    lookup=dict(vectors)
    # An independently calculated latent likelihood checks every coordinate on all
    # full suffixes up to m=4. Larger m uses the integer recurrence for support.
    latent_checks=0
    if m<=4:
        for ids,c in vectors:
            for j in range(m):
                require(F(c[j],den)==latent_lr(ids,z2,rho,j),'latent LR mismatch')
                latent_checks+=1
    min_gap=None
    comparisons=0
    for ids in permutations(range(m)):
        w=tuple(i+1 for i in ids)
        best=sum(a*b for a,b in zip(w,lookup[ids]))
        for other,c in vectors:
            if other==ids: continue
            gap=best-sum(a*b for a,b in zip(w,c))
            require(gap>0,'nonunique maximum')
            if min_gap is None or gap<min_gap: min_gap=gap
            comparisons+=1
    gap=F(min_gap,den)
    require(gap>=F(1,4) if interior else gap>=F(1,2),'gap below bound')
    return {'m':m,'N':N,'K':K,'J':m,'rho':str(rho),'ordered_suffixes':perm(N,m),
            'uniquely_exposed_suffixes':factorial(m),'weighted_comparisons':comparisons,
            'latent_lr_checks':latent_checks,'minimum_exact_support_gap':str(gap)}


def scalar_counterexample():
    # Two-coordinate columns (9,2),(2,9) at start 1; (9,0)/(2,0)
    # placed at start 2 in covering row order -> (0,9)/(0,2).
    # All-pair LP: x=(1/11,1/11,0,0), y=(1/11,1/11).
    # Scalar-first-max LP: x=(1/9,7/81), y=(7/81,1/9).
    def verify(cols,x,y):
        require(all(v>=0 for v in x+y),'negative certificate')
        require(all(sum(c[r]*v for c,v in zip(cols,x))>=1 for r in (0,1)),'cover')
        require(all(sum(a*b for a,b in zip(c,y))<=1 for c in cols),'packing')
        require(sum(x)==sum(y),'duality')
        return 1/sum(x)
    a=verify([(9,2),(2,9),(0,9),(0,2)], [F(1,11),F(1,11),F(0),F(0)], [F(1,11),F(1,11)])
    b=verify([(9,2),(0,9)],[F(1,9),F(7,81)],[F(7,81),F(1,9)])
    require(a==F(11,2) and b==F(81,16) and a>b,'slope comparison')
    return {'full_slope':str(a),'scalar_first_max_only_slope':str(b),'difference':str(a-b)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    if args.output.exists(): p.error('output already exists')
    rows=[]
    for m in range(2,6):
        for interior in (False,True):
            row=family(m,interior)
            rows.append(row)
            print('m',m,'rho',row['rho'],'exposed',row['uniquely_exposed_suffixes'], 'minimum gap',row['minimum_exact_support_gap'],flush=True)
    result={'cases':rows,'scalar_counterexample':scalar_counterexample(),
            'total_weighted_comparisons':sum(r['weighted_comparisons'] for r in rows),
            'total_latent_lr_checks':sum(r['latent_lr_checks'] for r in rows),
            'status':'PASS_EXACT_ARITHMETIC_NOT_PEER_REVIEW'}
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='cases'},indent=2))

if __name__=='__main__': main()
