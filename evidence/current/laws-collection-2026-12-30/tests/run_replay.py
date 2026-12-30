#!/usr/bin/env python3
"""Run the repo's own checkers from a scratch clone; exact integer timings (ms); one JSON line per script."""
import hashlib, json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
S = "/tmp/claude-0/s/331309591101/scratchpad"
REPO = S + "/replay/repo"; PY = S + "/replay/venv/bin/python"; OUT = S + "/tests/replay"
sha_agents = hashlib.sha256(open(REPO + "/AGENTS.md", "rb").read()).hexdigest()
R = S + "/tests/replay/receipts"; os.makedirs(R, exist_ok=True)
def t(n): return ["tools/%s" % n]
CMDS = [
 ("R01", t("check_instance_contract.py")), ("R02", t("check_winding_engine.py")), ("R03", t("check_sister_schedule.py")),
 ("R04", t("check_generalized_k_target_transport.py")), ("R05", t("check_continuum_lift_fpd.py")), ("R06", t("check_continuum_3sat_observability.py")),
 ("R07", t("check_crank_composition.py")), ("R08", t("check_crank_parity.py")), ("R09", t("check_crank_quintuple.py")),
 ("R10", t("check_analytic_shadow.py") + ["--receipt", R + "/R10.json"]), ("R11", t("check_compendium_claims.py") + ["--receipt", R + "/R11.json"]),
 ("R12", t("check_phi_radial_rate.py")), ("R13", t("check_quantum_radial.py")), ("R14", t("check_quantum_transport34.py")),
 ("R15", t("check_square_class_certificate.py") + ["--receipt", R + "/R15.json"]), ("R16", t("check_squarefree_lifting_followup.py") + ["--receipt", R + "/R16.json"]),
 ("R17", t("check_squarefree_lifting_scan.py") + ["--receipt", R + "/R17.json"]), ("R18", t("check_watson_char_two_5b_identity.py")),
 ("R19", t("check_watson_char_two_even_reduction.py")), ("R20", t("check_watson_even_roots.py")), ("R21", t("check_watson_exceptional_characteristics.py")),
 ("R22", t("check_watson_radial24.py")), ("R23", t("check_watson_radial34.py")),
 ("R24", t("replay_contract_controls.py") + ["--module", "AGENTS.md", "--sha256", sha_agents]), ("R25", t("run_reference_checks.py")),
 ("R26", t("verify_profinite_mock_theta.py") + ["--lean", S + "/lean_toolchain/lean-4.27.0-rc1-linux/bin/lean"]),
]
def run(item):
    rid, args = item
    t0 = time.monotonic_ns()
    try:
        p = subprocess.run([PY, "-I"] + args, cwd=REPO, capture_output=True, text=True, timeout=1800, errors="replace")
        rc, out, status = p.returncode, p.stdout + p.stderr, None
    except subprocess.TimeoutExpired as e:
        rc, out, status = None, ((e.stdout or b"").decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or "")) + "\n[timeout]", "TIMEOUT"
    ms = (time.monotonic_ns() - t0) // 10**6
    open("%s/%s.out" % (OUT, rid), "w").write(out)
    lines = out.splitlines()
    fail_line = next((l for l in lines if l.startswith("FAIL")), None)
    passes = sum(1 for l in lines if l.startswith("PASS"))
    st = status or ("PASS" if rc == 0 and not fail_line else "FAIL")
    rec = {"id": rid, "script": args[0], "args": args[1:], "rc": rc, "ms": ms, "status": st, "pass_lines": passes, "first_fail_line": fail_line,
           "tail": lines[-6:]}
    with open(OUT + "/results.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")
    return rec
open(OUT + "/results.jsonl", "w").close()
WORKERS = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 2   # the documented budget is two processes; the first R01-R26 run used 3 (recorded in results.jsonl), see REPORT frictions
with ThreadPoolExecutor(WORKERS) as ex:
    res = list(ex.map(run, CMDS))
print("replay done:", sum(r["status"] == "PASS" for r in res), "PASS of", len(res))
for r in res:
    print("%-4s %-45s %-8s rc=%s ms=%d pass_lines=%d" % (r["id"], r["script"].split("/")[-1], r["status"], r["rc"], r["ms"], r["pass_lines"]))
