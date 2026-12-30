import hashlib, os, re, shutil, subprocess, sys
S = "/tmp/claude-0/s/331309591101/scratchpad"; Z = S + "/emission_census_zip/emission-census-2026-12-28"; W = S + "/tests/R28/work"
REPO = "/home/user/Theory-of-the-One"
shutil.rmtree(W, ignore_errors=True); os.makedirs(W + "/head"); os.makedirs(W + "/patched/tools")
def norm(t): return [re.sub(r"took \d+ ms", "took N ms", l.rstrip()) for l in t.splitlines()]
def run(args, cwd=None, env=None):
    p = subprocess.run(args, cwd=cwd, capture_output=True, text=True, env=env, errors="replace"); return p.returncode, p.stdout + p.stderr
print("HEAD AGENTS.md sha256", hashlib.sha256(open(REPO + "/AGENTS.md", "rb").read()).hexdigest())
shutil.copy(REPO + "/AGENTS.md", W + "/head/AGENTS.md"); shutil.copy(REPO + "/AGENTS.md", W + "/patched/AGENTS.md")
shutil.copy(REPO + "/tools/check_instance_contract.py", W + "/patched/tools/check_instance_contract.py")
os.makedirs(W + "/headtree/tools"); shutil.copy(REPO + "/AGENTS.md", W + "/headtree/AGENTS.md"); shutil.copy(REPO + "/tools/check_instance_contract.py", W + "/headtree/tools/check_instance_contract.py")
chk = Z + "/checks/check_mandatory_controls.py"
rc, red = run([sys.executable, "-I", chk, W + "/head/AGENTS.md"]); print("--- R28.1 HEAD output (rc %d):" % rc); print(red)
rec_red = open(Z + "/checks/mandatory_controls_red.txt").read()
same1 = norm(red) == norm(rec_red); print("R28.1 HEAD output equals recorded RED (normalized):", "PASS" if same1 else "FAIL")
if not same1:
    for i, (a, b) in enumerate(zip(norm(red), norm(rec_red))):
        if a != b: print("  line", i + 1, "OUT:", a[:200]); print("  line", i + 1, "REC:", b[:200]); break
rc, dry = run(["patch", "-p1", "--dry-run", "-i", Z + "/patches/mandatory_controls.patch"], cwd=W + "/patched"); print("--- R28.2 patch --dry-run rc %d:" % rc); print(dry)
ok_apply = rc == 0
if ok_apply:
    rc2, ap = run(["patch", "-p1", "-i", Z + "/patches/mandatory_controls.patch"], cwd=W + "/patched"); print(ap)
    print("patched AGENTS.md sha256", hashlib.sha256(open(W + "/patched/AGENTS.md", "rb").read()).hexdigest())
    rc, grn = run([sys.executable, "-I", chk, W + "/patched/AGENTS.md"]); print("--- R28.2 patched output (rc %d):" % rc); print(grn)
    rec_grn = open(Z + "/checks/mandatory_controls_green.txt").read()
    same2 = norm(grn) == norm(rec_grn); print("R28.2 patch applies cleanly and patched output equals recorded GREEN (normalized):", "PASS" if same2 else "FAIL")
    if not same2:
        for i, (a, b) in enumerate(zip(norm(grn), norm(rec_grn))):
            if a != b: print("  line", i + 1, "OUT:", a[:200]); print("  line", i + 1, "REC:", b[:200]); break
    print("mutant check: HEAD output differs from GREEN output:", "yes (as it must)" if norm(red) != norm(grn) else "NO: checker cannot tell HEAD from patched")
    rc_h, out_h = run([sys.executable, "-I", "tools/check_instance_contract.py"], cwd=W + "/headtree"); rc_p, out_p = run([sys.executable, "-I", "tools/check_instance_contract.py"], cwd=W + "/patched")
    print("--- R28.3 HEAD tree rc %d, patched tree rc %d" % (rc_h, rc_p)); print("HEAD:", out_h[-600:]); print("PATCHED:", out_p[-600:])
    nh, np_ = norm(out_h), norm(out_p)
    print("R28.3 contract checker output HEAD vs patched equal after normalization:", "PASS" if rc_h == 0 and rc_p == 0 and nh == np_ else "FAIL (rc %d/%d, equal=%s)" % (rc_h, rc_p, nh == np_))
else:
    print("R28.2 FAIL: patch does not apply cleanly to HEAD AGENTS.md (first lines above); R28.3 NOT_RUN")
rc, comp = run([sys.executable, "-I", Z + "/compendium/compendium_checks.py"]); rec = open(Z + "/compendium/compendium_checks_output.txt").read()
print("--- R28.4 compendium rc %d lines %d vs recorded %d" % (rc, len(comp.splitlines()), len(rec.splitlines())))
print("R28.4 compendium output equals recorded byte for byte:", "PASS" if comp == rec else "FAIL")
if comp != rec:
    for i, (a, b) in enumerate(zip(comp.splitlines(), rec.splitlines())):
        if a != b: print("  line", i + 1, "OUT:", a[:200]); print("  line", i + 1, "REC:", b[:200]); break
rc, fl = run([sys.executable, "-I", Z + "/float-baseline/ieee754_baseline.py"]); rec = open(Z + "/float-baseline/ieee754_output.txt").read()
print("--- R28.5 BASELINE ONLY ieee754_baseline.py rc %d" % rc); print(fl[-500:])
print("R28.5 baseline output equals recorded:", "PASS (replay-identical)" if fl == rec else "DIFFERENT: lines %d vs %d" % (len(fl.splitlines()), len(rec.splitlines())))
if fl != rec:
    for i, (a, b) in enumerate(zip(fl.splitlines(), rec.splitlines())):
        if a != b: print("  line", i + 1, "OUT:", a[:200]); print("  line", i + 1, "REC:", b[:200]); break
env = dict(os.environ); env.pop("NINE65_SCRIPTS", None)
rc, ce = run([sys.executable, "-I", Z + "/census/census.py"], env=env); print("--- R28.6 census.py rc %d" % rc); print(ce[-600:])
print("R28.6 census.py:", "BLOCKED(NINE65_v7 scripts not available)" if rc != 0 else "RAN (unexpected)")
