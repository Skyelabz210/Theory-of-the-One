import sys, time
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as cp
C = cp.load_contract()
cfg = C.Config((260,365,584,819,242))
t=time.monotonic_ns()
N=20000
for x in range(-N//2, N//2):
    st = C.State.ingest(cfg, x*7919, "t", 0)
dt=(time.monotonic_ns()-t)
print("ingest us per call", dt//1000//N)
t=time.monotonic_ns()
for i in range(N):
    v = st.transduce(242)
dt=(time.monotonic_ns()-t)
print("transduce(242) us per call", dt//1000//N)
t=time.monotonic_ns()
for i in range(N):
    v = st.transduce(77)
dt=(time.monotonic_ns()-t)
print("transduce(77) us per call", dt//1000//N)
