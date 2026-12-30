# pilot 6: N0.3 contract route + N0.4(e) missing guard, window x in range(0, 30030, 7)
import sys, time, types
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
sys.dont_write_bytecode = True
import cram_preflight as cp
from math import gcd, lcm
from collections import Counter
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    C, cfg6 = cp.preflight("pilot6", sisters=(260, 365, 584, 819, 242, 1332))
    _, cfg5 = cp.preflight("pilot5", sisters=(260, 365, 584, 819, 242))
M = C.M; S6 = C.S6
E = {p: (M // p) * pow(M // p, -1, p) for p in S6}
STATED = {2: {260, 584, 242, 1332}, 3: {819, 1332}, 5: {260, 365}, 7: {819}, 11: {242}, 13: {260, 819}}
def gate_msg(st):
    try:
        st.admit(); return "ADMIT"
    except C.ContractViolation as e:
        return str(e)
class CfgSkip(C.Config):  # MUTANT: coverage gate skipped
    def __init__(self, sisters, extension=()):
        self.sisters = tuple(sisters); self.extension = tuple(extension)
        self.guarded = sorted(set().union(*[C._primes_of(gcd(M, a)) for a in self.sisters]))
        self.R = lcm(*[a // gcd(M, a) for a in self.sisters + self.extension + (C.A_ADJ, C.A_LOW)])
def faultstate(cfg, base, x, p, u):
    g = C.Reading(M, base.g.val + E[p] * u, "src", 0)
    lanes = dict(base.lanes); lanes[p] = C.Reading(p, x + u, "src", 0)
    return base.but(g=g, lanes=lanes)
t0 = time.monotonic_ns()
for name, cfg in (("SIX", cfg6), ("FIVE", cfg5)):
    cnt = Counter(); n = 0
    for x in range(0, M, 7):
        base = C.State.ingest(cfg, x, "src", 0)
        for p in S6:
            for u in range(1, p):
                msg = gate_msg(faultstate(cfg, base, x, p, u)); n += 1
                cnt[(p, msg)] += 1
    print(name, "faults", n)
    for k in sorted(cnt): print("   ", k, cnt[k])
print("ms", (time.monotonic_ns() - t0) // 10**6)
# N0.4(e): skip-coverage subclass, drop a sister
for name, sis in (("FIVE-242", (260, 365, 584, 819)), ("FIVE-819", (260, 365, 584, 242)), ("SIX-819", (260, 365, 584, 242, 1332))):
    cfg = CfgSkip(sis)
    guarded = set(cfg.guarded)
    cnt = Counter()
    for x in range(0, M, 7):
        base = C.State.ingest(cfg, x, "src", 0)
        for p in S6:
            for u in range(1, p):
                msg = gate_msg(faultstate(cfg, base, x, p, u))
                tag = "guarded" if p in guarded else "UNGUARDED"
                g = "(T05)" if "(T05)" in msg else ("(T03f)" if "(T03f)" in msg else msg)
                cnt[(tag, p, g)] += 1
    print(name, sorted(guarded))
    for k in sorted(cnt): print("   ", k, cnt[k])
