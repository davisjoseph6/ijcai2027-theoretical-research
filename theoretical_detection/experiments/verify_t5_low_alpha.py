"""Verify exact suffix certificates without invoking an optimization solver."""
import argparse,json
from pathlib import Path
from fractions import Fraction as F
from src.model import Item,sequence_probability
from src.low_alpha import columns,certificate,policy_mixture
from src.constrained_oracle import Problem,verify,evaluate
from experiments.verify_t3_witnesses import convert


def main():
    ap=argparse.ArgumentParser();ap.add_argument('directory');args=ap.parse_args();d=Path(args.directory)
    rows=json.loads((d/'witnesses.json').read_text());s=json.loads((d/'summary.json').read_text())
    exact=oracle=column_count=0
    for row in rows:
        items=tuple(Item(i,F(p),F(g),F(r)) for i,p,g,r in row['parameters']);K,m=row['K'],row['m'];J=K-m+1
        cols=tuple(columns(items,K,m));assert len(cols)==row['columns'];column_count+=len(cols)
        # Cross-check every column by a separate forward state recursion.
        for c in cols:
            seq=tuple(items[i] for i in c.suffix);q=sequence_probability(seq,c.answers);lo=c.time-len(seq)+1
            assert q==c.q
            r=tuple(sequence_probability(seq,c.answers,nu-lo+1)/q if nu<=c.time<nu+m else F(0) for nu in range(1,J+1))
            assert r==c.ratios
        weights={i:F(w) for i,w in row['weights']};eta=tuple(map(F,row['eta']));c=certificate(cols,weights,eta)
        expected=row['certificate'];assert c==dict(lower=F(expected['lower']),upper=F(expected['upper']),gap=F(expected['gap']),alpha_star=F(expected['alpha_star']),powers=tuple(map(F,expected['powers'])))
        exact+=c['gap']==0
        for x in row['oracle_checks']:
            p=Problem(items,K,m,F(x['alpha']));a,b=convert(x['adaptive']),convert(x['fixed'])
            assert a['mode']=='adaptive' and b['mode']=='fixed'
            verify(p,a);verify(p,b);oracle+=2
            mix=policy_mixture(items,cols,weights,p.alpha)
            assert sum(w for w,t in mix)==1 and min(w for w,t in mix)>=0
            v=tuple(sum((w*evaluate(p,t)[j] for w,t in mix),F(0)) for j in range(J+1))
            assert v[0]==min(p.alpha,c['alpha_star']) and min(v[1:])==v[0]*c['lower']
            assert min(v[1:])<=b['upper'] and a['lower']<=min(F(1),p.alpha*c['upper'])
    assert len(rows)==s['total_banks'] and exact==s['slope_exact'] and column_count==s['total_columns'] and oracle==2*s['small_oracle_comparisons']
    print(f'PASS: {len(rows)} slope certificates; {exact} exact; {column_count} columns cross-checked; {oracle} full oracle certificates')

if __name__=='__main__':main()
