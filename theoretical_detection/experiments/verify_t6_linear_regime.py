"""Verify archived Phase 9 rational witnesses without SciPy optimization."""
import argparse,csv,json
from pathlib import Path
from fractions import Fraction as F
from src.model import Item
from src.constrained_oracle import Problem,verify
from src.linear_regime import slope_check,verify_endpoint,supporting_line,power_upper
from experiments.verify_t3_witnesses import tree,convert
from experiments.t6_linear_regime_study import summary


def decode(r):
    return dict(r,lower=F(r['lower']),upper=F(r['upper']),gap=F(r['gap']),metrics=tuple(map(F,r['metrics'])),mixture=tuple((F(w),tree(t)) for w,t in r['mixture']),mu=tuple(map(F,r['mu'])),price=F(r['price']))


def main():
    ap=argparse.ArgumentParser();ap.add_argument('directory');args=ap.parse_args();d=Path(args.directory)
    s=json.loads((d/'summary.json').read_text());ws=json.loads((d/'witnesses.json').read_text());csvrows=list(csv.DictReader((d/'endpoints.csv').open()));rows=[]
    if len(ws)!=len(csvrows): raise ValueError('row mismatch')
    for w,row in zip(ws,csvrows):
        p=Problem(tuple(Item(i,F(a),F(b),F(c)) for i,a,b,c in w['parameters']),w['K'],w['m'],F(1))
        weights={int(i):F(x) for i,x in w['weights']};eta=tuple(map(F,w['eta']));_,c=slope_check(p,weights,eta);S=c['lower']
        for k,v in c.items():
            stored=tuple(map(F,w['slope'][k])) if isinstance(v,tuple) else F(w['slope'][k]);assert stored==v
        rr={mode:decode(w['results'][mode]) for mode in ('adaptive','fixed')};ll={}
        for mode,r in rr.items():
            assert r['mode']==mode;verify_endpoint(p,weights,eta,r);line=supporting_line(p,weights,eta,r);ll[mode]=line
            for key,v in line.items():
                stored=tuple(map(F,w['lines'][mode][key])) if isinstance(v,tuple) else F(w['lines'][mode][key]);assert stored==v
        a,f=rr['adaptive'],rr['fixed'];assert f['lower']<=a['upper'] and c['alpha_star']<=f['lower']
        for x in w['checks']:
            alpha=F(x['alpha']);mode=x['mode'];r=rr[mode];o=convert(x['oracle']);assert o['mode']==mode;verify(Problem(p.items,p.K,p.m,alpha),o)
            ub=power_upper(alpha,S,ll[mode]);assert F(x['upper'])==ub and o['lower']<=ub
            if alpha<=r['lower']:assert o['lower']<=S*alpha<=o['upper']
            if alpha>r['upper']:assert ub<S*alpha
        calc=dict(label=w['label'],N=len(p.items),K=p.K,m=p.m,slope=S,sufficient=c['alpha_star'],adaptive_lower=a['lower'],adaptive_upper=a['upper'],fixed_lower=f['lower'],fixed_upper=f['upper'],adaptive_exact=a['exact'],fixed_exact=f['exact'],extension_fixed=f['lower']-c['alpha_star'],extension_adaptive=a['lower']-c['alpha_star'],strict_endpoint_gap=max(F(0),a['lower']-f['upper']),adaptive_next_slope=ll['adaptive']['lambda_'],fixed_next_slope=ll['fixed']['lambda_'],outcome_columns=ll['adaptive']['outcome_columns'])
        assert all(str(v)==row[k] for k,v in calc.items());rows.append(calc)
    expected=summary(rows,ws,s['seed'],s['random_banks'])
    for k,v in expected.items():assert (F(s[k]) if isinstance(v,F) else s[k])==v
    print(f"PASS: {2*len(ws)} endpoint certificates; exact={s['exact_endpoints']}; {2*len(ws)} supporting lines; {s['oracle_certificates']} full oracle certificates; strict endpoint gaps={s['strict_endpoint_gaps']}")

if __name__=='__main__':main()
