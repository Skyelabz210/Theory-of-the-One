"""Replay the source-pinned join with the established analytic and Mathlib dependency caches."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import zipfile

HEAD = "17995a3354fd6997ba53be1766095a36af53b360"
CRANK = "de2f89a187d98135357261cf3bb07d42aa5656b6"
ML = "3bdc7047b97538f795b725dc0713c28c0f53ed10"
HERE = Path(__file__).resolve().parent

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for flag in ["repo","bin","cache-tree","out"]:
        p.add_argument("--"+flag, required=True, type=Path)
    args = p.parse_args()
    repo, binary, cache, out = [v.resolve() for v in (args.repo,args.bin,args.cache_tree,args.out)]
    def git(path,*cmd):
        return subprocess.check_output(["git","-C",path,*cmd])
    assert git(repo,"rev-parse","HEAD").decode().strip()==HEAD
    version = subprocess.check_output([binary/"lean","--version"],text=True)
    assert "4.27.0-rc1" in version and "2fcce7258eeb6e324366bc25f9058293b04b7547" in version
    print(version.strip(),HEAD,CRANK,flush=True)
    out.mkdir(parents=True,exist_ok=True)
    built=out/"lib"; built.mkdir(exist_ok=True)
    adapter=repo/"adapters/MockThetaAnalytic"
    cached=cache/"adapters/MockThetaAnalytic"
    evidence=repo/"evidence/current/cram-research-cycle"
    packages=cached/".lake/packages"
    paths=[]
    for pkg in json.loads((adapter/"lake-manifest.json").read_text())["packages"]:
        if pkg["type"]=="git":
            path=packages/pkg["name"]
            assert git(path,"rev-parse","HEAD").decode().strip()==pkg["rev"]
            if pkg["name"]=="mathlib": assert pkg["rev"]==ML
            paths.append(path/".lake/build/lib/lean")
    c05=evidence/"c05-all-degree"
    src=out/"pr9"
    src.mkdir()  # require a fresh output directory
    core=src/"formal/universal"
    core.mkdir(parents=True)
    for name, blob in {'CrankParitySectors': 'ab672caac8977ffa96f098c5f9fc811d59731a6b', 'CrankParitySummation': 'ff65c4171f7291bcd4f61f57364f118f40896604', 'CrankParityProduct': 'b9b092214695ed78436ee148de828da5ed1a4bbd', 'CrankShadowRecurrence': '098cf1808058186c97949daaea81a4af71b36487'}.items():
        f=HERE/"prerequisites"/(name+".lean")
        actual=subprocess.check_output(["git","hash-object",f],text=True).strip()
        assert actual==blob,(name,actual,blob)
        shutil.copyfile(f,core/f.name)
        print("PR9 source blob",name,blob,flush=True)
    with zipfile.ZipFile(c05/"c05-quintuple-checkpoint.zip") as z:
        patch=z.read("c05-quintuple.patch")
    for raw in (patch,(c05/"c05-compose.patch").read_bytes()):
        subprocess.run(["git","apply","--no-index","-"],input=raw,cwd=src,check=True)
    curcore=repo/"formal/universal"
    oldcore=src/"formal/universal"
    oldadapter=src/"adapters/MockThetaAnalytic"
    oldmath=packages/"mathlib"
    # Prepare a complete Mathlib namespace overlay; only these two extra pinned files are rebuilt.
    target=built/"Mathlib"
    (target/"Algebra").mkdir(parents=True,exist_ok=True)
    for sub in ("","Algebra"):
        for f in (oldmath/".lake/build/lib/lean/Mathlib"/sub).iterdir():
            if sub and f.name.split(".")[0] in ("DualNumber","TrivSqZeroExt"): continue
            dest=target/sub/f.name
            if not dest.exists(): dest.symlink_to(f,target_is_directory=f.is_dir())
    env=dict(os.environ,LEAN_PATH=os.pathsep.join(map(str,[built,*paths,cached/".lake/build/lib/lean"])))
    (out/"lean-path.txt").write_text(env["LEAN_PATH"])
    def compile(name,source,base):
        rel=name.replace(".","/")
        dst=built/(rel+".olean")
        dst.parent.mkdir(parents=True,exist_ok=True)
        print("build",name,digest(source),flush=True)
        subprocess.run([binary/"lean","-DwarningAsError=true","--root="+str(base),
                        "-o",dst,source],cwd=base,env=env,check=True)
    for name in ("Mathlib.Algebra.TrivSqZeroExt","Mathlib.Algebra.DualNumber"):
        rel=name.replace(".","/")+".lean"
        assert (oldmath/rel).read_bytes()==git(oldmath,"show",ML+":"+rel)
        compile(name,oldmath/rel,oldmath)
    hot={"ShadowReadings","ShadowReconstruction","ShadowPeriod","SafeBasisCRT","N02Finite",
         "ShadowPacketAudit","OriginalCoefficientAudit","SignedCoefficientAudit"}
    visited=set()
    for_lean=[(curcore,True),(oldcore,True),(oldadapter,True),(evidence/"a05",True),
              (evidence/"n02-finite-order34",True),(adapter,False)]
    def visit(name):
        if name in visited:return
        visited.add(name)
        rel=name.replace(".","/")+".lean"
        for base,force in for_lean:
            f=base/rel
            if f.is_file():break
        else:return
        if base==curcore and (oldcore/rel).exists():
            assert f.read_bytes()==(oldcore/rel).read_bytes(),("core revisions disagree",name)
        for deps in re.findall(r"^(?:public )?import ([\w. ]+)$",f.read_text(),re.M):
            for dep in deps.split():visit(dep)
        if not force and name not in hot and not name.startswith("checks."):
            assert f.read_bytes()==(cached/rel).read_bytes(),("analytic dependency drift",name)
            obj=cached/".lake/build/lib/lean"/(name.replace(".","/")+".olean")
            assert obj.is_file(),obj
            print("cached analytic prerequisite",name,digest(f),flush=True)
        else: compile(name,f,base)
    visit("CrankComposeFinal")
    visit("N02Finite")
    compile("N02CrankLive",HERE/"N02CrankLive.lean",HERE)
    audit=subprocess.check_output([binary/"lean","-DwarningAsError=true",HERE/"Audit.lean"],
                                  cwd=HERE,env=env,text=True)
    (out/"axioms.log").write_text(audit)
    for name in re.findall(r"^#print axioms (\S+)",(HERE/"Audit.lean").read_text(),re.M):
        m=re.search(r"'"+re.escape(name)+r"' (?:depends on axioms:\s*\[([^\]]*)\]|does not depend on any axioms)",audit)
        assert m and set(filter(None,map(str.strip,(m.group(1) or "").split(",")))) <= {"propext","Classical.choice","Quot.sound"},name
    print(audit,flush=True)
    print("PASS named source-to-endpoint audit",flush=True)

if __name__=="__main__":main()
