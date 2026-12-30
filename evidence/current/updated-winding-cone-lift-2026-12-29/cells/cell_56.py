# Cell 56 of the session notebook (notebook.ipynb in this folder).
# Rerun the attached flank-operator-laws scripts as received and compare with their attached outputs
# Run run_qpr1xf8agmv7zv7kmnmsmvyzgr, admitted 2026-12-30 02:18:50 UTC, 24.4 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import hashlib, os, re, shutil, subprocess, sys, tempfile, time
t0 = time.time()
UP = "/mnt/user-data/uploads"
REC = "/home/claude/theory-of-the-one/evidence/current/updated-winding-cone-lift-2026-12-29/scripts_received"
SKILL_LEDGER = "/root/.claude/skills/synced/ACCOUNT-ID-REMOVED/cram-lens-harvest/scripts/ledger.py"
WORK = os.environ.get("CS_WORKDIR") or "/root/claude-science-work/claude-042486f3"
CACHE = os.path.join(WORK, ".cache"); os.makedirs(CACHE, exist_ok=True)
S = tempfile.mkdtemp(prefix="flank_scripts_"); W = tempfile.mkdtemp(prefix="flank_run_")
names = {"06994be1-verify_patches.py": "verify_patches.py", "3c27ec4a-extra_checks.py": "extra_checks.py",
         "935e5ea1-next_phase_stress_tests_corrected.py": "next_phase_stress_tests_corrected.py"}
for src, dst in names.items():
    shutil.copyfile(os.path.join(UP, src), os.path.join(S, dst))
shutil.copyfile(os.path.join(REC, "stress_tests_as_received.py"), os.path.join(S, "next_phase_stress_tests.py"))
LOG = []
def say(s=""):
    LOG.append(s); print(s, flush=True)
def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()
def run(script, *args):
    p = subprocess.run([sys.executable, "-I", os.path.join(S, script), *args], cwd=W, capture_output=True, text=True, timeout=900)
    return p.returncode, p.stdout, p.stderr
MS = re.compile(r"\(\d+ ms\)")
def norm(text, drop_first=False):
    lines = [MS.sub("(ms)", l.rstrip()) for l in text.splitlines()]
    if drop_first:
        lines = lines[1:]
    lines = [l for l in lines if not l.startswith("sha256 of this output")]
    while lines and lines[-1] == "":
        lines.pop()
    return lines
def compare(label, got, attached):
    want = norm(open(os.path.join(UP, attached)).read(), drop_first=True)
    have = norm(got)
    diffs = [(i, a, b) for i, (a, b) in enumerate(zip(have, want)) if a != b]
    say(f"{label}: {len(have)} lines here, {len(want)} attached; equal line for line (timings and the output hash set aside): {have == want}; differing lines: {len(diffs)}")
    for i, a, b in diffs[:3]:
        say(f"   line {i + 1} here:     {a[:200]}"); say(f"   line {i + 1} attached: {b[:200]}")
    return have == want

say("RERUN OF THE ATTACHED PACKAGE (29 Dec 2026). Each script is run as received with python3 -I from an empty folder;")
say("its output is compared line for line with the attached output. Timings are masked; the output hash includes them, so it is set aside.")
say()
say("identity of the files")
say(f"FlankSpacetime.lean sha256 {sha(os.path.join(UP, '388ac10f-FlankSpacetime.lean'))[:16]} (the package's report and its receipt say 215bf79b12d3594f)")
say(f"report 1's script as I received it on 29 Dec (record folder, scripts_received): sha256 {sha(os.path.join(REC, 'stress_tests_as_received.py'))[:16]} (the package ran eeb3a69e58a6dad3)")
say(f"report 2's script as I received it: sha256 {sha(os.path.join(REC, 'verify_replacement.py'))[:16]} (the package ran 1eddfcbe19fefa45)")
say()
results = {}
for seed, attached in (("3081855710", "dc452ef2-verify_patches_output.txt"), ("2644483625", "06714948-verify_patches_output_rerun.txt")):
    rc, out, err = run("verify_patches.py", "--seed", seed)
    kill = [l for l in out.splitlines() if l.startswith("KILL conditions hit")]
    say(f"verify_patches.py --seed {seed}: exit {rc}; {MS.sub('(ms)', kill[0]) if kill else 'no KILL line'}")
    results[("vp", seed)] = compare("   against the attached output", out, attached) and rc == 0
