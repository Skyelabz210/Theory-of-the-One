# pilot 2: N0.2(b) gate classes and N0.6 per-state predictions on small windows
import sys, time
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
sys.dont_write_bytecode = True
import cram_preflight as cp
from math import gcd, lcm
from collections import Counter
C, cfg6 = cp.preflight("pilot6", sisters=(260, 365, 584, 819, 242, 1332))
_, cfg5 = cp.preflight("pilot5", sisters=(260, 365, 584, 819, 242))
M = C.M
def gate_of(st):
    try:
        st.admit(); return "ADMIT"
    except C.ContractViolation as e:
        s = str(e)
        for g in ("(O8)", "(T05)", "(T03f)"):
            if g in s: return g
        return "other:" + s[:40]
def plus(r, n=1): return C.Reading(r.mod, r.val + n, r.source, r.event)
# N0.2(b): classes on the T03f window
states = [*range(-100000, 100000, 97), *(s * 10**n for n in range(9, 60, 3) for s in (1, -1))]
print("window", len(states))
for name, cfg in (("SIX", cfg6), ("FIVE", cfg5)):
    cnt = Counter()
    for x in states:
        st = C.State.ingest(cfg, x, "ctl", 0)
        lifted = bool(st.star)
        cnt[("low+1", lifted, gate_of(st.but(low=plus(st.low))))] += 1
        cnt[("adj+1", lifted, gate_of(st.but(adj=plus(st.adj))))] += 1
        for i, nm in enumerate(("P+1", "(P+1)+1", "(P-1)+1")):
            if st.star:
                cnt[(nm, lifted, gate_of(st.but(star=st.star[:i] + (plus(st.star[i]),) + st.star[i+1:])))] += 1
    print(name)
    for k in sorted(cnt, key=str): print("  ", k, cnt[k])
