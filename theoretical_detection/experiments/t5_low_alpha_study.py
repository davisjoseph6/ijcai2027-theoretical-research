"""Synthetic low-alpha theorem checks. Exact rational certificates, no human data."""
import argparse,csv,json,random,time
from pathlib import Path
from fractions import Fraction as F
from src.model import Item
from src.low_alpha import optimize_slope,policy_mixture
from src.constrained_oracle import Problem,optimize,verify,evaluate
from src.budgeted_rollout import upper_bound
from experiments.t3_constrained_study import serialize


def witness_bank():
    return tuple(Item(str(i),F(p),F(g),F(r)) for i,(p,g,r) in enumerate([('0.6','0.1','0.1'),('0.9','0.1','0.6'),('0.9','0.2','0.1')]))


def run_case(label,items,K,m,alphas=None,small=True):
    start=time.perf_counter();cols,w,eta,s=optimize_slope(items,K,m);elapsed=time.perf_counter()-start
    row=dict(label=label,N=len(items),K=K,m=m,columns=len(cols),seconds=elapsed,**s)
    witness=dict(label=label,parameters=[[i.item_id,i.p,i.g,i.rho] for i in items],K=K,m=m,columns=len(cols),weights=[[i,v] for i,v in w.items()],eta=eta,certificate=s,oracle_checks=[])
    if alphas is None: alphas=[s['alpha_star']/2,F(1,20)] if small else [s['alpha_star']/2,F(1,20)]
    checks=[]
    for alpha in alphas:
        lower=min(alpha,s['alpha_star'])*s['lower']; upper=min(F(1),alpha*s['upper']); old=upper_bound(items,K,m,alpha)
        c=dict(label=label,N=len(items),K=K,m=m,alpha=alpha,suffix_lower=lower,slope_upper=upper,phase7_upper=old,combined_upper=min(upper,old),low_regime=alpha<=s['alpha_star'],adaptive_lower=None,adaptive_upper=None,fixed_lower=None,fixed_upper=None,strict_gap=None)
        if small:
            p=Problem(items,K,m,alpha)
            mix=policy_mixture(items,cols,w,alpha)
            v=tuple(sum((weight*evaluate(p,tree)[j] for weight,tree in mix),F(0)) for j in range(p.J+1))
            assert v[0]==min(alpha,s['alpha_star']) and min(v[1:])==lower
            a=optimize(p);b=optimize(p,'fixed');verify(p,a);verify(p,b)
            assert a['lower']<=upper and b['lower']<=upper and lower<=b['upper'] and a['lower']<=old
            if c['low_regime'] and s['gap']==0:
                assert a['lower']<=lower<=a['upper'] and b['lower']<=lower<=b['upper']
            c.update(adaptive_lower=a['lower'],adaptive_upper=a['upper'],fixed_lower=b['lower'],fixed_upper=b['upper'],strict_gap=max(F(0),a['lower']-b['upper']))
            witness['oracle_checks'].append(dict(alpha=alpha,adaptive=a,fixed=b))
        checks.append(c)
    return row,witness,checks


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--seed',type=int,default=20261209);ap.add_argument('--banks',type=int,default=24);ap.add_argument('--output',default='results/t5_low_alpha');args=ap.parse_args()
    if not 1<=args.banks<=200:raise ValueError('banks must be 1..200')
    out=Path(args.output)
    if out.exists() and any(out.iterdir()):raise FileExistsError(out)
    rng=random.Random(args.seed);rows=[];witnesses=[];checks=[]
    def add(*a,**kw):
        row,w,c=run_case(*a,**kw);rows.append(row);witnesses.append(w);checks.extend(c)
        print(f"{row['label']}: columns={row['columns']} slope=[{float(row['lower']):.8f},{float(row['upper']):.8f}] alpha_star={float(row['alpha_star']):.8f}",flush=True)
    add('phase6_witness',witness_bank(),3,2,[F(x) for x in ('0','0.001','0.005','0.01','0.02','0.05','0.1')])
    for j in range(args.banks):
        n=3 if j%2==0 else 4;m=2 if j%3!=2 else 3
        b=tuple(Item(str(i),F(rng.randrange(5,10),10),F(rng.randrange(1,5),10),F(rng.randrange(1,10),10)) for i in range(n))
        add(f'random_{j}',b,n,m)
    add('homogeneous_interior_N20',tuple(Item(str(i),F(9,10),F(1,5),F(1,2)) for i in range(20)),20,5,small=False)
    for N,K in [(24,12),(48,20)]:
        b=tuple(Item(str(i),F(9-(i%3),10),F(1+(i%3),10),F(1+2*(i%3),10)) for i in range(N))
        add(f'heterogeneous_N{N}',b,K,2,small=False)
    summary=dict(seed=args.seed,random_banks=args.banks,total_banks=len(rows),slope_exact=sum(r['gap']==0 for r in rows),total_columns=sum(r['columns'] for r in rows),small_oracle_comparisons=sum(c['adaptive_lower'] is not None for c in checks),exact_low_regime_checks=sum(c['low_regime'] and c['adaptive_lower'] is not None and c['adaptive_lower']==c['adaptive_upper']==c['fixed_lower']==c['fixed_upper']==c['suffix_lower']==c['slope_upper'] for c in checks),strict_separations=sum(c['strict_gap'] is not None and c['strict_gap']>0 for c in checks),strict_upper_improvements=sum(c['slope_upper']<c['phase7_upper'] for c in checks),limitations='Finite synthetic cases; slope LP exact only for zero rational gap. Sufficient alpha_star, not maximal; scalability experiments use repeated item types. No literature novelty or independent proof acceptance claimed.')
    out.mkdir(parents=True,exist_ok=True)
    for filename,data in [('slopes.csv',rows),('comparisons.csv',checks)]:
        with (out/filename).open('w',newline='') as f:
            wr=csv.DictWriter(f,fieldnames=data[0]);wr.writeheader();wr.writerows(data)
    for name,obj in [('summary.json',summary),('witnesses.json',witnesses)]:
        (out/name).write_text(json.dumps(obj,default=serialize,indent=2)+'\n')
    print(json.dumps(summary,indent=2));print('PASS: low-alpha structure study')

if __name__=='__main__':main()
