"""Fresh Std-only dependency closure at the reviewed Theory revision."""
import argparse, hashlib, os, pathlib, re, subprocess, sys
p = argparse.ArgumentParser()
p.add_argument('repo', type=pathlib.Path)
p.add_argument('--lean', default='lean')
p.add_argument('--out', type=pathlib.Path, required=True)
p.add_argument('modules', nargs='*')
a=p.parse_intermixed_args()
repo=a.repo.resolve()
here=pathlib.Path(__file__).resolve().parent
sha='a14a1032d0620b14c8e95d9a8f37010b64e39e6a'
assert subprocess.check_output(['git','-C',repo,'rev-parse','HEAD'],text=True).strip()==sha
version=subprocess.check_output([a.lean,'--version'],text=True).strip()
assert '4.27.0-rc1' in version
print('base',sha,version,flush=True)
dirs=[here,repo/'formal/universal',repo/'evidence/current/cram-research-cycle/p02-p03']
out=a.out.resolve()
out.mkdir(exist_ok=True,parents=True)
done=set()
def build(mod):
    if mod in done: return
    src=next((d/(mod+'.lean') for d in dirs if (d/(mod+'.lean')).is_file()),None)
    if src is None:
        assert mod.split('.')[0] in ['Init','Lean','Std'],mod
        return
    for dep in re.findall(r'^import (\w+(?:\.\w+)*)',src.read_text(),re.M): build(dep)
    done.add(mod)
    if src.parent!=here:
        rel=src.relative_to(repo)
        assert subprocess.check_output(['git','-C',repo,'show',sha+':'+str(rel)])==src.read_bytes()
    print('build',mod,hashlib.sha256(src.read_bytes()).hexdigest(),flush=True)
    subprocess.run([a.lean,'-DwarningAsError=true','--root='+str(src.parent),'-o',out/(mod+'.olean'),src],check=True,env=dict(os.environ,LEAN_PATH=str(out)))
for mod in a.modules or ['Audit']: build(mod)
