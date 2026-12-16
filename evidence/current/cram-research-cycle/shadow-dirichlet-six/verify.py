"""Rebuild the proof closure from pinned sources and collect the actual kernel axiom reports."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

MAIN = 'a22121a76928ad361c9dfc333c6b1db7348b7dd6'
MATHLIB = '3bdc7047b97538f795b725dc0713c28c0f53ed10'
LEAN = '2fcce7258eeb6e324366bc25f9058293b04b7547'
HERE = Path(__file__).resolve().parent

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def git(p,*args):
    return subprocess.check_output(['git','-C',p,*args])

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('theory','lean','adapter_cache','out'):
        p.add_argument(key,type=Path)
    a=p.parse_args()
    repo,lean,cache,out=[x.resolve() for x in (a.theory,a.lean,a.adapter_cache,a.out)]
    snapshot = repo == HERE / 'upstream'
    lock=json.loads((HERE/'source-lock.json').read_text())
    if not snapshot:
        assert git(repo,'rev-parse','HEAD').decode().strip()==MAIN
    for path, expected in lock.items():
        assert sha(repo/path) == expected, path
        if not snapshot:
            assert git(repo,'show',MAIN+':'+path)==(repo/path).read_bytes(), path
    manifest=json.loads((repo/'adapters/MockThetaAnalytic/lake-manifest.json').read_text())
    for package in manifest['packages']:
        if package['type']=='git':
            assert git(cache/'.lake/packages'/package['name'],'rev-parse','HEAD').decode().strip()==package['rev']
    assert sha(HERE/'HM02Coefficients.lean') == '4563ebfb6512ebbe56ba8ff558adb08c225223aa4cc1ca7d8206712662c36ce4'
    version=subprocess.check_output([lean,'--version'],text=True).strip()
    assert LEAN in version and '4.27.0-rc1' in version
    assert git(cache/'.lake/packages/mathlib','rev-parse','HEAD').decode().strip()==MATHLIB
    assert not out.exists() or not any(out.iterdir()), 'Use a new or empty build directory'
    out.mkdir(parents=True,exist_ok=True)
    core=repo/'formal/universal'
    adapter=repo/'adapters/MockThetaAnalytic'
    pkgs=cache/'.lake/packages'
    lp=os.pathsep.join(map(str,[out,*sorted(pkgs.glob('*/.lake/build/lib/lean'))]))
    sources={}
    axioms={}
    def build(name):
        if name in sources or name in ('Std','Lean','Init') or name.startswith('Mathlib.'):
            return
        path=next(d/(name+'.lean') for d in [HERE,core,adapter] if (d/(name+'.lean')).exists())
        if path.parent in (core,adapter):
            assert lock[str(path.relative_to(repo))]==sha(path),path
        for dep in re.findall(r'^import ([\w.]+)',path.read_text(),re.M):
            build(dep)
        sources[name]=sha(path)
        print('build',name,sources[name],flush=True)
        r=subprocess.run([lean,'-DwarningAsError=true','--root='+str(path.parent),'-o',out/(name+'.olean'),path],env=dict(os.environ,LEAN_PATH=lp),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        print(r.stdout,end='',flush=True)
        r.check_returncode()
        assert 'sorryAx' not in r.stdout
        for t,x in re.findall(r"'([^'\n]+)' depends on axioms:\s*\[([^\]]*)\]",r.stdout):
            v=sorted(s.strip() for s in x.split(',') if s.strip())
            assert set(v)<={'propext','Classical.choice','Quot.sound'},(t,v)
            axioms[t]=v
        for t in re.findall(r"'([^'\n]+)' does not depend on any axioms",r.stdout):
            axioms[t]=[]
    print(MAIN,MATHLIB,version,flush=True)
    build('AuditShadowL')
    names=re.findall(r'^#print axioms ([\w.]+)',(HERE/'AuditShadowL.lean').read_text(),re.M)
    assert names and all(k in axioms for k in names)
    receipt={'baseline':MAIN,'mathlib':MATHLIB,'lean':version,'sources':sources,
        'named_axioms':{k:axioms[k] for k in names}}
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
    print('PASS',len(sources),'modules;',len(names),'named transitive axiom reports.')

if __name__=='__main__':
    if not __debug__: raise RuntimeError('assertions must be enabled')
    main()
