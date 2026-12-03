"""Deterministic synthetic study; exact certificate intervals, no favorable-case filtering."""
import argparse,csv,json,random
from pathlib import Path
from fractions import Fraction as F
from src.model import Item
from src.constrained_oracle import Problem,optimize,verify
from src.impossibility import disjoint_window_bound,exact_adaptive_overlap
from src.achievability import envelope,choose_certificate,evaluate_fixed


def serialize(x):
    if isinstance(x,F): return str(x)
    raise TypeError(type(x))


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--seed',type=int,default=20261203);parser.add_argument('--banks',type=int,default=24);parser.add_argument('--output',default='results/t3_constrained');a=parser.parse_args()
    if not 1<=a.banks<=500:raise ValueError('banks must be 1..500')
    out=Path(a.output)
    if out.exists() and any(out.iterdir()):raise FileExistsError(out)
    rng=random.Random(a.seed);rows=[];witnesses=[]
    banks=[tuple(Item(str(i),F(rng.randrange(5,10),10),F(rng.randrange(1,5),10),F(rng.randrange(1,10),10)) for i in range(3)) for _ in range(a.banks)]
    for index,b in enumerate(banks):
        p=Problem(b,3,2,F(1,20));ad=optimize(p);fx=optimize(p,'fixed');verify(p,ad);verify(p,fx)
        assert ad['upper']>=fx['lower']
        gap=ad['lower']-fx['upper'];bound=1-disjoint_window_bound(b,p.K,p.m,p.alpha)
        weighted=min(1-max(F(0),exact_adaptive_overlap(b,p.m,null_weight=w)-w*p.alpha/(p.K//p.m)) for w in (F(1),F(2),F(4),F(8),F(16)))
        assert ad['lower']<=weighted<=bound
        try:c=choose_certificate(p.K,p.m,envelope(b),p.alpha)
        except ValueError:c=None
        scan=None
        if c:
            fa=evaluate_fixed(b,p.K,p.m,c.ell,c.h)['false_alarm'];scan=min(evaluate_fixed(b,p.K,p.m,c.ell,c.h,nu)['timely'] for nu in range(1,p.J+1));assert fa<=p.alpha and scan<=ad['upper']
        rows.append(dict(bank=index,parameters=json.dumps([[i.item_id,str(i.p),str(i.g),str(i.rho)] for i in b]),adaptive_lower=ad['lower'],adaptive_upper=ad['upper'],fixed_lower=fx['lower'],fixed_upper=fx['upper'],certified_separation=gap>0,separation_lower=gap,adaptive_gap=ad['gap'],fixed_gap=fx['gap'],T1_upper=bound,weighted_T1_upper=weighted,certified_scan_power=scan,adaptive_FA=ad['metrics'][0],fixed_FA=fx['metrics'][0]))
        witnesses.append(dict(bank=index,parameters=rows[-1]['parameters'],adaptive=ad,fixed=fx))
    out.mkdir(parents=True,exist_ok=True)
    with (out/'grid.csv').open('w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=rows[0]);wr.writeheader();wr.writerows(rows)
    summary=dict(seed=a.seed,banks=a.banks,K=3,m=2,alpha='1/20',adaptive_exact=sum(r['adaptive_gap']==0 for r in rows),fixed_exact=sum(r['fixed_gap']==0 for r in rows),strict_separations=sum(r['certified_separation'] for r in rows),max_certified_gap=max(r['separation_lower'] for r in rows),max_oracle_gap=max(max(r['adaptive_gap'],r['fixed_gap']) for r in rows),certified_scans=sum(r['certified_scan_power'] is not None for r in rows),limitations='Finite synthetic grid; exact only when rational interval closes; fixed class allows ex ante schedule mixtures and arbitrary stopping. Not proof of novelty or general superiority.')
    (out/'summary.json').write_text(json.dumps(summary,default=serialize,indent=2)+'\n');(out/'witnesses.json').write_text(json.dumps(witnesses,default=serialize,indent=2)+'\n');print(json.dumps(summary,default=serialize,indent=2));print('PASS: constrained oracle study')
if __name__=='__main__':main()
