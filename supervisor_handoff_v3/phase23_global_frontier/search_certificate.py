#!/usr/bin/env python3
"""Optional AI-assisted numerical discovery; exact verification is separate.
Requires numpy and scipy. Floating LP output is never accepted as a proof.
"""
import numpy as np
from scipy.optimize import linprog
from fractions import Fraction as F
from pathlib import Path
import json
import argparse
from verify_global_frontier import *

def solve_linear(A,b):
    n=len(b); mat=[list(r)+[v] for r,v in zip(A,b)]
    for c in range(n):
        r=next((r for r in range(c,n) if mat[r][c]),None)
        if r is None: raise ValueError('singular')
        mat[c],mat[r]=mat[r],mat[c]
        piv=mat[c][c];mat[c]=[v/piv for v in mat[c]]
        for j in range(n):
            if j!=c and mat[j][c]:
                u=mat[j][c];mat[j]=[a-u*b for a,b in zip(mat[j],mat[c])]
    return [r[-1] for r in mat]

def run(output):
    table=path_table(); T=np.array([[float(F(v,DEN)) for v in row] for row in table]);
    leaves=[[],detector_leaves('scan'),detector_leaves('run',1,K,2),detector_leaves('run',8,K,1)]
    vectors=[evaluate(table,l) for l in leaves]
    seen={tuple(l) for l in leaves}
    for it in range(500):
        V=np.array(vectors,dtype=float).T; C=len(vectors)
        obj=np.zeros(C+1);obj[-1]=-1
        U=np.vstack([np.r_[V[0],0],np.c_[-V[1:],np.ones(J)]])
        sol=linprog(obj,A_ub=U,b_ub=np.r_[float(ALPHA),np.zeros(J)],A_eq=[np.r_[np.ones(C),0]],b_eq=[1],bounds=(0,None),method='highs',options={'dual_feasibility_tolerance':1e-9,'primal_feasibility_tolerance':1e-9})
        check(sol.success,sol.message)
        lam=-sol.ineqlin.marginals[0];eta=-sol.ineqlin.marginals[1:]
        rewards=T@np.r_[-lam,eta]; W=np.maximum(rewards,0); stop=np.zeros(len(T),dtype=bool)
        for t in range(K,0,-1):
            l=2**t;h=2*l;cont=W[2*l:2*h:2]+W[2*l+1:2*h:2] if t<K else np.zeros(l)
            stop[l:h]=rewards[l:h]>cont;W[l:h]=np.maximum(rewards[l:h],cont)
        new=[]; stack=[2,3]
        while stack:
            n=stack.pop()
            if W[n]<=0:continue
            if stop[n]:new.append(n)
            elif 2*n<len(T):stack.extend((2*n+1,2*n))
        new.sort();pr=float(W[2]+W[3]); ub=pr+lam*float(ALPHA)
        if it%10==0 or ub-sol.x[-1]<1e-9: print(it,C,sol.x[-1],ub,flush=True)
        if ub-sol.x[-1]<2e-10 or tuple(new) in seen: break
        seen.add(tuple(new));leaves.append(new);vectors.append(evaluate(table,new))
    else: raise ValueError('iteration limit')
    ids=[i for i,x in enumerate(sol.x[:-1]) if x>1e-11]
    # Attempt exact solve on active support and active master constraints.
    active=[j for j,s in enumerate(sol.ineqlin.residual) if s<1e-8]
    print('active',active,'support',ids,flush=True)
    from itertools import combinations
    w=None; er=None
    for comb in combinations(active,len(ids)):
        A=[[F(1)]*len(ids)+[F(0)]];b=[F(1)]
        for j in comb:
            A.append([vectors[i][j] for i in ids]+[F(0 if j==0 else -1)]); b.append(ALPHA if j==0 else F(0))
        try: q=solve_linear(A,b)
        except ValueError: continue
        ww=q[:-1]; v=[sum(vectors[i][j]*x for i,x in zip(ids,ww)) for j in range(J+1)]
        if min(ww)>=0 and v[0]<=ALPHA and min(v[1:])>=q[-1] and abs(float(q[-1])-sol.x[-1])<1e-8:
            w=ww;er=q[-1];break
    if w is None:
        w=[F(float(sol.x[i])).limit_denominator(10**12) for i in ids]; w=[x/sum(w) for x in w]
        risk=sum(vectors[i][0]*x for i,x in zip(ids,w)); scale=min(F(1),ALPHA/risk) if risk else F(1);w=[x*scale for x in w]
        if sum(w)<1: ids.append(0);w.append(1-sum(w))
    # Solve exact dual from equality on positive columns and nonzero dual coordinates.
    positive=[j for j,v in enumerate([lam,*eta]) if v>1e-10]
    dual=None
    for sub in combinations(ids,len(positive)):
        A=[[F(j!=0) for j in positive]+[F(0)]];b=[F(1)]
        for i in sub:
            A.append([vectors[i][j]*(1 if j else -1) for j in positive]+[F(-1)]);b.append(F(0))
        try:q=solve_linear(A,b)
        except ValueError:continue
        ww=[F(0)]*(J+1)
        for j,v in zip(positive,q[:-1]):ww[j]=v
        if min(ww)<0 or sum(ww[1:])!=1:continue
        price,_=exact_price(table,ww[0],ww[1:]);
        if price==q[-1]:dual=ww;break
    if dual is None:
        la=F(float(lam)).limit_denominator(10**12);ee=[F(float(max(v,0))).limit_denominator(10**12) for v in eta];ee=[e/sum(ee) for e in ee];dual=[la,*ee]
    price,_=exact_price(table,dual[0],dual[1:]);upper=price+dual[0]*ALPHA
    v=[sum(vectors[i][j]*x for i,x in zip(ids,w)) for j in range(J+1)];lower=min(v[1:])
    cert={'alpha':str(ALPHA),'lambda':str(dual[0]),'eta':[str(e) for e in dual[1:]],'mixture':[{'weight':str(x),'alarm_leaves':sorted(leaves[i])} for i,x in zip(ids,w) if x], 'lower':str(lower),'upper':str(upper)}
    with output.open('x') as out:json.dump(cert,out,indent=2);out.write('\n')
    print('exact',float(lower),float(upper),float(upper-lower),flush=True)
    print('exact equality',lower==upper,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);run(p.parse_args().output)