rc, out, err = run("verify_patches.py")
seed_line = [l for l in out.splitlines() if l.startswith("seed:")]
kill = [l for l in out.splitlines() if l.startswith("KILL conditions hit")]
say(f"verify_patches.py at a new seed of this run ({seed_line[0] if seed_line else '?'}): exit {rc}; {MS.sub('(ms)', kill[0]) if kill else 'no KILL line'}")
results[("vp", "new")] = rc == 0 and bool(kill) and kill[0].startswith("KILL conditions hit: 0 ")
open(os.path.join(CACHE, "flank_package_verify_patches_new_seed.txt"), "w").write(out)
say()
asg = os.path.join(S, "next_phase_stress_tests.py")
rc, out, err = run("extra_checks.py", "--seed", "2652757557", "--as-given", asg)
kill = [l for l in out.splitlines() if l.startswith("KILL conditions hit")]
say(f"extra_checks.py --seed 2652757557 --as-given <report 1's script>: exit {rc}; {MS.sub('(ms)', kill[0]) if kill else 'no KILL line'}")
results[("xc", "2652757557")] = compare("   against the attached output", out, "b3529a63-extra_checks_output.txt") and rc == 0
rc, out, err = run("extra_checks.py", "--as-given", asg)
seed_line = [l for l in out.splitlines() if l.startswith("seed:")]
kill = [l for l in out.splitlines() if l.startswith("KILL conditions hit")]
say(f"extra_checks.py at a new seed of this run ({seed_line[0] if seed_line else '?'}): exit {rc}; {MS.sub('(ms)', kill[0]) if kill else 'no KILL line'}")
results[("xc", "new")] = rc == 0 and bool(kill) and kill[0].startswith("KILL conditions hit: 0 ")
open(os.path.join(CACHE, "flank_package_extra_checks_new_seed.txt"), "w").write(out)
say()
rc, out, err = run("next_phase_stress_tests_corrected.py")
say(f"next_phase_stress_tests_corrected.py: exit {rc}")
results[("corr", "")] = compare("   against the attached output", out, "e422f440-next_phase_stress_tests_corrected_output.txt") and rc == 0
say()
if os.path.exists(SKILL_LEDGER):
    L = tempfile.mkdtemp(prefix="flank_ledger_")
    shutil.copyfile(os.path.join(UP, "cbe4f61b-LEDGER.jsonl"), os.path.join(L, "LEDGER.jsonl"))
    p = subprocess.run([sys.executable, "-I", SKILL_LEDGER, "check", os.path.join(L, "LEDGER.jsonl")], cwd=W, capture_output=True, text=True, timeout=120)
    line = (p.stdout.strip().splitlines() or ["(no output)"])[0]
    say(f"his skill's ledger.py check on the attached LEDGER.jsonl: exit {p.returncode}; {line}  (attached: 16 cards, 13 nodes; problems: 0)")
    results[("ledger", "")] = p.returncode == 0 and line.strip() == "16 cards, 13 nodes; problems: 0"
else:
    say("his skill's ledger.py is not on this machine; the ledger check was not rerun")
say()
bad = [k for k, v in results.items() if not v]
say(f"runs that did not reproduce: {len(bad)} {bad}")
say(f"({int(time.time() - t0)} s)")
open(os.path.join(CACHE, "log_flank_package_rerun.txt"), "w").write("\n".join(LOG) + "\n")
print("log written: .cache/log_flank_package_rerun.txt")
