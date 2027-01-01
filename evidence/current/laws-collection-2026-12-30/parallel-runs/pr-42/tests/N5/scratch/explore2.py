import sys, io, contextlib
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as P
from math import gcd, lcm
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    C, cfg = P.preflight("explore", sisters=(260, 365, 584, 819, 242))
M = C.M
def bypass(sisters, extension=()):
    c = object.__new__(C.Config)
    c.sisters = tuple(sisters); c.extension = tuple(extension)
    c.guarded = sorted(set().union(*[C._primes_of(gcd(M, a)) for a in sisters]))
    c.R = lcm(*[a // gcd(M, a) for a in c.sisters + c.extension + (C.A_ADJ, C.A_LOW)])
    return c
for drop in (242, 819):
    sis = tuple(a for a in (260, 365, 584, 819, 242) if a != drop)
    try:
        C.Config(sis)
    except C.ContractViolation as e:
        print("real Config refuses drop", drop, ":", e)
    cfgx = bypass(sis)
    counts = {}
    import collections
    cnt = collections.Counter()
    for X in range(0, M, 7):
        st = C.State.ingest(cfgx, X, "e", 0)
        for p in C.S6:
            m = M // p
            for t in range(1, p):
                rp = (X + t * m) % M
                bad = st.but(lanes={q: C.Reading(q, rp, "e", 0) for q in C.S6}, g=C.Reading(M, rp, "e", 0))
                try:
                    bad.admit(); cnt[(p, "admitted")] += 1
                except C.ContractViolation as e:
                    s = str(e); cnt[(p, "T05" if "(T05)" in s else "T03f" if "(T03f)" in s else s)] += 1
    print("drop", drop, sorted(cnt.items()))
