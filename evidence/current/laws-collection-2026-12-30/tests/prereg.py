#!/usr/bin/env python3
"""Preregistration log. `register <TID>` hashes tests/<TID>/prereg.md and appends (UTC time, TID, sha256) to tests/PREREG_LOG.tsv.
`run <TID>` refuses unless prereg.md is registered and unchanged since registration, then runs tests/<TID>/run.py with
`python3 -I` (or the venv python when run.py first line contains '# venv'), saves out.txt, exit status and times to run_meta.json.
Exact integers only (times in ms)."""
import hashlib, json, os, subprocess, sys, time
S = "/tmp/claude-0/s/331309591101/scratchpad"; T = S + "/tests"; LOG = T + "/PREREG_LOG.tsv"
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
def utc(): return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
cmd, tid = sys.argv[1], sys.argv[2]
d = "%s/%s" % (T, tid); pre = d + "/prereg.md"
if not os.path.exists(pre): sys.exit("no prereg.md in %s" % d)
if cmd == "register":
    h = sha(pre)
    rows = [l.split("\t") for l in open(LOG)] if os.path.exists(LOG) else []
    if any(r[1] == tid and r[2].strip() == h for r in rows): print("already registered", tid, h); sys.exit(0)
    same = [r for r in rows if r[1] == tid]
    if same: sys.exit("REFUSED: %s is already registered with a different prereg.md (registered sha256 %s). A registered preregistration is never edited: restore the registered text, or make a new test id %sb with its own prereg.md and say why in its result.json." % (tid, same[-1][2].strip()[:16], tid))
    open(LOG, "a").write("%s\t%s\t%s\n" % (utc(), tid, h)); print("registered", tid, h)
elif cmd == "run":
    h = sha(pre); rows = [l.rstrip("\n").split("\t") for l in open(LOG)] if os.path.exists(LOG) else []
    mine = [r for r in rows if r[1] == tid]
    if not mine or mine[-1][2] != h: sys.exit("REFUSED: prereg.md of %s is not registered in its current form (run: prereg.py register %s)" % (tid, tid))
    py = S + "/replay/venv/bin/python" if "# venv" in open(d + "/run.py").readline() else sys.executable
    t0 = time.monotonic_ns(); start = utc()
    p = subprocess.run([py, "-I", d + "/run.py"], cwd=d, capture_output=True, text=True, errors="replace")
    ms = (time.monotonic_ns() - t0) // 10**6
    open(d + "/out.txt", "w").write(p.stdout + (("\n[stderr]\n" + p.stderr) if p.stderr else ""))
    json.dump({"tid": tid, "prereg_sha256": h, "registered_at": mine[-1][0], "run_started": start, "ms": ms, "rc": p.returncode}, open(d + "/run_meta.json", "w"))
    print("ran", tid, "rc", p.returncode, "ms", ms); print(p.stdout[-3000:]); sys.exit(p.returncode)
