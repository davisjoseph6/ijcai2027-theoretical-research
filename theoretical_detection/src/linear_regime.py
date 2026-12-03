"""Maximal initial linear segment of the minimax detection frontier.
Synthetic only. Full-support null. Rational lower/upper certificates.
The small-instance Problem limits apply. SciPy only proposes weights.
"""
from fractions import Fraction as F
from itertools import permutations, combinations, product
from functools import lru_cache
from .constrained_oracle import Problem, evaluate, exact_system, price, ALARM, QUIT
from .low_alpha import optimize_slope, columns, certificate, policy_mixture, dot, independent_solve


def slope_check(p, weights, eta):
    cols = tuple(columns(p.items, p.K, p.m))
    c = certificate(cols, weights, eta)
    if c['gap'] != 0:
        raise ValueError('an exactly closed slope certificate is required')
    return cols, c


def face_price(p, S, eta, mu, mode):
    """Maximize a + mu dot (b-S*a), over slope-tight alarm trees."""
    if mode not in ('adaptive', 'fixed') or len(mu) != p.J or min(mu) < 0:
        raise ValueError('invalid mode or multiplier')
    def solve(seq):
        @lru_cache(None)
        def visit(rest, masses, t):
            best = (F(0), QUIT)
            if t:
                a, *b = p.alarm_vector(masses, t)
                if dot(eta, b) == S*a:
                    score = a + dot(mu, [v-S*a for v in b])
                    if score > best[0]:
                        best = score, ALARM
            if t < p.K:
                for i in rest if seq is None else (seq[t],):
                    nxt = tuple(j for j in rest if j != i)
                    x,l = visit(nxt, p.advance(masses,i,0,t+1),t+1)
                    y,r = visit(nxt, p.advance(masses,i,1,t+1),t+1)
                    if x+y > best[0]:
                        best = x+y,(i,l,r)
            return best
        return visit(tuple(range(len(p.items))),p.initial(),0)
    if mode == 'adaptive':
        return solve(None)
    best = (F(0),QUIT)
    for seq in permutations(range(len(p.items)),p.K):
        v = solve(seq)
        if v[0] > best[0]: best = v
    return best


def metrics(p,mix):
    vv=[(w,evaluate(p,t)) for w,t in mix]
    return tuple(sum((w*v[j] for w,v in vv),F(0)) for j in range(p.J+1))


def fixed_check(tree,levels=None,depth=0):
    if tree in (ALARM,QUIT): return True
    if levels is None: levels={}
    i,l,r=tree
    if depth in levels and levels[depth]!=i: return False
    levels[depth]=i
    return fixed_check(l,levels,depth+1) and fixed_check(r,levels,depth+1)


def verify_endpoint(p,weights,eta,result):
    _,c=slope_check(p,weights,eta); S=c['lower']; mode=result['mode']
    mix=result['mixture']; mu=result['mu']
    if mode not in ('adaptive','fixed') or any(w<0 for w,t in mix) or sum(w for w,t in mix)!=1:
        raise ValueError('invalid mixture')
    if mode=='fixed' and not all(fixed_check(t) for w,t in mix): raise ValueError('not fixed')
    v=metrics(p,mix)
    if v!=tuple(result['metrics']) or min(v[1:])!=S*v[0] or v[0]!=result['lower']:
        raise ValueError('invalid slope-face primal')
    score,_=face_price(p,S,eta,mu,mode)
    if score!=result['price'] or min(F(1),score)!=result['upper'] or not 0<=v[0]<=result['upper']<=1:
        raise ValueError('invalid dual bound')
    if result['gap']!=result['upper']-v[0] or result['exact']!=(result['gap']==0): raise ValueError('invalid gap')
    return True


def recover(vectors,proposal,S):
    """Recover a rational vertex on the numerical support; never use an
    approximately feasible mixture on the exact face."""
    ids=[i for i,x in enumerate(proposal) if x>1e-10]
    if not ids: return None
    n=len(ids); J=len(vectors[0])-1
    rows=[[vectors[i][j]-S*vectors[i][0] for i in ids] for j in range(1,J+1)]
    best=None
    for act in combinations(rows,n-1):
        sol=exact_system([[F(1)]*n]+list(act),[F(1)]+[F(0)]*(n-1))
        if sol is None or min(sol)<0 or any(dot(row,sol)<0 for row in rows): continue
        val=dot([vectors[i][0] for i in ids],sol)
        if best is None or val>best[0]: best=val,dict(zip(ids,sol))
    return best


