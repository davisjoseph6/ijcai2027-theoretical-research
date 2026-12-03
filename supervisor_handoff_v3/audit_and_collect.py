#!/usr/bin/env python3
"""Private evidence audit and collection. Not a proof checker or approval tool.
Only copies manifest-listed artifacts and explicitly named reproductions.
Does not execute input scripts, access a network, or alter original directories.
"""
import argparse
import hashlib
import json
from fractions import Fraction as F
from math import factorial, perm
from pathlib import Path
import re
import shutil
import tempfile
import os

BASE = 'e69f6bc77e151ddefdd3a5dbe2732cafe9246aef'
PHASES = {
    'phase19_two_probe': (9, [('reference_default/summary.json','reproduced_default/summary.json'), ('reference_default/cases.json','reproduced_default/cases.json'), ('reference_replication/summary.json','reproduced_replication/summary.json'), ('reference_replication/cases.json','reproduced_replication/cases.json')]),
    'phase20_suffix_fpt': (10, [('reference_default/summary.json','reproduced_default/summary.json'), ('reference_default/cases.json','reproduced_default/cases.json'), ('reference_replication/summary.json','reproduced_replication/summary.json'), ('reference_replication/cases.json','reproduced_replication/cases.json')]),
    'phase21_novelty': (5, [('reference/results.json','reproduced/results.json')]),
    'phase22_matched_risk': (8, [('reference/summary.json','reproduced/summary.json'), ('reference/run_family.json','reproduced/run_family.json')]),
    'phase23_global_frontier': (7, [('reference_summary.json','reproduced_summary.json')]),
}

def check(ok,msg):
    if not ok: raise ValueError(msg)

def file_at(root,name):
    name = name.removeprefix('./')
    parts = name.split('/')
    check(name and not any(p in ('','.', '..') for p in parts) and '\\' not in name, f'unsafe path {name!r}')
    p = root
    for part in parts:
        p = p / part
        check(not p.is_symlink(), f'symlink refused: {p}')
    check(p.is_file(),f'missing regular file: {p}')
    return p

def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def manifest(root, expected=None):
    entries={}
    for line in file_at(root,'SHA256SUMS').read_text().splitlines():
        match=re.fullmatch(r'([a-f0-9]{64}) [ *](.+)',line)
        check(match is not None, f'invalid manifest at {root}')
        h,name=match.groups(); name=name.removeprefix('./')
        check(name not in entries and name!='SHA256SUMS',f'duplicate or self-referential manifest: {name}')
        check(sha(file_at(root,name))==h,f'hash mismatch: {root/name}')
        entries[name]=h
    check(bool(entries) and (expected is None or len(entries)==expected),f'wrong manifest length: {root}')
    return entries

def load(root,name): return json.loads(file_at(root,name).read_text())

def phase_checks(root, recent_only=False):
    report={}; sources={}
    for i,(name,(n,pairs)) in enumerate(PHASES.items()):
        if recent_only and i<2: continue
        d=root/name; entries=manifest(d,n); extra={}
        for a,b in pairs:
            check(a in entries,f'reference absent from manifest: {a}')
            check(file_at(d,a).read_bytes()==file_at(d,b).read_bytes(),f'reproduction differs: {d/b}')
            extra[b]=entries[a]
        report[name]={'manifest_files':len(entries),'identical_reproductions':len(extra)}
        sources[name]=(d,{**entries,**extra,'SHA256SUMS':sha(file_at(d,'SHA256SUMS'))})
    if not recent_only:
        for phase,expected,keys in [
          ('phase19_two_probe',(128,120,82076),('total_cases','exact_full_lp_comparisons','full_alarm_paths_checked')),
          ('phase20_suffix_fpt',(108,96,71188),('total_cases','full_lp_comparisons','alarm_paths_checked'))]:
            d=root/phase; rows=[load(d,f'reference_{kind}/summary.json') for kind in ('default','replication')]
            check(all(r['all_certificates_pass'] is True for r in rows),phase+' certificate status')
            check(tuple(sum(r[k] for r in rows) for k in keys)==expected,phase+' totals')
            report[phase]['totals']=dict(zip(keys,expected))
    return report,sources

