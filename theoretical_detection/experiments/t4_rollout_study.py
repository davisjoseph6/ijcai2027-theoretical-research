"""Phase 7 small-instance exact comparisons and exploratory scale tests.
All policies predeclared. Exact rational checks; independent simulation streams.
"""
import argparse,csv,json,math,random,time
from pathlib import Path
from fractions import Fraction as F
from src.model import Item
from src.budgeted_rollout import Planner,upper_bound
from src.constrained_oracle import Problem,optimize,verify,recover_primal
from src.achievability import envelope,choose_certificate,evaluate_fixed

ALPHA=F(1,20)

def make_bank(rng,n,regime):
    if regime=='qualified':
        params=[(F(rng.randrange(96,99),100),F(rng.randrange(7,14),100),F(rng.randrange(1,4),100)) for _ in range(n)]
    else:
        params=[(F(rng.randrange(5,10),10),F(rng.randrange(1,5),10),F(rng.randrange(1,10),10)) for _ in range(n)]
    return tuple(Item(str(i),*p) for i,p in enumerate(params))

def bank_data(bank): return [[i.item_id,str(i.p),str(i.g),str(i.rho)] for i in bank]

def record(b,K,m,alpha,policy,v,upper,**kw):
    return dict(policy=policy,N=len(b),K=K,m=m,alpha=str(alpha),false_alarm=str(v[0]),worst_timely=str(min(v[1:])),mean_timely=str(sum(v[1:])/len(v[1:])),rates=json.dumps(list(map(str,v[1:]))),upper=str(upper),gap_upper=str(upper-min(v[1:])),**kw)

def portfolio(vectors,alpha):
    from scipy.optimize import linprog
    n=len(vectors); J=len(vectors[0])-1
    sol=linprog([0.]*n+[-1.],A_ub=[[float(v[0]) for v in vectors]+[0.]]+[[float(-v[j]) for v in vectors]+[1.] for j in range(1,J+1)],b_ub=[float(alpha)]+[0.]*J,A_eq=[[1.]*n+[0.]],b_eq=[1.],bounds=(0,None),method='highs')
    if not sol.success: raise RuntimeError(sol.message)
    mix=recover_primal(vectors,sol.x,alpha)
    v=tuple(sum((w*vectors[i][j] for i,w in mix.items()),F(0)) for j in range(J+1))
    assert sum(mix.values())==1 and v[0]<=alpha
    best=max(range(n),key=lambda i:min(vectors[i][1:]) if vectors[i][0]<=alpha else -1)
    if min(vectors[best][1:])>min(v[1:]): v,mix=vectors[best],{best:F(1)}
    return v,mix,sol

def priced_portfolio(b,K,m,alpha,vectors,names,rounds=20):
    # LP is only over the generated columns; this is approximate pricing.
    # Cost of an individual column may exceed alpha; only its mixture must not.
    vectors=list(vectors);names=list(names);new_columns=[]
    for iteration in range(rounds):
        value,mix,sol=portfolio(vectors,alpha)
        lam=max(F(0),F(float(-sol.ineqlin.marginals[0])).limit_denominator(10**7))
        eta=tuple(max(F(0),F(float(-x)).limit_denominator(10**7)) for x in sol.ineqlin.marginals[1:]);s=sum(eta)
        eta=tuple(x/s for x in eta) if s else (F(1,K-m+1),)*(K-m+1)
        planner=Planner(b,K,m,F(1),depth=2,eta=eta)
        point=max(planner.frontier(planner.initial,2),key=lambda x:x.reward-lam*x.cost)
        candidate=planner.exact(point)
        scalar=lambda v:sum(w*x for w,x in zip(eta,v[1:]))-lam*v[0]
        if candidate in vectors or scalar(candidate)<=max(map(scalar,vectors)): break
        vectors.append(candidate);name=f'priced_{iteration}';names.append(name)
        new_columns.append(dict(name=name,eta=list(map(str,eta)),price=str(lam),cost=str(point.cost),reward=str(point.reward),vector=list(map(str,candidate)),initial_plan=point.plan))
    v,w,_=portfolio(vectors,alpha)
    return v,{names[i]:str(x) for i,x in w.items() if x},new_columns

def variant_specs():
    return [('local_depth1',dict(depth=1)),('local_depth2',dict(depth=2)),('all_index_depth2',dict(depth=2,selector='all')),('no_replan_depth2',dict(depth=2,replan=False)),('fixed_rollout',dict(depth=2,selector='fixed')),('blind_pareto',dict(depth=2,seed='blind',pareto=True)),('scan_or_blind_pareto',dict(depth=2,seed='scan',pareto=True)),('onset1_depth2',dict(depth=2,eta=(F(1),F(0)))),('onset2_depth2',dict(depth=2,eta=(F(0),F(1))))]

