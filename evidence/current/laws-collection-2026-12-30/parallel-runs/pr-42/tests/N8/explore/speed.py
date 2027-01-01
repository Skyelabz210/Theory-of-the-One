import sys, time
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as cp
C = cp.load_contract()
M = C.M
cfgA = C.Config((260,365,584,819,242,60061), (17,))
cfgB = C.Config((260,365,584,819,242), (17,19))
for lab, cfg in (("A5+60061+ext17", cfgA), ("A5+ext17,19", cfgB)):
    t=time.monotonic_ns(); n=0
    for x in range(-20000, 20000, 4):
        st = C.State.ingest(cfg, x, "s", 0); n+=1
    t1=(time.monotonic_ns()-t)//n
    t=time.monotonic_ns(); n2=0
    for x in range(-20000, 20000, 40):
        st = C.State.ingest(cfg, x, "s", 0)
        if cfg.readable(34): v = st.transduce(34)
        b = st.boundary_X(); n2+=1
    t2=(time.monotonic_ns()-t)//n2
    print(lab, "ingest us:", t1//1000, " ingest+transduce34+boundary us:", t2//1000, "readable34:", cfg.readable(34))
# large x
t=time.monotonic_ns()
for i in range(200):
    x = i*10**146
    st = C.State.ingest(cfgA, x, "s", 0); assert st.boundary_X()==x
print("10^150 range: us per ingest+boundary:", (time.monotonic_ns()-t)//200//1000, "star len", len(st.star), "P bits", st.star[0].mod.bit_length())
