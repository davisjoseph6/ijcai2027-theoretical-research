"""Reproducible small-instance study of the maximal linear regime."""
import argparse,csv,json,random
from pathlib import Path
from fractions import Fraction as F
from src.model import Item
from src.low_alpha import optimize_slope
from src.constrained_oracle import Problem,optimize,verify
from src.linear_regime import endpoint,supporting_line,power_upper
from experiments.t3_constrained_study import serialize
from experiments.t5_low_alpha_study import witness_bank


def study(label,b,K,m,full_checks=False):
    p=Problem(b,K,m,F(1)); _,w,e,c=optimize_slope(b,K,m)
    results={mode:endpoint(p,w,e,mode) for mode in ('adaptive','fixed')}
    lines={mode:supporting_line(p,w,e,r) for mode,r in results.items()}
    a,f=results['adaptive'],results['fixed'];S=c['lower']
    assert f['lower']<=a['upper'] and c['alpha_star']<=f['lower']
    checks=[]
    alphas=sorted({F(0),c['alpha_star']/2,a['lower'],f['lower'],min(F(1),a['upper']+F(1,100)),F(1,20)})
    for alpha in alphas if full_checks else []:
        for mode,r in results.items():
            q=Problem(b,K,m,alpha);o=optimize(q,mode);verify(q,o)
            ub=power_upper(alpha,S,lines[mode]);assert o['lower']<=ub
            if alpha<=r['lower']: assert o['lower']<=S*alpha<=o['upper']
            if alpha>r['upper']: assert ub<S*alpha
            checks.append(dict(alpha=alpha,mode=mode,oracle=o,upper=ub))
    row=dict(label=label,N=len(b),K=K,m=m,slope=S,sufficient=c['alpha_star'],adaptive_lower=a['lower'],adaptive_upper=a['upper'],fixed_lower=f['lower'],fixed_upper=f['upper'],adaptive_exact=a['exact'],fixed_exact=f['exact'],extension_fixed=f['lower']-c['alpha_star'],extension_adaptive=a['lower']-c['alpha_star'],strict_endpoint_gap=max(F(0),a['lower']-f['upper']),adaptive_next_slope=lines['adaptive']['lambda_'],fixed_next_slope=lines['fixed']['lambda_'],outcome_columns=lines['adaptive']['outcome_columns'])
    witness=dict(label=label,parameters=[[i.item_id,i.p,i.g,i.rho] for i in b],K=K,m=m,weights=list(w.items()),eta=e,slope=c,results=results,lines=lines,checks=checks)
    return row,witness


def summary(rows,witnesses,seed,banks):
    return dict(seed=seed,random_banks=banks,total_banks=len(rows),exact_endpoints=sum(r['adaptive_exact']+r['fixed_exact'] for r in rows),fixed_extensions=sum(F(r['extension_fixed'])>0 for r in rows),adaptive_extensions=sum(F(r['extension_adaptive'])>0 for r in rows),strict_endpoint_gaps=sum(F(r['strict_endpoint_gap'])>0 for r in rows),max_fixed_extension=max(F(r['extension_fixed']) for r in rows),max_adaptive_extension=max(F(r['extension_adaptive']) for r in rows),outcome_columns=sum(int(r['outcome_columns']) for r in rows),oracle_certificates=sum(len(w['checks']) for w in witnesses),limitations='Small synthetic instances; endpoint exact only for zero rational gap; supporting line need not be next exact segment; no universal equality of maximal endpoints inferred; novelty and independent proof review outstanding.')


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--seed',type=int,default=20261211);ap.add_argument('--banks',type=int,default=24);ap.add_argument('--output',default='results/t6_linear_regime');args=ap.parse_args()
    if not 1<=args.banks<=100:raise ValueError('banks must be 1..100')
    out=Path(args.output)
    if out.exists() and any(out.iterdir()):raise FileExistsError(out)
    rng=random.Random(args.seed);rows=[];witnesses=[]
    def add(label,b,K,m,full_checks=False):
        r,w=study(label,b,K,m,full_checks);rows.append(r);witnesses.append(w)
        print(f"{label}: sufficient={r['sufficient']} adaptive=[{r['adaptive_lower']},{r['adaptive_upper']}] fixed=[{r['fixed_lower']},{r['fixed_upper']}]",flush=True)
    add('phase6_witness',witness_bank(),3,2,True)
    add('homogeneous_m1',tuple(Item(str(i),F(4,5),F(1,5),F(1,2)) for i in range(4)),4,1,True)
    add('no_information',tuple(Item(str(i),F(4,5),F(4,5),F(1,2)) for i in range(3)),3,2,True)
    for j in range(args.banks):
        n=3+j%2;m=1+(j//2)%n
        if j%4==0:
            b=tuple(Item(str(i),F(rng.randrange(1,10),10),F(rng.randrange(1,10),10),F(rng.randrange(0,11),10)) for i in range(n))
        else:
            b=tuple(Item(str(i),F(rng.randrange(5,10),10),F(rng.randrange(1,5),10),F(rng.randrange(1,10),10)) for i in range(n))
        add(f'random_{j}',b,n,m,j in (0,2,11))
    s=summary(rows,witnesses,args.seed,args.banks)
    out.mkdir(parents=True,exist_ok=True)
    with (out/'endpoints.csv').open('w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=rows[0]);wr.writeheader();wr.writerows(rows)
    for name,obj in [('summary.json',s),('witnesses.json',witnesses)]: (out/name).write_text(json.dumps(obj,default=serialize,indent=2)+'\n')
    print(json.dumps(s,default=serialize,indent=2));print('PASS: maximal linear-regime study')

if __name__=='__main__':main()
