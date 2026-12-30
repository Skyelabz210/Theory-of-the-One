import subprocess, sys, time
S = "/tmp/claude-0/s/331309591101/scratchpad"
LEAN = S + "/lean_toolchain/lean-4.27.0-rc1-linux/bin/lean"
cwd = S + "/replay/repo/formal/universal"
t0 = time.monotonic_ns()
p = subprocess.run([sys.executable, "check_proofs.py", "--lean", LEAN], cwd=cwd, capture_output=True, text=True, errors="replace")
ms = (time.monotonic_ns() - t0) // 10**6
out = p.stdout + p.stderr
print(out[-6000:])
lines = out.splitlines()
bad = [l for l in lines if "sorry" in l.lower() and "no sorry" not in l.lower() and "sorry-free" not in l.lower() or l.lower().startswith("error")]
print("L1.1 exit status", p.returncode, "->", "PASS" if p.returncode == 0 else "FAIL")
print("L1.2 suspicious lines:", len(bad), "->", "PASS" if not bad else "REVIEW: " + bad[0][:200])
print("elapsed ms", ms)
