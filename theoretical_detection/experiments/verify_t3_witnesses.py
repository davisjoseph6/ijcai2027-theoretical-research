"""Recheck stored rational certificates independently of SciPy, without fitting."""
import argparse,json
from pathlib import Path
from fractions import Fraction as F
from src.model import Item
from src.constrained_oracle import Problem,verify


def tree(x):
    if isinstance(x,str):return x
    i,l,r=x;return (i,tree(l),tree(r))


def convert(x):
    return dict(x,lower=F(x['lower']),upper=F(x['upper']),gap=F(x['gap']),metrics=tuple(map(F,x['metrics'])),mixture=tuple((F(w),tree(t)) for w,t in x['mixture']),dual=(F(x['dual'][0]),tuple(map(F,x['dual'][1])),F(x['dual'][2])))


def main():
    ap=argparse.ArgumentParser();ap.add_argument('directory');args=ap.parse_args();d=Path(args.directory)
    s=json.loads((d/'summary.json').read_text()); rows=json.loads((d/'witnesses.json').read_text())
    exact=[0,0];strict=0;gap=F(0)
    for row in rows:
        p=Problem(tuple(Item(i,F(a),F(b),F(c)) for i,a,b,c in json.loads(row['parameters'])),s['K'],s['m'],F(s['alpha']))
        a,b=convert(row['adaptive']),convert(row['fixed'])
        for i,r in enumerate((a,b)):
            if r['mode']!=('adaptive','fixed')[i]:raise ValueError('wrong policy class')
            verify(p,r);assert r['gap']==r['upper']-r['lower'] and r['exact']==(r['gap']==0)
            exact[i]+=r['exact'];gap=max(gap,r['gap'])
        strict+=a['lower']>b['upper']
    assert len(rows)==s['banks'] and exact==[s['adaptive_exact'],s['fixed_exact']] and strict==s['strict_separations'] and gap==F(s['max_oracle_gap'])
    print(f'PASS: {2*len(rows)} rational certificates; exact adaptive/fixed={exact}; strict separations={strict}; max gap={gap}')
if __name__=='__main__':main()
