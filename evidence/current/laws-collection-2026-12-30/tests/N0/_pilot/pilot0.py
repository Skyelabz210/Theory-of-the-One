import sys, time
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as cp
t0 = time.monotonic_ns()
C, cfg = cp.preflight("pilot SIX", sisters=(260, 365, 584, 819, 242, 1332), reads=("pilot",))
print("ms", (time.monotonic_ns() - t0) // 10**6)
t0 = time.monotonic_ns()
C, cfg5 = cp.preflight("pilot FIVE", sisters=(260, 365, 584, 819, 242), reads=("pilot",))
print("ms", (time.monotonic_ns() - t0) // 10**6)
print("cfg.R SIX", cfg.R, "cfg.R FIVE", cfg5.R, "9636*30031*30029 =", 9636 * 30031 * 30029)
