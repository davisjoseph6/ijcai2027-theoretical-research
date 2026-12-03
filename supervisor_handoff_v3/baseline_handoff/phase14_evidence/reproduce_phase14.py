#!/usr/bin/env python3
"""Read-only Git snapshot and selected synthetic reproducibility audit.
Run in the existing theory venv. No deployment, network, or Git writes.
"""
import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
import zipfile

BASE = 'd0ee0b49194ba2504d8f24bc2754ce19bdb1f10b'
PIN = 'e69f6bc'
BRANCH = 'research/ijcai2027-historical-loss-theory-20261203'
PREFIX = 'theoretical_detection/'
MODULES = 'achievability budgeted_rollout constrained_oracle impossibility linear_regime low_alpha mixture model restoration_structure robust_detection suffix_structure window_detector'.split()
EXPERIMENTS = '''t1_gap_search t2_achievability_study t3_constrained_study t3_restoration_study t4_rollout_study t5_low_alpha_study t6_linear_regime_study t7_robust_study t8_window_study t9_suffix_structure_study verify_core_witnesses_independent verify_t3_restoration verify_t3_witnesses verify_t4_rollout verify_t5_low_alpha verify_t6_linear_regime verify_t7_robust verify_t8_window'''.split()
ALLOWED = {f'PHASE{i}_README.md' for i in range(3,14)} | {f'src/{m}.py' for m in MODULES} | {f'tests/test_{m}.py' for m in MODULES if m != 'model'} | {f'experiments/{m}.py' for m in EXPERIMENTS} | {'reference_phase12/selected_witnesses.json'}
WINDOW = [(20261216,2,10,9,1,7,2),(20261217,2,10,9,0,8,2),(20261218,12,50,40,2,43,12)]
SUFFIX = [(20261219,18,44,39,35,9,99,26),(20261220,24,56,51,43,13,127,32)]

def require(condition, message):
    if not condition: raise RuntimeError(message)

def git(repo,*args):
    return subprocess.check_output(['git','-C',str(repo),*args],stderr=subprocess.PIPE,env={**os.environ,'GIT_OPTIONAL_LOCKS':'0'})

def digest(path):
    with path.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def write_json(path,value):
    path.write_text(json.dumps(value,indent=2,sort_keys=True)+'\n',encoding='utf-8')

def names(raw): return [x.decode('utf-8') for x in raw.split(b'\0') if x]

def snapshot(repo,commit,source):
    entries=git(repo,'ls-tree','-r','-z',commit,'--',PREFIX)
    files=[]
    for entry in entries.split(b'\0'):
        if not entry: continue
        meta, name=entry.split(b'\t',1); mode,kind,oid=meta.decode().split(); name=name.decode()
        require(name.startswith(PREFIX),'outside theory prefix')
        relative=name[len(PREFIX):]
        require(relative in ALLOWED,f'unexpected tracked path: {relative}')
        require(mode in ('100644','100755') and kind=='blob',f'nonregular Git entry: {relative}')
        files.append((relative,oid))
    require({x for x,_ in files}==ALLOWED,'tracked source differs from expected 53-file allowlist: '+str(sorted(ALLOWED-{x for x,_ in files})))
    for relative,oid in files:
        dest=source/relative; dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(git(repo,'cat-file','blob',oid))
    return sorted(x for x,_ in files)

def check_summary(path,expected):
    data=json.loads(path.read_text())
    for k,v in expected.items(): require(data.get(k)==v,f'{path.name}: {k}: expected {v}, got {data.get(k)}')
    return data

def run_logged(command,cwd,log,env,contains=()):
    print('RUN',log.name,flush=True)
    with log.open('w',encoding='utf-8') as f:
        f.write('COMMAND: '+json.dumps(command)+'\n');f.flush()
        process=subprocess.run(command,cwd=cwd,env=env,stdout=f,stderr=subprocess.STDOUT)
    text=log.read_text(encoding='utf-8',errors='replace')
    require(process.returncode==0,f'command failed, see {log}')
    for token in contains: require(token in text,f'missing expected marker {token!r}: {log}')
    print('PASS',log.name,flush=True)
    return text

