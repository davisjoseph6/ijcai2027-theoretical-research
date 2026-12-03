"""Synthetic audit, not human peer review. Exact fractions; fixed seeds.
Compare the recurrence with Phase 8 LP and separate Phase 12 path laws.
"""
from fractions import Fraction as F
from pathlib import Path
from math import prod
import argparse, csv, json, random
from src.model import Item
from src.low_alpha import optimize_slope, favorable
from src.suffix_structure import uniform_certificate, recurrence, full_suffixes, monotone
from experiments.verify_core_witnesses_independent import Experiment


def bank(params):return tuple(Item(str(i),*map(F,row)) for i,row in enumerate(params))


def laws(items,K,m,chosen,weights,alpha,times):
    """Build explicit single-suffix policies and check with independent path law."""
    e=Experiment([(i.item_id,i.p,i.g,i.rho) for i in items],K,m)
    mix=[]
    for t,s,w in zip(times,chosen,weights):
        if not w:continue
        ids=s.ids[-min(t,m):];q=prod(favorable(items[i])[1] for i in ids)
        pre=tuple(i for i in range(len(items)) if i not in ids)[:t-len(ids)];tree='alarm'
        for i in reversed(ids):tree=[i,tree,'quit'] if favorable(items[i])[2]==0 else [i,'quit',tree]
        for i in reversed(pre):tree=[i,tree,tree]
        mix.append((alpha*w/q,tree))
    mix.append((1-sum(w for w,t in mix),'quit'))
    return e.mixture(mix,'fixed')


def run(seed,banks,output):
    rng=random.Random(seed);output=Path(output)
    if output.exists() and any(output.iterdir()):raise ValueError('output directory must be empty')
    output.mkdir(parents=True,exist_ok=True)
    cases=[]
    for label in ('arbitrary','qualified_monotone'):
        for k in range(banks):
            N=3+k%3; K=N; m=1+k%K
            if label=='arbitrary':
                rows=[(F(rng.randint(1,9),10),F(rng.randint(0,10),10),F(rng.randint(0,10),10)) for _ in range(N)]
            else:
                rows=[(F(rng.randint(8,9),10),F(rng.randint(0,2),10),F(rng.randint(0,3),10)) for _ in range(N)]
            cases.append((f'{label}_{k}',bank(rows),K,m,True))
    # Fixed controls, including nonmonotonic and no-information cases.
    cases.extend([
        ('phase6_witness',bank([('0.6','0.1','0.1'),('0.9','0.1','0.6'),('0.9','0.2','0.1')]),3,2,True),
        ('nonmonotone',bank([('0.5','0.5','1'),('0.9','0.2','0'),('0.9','0.2','0')]),3,2,True),
        ('no_information',bank([('0.8','0.8','0.5')]*4),4,2,True),
        *[(f'homogeneous_{K}_{m}',bank([('0.9','0.2','0.5')]*K),K,m,False) for K,m in [(12,3),(20,5),(50,5),(100,5),(200,5)]]
    ])
    out=[];lp_closed=0;path_checks=0;recurrence_count=0;strict_upper=0
    for name,items,K,m,small in cases:
        J=K-m+1;b=uniform_certificate(items,K,m);s=b['suffix'];exact=None;lp_gap=None;ralpha=None
        qualified=all(map(monotone,full_suffixes(items,K,m)))
        if small:
            cols,w,eta,c=optimize_slope(items,K,m);lp_gap=c['gap'];lp_closed+=not lp_gap
            assert b['lower']<=c['lower']<=c['upper']<=b['upper']
            alpha=b['alpha0']/2;a,*v=laws(items,K,m,[s]*K,[F(1,K)]*K,alpha,range(1,K+1))
            assert a==alpha and v==[alpha*b['lower']]*J;path_checks+=1
            if not lp_gap:exact=c['lower']
        if qualified:
            r=recurrence(items,K,m);recurrence_count+=1;ralpha=r['alpha0'];assert b['lower']<=r['slope']<=b['upper']
            if exact is not None:assert exact==r['slope']
            exact=r['slope']
            if small:
                alpha=ralpha/2;a,*v=laws(items,K,m,r['chosen'],r['weights'],alpha,range(m,K+1))
                assert a==alpha and v==[alpha*exact]*J;path_checks+=1
                e=Experiment([(i.item_id,i.p,i.g,i.rho) for i in items],K,m)
                maxdual=max(sum(y*v/a for y,v in zip(r['eta'],vec[1:])) for path in e.paths() for vec in [e.vector(path)] for a in [vec[0]])
                assert maxdual==exact;path_checks+=1
        if exact is not None:strict_upper+=b['upper']>exact
        out.append(dict(case=name,N=len(items),K=K,m=m,parameters=json.dumps([[str(i.p),str(i.g),str(i.rho)] for i in items]),
                        C=str(b['C']),lower=str(b['lower']),upper=str(b['upper']),uniform_alpha0=str(b['alpha0']),
                        guaranteed_ratio=str(F(J,K)),monotone=qualified,slope=str(exact) if exact is not None else '',
                        lp_gap=str(lp_gap) if lp_gap is not None else '',recurrence_alpha0=str(ralpha) if ralpha is not None else '',
                        actual_ratio=float(b['lower']/exact) if exact is not None else '',suffix_count=b['count']))
        if name.startswith('homogeneous'):print(name,'slope',float(exact),'uniform/exact',float(b['lower']/exact),'threshold',float(ralpha))
    with (output/'grid.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
    summary=dict(seed=seed,random_banks=2*banks,cases=len(cases),small_lp_checks=sum(c[4] for c in cases),closed_lp=lp_closed,
                 recurrence_certificates=recurrence_count,nonmonotone=sum(not r['monotone'] for r in out),
                 independent_path_check_groups=path_checks,strict_upper_over_exact=strict_upper,
                 limitations='Exact rational synthetic checks; shared controls; no human proof review; ratio restricted to low alpha and exact Cmax; heterogeneous suffix enumeration may be exponential.')
    (output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2));print('PASS: suffix structure study')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--seed',type=int,default=20261219);ap.add_argument('--banks',type=int,default=18);ap.add_argument('--output',default='results/t9_suffix_structure');a=ap.parse_args();run(a.seed,a.banks,a.output)
