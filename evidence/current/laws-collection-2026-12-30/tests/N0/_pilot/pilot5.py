# pilot 5: N0.5 zero violations on clean states and under the update law (small window first)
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
sg = [c * (M * (M + 1) // 8) + r for c in range(-24, 25) for r in (-1, 0, 1, 12345)] + [s * 10**n for n in (12, 21, 30, 45, 57) for s in (1, -1)]
print("signed states", len(sg))
for name, cfg, vs in (("SIX", cfg6, (1, -1, 2, 30030, 30031, -30030, 450915465, 901830930, 10**12)), ("FIVE", cfg5, (1, 30030, 901830930))):
    t0 = time.monotonic_ns(); bad = 0; viol = 0
    for x in range(0, M):
        try:
            st = C.State.ingest(cfg, x, "src", 0)
        except C.ContractViolation:
            viol += 1; continue
        if st.boundary_X() != x or st.K_signed() != 0: bad += 1
    print(name, "clean addresses viol", viol, "bad read", bad, "ms", (time.monotonic_ns() - t0) // 10**6)
    t0 = time.monotonic_ns(); viol = 0; bad = 0
    for x in sg:
        try:
            st = C.State.ingest(cfg, x, "src", 0)
        except C.ContractViolation:
            viol += 1; continue
        if st.boundary_X() != x: bad += 1
    print(name, "signed viol", viol, "bad read", bad, "ms", (time.monotonic_ns() - t0) // 10**6)
    t0 = time.monotonic_ns(); viol = 0; bad = 0; n = 0
    for x in range(0, M, 7):
        st = C.State.ingest(cfg, x, "src", 0)
        for v in vs:
            n += 1
            try:
                mv = st.step_add(v, 1)
            except C.ContractViolation as e:
                viol += 1; continue
            if mv.boundary_X() != x + v: bad += 1
    print(name, "steps", n, "viol", viol, "bad", bad, "ms", (time.monotonic_ns() - t0) // 10**6)
