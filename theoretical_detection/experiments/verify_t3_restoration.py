"""Verify stored certificates without using SciPy or fitting another optimizer."""
import argparse,json
from pathlib import Path
from fractions import Fraction as F
from src.model import Item
from src.constrained_oracle import Problem,verify
from src.restoration_structure import probability_box,robust_primal,robust_dual,gap_interval,counterfactual,witness_problem
from experiments.verify_t3_witnesses import convert


def problem(params):
    return Problem(tuple(Item(i,F(p),F(g),F(r)) for i,p,g,r in params),3,2,F(1,20))


def checked(p,w):
    a,b=convert(w['adaptive']),convert(w['fixed'])
    for r,mode in ((a,'adaptive'),(b,'fixed')):
        assert r['mode']==mode and r['gap']==r['upper']-r['lower'] and r['exact']==(r['gap']==0)
        verify(p,r)
    return a,b


def main():
    ap=argparse.ArgumentParser();ap.add_argument('directory');args=ap.parse_args();d=Path(args.directory)
    s=json.loads((d/'summary.json').read_text());rows=json.loads((d/'witnesses.json').read_text());closed=0;groups={}
    for w in rows:
        p=problem(w['parameters']);a,b=checked(p,w);closed+=a['exact']+b['exact'];key=(w['group'],w['bank']);group=groups.setdefault(key,{})
        assert w['condition'] not in group;group[w['condition']]=(p,gap_interval(a,b))
    assert len(rows)==s['rows'] and closed==s['closed_optima'] and len(groups)==s['banks'] and 2*len(rows)==s['certificates']
    for name in ('original','zero','mean','one'):
        rr=[g[name][1] for g in groups.values()];actual=dict(strict=sum(l>0 for l,h in rr),zero=sum(h==0 for l,h in rr),unresolved=sum(l==0 and h>0 for l,h in rr),max_gap_lower=max(l for l,h in rr));assert actual==dict(s['by_condition'][name],max_gap_lower=F(s['by_condition'][name]['max_gap_lower']))
        for g in groups.values():assert g[name][0]==counterfactual(g['original'][0],name)
        if name!='original':
            v=[(g['original'][1],g[name][1]) for g in groups.values()];bounds=[(l-h2,h-l2) for (l,h),(l2,h2) in v];actual=dict(amplified=sum(l>0 for l,h in bounds),reduced=sum(h<0 for l,h in bounds),equal=sum(l==h==0 for l,h in bounds),unresolved=sum(l<=0<=h and not l==h==0 for l,h in bounds),created=sum(l>0 and h2==0 for (l,h),(l2,h2) in v));assert actual==s['paired'][name]
    centers={}
    for name,w in s['witness'].items():
        p=problem(w['parameters']);assert p==counterfactual(witness_problem(),name);a,b=checked(p,w);assert gap_interval(a,b)==(F(w['gap_lower']),F(w['gap_upper']));centers[name]=(p,a,b)
    for r in s['robust']:
        e=F(r['radius']);v={}
        for name,(p,a,b) in centers.items():
            box=probability_box(p,e);v[name]=(max(F(0),robust_primal(p,box,a)['lower']-robust_dual(p,box,b)),robust_dual(p,box,a)-robust_primal(p,box,b)['lower'])
        assert v['original']==(F(r['original_gap_lower']),F(r['original_gap_upper']))
        for name in ('zero','mean'):
            assert v[name][1]==F(r[name+'_gap_upper']) and v['original'][0]-v[name][1]==F(r['amplification_vs_'+name+'_lower'])
    print(f'PASS: {2*len(rows)} paired rational certificates; closed={closed}; 8 witness certificates; {len(s["robust"])} parameter-box rows')
if __name__=='__main__':main()