def check_science(root):
    # Cross-check archived exact metrics, rather than rerunning the solvers.
    a=load(root/'phase21_novelty','reference/results.json')
    check(a['status']=='PASS_EXACT_ARITHMETIC_NOT_PEER_REVIEW','sharpness status')
    check({(r['m'],F(r['rho'])==1) for r in a['cases']}=={(m,b) for m in range(2,6) for b in (True,False)} and len(a['cases'])==8,'sharpness case set')
    for r in a['cases']:
        m=r['m']; check(r['N']==r['K']==2*m-1 and r['J']==m,'sharpness dimensions')
        check(r['ordered_suffixes']==perm(r['N'],m) and r['uniquely_exposed_suffixes']==factorial(m),'sharpness counts')
        check(r['weighted_comparisons']==factorial(m)*(perm(r['N'],m)-1) and F(r['minimum_exact_support_gap'])>=F(1,4),'sharpness comparison count/margin')
    check(sum(r['weighted_comparisons'] for r in a['cases'])==a['total_weighted_comparisons']==3669560,'weighted total')
    check(sum(r['latent_lr_checks'] for r in a['cases'])==a['total_latent_lr_checks']==7104,'latent total')
    s=a['scalar_counterexample']; check(F(s['full_slope'])==F(11,2) and F(s['scalar_first_max_only_slope'])==F(81,16) and F(s['difference'])==F(7,16),'scalar counterexample')
    d=load(root/'phase22_matched_risk','reference/summary.json'); rows=load(root/'phase22_matched_risk','reference/run_family.json')
    K,m,N=d['K'],d['m'],d['N']; J=K-m+1
    check((K,m,N)==(12,5,12) and (F(d['p']),F(d['g']),F(d['rho']))==(F(97,100),F(1,10),F(1,50)),'baseline model')
    check(d['policy_hypothesis_distributions_checked']==(364+1)*(J+1)==3285,'distribution comparison count')
    bank={tuple(r['spec']):r for r in rows}
    check(len(bank)==len(rows)==364 and set(bank)=={('run',s,e,r,0) for s in range(1,K+1) for e in range(s,K+1) for r in range(1,e-s+2)},'run family not exhaustive')
    scan,run=d['scan'],d['optimal_run_mixture']; w=tuple(map(F,d['certificate']['onset_weights'])); U=F(d['certificate']['upper_without_risk_constraint'])
    check(len(w)==J and min(w)>=0 and sum(w)==1,'run dual')
    for r in rows:
        check(0<=F(r['false_alarm'])<=1 and len(r['timely'])==J and all(0<=F(b)<=1 for b in r['timely']),'invalid run row')
    check(max(sum(wi*F(b) for wi,b in zip(w,r['timely'])) for r in rows)==U,'run upper support')
    t=tuple(map(F,run['probabilities'])); selected=[bank[tuple(s)] for s in run['specs']]
    check(len(t)==len(selected) and min(t)>=0 and sum(t)==1,'run mixture weights')
    b=[sum(q*F(r['timely'][j]) for q,r in zip(t,selected)) for j in range(J)]
    risk=sum(q*F(r['false_alarm']) for q,r in zip(t,selected))
    check(b==list(map(F,run['per_onset']['timely'])) and min(b)==U==F(run['worst_timely']) and risk==F(run['false_alarm']),'run mixture mismatch')
    for det in (scan,run):
        po=det['per_onset']; parts=[list(map(F,po[k])) for k in ('early','timely','late','no_alarm')]
        check(all(len(x)==J and all(0<=v<=1 for v in x) for x in parts),'invalid probability partitions')
        check(all(sum(x[j] for x in parts)==1 for j in range(J)),'probability partitions do not sum to one')
        check(min(parts[1])==F(det['worst_timely']),'worst onset inconsistent')
        check(all(1<=F(v)<=m for v in po['conditional_delay_including_onset_probe']),'conditional delay out of bounds')
    alpha=F(scan['false_alarm']); v=F(scan['worst_timely']); gap=v-U
    check(risk<=alpha and gap==F(d['certificate']['gap'])>0 and alpha-risk==F(d['certificate']['risk_slack']),'matched cap/gap')
    box=d['robust_box']; eps=F(box['coordinate_radius']); robust=gap-4*K*eps
    check(robust==F(box['gap_lower'])>0 and alpha+K*eps==F(box['scan_false_alarm_upper'])<=F(box['common_ceiling']),'robustness arithmetic')
    e=load(root/'phase23_global_frontier','reference_summary.json'); cert=load(root/'phase23_global_frontier','certificate.json')
    L,H=F(e['global_lower']),F(e['global_upper'])
    check(F(e['alpha'])==alpha==F(e['mixture_false_alarm']) and F(e['run_optimum'])==U and F(e['scan'])==v,'cross-phase anchors')
    check(L==H==F(cert['lower'])==F(cert['upper']) and F(e['width'])==0 and U<v<L<=1,'closed global certificate')
    check(F(cert['alpha'])==alpha and len(e['per_onset_global'])==J and all(F(x)==L for x in e['per_onset_global']),'global onset anchors')
    check(F(e['scan_regret_upper'])==F(e['scan_regret_lower'])==L-v,'exact regret')
    check(e['independent_prefix_nodes']==2**(K+1)-1 and len(cert['mixture'])==e['stopping_trees']==9,'global size anchors')
    check(sum(F(r['weight']) for r in cert['mixture'])==1 and all(F(r['weight'])>=0 for r in cert['mixture']),'global mixture weights')
    eta=list(map(F,cert['eta'])); check(len(eta)==J and min(eta)>=0 and sum(eta)==1 and F(cert['lambda'])>=0,'global dual signs')
    return {'sharpness_cases':8,'weighted_comparisons':3669560,'run_rules':364,'normalized_onset_partitions':2*J,'common_false_alarm_ceiling':str(alpha),'run_risk':str(risk),'run_optimum':str(U),'scan':str(v),'global_optimum':str(L),'exact_global_width':'0','scan_minus_run':str(gap),'global_minus_scan':str(L-v),'robust_gap_lower':str(robust),'t3_reported_gap':'34843/619380'}

