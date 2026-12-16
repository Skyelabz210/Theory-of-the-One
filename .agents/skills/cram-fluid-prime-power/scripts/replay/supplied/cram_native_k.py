# cram_native_k.py -- held-out test of the staircase reading for the slow primes.
# Pre-registered BEFORE running (written here so the receipt carries it):
#   From T <= 20000 (cram_native_j.out): p = 5 steps up at 6, 91, 841, 7091 ; p = 7 at 20, 524, 3464.
#   Reading (mine): the budget is a staircase whose steps are spaced geometrically, each next step-up arriving about 7-10 times later (p = 5)
#   and 5-8 times later (p = 7) than the last.
#   Prediction P5: p = 5 has its next step-up between steps 50000 and 75000, and none before step 50000.
#   Prediction P7: p = 7 has its next step-up between steps 18000 and 28000, and none before step 18000.
import sys
from cram_native_h import run_v3

def staircase(p, T, e):
    r = run_v3(p, T, e)
    if not r["ok"]: return None, r["step"]
    run = 0; ev = []
    for t in range(T):
        v = r["S"][t] + r["maxv"][t] + 1
        if v > run: run = v; ev.append((t + 1, v))
    return ev, None

def main():
    T = 200000
    print("=" * 112); print("K1  Held-out staircase test, T = %d, start digits 1500" % T); print("=" * 112)
    for p, lo, hi, last in ((5, 50000, 75000, 7091), (7, 18000, 28000, 3464)):
        ev, bad = staircase(p, T, 1500)
        if ev is None: print("p = %d refused at step %d" % (p, bad)); continue
        later = [(t, v) for t, v in ev if t > last]
        print("p = %d : step-ups after step %d: %s ; E0(%d) = %d" % (p, last, later, T, ev[-1][1]))
        if later:
            t1 = later[0][0]
            print("    pre-registered window [%d, %d] ; first step-up at %d ; inside window = %s ; ratio to previous step-up (x1000) = %d" % (
                lo, hi, t1, lo <= t1 <= hi, 1000 * t1 // last))
        else:
            print("    no step-up after %d in %d steps ; pre-registered window [%d, %d] ; prediction %s" % (last, T, lo, hi, "failed (a step-up was due)" if hi < T else "not decided"))
        sys.stdout.flush()

if __name__ == "__main__":
    main()