def manifest(out):
    target=out/'SHA256SUMS'
    paths=sorted(p for p in out.rglob('*') if p.is_file() and p!=target)
    target.write_text(''.join(f'{digest(p)}  {p.relative_to(out).as_posix()}\n' for p in paths),encoding='utf-8')

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repo',type=Path,default=Path.home()/'ijcai2027_theory')
    ap.add_argument('--output',type=Path,required=True,help='new directory outside Git worktree')
    ap.add_argument('--extended',action='store_true',help='re-run all five Phase 11/13 studies and Phase 11 verifiers')
    args=ap.parse_args(); repo=args.repo.resolve();out=args.output.resolve()
    root=Path(git(repo,'rev-parse','--show-toplevel').decode().strip()).resolve()
    require(root==repo,'--repo must be worktree root')
    require(not out.is_relative_to(repo),'output must be outside theory worktree')
    require(git(repo,'branch','--show-current').decode().strip()==BRANCH,'wrong theory branch')
    commit=git(repo,'rev-parse','HEAD').decode().strip()
    require(commit.startswith(PIN),'HEAD does not match audited Phase 13 commit; do not silently change pin')
    require(not git(repo,'status','--porcelain','--untracked-files=no').strip(),'tracked working tree/index not clean')
    subprocess.run(['git','-C',str(repo),'merge-base','--is-ancestor',BASE,commit],check=True)
    changed=names(git(repo,'diff','--name-only','-z',BASE,commit))
    require(len(changed)==53 and all(x.startswith(PREFIX) for x in changed),'unexpected baseline diff')
    require({x[len(PREFIX):] for x in changed}==ALLOWED,'baseline diff does not match allowlist')
    require(not out.exists(),'refusing to overwrite an existing output directory')
    os.umask(0o077);out.mkdir(parents=True,mode=0o700);(out/'logs').mkdir();(out/'results').mkdir()
    status={'status':'INCOMPLETE','commit':commit,'base':BASE,'started_utc':datetime.now(timezone.utc).isoformat(),'extended':args.extended,'completed':[],'limitations':['Existing virtual environment, not fresh dependency installation','Selected experiments only; no human proof review, novelty determination, calibration or production validation','Hashes establish integrity, not authenticity or independent review']}
    write_json(out/'audit.json',status)
    try:
        require(sys.version_info >= (3,11),'Python >=3.11 required')
        versions={x:importlib.metadata.version(x) for x in ('numpy','scipy')}
        write_json(out/'environment.json',{'python':platform.python_version(),'implementation':platform.python_implementation(),'os':platform.system(),'machine':platform.machine(),'packages':versions})
        (out/'requirements-observed.txt').write_text(''.join(f'{k}=={v}\n' for k,v in versions.items()))
        (out/'changed_files.txt').write_text('\n'.join(sorted(changed))+'\n')
        shutil.copyfile(Path(__file__),out/'reproduce_phase14.py')
        with tempfile.TemporaryDirectory(prefix='ijcai-phase14-') as tmp:
            source=Path(tmp)/'theory';source.mkdir()
            files=snapshot(repo,commit,source)
            with zipfile.ZipFile(out/'theory_source.zip','w',zipfile.ZIP_DEFLATED) as z:
                for name in files: z.write(source/name,name)
            env={**os.environ,'PYTHONNOUSERSITE':'1','PYTHONDONTWRITEBYTECODE':'1','PYTHONHASHSEED':'0','OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'}
            env.pop('PYTHONPATH',None);env.pop('PYTHONHOME',None);env.pop('PYTHONOPTIMIZE',None)
            def run(label,module,*flags,markers=()):
                text=run_logged([sys.executable,'-B','-m',module,*map(str,flags)],source,out/'logs'/f'{label}.txt',env,markers)
                status['completed'].append(label);write_json(out/'audit.json',status);return text
            text=run('regression','unittest','discover','-s','tests','-v',markers=('Ran 99 tests','OK'))
            require(re.search(r'^Ran 99 tests\b',text,re.M) and not re.search(r'\b(?:skipped|expected failures|unexpected successes)=',text),'test count or skipped tests mismatch')
            run('core_witnesses','experiments.verify_core_witnesses_independent',markers=('PASS: 8 Phase 6 global certificates, 2 Phase 9 endpoint certificates, 2 Phase 9 global certificates, full-path slope bound','725400841/82335046500','34843/619380'))
            run('suffix_benchmark','src.suffix_structure',markers=('19234337489671396/1028920188239325','PASS: suffix-sum and monotone recurrence certificates'))
            if args.extended:
                for seed,banks,n,improved,wins,losses,certs in WINDOW:
                    label=f't8_{seed}';path=out/'results'/label
                    run(label,'experiments.t8_window_study','--seed',seed,'--banks',banks,'--output',path,markers=('PASS: exact matched-risk window study',))
                    check_summary(path/'summary.json',dict(seed=seed,banks_per_scale=banks,cases=n,rows=n*7,strict_roc_improvements=improved,aware_beats_all_listed_baselines=wins,aware_below_best_baseline=losses,oracle_certificates=certs))
                    run(label+'_verify','experiments.verify_t8_window',path,markers=(f'PASS: {n} cases; {n*7} matched-risk policies; {certs} global oracle certificates',))
                for seed,banks,n,small,rec,nonmono,pathchecks,strict in SUFFIX:
                    label=f't9_{seed}';path=out/'results'/label
                    run(label,'experiments.t9_suffix_structure_study','--seed',seed,'--banks',banks,'--output',path,markers=('PASS: suffix structure study',))
                    check_summary(path/'summary.json',dict(seed=seed,random_banks=2*banks,cases=n,small_lp_checks=small,closed_lp=small,recurrence_certificates=rec,nonmonotone=nonmono,independent_path_check_groups=pathchecks,strict_upper_over_exact=strict))
            # A second snapshot hash check detects accidental edits to the copy.
            with zipfile.ZipFile(out/'theory_source.zip') as z:
                require(all(hashlib.sha256(z.read(n)).hexdigest()==digest(source/n) for n in files),'source mutated during tests')
        require(git(repo,'rev-parse','HEAD').decode().strip()==commit,'original HEAD changed during run')
        require(not git(repo,'status','--porcelain','--untracked-files=no').strip(),'original tracked worktree changed during run')
        status['status']='PASS';status['tracked_files']=len(files)
    except BaseException as exc:
        status['status']='FAILED';status['error']=str(exc);raise
    finally:
        status['finished_utc']=datetime.now(timezone.utc).isoformat();write_json(out/'audit.json',status);manifest(out)
    print('PASS: selected reproducibility audit',out)
    print('No Git writes, deployment, human data, or approval actions performed.')

if __name__=='__main__':main()
