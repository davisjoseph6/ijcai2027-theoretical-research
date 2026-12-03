#!/usr/bin/env python3
"""AI-assisted private synthetic theory: exact verification of global alarm frontier.
Standard library only for verification. Full null support; one forced loss;
12 distinct identical probes. Never touches operational software or human data.
"""
from fractions import Fraction as F
from math import lcm
from pathlib import Path
import argparse
import json

K, m, J = 12, 5, 8
DEN = 5000**K
P, G, R = F(97,100), F(1,10), F(1,50)
ALPHA = F('4869213481956782056959/200000000000000000000000')
SCAN = F('15091204409942713104695607/15625000000000000000000000')
RUN = F('50042468636835875256375792/52198377224581003758076027')

def check(ok,msg):
    if not ok: raise ValueError(msg)

def path_table():
    """Integer prefix masses over common denominator DEN; bit 1 = wrong.
    Heap index 1=root, children 2i (correct), 2i+1 (wrong).
    Forward filtering with exact scaled mastered/unmastered masses.
    """
    size=2**(K+1)
    result=[[0]*(J+1) for _ in range(size)]
    for h in range(J+1):
        states=[(1,0)]
        for t in range(K+1):
            factor=5000**(K-t)
            for k,(M,U) in enumerate(states):
                result[2**t+k][h]=(M+U)*factor
            if t==K: break
            next_states=[]
            for M,U in states:
                if h==t+1: M,U=0,M+U
                for pm,pu in ((97,10),(3,90)):
                    next_states.append((50*M*pm+U*pu,49*U*pu))
            states=next_states
    for n in range(1,2**K):
        check(all(a==b+c for a,b,c in zip(result[n],result[2*n],result[2*n+1])), 'prefix law inconsistency')
    check(result[1]==[DEN]*(J+1),'root normalization')
    for n in range(1,size):
        t=n.bit_length()-1
        for nu in range(1,J+1):
            if not nu<=t<nu+m: result[n][nu]=0
    return result

def verify_prefix_laws(table):
    """Independent dwell-length summation at full histories, then marginalize.
    No filtering recurrence. A common denominator is 100^K * 50^K.
    The final dwell component is right censored (no restoration coin required).
    """
    from itertools import product
    full=[[0]*(J+1) for _ in range(len(table))]
    for index,answers in enumerate(product((0,1),repeat=K),2**K):
        counts=[0]
        for a in answers: counts.append(counts[-1]+a)
        nwrong=counts[-1]
        full[index][0]=3**nwrong*97**(K-nwrong)*50**K
        for nu in range(1,J+1):
            remaining=K-nu+1
            for dwell in range(1,remaining+1):
                wrong_u=counts[nu-1+dwell]-counts[nu-1]
                wrong_m=nwrong-wrong_u
                emit=90**wrong_u*10**(dwell-wrong_u)*3**wrong_m*97**(K-dwell-wrong_m)
                duration=49**(dwell-1)*50**(K-dwell+(dwell==remaining))
                full[index][nu]+=emit*duration
    for n in range(2**K-1,0,-1):
        full[n]=[a+b for a,b in zip(full[2*n],full[2*n+1])]
    check(full[1]==[DEN]*(J+1),'independent normalization mismatch')
    count=0
    for n in range(1,len(table)):
        t=n.bit_length()-1
        for nu in range(1,J+1):
            if not nu<=t<nu+m: full[n][nu]=0
        check(full[n]==table[n],f'independent prefix likelihood mismatch {n}')
        count+=1
    return count

def evaluate(table,leaves):
    """Exact null and timely masses for an antichain of nonroot alarm leaves."""
    check(len(set(leaves))==len(leaves),'duplicate leaf')
    s=set(leaves)
    for n in s:
        check(type(n)==int and 2<=n<len(table),'invalid leaf')
        k=n//2
        while k:
            check(k not in s,'alarm leaves not an antichain')
            k//=2
    return tuple(F(sum(table[n][j] for n in s),DEN) for j in range(J+1))