def small_study(rng,count):
    witness=tuple(Item(str(i),F(p,10),F(g,10),F(r,10)) for i,(p,g,r) in enumerate(((6,1,1),(9,1,6),(9,2,1))))
    banks=[witness]+[make_bank(rng,3,'broad') for _ in range(count-1)]; rows=[]; details=[]
    for k,b in enumerate(banks):
        p=Problem(b,3,2,ALPHA); ad=optimize(p);fx=optimize(p,'fixed');verify(p,ad);verify(p,fx); U=upper_bound(b,3,2,ALPHA); assert ad['lower']<=U
        variants=variant_specs()
        vecs=[(F(0),)*(p.J+1)]; names=['quit']
        for name,kwargs in variants:
            start=time.perf_counter();obj=Planner(b,3,2,ALPHA,**kwargs);v=obj.exact();elapsed=time.perf_counter()-start
            assert v[0]<=ALPHA and min(v[1:])<=ad['upper']
            vecs.append(v);names.append(name)
            rows.append(record(b,3,2,ALPHA,name,v,ad['upper'],bank=k,parameters=json.dumps(bank_data(b)),seconds=elapsed,analytic_upper=str(U)))
        v,weights,_=portfolio(vecs,ALPHA);assert min(v[1:])<=ad['upper'] and min(v[1:])>=max(min(x[1:]) for x in vecs)
        rows.append(record(b,3,2,ALPHA,'portfolio',v,ad['upper'],bank=k,parameters=json.dumps(bank_data(b)),seconds='',analytic_upper=str(U)))
        priced,pweights,columns=priced_portfolio(b,3,2,ALPHA,vecs,names)
        assert min(priced[1:])>=min(v[1:]) and min(priced[1:])<=ad['upper']
        rows.append(record(b,3,2,ALPHA,'priced_portfolio',priced,ad['upper'],bank=k,parameters=json.dumps(bank_data(b)),seconds='',analytic_upper=str(U)))
        details.append(dict(bank=k,parameters=bank_data(b),priced_weights=pweights,priced_vector=list(map(str,priced)),priced_columns=columns,adaptive_certificate=ad,fixed_certificate=fx,adaptive_lower=str(ad['lower']),adaptive_upper=str(ad['upper']),fixed_lower=str(fx['lower']),fixed_upper=str(fx['upper']),portfolio_weights={names[i]:str(w) for i,w in weights.items() if w},portfolio_vector=list(map(str,v)),portfolio_gap=str(ad['upper']-min(v[1:]))))
    return rows,details

def lr_trial(planner,rng,nu):
    state=planner.initial;u=False
    for t in range(1,planner.K+1):
        i=state[1][0];item=planner.items[i]
        if t==nu:u=True
        y=int(planner.coin(rng,F(item.g if u else item.p)))
        if u and planner.coin(rng,F(item.rho)):u=False
        _,state=planner.advance(state,i,y)
        if sum((w*(a+b) for w,(a,b) in zip(planner.eta,state[2])),F(0))>=1/planner.alpha:return t,t
    return None,planner.K

def mc(obj,trial,n,seed):
    # Each law has its own independent pseudo-random stream. No fitting.
    rates=[]; start=time.perf_counter()
    for nu in [None]+list(range(1,obj.J+1)):
        rng=random.Random(seed+100003*(nu or 0)); count=early=late=none=probes=0
        for _ in range(n):
            t,k=trial(obj,rng,nu);probes+=k
            if t is None:none+=1
            elif nu is None or nu<=t<nu+obj.m:count+=1
            elif t<nu:early+=1
            else:late+=1
        rates.append(dict(nu=nu,success=count,early=early,late=late,none=none,mean_probes=probes/n))
    # Simultaneous two-sided Hoeffding intervals within this bank/policy.
    eps=math.sqrt(math.log(2*len(rates)/.05)/(2*n)); vals=[x['success']/n for x in rates]
    return dict(false_alarm=vals[0],worst_timely=min(vals[1:]),mean_timely=sum(vals[1:])/obj.J,fa_interval=[max(0,vals[0]-eps),min(1,vals[0]+eps)],worst_interval=[max(0,min(vals[1:])-eps),min(1,min(vals[1:])+eps)],halfwidth=eps,rates=rates,seconds=time.perf_counter()-start)

