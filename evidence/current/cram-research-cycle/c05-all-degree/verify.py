"""Fresh, offline replay from a clean git archive at the required commit."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tempfile
import zipfile

BASE = "de2f89a187d98135357261cf3bb07d42aa5656b6"
MATHLIB = "3bdc7047b97538f795b725dc0713c28c0f53ed10"
HERE = Path(__file__).resolve().parent

def output(args, **kwargs):
    return subprocess.check_output(args, text=True, **kwargs).strip()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, required=True)
    p.add_argument("--bin", type=Path, required=True, help="Pinned Lean bin directory")
    p.add_argument("--packages", type=Path, required=True, help="Populated adapter .lake/packages")
    args = p.parse_args()
    repo, binary, packages = [x.resolve() for x in (args.repo,args.bin,args.packages)]
    version = output([binary/"lean","--version"])
    assert "4.27.0-rc1" in version
    print(version, flush=True)
    rev = output(["git","-C",repo,"rev-parse",BASE+"^{commit}"])
    assert rev == BASE
    print("Theory-of-the-One",rev, flush=True)
    deps = []
    manifest = json.loads(output(["git","-C",repo,"show",BASE+":adapters/MockThetaAnalytic/lake-manifest.json"]))
    for pkg in manifest["packages"]:
        if pkg["type"] == "git":
            path = packages/pkg["name"]
            actual = output(["git","-C",path,"rev-parse","HEAD"])
            assert actual == pkg["rev"], (pkg["name"],actual,pkg["rev"])
            if pkg["name"]=="mathlib":
                assert actual==MATHLIB
            print("dependency",pkg["name"],actual,flush=True)
            deps.append(path/".lake/build/lib/lean")
    with tempfile.TemporaryDirectory(prefix="c05-fresh-") as temp:
        tree = Path(temp)
        archive = subprocess.check_output(["git","-C",repo,"archive",BASE,"formal/universal","adapters/MockThetaAnalytic/lake-manifest.json"])
        with tarfile.open(fileobj=io.BytesIO(archive),mode="r:") as tar:
            tar.extractall(tree, filter="data")
        prior = HERE/"c05-quintuple-checkpoint.zip"
        assert hashlib.sha256(prior.read_bytes()).hexdigest()=="cb1dfa75250e9a739423c94a7392709a3e9e56596a7a330184dc43fa6e2ff6d5"
        with zipfile.ZipFile(prior) as z:
            patch = tree/"prerequisite.patch"
            patch.write_bytes(z.read("c05-quintuple.patch"))
        subprocess.run(["git","apply","--no-index","--check",patch],cwd=tree,check=True)
        subprocess.run(["git","apply","--no-index",patch],cwd=tree,check=True)
        delta = HERE/"c05-compose.patch"
        subprocess.run(["git","apply","--no-index","--check",delta],cwd=tree,check=True)
        subprocess.run(["git","apply","--no-index",delta],cwd=tree,check=True)
        print("patches",hashlib.sha256(patch.read_bytes()).hexdigest(),hashlib.sha256(delta.read_bytes()).hexdigest(),flush=True)
        core = tree/"formal/universal"
        adapter = tree/"adapters/MockThetaAnalytic"
        built = tree/"olean"
        built.mkdir()
        env = dict(os.environ, LEAN_PATH=str(built))
        seen = set()
        def module(name):
            if name in seen: return
            source = core/(name+".lean")
            if not source.exists(): return
            seen.add(name)
            for dep in re.findall(r"^import (\w+)$",source.read_text(),re.M):
                module(dep)
            compile_lean(name,source)
        def compile_lean(name,source):
            print("build",name,hashlib.sha256(source.read_bytes()).hexdigest(),flush=True)
            subprocess.run([binary/"lean","-DwarningAsError=true","-o",built/(name+".olean"),source.name],
                env=env,cwd=source.parent,check=True)
        module("CrankWeightedEuler")
        print("Std-only modules",len(seen),flush=True)
        env["LEAN_PATH"] = os.pathsep.join(map(str,[built,*deps]))
        # Overlay only the two additional pinned Mathlib modules, keeping the cache read-only.
        mathlib = packages/"mathlib"
        target = built/"Mathlib"
        (target/"Algebra").mkdir(parents=True)
        for sub in ("","Algebra"):
            for f in (mathlib/".lake/build/lib/lean/Mathlib"/sub).iterdir():
                if sub=="Algebra" and f.name.split(".")[0] in ("DualNumber","TrivSqZeroExt"):
                    continue
                dest = target/sub/f.name
                if not dest.exists():
                    dest.symlink_to(f,target_is_directory=f.is_dir())
        for short in ("TrivSqZeroExt","DualNumber"):
            rel = "Mathlib/Algebra/"+short+".lean"
            raw = subprocess.check_output(["git","-C",mathlib,"show",MATHLIB+":"+rel])
            assert (mathlib/rel).read_bytes()==raw
            print("build",rel,hashlib.sha256(raw).hexdigest(),flush=True)
            subprocess.run([binary/"lean","-DwarningAsError=true","-o",target/"Algebra"/(short+".olean"),rel],cwd=mathlib,env=env,check=True)
        for name in ("CrankJacobiRectangle","CrankQuintuple","CrankComposeSeries","CrankComposeProducts","CrankComposeJet","CrankComposeFinal"):
            compile_lean(name,adapter/(name+".lean"))
        for audit in [adapter/"checks/CrankQuintupleAudit.lean",adapter/"checks/CrankComposeAudit.lean"]:
            report = output([binary/"lean","-DwarningAsError=true",audit.name],cwd=audit.parent,env=env)
            print(report,flush=True)
            names = re.findall(r"^#print axioms (\S+)",audit.read_text(),re.M)
            for name in names:
                m = re.search(r"'"+re.escape(name)+r"' (?:depends on axioms:\s*\[([^\]]*)\]|does not depend on any axioms)",report)
                assert m, name
                found = {a.strip() for a in (m.group(1) or "").split(",") if a.strip()}
                assert found <= {"propext","Classical.choice","Quot.sound"}, (name,found)
            print("PASS",len(names),"named transitive axiom reports",flush=True)
        subprocess.run([sys.executable,"-I",tree/"tools/check_crank_quintuple.py"],check=True)
        subprocess.run([sys.executable,"-I",tree/"tools/check_crank_composition.py"],check=True)
        print("PASS clean local replay",flush=True)

if __name__=="__main__": main()
