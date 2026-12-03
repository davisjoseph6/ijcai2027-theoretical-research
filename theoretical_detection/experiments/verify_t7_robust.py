"""Verify LP certificates with a separate path-law evaluator, no SciPy calls."""
import argparse, json
from fractions import Fraction as F
from pathlib import Path
from src.model import Item, sequence_probability
from src.robust_detection import Box, all_trees, verify_lp, WindowBet
from src.achievability import choose_certificate


def unpack(t):
    if isinstance(t,str): return t
    i,a,b=t;return (i,unpack(a),unpack(b))


def path_vector(items,K,m,tree):
    J=K-m+1; v=[F(0)]*(J+1)
    def walk(t,seq,ans):
        if t=='quit':return
        if t=='alarm':
            v[0]+=sequence_probability(seq,ans)
            for nu in range(1,J+1):
                if nu<=len(ans)<nu+m:v[nu]+=sequence_probability(seq,ans,nu)
            return
        i,l,r=t;walk(l,seq+(items[i],),ans+(0,));walk(r,seq+(items[i],),ans+(1,))
    walk(tree,(),());return tuple(v)


def independent_matrix(b,K,m,mode):
    ts=all_trees(len(b.center),K,mode);A=set();B=set()
    for items in b.vertices():
        v=[path_vector(items,K,m,t) for t in ts]
        A.add(tuple(x[0] for x in v));B.update(tuple(x[j] for x in v) for j in range(1,K-m+2))
    return ts,tuple(sorted(A)),tuple(sorted(B))


def independent_metrics(b,K,m,mix):
    if sum(w for w,t in mix)!=1 or any(w<0 for w,t in mix):raise ValueError('bad mixture')
    rows=[]
    for items in b.vertices():
        vectors=[(w,path_vector(items,K,m,t)) for w,t in mix]
        rows.append(tuple(sum(w*v[j] for w,v in vectors) for j in range(K-m+2)))
    return max(v[0] for v in rows),min(x for v in rows for x in v[1:])


def main():
    ap=argparse.ArgumentParser();ap.add_argument('directory');args=ap.parse_args();d=Path(args.directory)
    rows=json.loads((d/'witnesses.json').read_text());summary=json.loads((d/'summary.json').read_text());alpha=F(1,20);closed=0;bad=0;beats=0;strict=0
    for w in rows:
        row=w['row'];m=row['m'];items=tuple(Item(i['item_id'],F(i['p']),F(i['g']),F(i['rho'])) for i in w['items']);b=Box(items,tuple(tuple(tuple(map(F,r)) for r in v) for v in w['intervals']))
        assert b==Box.radius(items,F(row['radius']))
        nom=tuple((F(a),unpack(t)) for a,t in w['nominal']['mixture']);fa,power=independent_metrics(b,2,m,nom)
        assert (fa,power)==(F(row['nominal_box_fa']),F(row['nominal_box_power']));bad+=fa>alpha
        c=min(F(1),alpha/fa) if fa else F(1)
        assert fa*c==F(row['scaled_box_fa']) and power*c==F(row['scaled_box_power'])
        for robust in (False,True):
            f,p=independent_metrics(b,2,m,((F(1),WindowBet(b,2,m,alpha,robust).tree()),));key='robust_e' if robust else 'nominal_e'
            assert (f,p)==(F(row[key+'_fa']),F(row[key+'_power']))
            if robust:assert f<=alpha
        for mode in ('adaptive','fixed'):
            r=w[mode];assert r['mode']==mode
            ts,A,B=independent_matrix(b,2,m,mode)
            weights=tuple(map(F,r['weights']));lam=tuple(map(F,r['lam']));eta=tuple(map(F,r['eta']))
            result=verify_lp(ts,A,B,alpha,weights,lam,eta)
            assert tuple((v,t) for v,t in zip(weights,ts) if v)==tuple((F(v),unpack(t)) for v,t in r['mixture'])
            assert all(result[k]==F(r[k]) for k in ('lower','upper','risk','gap'))
            assert result['lower']==F(row[mode+'_lower']) and result['upper']==F(row[mode+'_upper'])
            closed+=result['gap']==0
        beats+=F(row['adaptive_lower'])>F(row['scaled_box_power']);strict+=F(row['adaptive_lower'])>F(row['fixed_upper'])
    assert len(rows)==summary['rows'] and closed==summary['exact_optima'] and bad==summary['nominal_violations'] and beats==summary['robust_beats_scaled'] and strict==summary['strict_robust_adaptive_separation']
    items=tuple(Item(str(i),F(97,100),F(1,10),F(1,50)) for i in range(12))
    for row in summary['scan']:
        b=Box.radius(items,F(row['radius']));c=choose_certificate(12,5,b.envelope(),alpha,'exact');assert bool(c)==row['certified']
        if c: assert c.false_alarm_upper==F(row['fa_upper']) and c.timely_lower==F(row['timely_lower']) and c.ell==row['ell'] and c.h==row['h']
    print(f'PASS: {2*len(rows)} robust LP certificates; closed={closed}; nominal violations={bad}; independent alarm-path evaluator')
if __name__=='__main__':main()
