# cram_native_j.py -- long-horizon census for the primes that did not grow linearly: when does the digit budget step up?
# Same lane as cram_native_h.run_v3 (division-free, nonunit reduction).  Integers only.
import sys
from cram_native_h import run_v3

PRIMES = [5, 7, 13, 17, 19, 23, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 137]
T = int(sys.argv[1]) if len(sys.argv) > 1 else 20000

def main():
    print("=" * 112); print("J1  When does the digit budget E0 step up?  Primes that are not 2, 3, 11, 29;  T = %d, start digits 1500" % T); print("=" * 112)
    for p in PRIMES:
        r = run_v3(p, T, 1500)
        if not r["ok"]:
            print("p = %3d : refused at step %d with 1500 start digits (budget exceeds 1500)" % (p, r["step"])); continue
        run = 0; ev = []
        for t in range(T):
            v = r["S"][t] + r["maxv"][t] + 1
            if v > run:
                run = v; ev.append((t + 1, v))
        print("p = %3d : E0(%d) = %d ; step-ups (step, E0): %s" % (p, T, run, ev))
        sys.stdout.flush()

if __name__ == "__main__":
    main()