def prior_checks(root):
    entries=manifest(root); report=load(root,'handoff_status.json')
    check(report['baseline_commit']==BASE and report['phase14_hashes_verified']==30 and report['missing_working_references']==[],'prior handoff anchors')
    check(len(report['working_reference_files_present'])==13 and all(report['working_reference_files_present'].values()),'prior missing references')
    for name in report['working_reference_files_present']:
        check('ai_assisted_working_references/'+name in entries,'prior reference not covered by manifest')
    original=manifest(root/'phase14_evidence',30)
    check(all(entries.get('phase14_evidence/'+n)==h for n,h in original.items()),'nested manifest mismatch')
    audit=load(root/'phase14_evidence','audit.json'); check(audit['commit']==BASE and audit['status']=='PASS' and audit['extended'] is True and audit['tracked_files']==53,'phase14 audit anchors')
    # Do not copy private user-supplied records into this pre-review dossier.
    entries={n:h for n,h in entries.items() if not n.startswith('user_supplied_records/')}
    return entries,{'phase14_hashes':len(original),'baseline_commit':BASE,'working_references':13,'prior_files_copied':len(entries)}

def copy_verified(source,entries,dest):
    for n,h in entries.items():
        p=file_at(source,n); target=dest/n; target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(p,target); check(sha(target)==h,f'copy hash mismatch {n}')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proof-dir',required=True,type=Path);p.add_argument('--prior-handoff',type=Path);p.add_argument('--output',required=True,type=Path);p.add_argument('--recent-only',action='store_true',help='Test only Phases 21–23; not full dossier')
    args=p.parse_args();os.umask(0o077)
    root=args.proof_dir.expanduser().resolve();out=args.output.expanduser().resolve();prior=args.prior_handoff.expanduser().resolve() if args.prior_handoff else None
    try:
        check(not out.exists(),'output exists; choose a fresh directory'); check(not out.is_relative_to(root) and (prior is None or not out.is_relative_to(prior)),'output must be outside input directories')
        check(args.recent_only or prior is not None,'full collection requires prior handoff')
        reports,sources=phase_checks(root,args.recent_only);metrics=check_science(root)
        status={'status':'RECENT_EVIDENCE_CHECKED' if args.recent_only else 'COLLECTED_FOR_SUPERVISOR_REVIEW','scientific_approval':'NOT_ASSESSED','independent_human_review':'DEFERRED','final_novelty_adjudication':'DEFERRED','submission_eligibility':'NOT_ASSESSED','phase_checks':reports,'cross_phase_arithmetic':metrics,'limitations':['Checks stored manifests, reproduction equality, and selected cross-phase arithmetic, not proofs or independent authorship.','No automatic verification of source authenticity, priority, or classroom calibration.','Phase 18 not included; its contents were not available for inspection.','Five formal review records deliberately excluded; keep genuine originals separately.','Private AI-assisted dossier, not anonymous submission material.']}
        out.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='.phase24-',dir=out.parent) as tmp:
            dst=Path(tmp)/'dossier';dst.mkdir()
            if prior is not None and not args.recent_only:
                entries,info=prior_checks(prior);status['prior_handoff']=info
                copy_verified(prior,entries,dst/'baseline_handoff')
                # Preserve the old manifest as a record, not a new verification claim for omitted private records.
                shutil.copyfile(file_at(prior,'SHA256SUMS'),dst/'baseline_handoff'/'ORIGINAL_SHA256SUMS.txt')
            for name,(d,entries) in sources.items():copy_verified(d,entries,dst/name)
            for n in ('SCIENTIFIC_AUDIT.md','README.md','audit_and_collect.py'):
                shutil.copyfile(Path(__file__).with_name(n),dst/n)
            (dst/'audit_status.json').write_text(json.dumps(status,indent=2)+'\n')
            (dst/'SHA256SUMS').write_text(''.join(f'{sha(f)}  {f.relative_to(dst).as_posix()}\n' for f in sorted(dst.rglob('*')) if f.is_file()))
            manifest(dst);dst.rename(out)
        print(json.dumps(status,indent=2));print('PASS: evidence collection and cross-phase arithmetic; scientific approval NOT assessed')
    except (ValueError,OSError,KeyError,TypeError,IndexError) as e:p.exit(1,f'ERROR: {e}\n')
if __name__=='__main__':main()
