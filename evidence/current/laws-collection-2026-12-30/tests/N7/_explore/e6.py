import sys, time
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
sys.dont_write_bytecode = True
import io, contextlib
import cram_preflight as CP
from math import gcd
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    C, CFG1 = CP.preflight("e6", sisters=(260, 365, 584, 819, 242), reads=["x"])
M = C.M
tl = [b for b in range(1, 421) if CFG1.covering(b) == 584 and b // gcd(M, b) > 1]
t0 = time.monotonic_ns()
n = 20000
for x in range(-n // 2, n // 2):
    st = C.State.ingest(CFG1, x, "N7", 0)
    for b in tl:
        st.transduce(b)
dt = (time.monotonic_ns() - t0) // 10**6
print("584 targets", len(tl), "states", n, "ms", dt, "ms per 1000 states", dt * 1000 // n)
t0 = time.monotonic_ns()
for x in range(-n // 2, n // 2):
    st = C.State.ingest(CFG1, x, "N7", 0)
dt = (time.monotonic_ns() - t0) // 10**6
print("ingest only: ms", dt, "per 1000", dt * 1000 // n)