def exact_price(table,lam,eta):
    """Globally maximize eta dot b-lambda*a over every causal stopping rule.
    Integer arithmetic, one common denominator for all rewards.
    """
    check(lam>=0 and len(eta)==J and min(eta)>=0 and sum(eta)==1,'dual infeasible')
    d=lcm(*(x.denominator for x in (lam,*eta)))
    w=[int(-lam*d),*(int(e*d) for e in eta)]
    W=[0]*len(table); stop=[False]*len(table)
    for n in range(len(table)-1,0,-1):
        cont=W[2*n]+W[2*n+1] if 2*n<len(table) else 0
        r=sum(v*u for v,u in zip(table[n],w)) if n>1 else -1
        if r>cont: W[n]=r;stop[n]=True
        else: W[n]=cont
    leaves=[]; stack=[1]
    while stack:
        n=stack.pop()
        if W[n]==0: continue
        if stop[n]: leaves.append(n)
        elif 2*n<len(table): stack.extend((2*n+1,2*n))
    price=F(W[1],d*DEN)
    v=evaluate(table,leaves)
    check(price==sum(e*b for e,b in zip(eta,v[1:]))-lam*v[0],'pricing tree mismatch')
    return price,leaves

def detector_leaves(kind,start=1,end=K,r=2,ell=4):
    """First alarm leaves for a prescribed finite-memory detector."""
    result=[]
    def walk(n,t,ans):
        hit=False
        if t>=start:
            seq=ans[start-1:]
            if kind=='scan': hit=len(seq)>=ell and sum(seq[-ell:])>=r
            else: hit=len(seq)>=r and all(seq[-r:])
        if hit: result.append(n)
        elif t<end:
            walk(2*n,t+1,ans+(0,));walk(2*n+1,t+1,ans+(1,))
    walk(1,0,())
    return result

def verify(source):
    table=path_table()
    prefix_count=verify_prefix_laws(table)
    scan=evaluate(table,detector_leaves('scan'))
    check(scan[0]==ALPHA and min(scan[1:])==SCAN,'scan anchor mismatch')
    w1=F('2056698667231003758076027/52198377224581003758076027')
    q=F('218095554231003758076027/52198377224581003758076027')
    upper=F(0);count=0
    for s in range(1,K+1):
        for e in range(s,K+1):
            for r in range(1,e-s+2):
                v=evaluate(table,detector_leaves('run',s,e,r))
                upper=max(upper,w1*v[1]+(1-w1)*v[-1]);count+=1
    check(count==364 and upper==RUN,'run upper mismatch')
    r1=evaluate(table,detector_leaves('run',1,K,2));r2=evaluate(table,detector_leaves('run',8,K,1))
    mixture=[(1-q)*a+q*b for a,b in zip(r1,r2)]
    check(min(mixture[1:])==RUN and mixture[0]<=ALPHA,'run mixture mismatch')
    cert=json.loads(source.read_text())
    check(cert['alpha']==str(ALPHA),'wrong alpha')
    mix=[F(0)]*(J+1);mass=F(0)
    for row in cert['mixture']:
        w=F(row['weight']);check(w>=0,'negative weight');mass+=w
        v=evaluate(table,row['alarm_leaves'])
        for j in range(J+1):mix[j]+=w*v[j]
    check(mass==1 and mix[0]<=ALPHA,'infeasible root mixture')
    lam=F(cert['lambda']);eta=tuple(map(F,cert['eta']))
    price,_=exact_price(table,lam,eta)
    lower=min(mix[1:]);bound=price+lam*ALPHA
    check(lower<=bound and lower>=SCAN,'global interval invalid')
    check(lower==F(cert['lower']) and bound==F(cert['upper']),'certificate values mismatch')
    check(lower==bound,'exact global optimum not closed')
    print('Independent prefix nodes checked (including root):',prefix_count)
    print('Run policies checked:',count)
    print('Common FA ceiling:',float(ALPHA))
    print('Run-family exact optimum:',float(RUN))
    print('Rolling-count detector:',float(SCAN))
    print('Global feasible policy FA:',float(mix[0]))
    print('Global certified lower:',float(lower))
    print('Global certified upper:',float(bound))
    print('Global certificate width:',str(bound-lower),float(bound-lower))
    print('Gap of global feasible policy over scan:',float(lower-SCAN))
    print('Scan regret upper bound:',float(bound-SCAN))
    print('Deterministic stopping trees in mixture:',len(cert['mixture']))
    print('PASS: exact rational global certificate; not human review')
    return {'alpha':str(ALPHA),'run_optimum':str(RUN),'scan':str(SCAN),'global_lower':str(lower),'global_upper':str(bound),'width':str(bound-lower),'independent_prefix_nodes':prefix_count,'per_onset_global':[str(v) for v in mix[1:]],'mixture_false_alarm':str(mix[0]),'scan_regret_upper':str(bound-SCAN),'scan_regret_lower':str(lower-SCAN),'stopping_trees':len(cert['mixture'])}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--certificate',type=Path,default=Path(__file__).with_name('certificate.json'))
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    result=verify(args.certificate)
    if args.output:
        with args.output.open('x') as out: json.dump(result,out,indent=2);out.write('\n')
