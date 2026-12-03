"""Re-evaluate small-instance policy mixtures and exact Phase 5 certificates.
No SciPy optimizer invoked; does not certify large MC estimates as exact.
"""
import argparse,csv,json
from pathlib import Path
from fractions import Fraction as F
from src.model import Item
from src.budgeted_rollout import Planner,Point,upper_bound
from src.constrained_oracle import Problem,verify
from experiments.verify_t3_witnesses import convert
from experiments.t4_rollout_study import variant_specs

def plan(x):
    if x[0] in ('quit','wait'):return tuple(x)
    if x[0]=='probe':return (x[0],x[1],plan(x[2]),plan(x[3]))
    if x[0]=='mix':return (x[0],F(x[1]),plan(x[2]),plan(x[3]))
    raise ValueError('unknown plan')

def check(d):
    rows=list(csv.DictReader((d/'exact.csv').open())); data=json.loads((d/'small_witnesses.json').read_text());count=0
    for w in data:
        idx=w['bank'];b=tuple(Item(i,F(p),F(g),F(r)) for i,p,g,r in w['parameters']);p=Problem(b,3,2,F(1,20))
        ad,fx=(convert(w[key]) for key in ('adaptive_certificate','fixed_certificate'))
        verify(p,ad);verify(p,fx);assert ad['mode']=='adaptive' and fx['mode']=='fixed'
        assert (ad['lower'],ad['upper'],fx['lower'],fx['upper'])==tuple(F(w[k]) for k in ('adaptive_lower','adaptive_upper','fixed_lower','fixed_upper'))
        vectors={'quit':(F(0),)*(p.J+1)}
        for name,kw in variant_specs():vectors[name]=Planner(b,p.K,p.m,p.alpha,**kw).exact()
        for col in w['priced_columns']:
            obj=Planner(b,p.K,p.m,F(1),depth=2,eta=tuple(map(F,col['eta'])))
            pt=Point(F(col['cost']),F(col['reward']),plan(col['initial_plan']))
            assert obj.value(obj.initial,pt.plan)==(pt.cost,pt.reward)
            v=obj.exact(pt);assert v==tuple(map(F,col['vector']));vectors[col['name']]=v;count+=1
        for label,key in (('portfolio','portfolio_weights'),('priced_portfolio','priced_weights')):
            mix={k:F(v) for k,v in w[key].items()};assert sum(mix.values())==1 and min(mix.values())>=0
            v=tuple(sum((weight*vectors[k][j] for k,weight in mix.items()),F(0)) for j in range(p.J+1));assert v[0]<=p.alpha
            expected=w['portfolio_vector' if label=='portfolio' else 'priced_vector'];assert v==tuple(map(F,expected));vectors[label]=v
        for row in [r for r in rows if int(r['bank'])==idx]:
            v=vectors[row['policy']];assert v[0]==F(row['false_alarm']) and min(v[1:])==F(row['worst_timely']) and tuple(map(F,json.loads(row['rates'])))==v[1:]
            assert F(row['upper'])==ad['upper'] and F(row['gap_upper'])==ad['upper']-min(v[1:]) and F(row['analytic_upper'])==upper_bound(b,p.K,p.m,p.alpha)
    assert len(rows)==len(data)*(len(variant_specs())+2)
    print(f'PASS: {len(data)} banks, {len(rows)} exact policy rows, {2*len(data)} oracle certificates, {count} priced columns')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('directory');a=ap.parse_args();check(Path(a.directory))
if __name__=='__main__':main()