def scale_study(rng,trials,seed):
    out=[];details=[]
    for case,(N,K,m,regime) in enumerate(((12,8,4,'qualified'),(24,12,4,'broad'),(48,20,5,'broad'))):
        b=make_bank(rng,N,regime); U=upper_bound(b,K,m,ALPHA)
        c=None
        try:c=choose_certificate(K,m,envelope(b),ALPHA)
        except ValueError:pass
        for j,(name,kw) in enumerate((('local_depth1',dict(depth=1)),('local_depth2',dict(depth=2)),('scan_or_blind_pareto',dict(depth=1,seed='scan',pareto=True)),('no_replan_depth2',dict(depth=2,replan=False)),('fixed_mixture_LR',dict(depth=1,selector='fixed')))):
            obj=Planner(b,K,m,ALPHA,**kw); root=obj.root()
            trial=lr_trial if name=='fixed_mixture_LR' else lambda o,r,n:o.trial(r,n)
            v=mc(obj,trial,trials,seed+10000000*case+100000000*j)
            # Exact deterministic guarantees, not inferred from MC.
            if name=='fixed_mixture_LR': certified_avg=F(0); certified_min=F(0)
            else:
                certified_avg=root.reward
                certified_min=min(obj.vector(obj.initial,root.plan)[1:]) if obj.pareto else F(0)
                if obj.pareto and c: certified_min=max(certified_min,c.timely_lower)
            row=dict(case=case,regime=regime,policy=name,N=N,K=K,m=m,trials_per_law=trials,analytic_upper=str(U),certified_FA=str(ALPHA if name=='fixed_mixture_LR' else root.cost),certified_avg=str(certified_avg),certified_min=str(certified_min),fa_est=v['false_alarm'],worst_est=v['worst_timely'],mean_est=v['mean_timely'],worst_ci_low=v['worst_interval'][0],worst_ci_high=v['worst_interval'][1],fa_ci_low=v['fa_interval'][0],fa_ci_high=v['fa_interval'][1],seconds=v['seconds'])
            out.append(row);details.append(dict(row,parameters=bank_data(b),**{'per_law':v['rates']}));print(f"N={N} K={K} {name}: FA={v['false_alarm']:.3f} worst={v['worst_timely']:.3f} avg={v['mean_timely']:.3f} seconds={v['seconds']:.2f}",flush=True)
        if c:
            fa=evaluate_fixed(b,K,m,c.ell,c.h)['false_alarm'];rates=[evaluate_fixed(b,K,m,c.ell,c.h,nu)['timely'] for nu in range(1,K-m+2)]
            out.append(dict(case=case,regime=regime,policy='fixed_certified_scan_exact',N=N,K=K,m=m,trials_per_law=0,analytic_upper=str(U),certified_FA=str(fa),certified_avg=str(sum(rates)/len(rates)),certified_min=str(min(rates)),fa_est=float(fa),worst_est=float(min(rates)),mean_est=float(sum(rates)/len(rates)),worst_ci_low=float(min(rates)),worst_ci_high=float(min(rates)),fa_ci_low=float(fa),fa_ci_high=float(fa),seconds=''))
    return out,details

def write_csv(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--seed',type=int,default=20261203);ap.add_argument('--banks',type=int,default=24);ap.add_argument('--trials',type=int,default=100);ap.add_argument('--output',default='results/t4_rollout');a=ap.parse_args()
    if not 1<=a.banks<=500 or not 1<=a.trials<=100000: raise ValueError('invalid counts')
    out=Path(a.output)
    if out.exists() and any(out.iterdir()):raise FileExistsError(out)
    out.mkdir(parents=True,exist_ok=True);rng=random.Random(a.seed)
    rows,details=small_study(rng,a.banks);write_csv(out/'exact.csv',rows);(out/'small_witnesses.json').write_text(json.dumps(details,indent=2,default=str)+'\n')
    print('Exact small study:',len(rows),'rows',flush=True)
    scale,large=scale_study(rng,a.trials,a.seed+9001);write_csv(out/'scale.csv',scale);(out/'scale_details.json').write_text(json.dumps(large,indent=2)+'\n')
    portfolios=[r for r in rows if r['policy']=='portfolio'];priced=[r for r in rows if r['policy']=='priced_portfolio'];local=[r for r in rows if r['policy']=='local_depth2'];baseline=[r for r in rows if r['policy']=='no_replan_depth2']
    summary=dict(seed=a.seed,banks=a.banks,exact_rows=len(rows),portfolio_exact=sum(F(r['gap_upper'])==0 for r in portfolios),priced_portfolio_exact=sum(F(r['gap_upper'])==0 for r in priced),priced_portfolio_mean_gap=float(sum(F(r['gap_upper']) for r in priced)/len(priced)),priced_exceeds_fixed=sum(min(map(F,d['priced_vector'][1:]))>F(d['fixed_upper']) for d in details),portfolio_mean_gap=float(sum(F(r['gap_upper']) for r in portfolios)/len(portfolios)),local_mean_gap=float(sum(F(r['gap_upper']) for r in local)/len(local)),replan_average_improvements=sum(F(x['mean_timely'])>F(y['mean_timely']) for x,y in zip(local,baseline)),replan_worst_decreases=sum(F(x['worst_timely'])<F(y['worst_timely']) for x,y in zip(local,baseline)),scale_rows=len(scale),trials_per_law=a.trials,limitations='Exact small synthetic cases; large simulations exploratory; simultaneous Hoeffding intervals per bank/policy only. No global minimax approximation ratio or general superiority. Portfolio is small-instance only. No empirical human data.')
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2));print('PASS: exact small-instance and exploratory scale study')
if __name__=='__main__':main()
