import sys, types, time
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
sys.dont_write_bytecode = True
import cram_preflight as cp
from math import gcd
from collections import Counter
SRC = open(cp.AGENTS).read()
sn = 'if self.g.val % p != self.lanes[p].val:'
assert SRC.count(sn) == 1
m = types.ModuleType("mut"); exec(compile(SRC.replace(sn, "if False:"), "mut", "exec"), m.__dict__)
def gate_of(st):
    try:
        st.admit(); return "ADMIT"
    except Exception as e:
        s = str(e)
        for g in ("(O8)", "(T05)", "(T03f)"):
            if g in s: return g
        return "other:" + s[:40]
for sis in ((260, 365, 584, 819, 242, 1332), (260, 365, 584, 819, 242)):
    cfg = m.Config(sis); cnt = Counter()
    for x in range(-100000, 100000, 97):
        base = m.State.ingest(cfg, x, "src", 0)
        for p in m.S6:
            for d in (1, -1):
                st = base.but(lanes={**base.lanes, p: m.Reading(p, base.lanes[p].val + d, "src", 0)})
                cnt[gate_of(st)] += 1
    print(len(sis), dict(cnt))
# toy ring
Mt, At, As = 30, 31, (4, 6, 10, 12)
pairs = set(); auth_bad = 0; refused = 0; total = 0; pm1 = 0
for X in range(Mt * At):
    g, s = X % Mt, X % At; pairs.add((g, s)); kappa = (g - s) % Mt
    for a in As:
        r = X % a
        if (r - s - At * (kappa % a)) % a: auth_bad += 1
        for dl in range(1, a):
            total += 1
            if ((r + dl) - s - At * (kappa % a)) % a: refused += 1
        for dl in (1, -1):
            pm1 += 1
print("toy pairs", len(pairs), "authentic nonzero", auth_bad, "wrong", total, "refused", refused, "pm1", pm1)
