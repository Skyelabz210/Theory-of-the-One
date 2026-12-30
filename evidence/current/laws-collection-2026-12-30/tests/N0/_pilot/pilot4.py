# pilot 4: sister +delta sweep on lifted states; Lambda rule extended with gcd(A, P-1) (view star[2]) and gcd(A, P-1)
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
states = [s * 10**n for n in (9, 12, 21, 30, 45, 57) for s in (1, -1)]
for name, cfg in (("SIX", cfg6), ("FIVE", cfg5)):
    sis = cfg.sisters
    cnt = Counter(); bad = 0; shown = 0
    for x in states:
        base = C.State.ingest(cfg, x, "ctl", 0)
        views_extra = [r.mod for r in base.star[2:]]
        P = base.star[0].mod if base.star else M
        for A in sis:
            Lam = lcm(gcd(M, A), *[gcd(A, B) for B in sis if B != A], gcd(A, M - 1), *[gcd(A, v) for v in views_extra])
            for d in range(1, A):
                st = base.but(sis={**base.sis, A: C.Reading(A, base.sis[A].val + d, "ctl", 0)})
                g = gate_of(st)
                pred = "(T05)" if d % Lam else "(T03f)"
                cnt[g] += 1
                if g != pred:
                    bad += 1
                    if shown < 5: print("   mismatch", x, A, d, g, pred, "Lam", Lam); shown += 1
    print(name, "lifted states", len(states), cnt, "pred mismatches", bad)
    print("   P of first states", [C.State.ingest(cfg, x, 'c', 0).star[0].mod if C.State.ingest(cfg, x, 'c', 0).star else None for x in states[:4]])
