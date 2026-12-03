#!/usr/bin/env python3
"""Private AI-assisted exact comparison; Python standard library only.
No operational quiz, participant data, or network access.
"""
from fractions import Fraction as F
from collections import defaultdict
from itertools import product
import argparse
import json
from pathlib import Path

K, m, J = 12, 5, 8
p, g, rho = F(97,100), F(1,10), F(1,50)
DEN = 100**K * 50**K
SCAN = ('count',1,K,2,4)
RUN1 = ('run',1,K,2,0)
RUN2 = ('run',8,K,1,0)

def check(ok, message):
    if not ok:
        raise ValueError(message)

def law(spec, nu):
    kind,start,end,r,ell=spec
    alive={(0,0):F(1)} # hidden state U indicator, detector state
    alarms=[F(0)]*(K+1)
    for t in range(1,end+1):
        nxt=defaultdict(F)
        for (u,s),v in alive.items():
            if t==nu: u=1
            q=g if u else p
            for wrong,prob in ((0,q),(1,1-q)):
                b=v*prob
                if t<start: a=0; hit=False
                elif kind=='run': a=s+1 if wrong else 0; hit=a>=r
                else:
                    a=((s<<1)|wrong)&((1<<ell)-1)
                    hit=t-start+1>=ell and a.bit_count()>=r
                if hit: alarms[t]+=b
                elif u:
                    nxt[1,a]+=b*(1-rho); nxt[0,a]+=b*rho
                else: nxt[0,a]+=b
        alive=nxt
    check(sum(alarms)+sum(alive.values())==1,'DP mass mismatch')
    return tuple(alarms)

def direct_history_masses():
    """Independent dwell-length mixture: no recursive latent-state update."""
    histories=list(product((0,1),repeat=K)) # 1=wrong
    weights=[]
    for nu in [None,*range(1,J+1)]:
        row=[]
        for ans in histories:
            prefix=[0]
            for b in ans: prefix.append(prefix[-1]+b)
            if nu is None:
                w=prefix[-1]; num=3**w*97**(K-w)*50**K
            else:
                remain=K-nu+1; num=0
                for length in range(1,remain+1):
                    wu=prefix[nu-1+length]-prefix[nu-1]
                    wm=prefix[-1]-wu
                    emit=90**wu*10**(length-wu)*3**wm*97**(K-length-wm)
                    dwell=49**(length-1)*50**(K-length+(length==remain))
                    num+=emit*dwell
            row.append(num)
        check(sum(row)==DEN,'direct mixture not normalized')
        weights.append(row)
    return histories,weights

def first_alarm(spec, ans):
    kind,start,end,r,ell=spec
    for t in range(start,end+1):
        if kind=='run':
            if t-start+1>=r and all(ans[t-r:t]): return t
        elif t-start+1>=ell and sum(ans[t-ell:t])>=r: return t
    return 0

def direct_laws(spec,histories,weights):
    stops=[first_alarm(spec,a) for a in histories]
    result=[]
    for row in weights:
        masses=[0]*(K+1)
        for t,v in zip(stops,row):
            if t: masses[t]+=v
        result.append(tuple(F(x,DEN) for x in masses))
    return result

def metrics(laws):
    a=sum(laws[0]); b=[]; delays=[]; early=[]; late=[]; never=[]
    for nu,ls in enumerate(laws[1:],1):
        timely=sum(ls[nu:nu+m]); b.append(timely)
        early.append(sum(ls[:nu])); late.append(sum(ls[nu+m:])); never.append(1-sum(ls))
        delays.append(sum((t-nu+1)*ls[t] for t in range(nu,nu+m))/timely if timely else None)
    return a,b,early,late,never,delays

def encode(x):
    if isinstance(x,F): return str(x)
    if isinstance(x,(list,tuple)): return [encode(i) for i in x]
    if isinstance(x,dict): return {k:encode(v) for k,v in x.items()}
    return x

