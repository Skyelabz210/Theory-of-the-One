import sys, time
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as cp
C = cp.load_contract(); M = C.M
cfg = C.Config((260,365,584,819,242), (17,19))
t=time.monotonic_ns(); n=0
for x in range(0, 30030, 3):
    st = C.State.ingest(cfg, x, "s", 0); n+=1
print("ingest us", (time.monotonic_ns()-t)//n//1000)
R=C.Reading
t=time.monotonic_ns(); n=0
for x in range(0,30030,3):
    a=x
    st=C.State(cfg,{p:R(p,x,"s",0) for p in C.S6+(17,19)},R(M,a,"s",0),{s:R(s,a,"s",0) for s in cfg.sisters},R(M+1,a,"s",0),R(M-1,a,"s",0),"s",0)
    st.admit(); n+=1
print("modelR us", (time.monotonic_ns()-t)//n//1000)
cfg2 = C.Config((260,365,584,819,242,60061), ())
t=time.monotonic_ns(); n=0
for x in range(-3000, 3000):
    st = C.State.ingest(cfg2, x, "s", 0); a=st.transduce(34); b=st.K_overlap(60061); c=st.transduce(10); n+=1
print("2b us", (time.monotonic_ns()-t)//n//1000)
