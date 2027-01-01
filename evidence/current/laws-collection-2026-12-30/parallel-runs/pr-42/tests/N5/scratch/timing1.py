import sys, time
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as P
t0 = time.monotonic_ns()
C, cfg = P.preflight("timing: standard", sisters=(260, 365, 584, 819, 242))
print("preflight ms", (time.monotonic_ns() - t0) // 10**6)
t0 = time.monotonic_ns()
n = 0
for x in range(0, 3000):
    st = C.State.ingest(cfg, x, "t", 0); n += 1
print("ingest x3000 ms", (time.monotonic_ns() - t0) // 10**6)
st = C.State.ingest(cfg, 12345, "t", 0)
t0 = time.monotonic_ns()
for _ in range(3000):
    st.admit()
print("admit x3000 ms", (time.monotonic_ns() - t0) // 10**6)
print("M*A_ADJ", C.M * C.A_ADJ, "R", cfg.R)
