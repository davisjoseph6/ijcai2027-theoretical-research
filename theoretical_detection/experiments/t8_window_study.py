"""Synthetic matched-risk experiment; exact, no Monte Carlo."""
import argparse,csv,json
from pathlib import Path
from random import Random
from fractions import Fraction as F
from src.model import Item
from src.window_detector import Window,roc_bound
from src.budgeted_rollout import upper_bound
from src.constrained_oracle import Problem,optimize,verify

METHODS=(('aware','restorative'),('fixed','restorative'),('gap','restorative'),('low_restore','restorative'),('aware','persistent'),('aware','count'),('aware','run'))

def cases(seed,banks):
    rng=Random(seed)
    yield 'homogeneous_moderate',tuple(Item(str(i),F(9,10),F(1,5),F(1,2)) for i in range(12)),12,3
    yield 'homogeneous_qualified',tuple(Item(str(i),F(97,100),F(1,10),F(1,50)) for i in range(12)),12,5
    for n,k,m in ((12,6,3),(24,12,4),(48,20,5),(4,3,2)):
        for b in range(banks):
            items=tuple(Item(str(i),F(rng.randrange(6,10),10),F(rng.randrange(1,5),10),F(rng.randrange(1,9),10)) for i in range(n))
            yield f'N{n}_bank{b}',items,k,m

def study(seed,banks,output):
    out=Path(output)
    if out.exists() and any(out.iterdir()): raise ValueError('refuse overwrite')
    out.mkdir(parents=True,exist_ok=True)
    alpha=F(1,20); rows=[]; summary=dict(seed=seed,banks_per_scale=banks,cases=0,rows=0,strict_roc_improvements=0,aware_beats_all_listed_baselines=0,aware_below_best_baseline=0,adaptive_choice_cases=0,oracle_certificates=0); details=[]
    for name,items,K,m in cases(seed,banks):
        old=upper_bound(items,K,m,alpha); roc=roc_bound(items,K,m,alpha); ub=min(old,roc); summary['strict_roc_improvements']+=roc<old
        oracle=None
        if K<=4:
            p=Problem(items,K,m,alpha); oracle=optimize(p);verify(p,oracle);summary['oracle_certificates']+=1
            assert oracle['lower']<=ub
        bankrows=[]; methods=[]
        for selector,score in METHODS:
            w=Window(items,K,m,selector,score); res=w.calibrate(alpha); v=res['metrics']; power=min(v[1:]); assert v[0]==alpha and power<=ub
            if oracle: assert power<=oracle['upper']
            row=dict(bank=name,N=len(items),K=K,m=m,selector=selector,score=score,fa=str(v[0]),worst=str(power),worst_decimal=float(power),mean_decimal=float(sum(v[1:])/w.J),old_upper=float(old),roc_upper=float(roc),upper=float(ub),oracle_upper=float(oracle['upper']) if oracle else '')
            rows.append(row);bankrows.append(row);methods.append({'selector':selector,'score':score,'mixture':res['mixture'],'metrics':v})
        vals=[F(x['worst']) for x in bankrows]; summary['aware_beats_all_listed_baselines']+=vals[0]>max(vals[1:]);summary['aware_below_best_baseline']+=vals[0]<max(vals[1:]);w=Window(items,K,m);summary['adaptive_choice_cases']+=any(w.pick(t,0)!=w.pick(t,1) for t in range(2,K+1))
        details.append(dict(bank=name,items=[(i.item_id,i.p,i.g,i.rho) for i in items],K=K,m=m,alpha=alpha,old_upper=old,roc_upper=roc,methods=methods,oracle=oracle))
        print(f'{name}: aware={float(vals[0]):.6f} best_baseline={float(max(vals[1:])):.6f} old={float(old):.6f} ROC={float(roc):.6f}',flush=True)
        summary['cases']+=1
    summary['rows']=len(rows);summary['limitations']='Exact nominal model; seven specified finite-memory policies; restricted disjoint time pools; threshold interpolation not global optimum; synthetic cases; ROC bound reveals restoration and permits reference reuse. No novelty or human-data inference.'
    with (out/'grid.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    (out/'witnesses.json').write_text(json.dumps(details,default=str,indent=2)+'\n');(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2));print('PASS: exact matched-risk window study')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--seed',type=int,default=20261216);p.add_argument('--banks',type=int,default=2);p.add_argument('--output',default='results/t8_window');a=p.parse_args();study(a.seed,a.banks,a.output)
