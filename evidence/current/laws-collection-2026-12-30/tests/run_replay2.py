#!/usr/bin/env python3
"""Second attempt for the four replay scripts whose first run failed for harness reasons (documented in the report):
R12 needed python-flint, R21/R22 import sibling scripts (so the script directory must be on sys.path: no -I), R24 needs a .py module path."""
import hashlib, json, os, shutil, subprocess, time
S = "/tmp/claude-0/s/331309591101/scratchpad"; REPO = S + "/replay/repo"; PY = S + "/replay/venv/bin/python"; OUT = S + "/tests/replay"
mod = S + "/replay/contract_module.py"
if not os.path.exists(mod):
    shutil.copy(REPO + "/AGENTS.md", mod)   # the replay tool needs a .py path; the copy is the checkout's AGENTS.md unchanged
sha = hashlib.sha256(open(mod, "rb").read()).hexdigest()
CMDS = [("R12b", ["-I", "tools/check_phi_radial_rate.py"]), ("R21b", ["-E", "-s", "tools/check_watson_exceptional_characteristics.py"]),
        ("R22b", ["-E", "-s", "tools/check_watson_radial24.py"]), ("R24b", ["-I", "tools/replay_contract_controls.py", "--module", mod, "--sha256", sha])]
for rid, args in CMDS:
    t0 = time.monotonic_ns()
    try:
        p = subprocess.run([PY] + args, cwd=REPO, capture_output=True, text=True, timeout=1800, errors="replace"); rc, out, st = p.returncode, p.stdout + p.stderr, None
    except subprocess.TimeoutExpired:
        rc, out, st = None, "[timeout]", "TIMEOUT"
    ms = (time.monotonic_ns() - t0) // 10**6
    open("%s/%s.out" % (OUT, rid), "w").write(out); lines = out.splitlines()
    fl = next((l for l in lines if l.startswith("FAIL")), None)
    rec = {"id": rid, "script": args[-1] if rid != "R24b" else "tools/replay_contract_controls.py", "rc": rc, "ms": ms,
           "status": st or ("PASS" if rc == 0 and not fl else "FAIL"), "pass_lines": sum(1 for l in lines if l.startswith("PASS")), "first_fail_line": fl, "tail": lines[-6:]}
    open(OUT + "/results.jsonl", "a").write(json.dumps(rec) + "\n")
    print(rid, rec["status"], "rc", rc, "ms", ms, "pass_lines", rec["pass_lines"]); print("\n".join(lines[-4:])[:600])
