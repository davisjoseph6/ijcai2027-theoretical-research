"""Reproducible exact T2 experiment, no empirical or human data.
Fixed parameter grid and seeded heterogeneous banks. All cases reported,
including those with no certified scan. No external dependencies.
Run from theoretical_detection: python -m experiments.t2_achievability_study
"""
import argparse
import csv
import json
from fractions import Fraction as F
from itertools import product, combinations
from pathlib import Path
from random import Random
from src.model import Item
from src.mixture import onset_weights, detection_metrics
from src.impossibility import disjoint_window_bound
from src.achievability import (envelope, Envelope, qualified_pool, choose_certificate,
                               evaluate_policy, evaluate_fixed, evaluate_adaptive)


def fracdict(x):
    if isinstance(x,F): return str(x)
    if isinstance(x,dict): return {str(k):fracdict(v) for k,v in x.items()}
    if isinstance(x,(tuple,list)): return [fracdict(v) for v in x]
    return x


def bank_of(K,s,g,r):
    return tuple(Item(f'i{i:03}',1-s,g,r) for i in range(K))


def mean(xs):
    xs=tuple(xs)
    return sum(xs,F(0))/len(xs)


def prior_average(rates,K,f):
    # Forced-onset performance is reported for all eligible nu. This average
    # conditions the design prior on eligible nu, not on successful detection.
    w=onset_weights(K,f,conditional=True)
    z=sum((w[nu] for nu in rates),F(0))
    return sum((w[nu]*v['timely'] for nu,v in rates.items()),F(0))/z


def run_mixture_upper(points,cap):
    """Max uniform-mean timely detection among ex ante random mixtures of
    deterministic run thresholds with false alarm <=cap. One constraint plus
    normalization means an optimal mixture uses <=2 thresholds. Therefore
    this is also an upper bound on the best WORST-onset power in this class.
    It is not the true multi-onset minimax optimum.
    """
    feasible=[(v['mean_timely'],[(v['run'],F(1))]) for v in points if v['fa']<=cap]
    for a,b in combinations(points,2):
        if a['fa']>b['fa']: a,b=b,a
        if a['fa']<cap<b['fa']:
            t=(cap-a['fa'])/(b['fa']-a['fa'])
            v=(1-t)*a['mean_timely']+t*b['mean_timely']
            feasible.append((v,[(a['run'],1-t),(b['run'],t)]))
    return max(feasible,key=lambda x:x[0])


def separation_example(alpha):
    K,m=12,5; bank=bank_of(K,F(3,100),F(1,10),F(1,50));env=envelope(bank)
    c=choose_certificate(K,m,env,alpha);fa,rates=evaluate_policy(bank,c,env,selector='fixed')
    points=[]
    for h in range(1,K+1):
        run_fa=evaluate_fixed(bank,K,m,h,h)['false_alarm']
        run_rates={nu:evaluate_fixed(bank,K,m,h,h,nu) for nu in rates}
        powers=[v['timely'] for v in run_rates.values()]
        points.append(dict(run=h,fa=run_fa,mean_timely=mean(powers),worst_timely=min(powers)))
    points.append(dict(run='never',fa=F(0),mean_timely=F(0),worst_timely=F(0)))
    upper,mix=run_mixture_upper(points,fa)
    worst=min(v['timely'] for v in rates.values())
    assert worst>upper, (worst,upper)
    return dict(K=K,m=m,parameters=dict(slip=env.slip_max,guess=F(1,10),rho=env.restore_max),
                certificate=vars(c),scan_fa=fa,scan_worst_timely=worst,
                scan_per_onset=rates,run_thresholds=points,run_mixture_mean_upper=upper,
                maximizing_run_mixture=mix,strict_gap=worst-upper,
                interpretation='Exact separation vs ex ante mixtures of fixed run thresholds at the scan actual global false-alarm ceiling; not general detector optimality.')


