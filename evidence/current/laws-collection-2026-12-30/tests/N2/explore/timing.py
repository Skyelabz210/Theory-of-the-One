# exploration only (timing and API smoke); not part of the registered test
import sys, time
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as cp
C = cp.load_contract()
t0 = time.time()
cfg = C.Config((260, 365, 584, 819, 242, 121))
print("cfg ok", cfg.guarded, cfg.R, "build %.3fs" % (time.time() - t0))
M = C.M
# time ingest
t0 = time.time()
N = 2000
for x in range(N):
    st = C.State.ingest(cfg, x * 7, "t", 0)
dt = time.time() - t0
print("ingest per call us:", dt / N * 1e6)
# time admit alone
st = C.State.ingest(cfg, 12345, "t", 0)
t0 = time.time()
for _ in range(N):
    st.admit()
dt = time.time() - t0
print("admit per call us:", dt / N * 1e6)
# time but + admit with lanes replaced
t0 = time.time()
for _ in range(N):
    g = C.Reading(M, 12346, "t", 0)
    lanes = {p: C.Reading(p, 12346, "t", 0) for p in C.S6}
    s2 = st.but(g=g, lanes=lanes)
    try:
        s2.admit()
    except C.ContractViolation as e:
        msg = str(e)
dt = time.time() - t0
print("fault trial per call us:", dt / N * 1e6, msg)
