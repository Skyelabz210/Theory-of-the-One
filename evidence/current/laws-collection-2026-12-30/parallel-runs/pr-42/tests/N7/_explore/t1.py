import sys, time
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as cp
C = cp.load_contract()
cfg = C.Config((260,365,584,819,242))
M = C.M
t0=time.monotonic_ns()
st = C.State.ingest(cfg, 3*M-5, "s", 0)
n=2000
for i in range(1,n+1):
    st = st.step_add(1, i)
t1=time.monotonic_ns()
print("step_add us/step", (t1-t0)//1000//n)
t0=time.monotonic_ns()
for x in range(-5000,5000):
    s = C.State.ingest(cfg, x*7919, "s", 0)
t1=time.monotonic_ns()
print("ingest us", (t1-t0)//1000//10000)
bs=[b for b in range(1,421) if cfg.readable(b)]
print(len(bs))
t0=time.monotonic_ns()
c=0
for b in bs:
    for _ in range(100):
        s.transduce(b); c+=1
t1=time.monotonic_ns()
print("transduce us", (t1-t0)//1000//c)