def row(case,bank,K,m,alpha,method,selector,f,env=None):
    env=env or envelope(bank)
    base=dict(case=case,parameters=json.dumps(fracdict([(i.item_id,i.p,i.g,i.rho) for i in bank]),separators=(',',':')),
              N=len(bank),K=K,m=m,alpha=str(alpha),calibration=method,selector=selector,design_f=str(f),
              slip_max=str(env.slip_max),slip_min=str(env.slip_min),wrong_u_min=str(env.wrong_u_min),restore_max=str(env.restore_max))
    c=choose_certificate(K,m,env,alpha,method)
    b=disjoint_window_bound(bank,K,m,alpha)
    base['T1_failure_lower']=str(b)
    if c is None:
        return dict(base,status='no_certified_scan',ell='',h='',fa_upper='',fa_actual='',timely_cert='',worst_timely='',mean_timely='',weighted_timely='',mean_timely_delay='',mean_probes='',null_mean_probes='',early_max='',late_max='',no_alarm_max='')
    fa,rates=evaluate_policy(bank,c,env,f=f,selector=selector)
    worst=min(v['timely'] for v in rates.values()); assert b<=1-worst
    pool=qualified_pool(bank,K,env)
    if selector=='lookahead': null_metrics=evaluate_adaptive(pool,K,m,c.ell,c.h,f=f,selector=selector)
    else:
        from src.achievability import select
        seq=[];rest=pool
        for _ in range(K):
            i=select(rest,(F(1),F(0),F(0)),f,K,selector)
            seq.append(i);rest=tuple(x for x in rest if x.item_id!=i.item_id)
        null_metrics=evaluate_fixed(seq,K,m,c.ell,c.h)
    if null_metrics['false_alarm']!=fa: raise AssertionError('null metric mismatch')
    # Pool equally likely eligible onsets, then condition on timely alarm.
    mass=sum((v['timely'] for v in rates.values()),F(0))
    delay=sum((v['timely']*v['mean_timely_delay'] for v in rates.values() if v['timely']),F(0))/mass if mass else ''
    return dict(base,status='certified',ell=c.ell,h=c.h,fa_upper=str(c.false_alarm_upper),fa_actual=str(fa),
                timely_cert=str(c.timely_lower),worst_timely=str(worst),mean_timely=str(mean(v['timely'] for v in rates.values())),
                weighted_timely=str(prior_average(rates,K,f)),mean_timely_delay=str(delay),
                mean_probes=str(mean(v['mean_probes'] for v in rates.values())),null_mean_probes=str(null_metrics['mean_probes']),
                early_max=str(max(v['early'] for v in rates.values())),late_max=str(max(v['late'] for v in rates.values())),no_alarm_max=str(max(v['no_alarm'] for v in rates.values())))


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--seed',type=int,default=20261203)
    ap.add_argument('--banks',type=int,default=12)
    ap.add_argument('--output',type=Path,default=Path('results/t2_achievability'))
    a=ap.parse_args()
    if not 1<=a.banks<=1000: ap.error('banks must be 1..1000')
    if a.output.exists() and any(a.output.iterdir()): ap.error('output directory is not empty; choose a fresh path')
    rng=Random(a.seed);alpha=F(1,20);rows=[]
    # 54 parameter banks, two prior weights (prior-independent guarantees).
    for (K,m),s,g,r in product(((6,3),(12,5)),(F(2,100),F(6,100),F(12,100)),(F(1,10),F(3,10),F(1,2)),(F(1,50),F(3,20),F(1,2))):
        bank=bank_of(K,s,g,r)
        for f in (F(1,20),F(1,5)):
            rows.append(row('homogeneous_grid',bank,K,m,alpha,'union','fixed',f))
    print('Homogeneous grid:',len(rows),'rows (54 distinct banks, two prior summaries)')
    # All selectors share the same envelope and scan threshold; their realized
    # FA may differ. These comparisons are not claims of matched optimality.
    for j in range(a.banks):
        bank=tuple(Item(str(i),F(rng.choice((94,96,98)),100),F(rng.choice((10,20,30)),100),F(rng.choice((1,5,15)),100)) for i in range(6))
        for f in (F(1,20),F(1,5)):
            for selector in ('fixed','low_restore','max_gap','lookahead'):
                rows.append(row(f'heterogeneous_{j:03}',bank,5,3,alpha,'exact',selector,f))
    print('Heterogeneous grid:',a.banks,'banks,',a.banks*8,'policy/prior rows')
    # Deliberately difficult short-window regimes, not filtered out.
    for s,g,r in product((F(1,5),F(3,10)),(F(2,5),F(3,5)),(F(1,2),F(9,10))):
        rows.append(row('stress_short_window',bank_of(8,s,g,r),8,2,alpha,'union','fixed',F(1,10)))
    # Explicit finite-stock qualification demonstration: decoys are excluded
    # BEFORE probing; K distinct suitable probes must exist.
    good=bank_of(8,F(3,100),F(1,10),F(1,50));env=envelope(good)
    decoys=(Item('decoy1',F(1,2),F(1,10),F(9,10)),Item('decoy2',F(99,100),F(9,10),F(1,50)))
    full=good+decoys
    assert len(qualified_pool(full,8,env))==8
    rows.append(row('qualified_stock_with_decoys',full,8,4,alpha,'union','fixed',F(1,10),env))
    # Independent existing LR detector comparison on small fixed bank, same
    # alpha ceiling, not necessarily equal actual false alarm.
    lr_bank=bank_of(6,F(3,100),F(1,10),F(1,50)); f=F(1,10)
    fa_lr, lr_rates=detection_metrics(lr_bank,f,alpha,3)
    env=envelope(lr_bank); c=choose_certificate(6,3,env,alpha)
    fa_scan,scan_rates=evaluate_policy(lr_bank,c,env,selector='fixed')
    lr_comparison=dict(K=6,m=3,f=f,alpha=alpha,lr_fa=fa_lr,scan_fa=fa_scan,
                       lr_worst=min(lr_rates[nu]['timely'] for nu in scan_rates),
                       scan_worst=min(v['timely'] for v in scan_rates.values()),
                       warning='Same ceiling, not equal realized false-alarm rates; not a separation claim.')
    sep=separation_example(alpha)
    print('Exact run-family comparison (K=12,m=5):')
    print(f"scan FA={float(sep['scan_fa']):.8f}; worst timely={float(sep['scan_worst_timely']):.8f}")
    print(f"matched-cap run-mixture upper on worst timely={float(sep['run_mixture_mean_upper']):.8f}")
    print(f"strict certified numerical separation gap={float(sep['strict_gap']):.8f}")
    valid=[r for r in rows if r['status']=='certified']
    high=[r for r in valid if F(r['timely_cert'])>=F(9,10)]
    # Report both wins and losses instead of selecting favorable examples.
    paired={}
    for r in valid:
        if r['case'].startswith('heterogeneous_'):
            paired.setdefault((r['case'],r['design_f']),{})[r['selector']]=F(r['worst_timely'])
    comparisons={}
    for baseline in ('fixed','low_restore','max_gap'):
        counts=dict(higher=0,lower=0,equal=0)
        for v in paired.values():
            d=v['lookahead']-v[baseline];counts['higher' if d>0 else 'lower' if d<0 else 'equal']+=1
        comparisons[baseline]=counts
    summary=dict(seed=a.seed,heterogeneous_banks=a.banks,rows=len(rows),certified_rows=len(valid),
                 lookahead_vs_baselines_worst_timely_counts=comparisons,
                 no_certified_scan_rows=len(rows)-len(valid),certified_at_least_90pct_rows=len(high),
                 all_envelope_and_T1_inequality_checks_passed=True,
                 lr_comparison=lr_comparison,separation=sep,
                 limitations='Exact finite synthetic grid, not empirical calibration. Prior summaries can duplicate policies; rows are not independent statistical samples. A failed scan certificate is not impossibility. No globally constrained optimal oracle or general novelty established.')
    a.output.mkdir(parents=True,exist_ok=True)
    with (a.output/'grid.csv').open('w',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (a.output/'summary.json').write_text(json.dumps(fracdict(summary),indent=2)+'\n')
    print('Certified rows:',len(valid),'/',len(rows),'; >=90% guarantee:',len(high),'; no certified scan:',len(rows)-len(valid))
    print('PASS: exact T2 study; results in',a.output)

if __name__=='__main__': main()
