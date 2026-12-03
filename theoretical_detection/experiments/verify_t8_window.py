"""Re-evaluate saved threshold mixtures and upper bounds without LP solver."""
import sys,json
from pathlib import Path
from fractions import Fraction as F
from src.model import Item
from src.window_detector import Window,roc_bound
from src.budgeted_rollout import upper_bound
from src.constrained_oracle import Problem,verify

def tree(x): return x if isinstance(x,str) else (x[0],tree(x[1]),tree(x[2]))

def main(path):
    data=json.loads((Path(path)/'witnesses.json').read_text());count=0;certs=0
    for d in data:
        items=tuple(Item(i,F(p),F(g),F(r)) for i,p,g,r in d['items']);K,m,alpha=d['K'],d['m'],F(d['alpha']);old=upper_bound(items,K,m,alpha);roc=roc_bound(items,K,m,alpha)
        assert old==F(d['old_upper']) and roc==F(d['roc_upper'])
        if d['oracle']:
            o=d['oracle'];o={**o,**{k:F(o[k]) for k in ('lower','upper','gap')},'metrics':tuple(map(F,o['metrics'])),'mixture':tuple((F(w),tree(t)) for w,t in o['mixture']),'dual':(F(o['dual'][0]),tuple(map(F,o['dual'][1])),F(o['dual'][2]))};verify(Problem(items,K,m,alpha),o);assert o['lower']<=min(old,roc);certs+=1
        for method in d['methods']:
            w=Window(items,K,m,method['selector'],method['score']); mix=[(F(x),None if y is None else F(y)) for x,y in method['mixture']]; assert all(x>=0 for x,y in mix) and sum(x for x,y in mix)==1
            vec=[(x,w.metrics(y)) for x,y in mix];actual=tuple(sum(x*v[j] for x,v in vec) for j in range(w.J+1)); assert actual==tuple(map(F,method['metrics'])) and actual[0]==alpha and min(actual[1:])<=min(old,roc)
            if d['oracle']: assert min(actual[1:])<=o['upper']
            count+=1
    print(f'PASS: {len(data)} cases; {count} matched-risk policies; {certs} global oracle certificates')

if __name__=='__main__': main(sys.argv[1])