def run(output):
    histories,weights=direct_history_masses()
    specs=[('run',s,e,r,0) for s in range(1,K+1) for e in range(s,K+1) for r in range(1,e-s+2)]
    check(len(specs)==364,'wrong family size')
    rows={}; all_laws={}
    for spec in [SCAN,*specs]:
        laws=[law(spec,nu) for nu in [None,*range(1,J+1)]]
        check(laws==direct_laws(spec,histories,weights),f'DP/path mismatch {spec}')
        rows[spec]=metrics(laws); all_laws[spec]=laws
    a,b,*_=rows[SCAN]
    a1,b1,*_=rows[RUN1]; a2,b2,*_=rows[RUN2]
    t=(b1[-1]-b1[0])/((b2[0]-b1[0])-(b2[-1]-b1[-1]))
    w=(b2[-1]-b1[-1])/((b1[0]-b1[-1])-(b2[0]-b2[-1]))
    check(0<=t<=1 and 0<=w<=1,'invalid mixture or weights')
    mix=[(1-t)*x+t*y for x,y in zip(b1,b2)]
    risk=(1-t)*a1+t*a2
    upper=w*b1[0]+(1-w)*b1[-1]
    check(min(mix)==upper and upper>=0,'primal/dual mismatch')
    check(all(w*rows[s][1][0]+(1-w)*rows[s][1][-1]<=upper for s in specs),'dual infeasible')
    check(risk<=a and min(b)>upper,'strict feasible separation not established')
    check(a==F('4869213481956782056959/200000000000000000000000'),'original scan null mismatch')
    check(min(b)==F('15091204409942713104695607/15625000000000000000000000'),'original scan power mismatch')
    mix_laws=[tuple((1-t)*x+t*y for x,y in zip(u,v)) for u,v in zip(all_laws[RUN1],all_laws[RUN2])]
    eps=F(1,10000)
    robust_gap=min(b)-upper-4*K*eps
    robust_fa=a+K*eps
    check(robust_gap>0 and robust_fa<=F(1,20),'robust box bound failed')
    names=('timely','early','late','no_alarm','conditional_delay_including_onset_probe')
    summary={'K':K,'m':m,'N':K,'p':p,'g':g,'rho':rho,'run_rules':len(specs),'never_alarm_rule':1,
             'histories_per_hypothesis':len(histories),'hypotheses':len(weights),
             'policy_hypothesis_distributions_checked':(len(specs)+1)*len(weights),
             'scan':{'spec':SCAN,'false_alarm':a,'worst_timely':min(b),'per_onset':dict(zip(names,rows[SCAN][1:]))},
             'optimal_run_mixture':{'specs':[RUN1,RUN2],'probabilities':[1-t,t],'false_alarm':risk,'worst_timely':min(mix),'per_onset':dict(zip(names,metrics(mix_laws)[1:]))},
             'certificate':{'onset_weights':[w,*[F(0)]*(J-2),1-w],'upper_without_risk_constraint':upper,'gap':min(b)-upper,'risk_slack':a-risk},
             'robust_box':{'coordinate_radius':eps,'scan_false_alarm_upper':robust_fa,'gap_lower':robust_gap,'common_ceiling':F(1,20)},
             'status':'PASS_EXACT_ARITHMETIC_NOT_PEER_REVIEW'}
    output.mkdir(parents=True,exist_ok=False)
    (output/'summary.json').write_text(json.dumps(encode(summary),indent=2)+'\n')
    (output/'run_family.json').write_text(json.dumps(encode([{'spec':s,'false_alarm':rows[s][0],'timely':rows[s][1]} for s in specs]),indent=2)+'\n')
    print('Run policies:',len(specs),'+ never alarm; arbitrary ex ante mixture')
    print('Complete binary histories per law:',len(histories))
    print('DP versus direct full-history first-alarm distributions:',summary['policy_hypothesis_distributions_checked'])
    print('Scan: FA',float(a),'worst timely',float(min(b)))
    print('Optimal run mixture: FA',float(risk),'worst timely',float(upper))
    print('Exact gap:',min(b)-upper,'=',float(min(b)-upper))
    print('Certified box radius:',eps,'gap lower:',float(robust_gap),'scan FA upper:',float(robust_fa))
    print('PASS: all exact comparisons and global mixture certificate')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    run(parser.parse_args().output)
