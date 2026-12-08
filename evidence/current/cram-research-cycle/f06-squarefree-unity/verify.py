"""Offline replay using the locked Mathlib cache and a new output directory."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

MAIN = "fde33876dc4745feb50ba7da43c93b8765ea84a1"
DRAFT = "812f210b410450c17e55bd72e466da964b335e05"
MATHLIB = "3bdc7047b97538f795b725dc0713c28c0f53ed10"
COMPILER = "2fcce7258eeb6e324366bc25f9058293b04b7547"
HERE = Path(__file__).resolve().parent

def read(command):
    return subprocess.check_output(command, text=True).strip()

def main():
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    p = argparse.ArgumentParser(description=__doc__)
    for flag in ("theory","bin","packages","out"):
        p.add_argument("--"+flag, required=True, type=Path)
    args = p.parse_args()
    theory, binary, packages, out = (x.resolve() for x in (args.theory,args.bin,args.packages,args.out))
    out.mkdir(parents=True,exist_ok=False)
    def tracked(path):
        return subprocess.check_output(["git","-C",theory,"show",rev+":"+path])
    rev=read(["git","-C",theory,"rev-parse","HEAD"])
    assert rev in (MAIN,DRAFT),rev
    adapter="adapters/MockThetaAnalytic/"
    for path in ("formal/universal/lean-toolchain",adapter+"lean-toolchain"):
        assert tracked(path).decode().strip()=="leanprover/lean4:v4.27.0-rc1"
    v=read([binary/"lean","--version"])
    assert "4.27.0-rc1" in v and COMPILER in v
    manifest=tracked(adapter+"lake-manifest.json")
    print("Theory",rev,"|",v,flush=True)
    print("Manifest SHA256",hashlib.sha256(manifest).hexdigest(),flush=True)
    paths=[out]
    for pkg in json.loads(manifest)["packages"]:
        if pkg["type"]!="git": continue
        src=packages/pkg["name"]
        assert read(["git","-C",src,"rev-parse","HEAD"])==pkg["rev"]
        if pkg["name"]=="mathlib": assert pkg["rev"]==MATHLIB
        print("pinned dependency",pkg["name"],pkg["rev"],flush=True)
        paths.append(src/".lake/build/lib/lean")
    env={**os.environ,"LEAN_PATH":os.pathsep.join(map(str,paths))}
    def lean(args):
        result=subprocess.run([binary/"lean","-DwarningAsError=true","--root="+str(HERE),*args],
                              cwd=HERE,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        if result.returncode: raise RuntimeError(result.stdout)
        return result.stdout
    proof=(HERE/"SquarefreeUnity.lean").read_text()
    assert not re.search(r"\b(sorry|admit|axiom|native_decide|unsafe)\b",proof)
    for name in ("SquarefreeUnity.lean","Audit.lean","check.py"):
        print("source",name,hashlib.sha256((HERE/name).read_bytes()).hexdigest(),flush=True)
    lean(["-o",out/"SquarefreeUnity.olean","SquarefreeUnity.lean"])
    audit=lean(["Audit.lean"])
    (out/"axioms.txt").write_text(audit)
    names=re.findall(r"^#print axioms (\S+)",(HERE/"Audit.lean").read_text(),re.M)
    for name in names:
        m=re.search("'"+re.escape(name)+r"' (?:depends on axioms:\s*\[([^\]]*)\]|does not depend on any axioms)",audit)
        assert m,name
        assert {x.strip() for x in (m.group(1) or "").split(",") if x.strip()} <= {"Classical.choice","propext","Quot.sound"},name
    output=read([sys.executable,"-I",HERE/"check.py"])
    rows=json.loads(output)
    (out/"fixtures.json").write_text(output+"\n")
    print("PASS warning-as-error Lean build and",len(names),"transitive axiom checks",flush=True)
    print("PASS direct scan",rows["moduli"],"moduli;",rows["squarefree_tested"],"squarefree;",rows["roots_at_30030"],"Safe Basis roots",flush=True)

if __name__=="__main__":
    main()
