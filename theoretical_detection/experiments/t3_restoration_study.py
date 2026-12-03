"""Paired counterfactuals of all Phase 5 sampled banks; retain null findings.
Recompute both policy classes; report intervals, never round gaps to zero.
"""
import argparse,csv,json,random
from pathlib import Path
from fractions import Fraction as F
from src.model import Item
from src.constrained_oracle import Problem,optimize,verify
from src.restoration_structure import (counterfactual,gap_interval,rho_only_delta,probability_box,
    robust_primal,robust_dual,witness_problem)
from experiments.t3_constrained_study import serialize

MODES=('original','zero','mean','one')

def parameters(p):
    return [[i.item_id,str(i.p),str(i.g),str(i.rho)] for i in p.items]

def solve(p):
    a,b=optimize(p),optimize(p,'fixed');verify(p,a);verify(p,b)
    lo,hi=gap_interval(a,b);assert 0<=lo<=hi
    return a,b,lo,hi

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--seed',type=int,default=20261203);ap.add_argument('--banks',type=int,default=24);ap.add_argument('--replication-seed',type=int,default=20261204);ap.add_argument('--replication-banks',type=int,default=48);ap.add_argument('--output',default='results/t3_restoration');args=ap.parse_args()
    if not 1<=args.banks<=500 or not 1<=args.replication_banks<=500:raise ValueError('banks must be 1..500')
    out=Path(args.output)
    if out.exists() and any(out.iterdir()):raise FileExistsError(out)
    rows=[];pairs=[];witnesses=[];robust=[];sweep=[]
    for group,seed,count in [('original',args.seed,args.banks),('replication',args.replication_seed,args.replication_banks)]:
        rng=random.Random(seed)
        for n in range(count):
            base=Problem(tuple(Item(str(i),F(rng.randrange(5,10),10),F(rng.randrange(1,5),10),F(rng.randrange(1,10),10)) for i in range(3)),3,2,F(1,20))
            results={}
            for mode in MODES:
                p=counterfactual(base,mode);a,b,lo,hi=solve(p);results[mode]=(a,b,lo,hi)
                rows.append(dict(group=group,seed=seed,bank=n,condition=mode,parameters=json.dumps(parameters(p)),adaptive_lower=a['lower'],adaptive_upper=a['upper'],fixed_lower=b['lower'],fixed_upper=b['upper'],gap_lower=lo,gap_upper=hi,both_exact=a['exact'] and b['exact']))
                witnesses.append(dict(group=group,bank=n,condition=mode,parameters=parameters(p),adaptive=a,fixed=b))
            a,b,lo,hi=results['original']
            for mode in MODES[1:]:
                c,d,l,h=results[mode];delta=rho_only_delta(base,counterfactual(base,mode))
                for x,y in ((a,c),(b,d)):
                    assert x['lower']-y['upper']<=delta and y['lower']-x['upper']<=delta
                assert lo-h<=2*delta and l-hi<=2*delta
                pairs.append(dict(group=group,bank=n,counterfactual=mode,original_gap_lower=lo,original_gap_upper=hi,control_gap_lower=l,control_gap_upper=h,amplification_lower=lo-h,amplification_upper=hi-l,restoration_only_delta=delta))
    # Freeze a single exploratory witness from the previously reported Phase 5 maximum.
    p=witness_problem();centers={mode:(counterfactual(p,mode),*solve(counterfactual(p,mode))) for mode in MODES}
    for e in map(F,('0','1/10000','1/2000','1/1000','1/500','1/200')):
        intervals={}
        for mode,(q,a,b,_,__) in centers.items():
            box=probability_box(q,e);al=robust_primal(q,box,a)['lower'];au=robust_dual(q,box,a);fl=robust_primal(q,box,b)['lower'];fu=robust_dual(q,box,b)
            intervals[mode]=(max(F(0),al-fu),au-fl)
        robust.append(dict(radius=e,original_gap_lower=intervals['original'][0],original_gap_upper=intervals['original'][1],zero_gap_upper=intervals['zero'][1],mean_gap_upper=intervals['mean'][1],amplification_vs_zero_lower=intervals['original'][0]-intervals['zero'][1],amplification_vs_mean_lower=intervals['original'][0]-intervals['mean'][1]))
    # 11 equally spaced values per path, both endpoints included.
    mean=sum(i.rho for i in p.items)/len(p.items)
    for path in ('uniform','heterogeneity'):
        for j in range(11):
            t=F(j,10);q=Problem(tuple(Item(i.item_id,i.p,i.g,t if path=='uniform' else (1-t)*mean+t*i.rho) for i in p.items),3,2,p.alpha)
            a,b,l,h=solve(q);sweep.append(dict(path=path,t=t,parameters=json.dumps(parameters(q)),adaptive_lower=a['lower'],adaptive_upper=a['upper'],fixed_lower=b['lower'],fixed_upper=b['upper'],gap_lower=l,gap_upper=h))
    summary=dict(banks=args.banks+args.replication_banks,rows=len(rows),certificates=2*len(rows),closed_optima=sum(int(w['adaptive']['exact'])+int(w['fixed']['exact']) for w in witnesses),by_condition={},paired={},witness={},robust=robust,sweep_rows=len(sweep),limitations='Finite paired synthetic bank sample, not population inference; witness selected on prior results; interval bounds valid for every point in box if derivation holds; no claim that restoration always creates or increases adaptation gains; novelty not adjudicated.')
    for mode in MODES:
        rr=[r for r in rows if r['condition']==mode];summary['by_condition'][mode]=dict(strict=sum(r['gap_lower']>0 for r in rr),zero=sum(r['gap_upper']==0 for r in rr),unresolved=sum(r['gap_lower']==0 and r['gap_upper']>0 for r in rr),max_gap_lower=max(r['gap_lower'] for r in rr))
        q,a,b,l,h=centers[mode];summary['witness'][mode]=dict(parameters=parameters(q),adaptive=a,fixed=b,gap_lower=l,gap_upper=h)
    for mode in MODES[1:]:
        rr=[r for r in pairs if r['counterfactual']==mode];summary['paired'][mode]=dict(amplified=sum(r['amplification_lower']>0 for r in rr),reduced=sum(r['amplification_upper']<0 for r in rr),equal=sum(r['amplification_lower']==r['amplification_upper']==0 for r in rr),unresolved=sum(r['amplification_lower']<=0<=r['amplification_upper'] and not r['amplification_lower']==r['amplification_upper']==0 for r in rr),created=sum(r['original_gap_lower']>0 and r['control_gap_upper']==0 for r in rr))
    out.mkdir(parents=True,exist_ok=True)
    for name,data in [('grid',rows),('pairs',pairs),('sweep',sweep),('robust',robust)]:
        with (out/(name+'.csv')).open('w',newline='') as f:
            wr=csv.DictWriter(f,fieldnames=data[0]);wr.writeheader();wr.writerows(data)
    (out/'witnesses.json').write_text(json.dumps(witnesses,default=serialize,indent=2)+'\n');(out/'summary.json').write_text(json.dumps(summary,default=serialize,indent=2)+'\n')
    print(json.dumps({k:v for k,v in summary.items() if k not in ('witness','robust')},default=serialize,indent=2))
    r=next(r for r in robust if r['radius']==F(1,1000));print('radius=1/1000: gap >= %.8f; amplification vs mean >= %.8f; vs zero >= %.8f'%(r['original_gap_lower'],r['amplification_vs_mean_lower'],r['amplification_vs_zero_lower']))
    print('PASS: paired restoration study and rational box certificates')
if __name__=='__main__':main()