def endpoint(p,weights,eta,mode='adaptive',max_iterations=100):
    from scipy.optimize import linprog
    cols,c=slope_check(p,weights,eta); S=c['lower']
    initial=policy_mixture(p.items,cols,weights,c['alpha_star'])
    trees=[QUIT]+list(dict.fromkeys(t for w,t in initial if t!=QUIT))
    vectors=[evaluate(p,t) for t in trees]
    best_mix={}
    for w,t in initial:
        i=trees.index(t); best_mix[i]=best_mix.get(i,F(0))+w
    lo=c['alpha_star']; up=F(1); best_mu=(F(0),)*p.J
    score,_=face_price(p,S,eta,best_mu,mode); up=min(up,score); best_score=score
    for iteration in range(1,max_iterations+1):
        sol=linprog([-float(v[0]) for v in vectors], A_ub=[[float(S*v[0]-v[j]) for v in vectors] for j in range(1,p.J+1)], b_ub=[0.]*p.J,A_eq=[[1.]*len(vectors)],b_eq=[1.],bounds=(0,None),method='highs')
        if not sol.success: raise RuntimeError(sol.message)
        cand=recover(vectors,sol.x,S)
        if cand is not None and cand[0]>lo: lo,best_mix=cand
        mu=tuple(max(F(0),F(float(-x)).limit_denominator(10**9)) for x in sol.ineqlin.marginals)
        score,tree=face_price(p,S,eta,mu,mode)
        # Recover an exact dual vertex from active columns on the numeric support.
        js=[j for j,x in enumerate(mu) if x>0]
        active=sorted(vectors,key=lambda v:abs(v[0]+dot(mu,[x-S*v[0] for x in v[1:]])+F(float(sol.fun))))
        rows=[([v[j+1]-S*v[0] for j in js]+[-F(1)],-v[0]) for v in active]
        exact=independent_solve(rows,len(js)+1)
        if exact and min(exact[:-1],default=F(0))>=0:
            cand_mu=tuple(exact[js.index(j)] if j in js else F(0) for j in range(p.J))
            vscore,vtree=face_price(p,S,eta,cand_mu,mode)
            if vscore<=score: score,tree,mu=vscore,vtree,cand_mu
        v=evaluate(p,tree)
        assert score==v[0]+dot(mu,[x-S*v[0] for x in v[1:]])
        if score<=up: up,best_mu,best_score=score,mu,score
        assert lo<=up
        if lo==up or v in vectors: break
        trees.append(tree);vectors.append(v)
    mix=tuple((w,trees[i]) for i,w in best_mix.items() if w)
    result=dict(mode=mode,lower=lo,upper=up,gap=up-lo,exact=lo==up,metrics=metrics(p,mix),mixture=mix,mu=best_mu,price=best_score,iterations=iteration,columns=len(trees))
    verify_endpoint(p,weights,eta,result)
    return result


def all_suffix_ratios(p):
    """All actual outcome columns, including nonfavorable outcomes.
    Type-compressed suffix enumeration is inherited from Phase 8."""
    for c in columns(p.items,p.K,p.m):
        lo=c.time-len(c.suffix)+1
        for answers in product((0,1),repeat=len(c.suffix)):
            v=[F(0)]*p.J; x=F(1)
            for i,y,nu in reversed(tuple(zip(c.suffix,answers,range(lo,c.time+1)))):
                item=p.items[i]
                lr=F(item.g)/item.p if y else F(1-item.g)/(1-item.p)
                x=lr*(item.rho+(1-item.rho)*x)
                if nu<=p.J: v[nu-1]=x
            yield tuple(v)


def supporting_line(p,weights,eta,result):
    """Lift the endpoint dual to a global power bound beyond the linear face.
    The penalty makes every non-tight alarm leaf nonpositive. The returned
    line is valid for all alpha, and is tangent at an exactly closed endpoint.
    """
    verify_endpoint(p,weights,eta,result)
    _,c=slope_check(p,weights,eta); S=c['lower']; mu=result['mu']
    M=max(F(0),1/S-sum(mu)); count=0
    for R in all_suffix_ratios(p):
        count+=1
        slack=S-dot(eta,R)
        if slack<0: raise ValueError('invalid slope dual')
        if slack:
            M=max(M,(1+dot(mu,[r-S for r in R]))/slack)
    W=sum(mu)+M
    lam=S-1/W
    eta_new=tuple((u+M*v)/W for u,v in zip(mu,eta))
    intercept=result['price']/W
    actual,_=price(p,lam,eta_new,result['mode'])
    if actual!=intercept: raise ValueError('supporting-line pricing mismatch')
    return dict(penalty=M,weight=W,lambda_=lam,eta=eta_new,intercept=intercept,outcome_columns=count)


def power_upper(alpha,S,line):
    return min(F(1),S*alpha,line['lambda_']*alpha+line['intercept'])

def main():
    from .model import Item
    items=tuple(Item(str(i),F(p),F(g),F(r)) for i,(p,g,r) in enumerate([('0.6','0.1','0.1'),('0.9','0.1','0.6'),('0.9','0.2','0.1')]))
    p=Problem(items,3,2,F(1)); _,w,eta,c=optimize_slope(items,3,2)
    print('Slope:',c['lower'],'sufficient threshold:',c['alpha_star'])
    for mode in ('adaptive','fixed'):
        r=endpoint(p,w,eta,mode);print(mode, r['lower'],r['upper'])
    print('PASS: maximal linear-regime certificates')

if __name__=='__main__': main()
