# venv
import hashlib, os, subprocess, sys, time, shutil
S = "/tmp/claude-0/s/331309591101/scratchpad"; REPO = S + "/replay/repo"; W = S + "/tests/R27/work"; os.makedirs(W, exist_ok=True)
EV = REPO + "/evidence/current/one-series-for-the-seventeen-2026-12-26"
PR = (2147145001, 2147024881); N = 1400000
def sh(cmd, **kw):
    t0 = time.monotonic_ns(); p = subprocess.run(cmd, capture_output=True, text=True, **kw); print("$", " ".join(cmd), "->", p.returncode, "(%d ms)" % ((time.monotonic_ns() - t0) // 10**6)); return p
p = sh(["gcc", "-O3", "-march=native", "-o", W + "/gen_q", EV + "/scripts/gen_q_series.c"]); assert p.returncode == 0, p.stderr
hashes = {}
for pr in PR:
    f = "%s/ser_%d.bin" % (W, pr)
    p = sh([W + "/gen_q", str(pr), str(N), f]); assert p.returncode == 0, p.stderr
    size = os.path.getsize(f); print("R27.1 prime %d: size %d expected %d -> %s" % (pr, size, 23 * (N + 1) * 4, "PASS" if size == 23 * (N + 1) * 4 else "FAIL"))
    h = hashlib.sha256(open(f, "rb").read()).hexdigest(); hashes[pr] = h; print("   sha256", h)
listed = open(REPO + "/evidence/current/open-nodes-2026-12-26/shared-series-arrays-sha256.txt").read()
for pr, h in hashes.items():
    print("R27.2 prime %d sha256 listed in shared-series-arrays-sha256.txt: %s" % (pr, "PASS" if h in listed else "FAIL (not listed)"))
# R27.3 compare rows to the stored per-series arrays
import numpy as np
ROWS = ["qq", "f0", "f1", "psi0", "psi1", "F0", "F1", "chi0", "chi1", "G0", "G1", "G2"]
DATA = REPO + "/evidence/current/working-laws-2026-12-22/agents/gen/data1400k"
names = sorted(os.listdir(DATA)); print("stored arrays:", len(names), names[:6], "...")
for i, pr in enumerate(PR):
    a = np.fromfile("%s/ser_%d.bin" % (W, pr), dtype=np.uint32).reshape(23, N + 1)
    tag = "P%d" % (i + 1)
    for r, nm in enumerate(ROWS):
        for cand in (nm, nm.upper(), "Q_" + nm, "Q" + nm):
            fp = "%s/%s.%s.u32" % (DATA, cand, tag)
            if os.path.exists(fp):
                b = np.fromfile(fp, dtype=np.uint32)
                same = b.shape[0] == N + 1 and bool(np.array_equal(a[r], b))
                first = None if same else (int(np.nonzero(a[r][:min(len(b), N + 1)] != b[:min(len(b), N + 1)])[0][0]) if len(b) else -1)
                print("R27.3 %s row %-4s (index %2d) vs %s: %s%s" % (tag, nm, r, os.path.basename(fp), "PASS" if same else "FAIL", "" if same else " first diff at index %s" % first))
                break
        else:
            print("R27.3 %s row %-4s: no stored array of that name (not compared)" % (tag, nm))
# R27.4 n11
python = sys.executable
p = subprocess.run([python, "-I", EV + "/scripts/n11_laws_on_the_long_window.py", W, str(N)], capture_output=True, text=True)
open(W + "/n11_output.txt", "w").write(p.stdout)
rec = open(EV + "/logs/laws_long_window_log.txt").read().splitlines(); out = p.stdout.splitlines()
import re
tm = re.compile(r"\b(seconds|secs|s\))\b|time|elapsed", re.I)
diffs = [(i, a, b) for i, (a, b) in enumerate(zip(out, rec)) if a != b and not (tm.search(a) or tm.search(b))]
print("R27.4 n11 rc", p.returncode, "lines out", len(out), "recorded", len(rec), "non-time line differences", len(diffs), "->", "PASS" if p.returncode == 0 and not diffs and len(out) == len(rec) else "FAIL")
for i, a, b in diffs[:6]:
    print("  line", i + 1, "OUT:", a[:160]); print("  line", i + 1, "REC:", b[:160])
if p.stderr: print("[stderr tail]", p.stderr[-500:])
