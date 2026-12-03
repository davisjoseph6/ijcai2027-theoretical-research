"""Synthetic fixed-box experiments. Exact corner metrics, no human data."""
import argparse, csv, json, random
from dataclasses import asdict
from fractions import Fraction as F
from pathlib import Path
from src.model import Item
from src.constrained_oracle import Problem, optimize, verify
from src.robust_detection import Box, WindowBet, robust_optimize, box_metrics, scale_to_budget
from src.achievability import choose_certificate, evaluate_fixed


def study(seed,banks,out):
    rng=random.Random(seed); a=F(1,20); rows=[]; witnesses=[]; scan=[]
    out=Path(out)
    if out.exists() and any(out.iterdir()): raise ValueError('output directory not empty')
    out.mkdir(parents=True,exist_ok=True)
    cases=[('benchmark',tuple(Item(str(i),F(9,10),F(1,5),F(1,2)) for i in range(2)),2)]
    for k in range(banks):
        items=tuple(Item(str(i),F(rng.randint(5,9),10),F(rng.randint(1,4),10),F(rng.randint(1,9),10)) for i in range(2))
        cases.append((f'random_{k}',items,1+k%2))
    for name,items,m in cases:
        p=Problem(items,2,m,a); nominal=optimize(p); verify(p,nominal)
        for e in (F(0),F(1,100),F(1,20)):
            b=Box.radius(items,e); n=box_metrics(b,2,m,nominal['mixture']); scaled=scale_to_budget(nominal['mixture'],n[0],a)
            s=box_metrics(b,2,m,scaled)
            en=box_metrics(b,2,m,((F(1),WindowBet(b,2,m,a,False).tree()),)); er=box_metrics(b,2,m,((F(1),WindowBet(b,2,m,a,True).tree()),))
            assert er[0]<=a and s[0]<=a
            r=robust_optimize(b,2,m,a); f=robust_optimize(b,2,m,a,'fixed')
            assert r['lower']<=nominal['upper'] and r['upper']>=f['lower'] and r['upper']>=min(s[1:])
            if not r['gap']: assert r['lower']>=min(s[1:])
            row=dict(case=name,m=m,radius=e,vertices=sum(1 for _ in b.vertices()),nominal_value=nominal['lower'],nominal_box_fa=n[0],nominal_box_power=min(n[1:]),scaled_box_fa=s[0],scaled_box_power=min(s[1:]),adaptive_lower=r['lower'],adaptive_upper=r['upper'],fixed_lower=f['lower'],fixed_upper=f['upper'],nominal_e_fa=en[0],nominal_e_power=min(en[1:]),robust_e_fa=er[0],robust_e_power=min(er[1:]))
            rows.append(row); witnesses.append(dict(row=row,items=[asdict(i) for i in items],intervals=b.intervals,nominal=nominal,adaptive=r,fixed=f))
        print(name,'passed',flush=True)
    # Larger qualified bank: analytic certificate is uniform over the box.
    # Null worst corner is exact for fixed scan by monotonicity.
    items=tuple(Item(str(i),F(97,100),F(1,10),F(1,50)) for i in range(12))
    for e in (F(0),F(1,200),F(1,100),F(1,50),F(29,1000)):
        b=Box.radius(items,e); c=choose_certificate(12,5,b.envelope(),a,'exact')
        row=dict(radius=e,certified=bool(c))
        if c:
            worst_null=tuple(Item(i.item_id,r[0][0],i.g,i.rho) for i,r in zip(items,b.intervals))
            # Alternative high corner is illustrative, not necessarily worst.
            # Pre-onset responses affect both premature alarms and carryover.
            high=tuple(Item(i.item_id,r[0][1],r[1][1],r[2][1]) for i,r in zip(items,b.intervals))
            row.update(ell=c.ell,h=c.h,fa_upper=c.false_alarm_upper,timely_lower=c.timely_lower,
                exact_null_corner=evaluate_fixed(worst_null,12,5,c.ell,c.h)['false_alarm'],
                high_corner_worst=min(evaluate_fixed(high,12,5,c.ell,c.h,nu)['timely'] for nu in range(1,9)))
            assert row['exact_null_corner']<=c.false_alarm_upper and row['high_corner_worst']>=c.timely_lower
        scan.append(row)
    # Explicit misspecified nominal LR example, asymmetric p interval.
    b=Box(tuple(Item(str(i),F(9,10),F(1,10),F(1,10)) for i in range(2)),(((F(7,10),F(19,20)),(F(1,10),F(1,10)),(F(1,10),F(1,10))),)*2)
    stress={str(rob):box_metrics(b,2,2,((F(1),WindowBet(b,2,2,a,rob).tree()),)) for rob in (False,True)}
    assert stress['False'][0]>a>=stress['True'][0]
    summary=dict(seed=seed,random_banks=banks,rows=len(rows),oracle_certificates=2*len(rows),exact_optima=sum(r[f'{mode}_lower']==r[f'{mode}_upper'] for r in rows for mode in ('adaptive','fixed')),nominal_violations=sum(r['nominal_box_fa']>a for r in rows),robust_e_violations=sum(r['robust_e_fa']>a for r in rows),robust_beats_scaled=sum(r['adaptive_lower']>r['scaled_box_power'] for r in rows),strict_robust_adaptive_separation=sum(r['adaptive_lower']>r['fixed_upper'] for r in rows),scan=scan,stress=stress,limitations='Tiny exhaustive robust oracle N=K=2; fixed rectangular uncertainty and common policy; scan uniform certificate, not full robust optimum at scale; no empirical calibration or novelty claim.')
    with (out/'grid.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    (out/'witnesses.json').write_text(json.dumps(witnesses,default=str,indent=2)+'\n')
    (out/'summary.json').write_text(json.dumps(summary,default=str,indent=2)+'\n')
    print(json.dumps(summary,default=str,indent=2)); print('PASS: robust box study')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--seed',type=int,default=20261213);ap.add_argument('--banks',type=int,default=12);ap.add_argument('--output',default='results/t7_robust'); args=ap.parse_args()
    study(args.seed,args.banks,args.output)
