# pilot 3: N0.6 (a) T05 sweep and (b) T08b sweep, Lambda rule vs the contract
import sys, time
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
sys.dont_write_bytecode = True
import cram_preflight as cp
from math import gcd, lcm
from collections import Counter
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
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
def lam(A, sis):
    return lcm(gcd(M, A), *[gcd(A, B) for B in sis if B != A], gcd(A, M - 1))
for name, cfg in (("SIX", cfg6), ("FIVE", cfg5)):
    sis = cfg.sisters
    L = {A: lam(A, sis) for A in sis}
    print(name, "Lambda", [L[A] for A in sis])
    t0 = time.monotonic_ns()
    cnt = Counter(); bad = 0
    states = list(range(-60000, 60000, 1201))
    for x in states:
        base = C.State.ingest(cfg, x, "ctl", 0)
        for A in sis:
            for d in range(1, A):
                st = base.but(sis={**base.sis, A: C.Reading(A, base.sis[A].val + d, "ctl", 0)})
                g = gate_of(st)
                pred = "(T05)" if d % L[A] else "(T03f)"
                cnt[g] += 1
                if g != pred: bad += 1
    print("  (a) states", len(states), cnt, "pred mismatches", bad, "ms", (time.monotonic_ns() - t0) // 10**6)
    t0 = time.monotonic_ns()
    cnt = Counter(); bad = 0
    states = list(range(-60000, 60000, 6007))
    for x in states:
        base = C.State.ingest(cfg, x, "ctl", 0)
        for A in sis:
            for v in range(1, A + 1):
                moved = base.step_add(v, 0)
                st = moved.but(sis={**moved.sis, A: base.sis[A]})
                g = gate_of(st)
                pred = "ADMIT" if v % A == 0 else ("(T05)" if v % L[A] else "(T03f)")
                cnt[g] += 1
                if g != pred: bad += 1
    print("  (b) states", len(states), cnt, "pred mismatches", bad, "ms", (time.monotonic_ns() - t0) // 10**6)
