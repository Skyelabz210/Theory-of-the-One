# cram_native_i.py -- held-out laws for the simple primes, the first-step trace for 2 and 3, and the growing primes 11 and 29.
# Integers only (A1).  No Garner, no inverse; the only division is exact division by p^k (nonunit reduction).
import gmpy2
from gmpy2 import mpz
from cram_native_f import hstep
from cram_native_g import lane_start, run_v2
from cram_native_h import run_v3

EARLIER = {2: [11, 11, 11, 11, 11, 11], 3: [23, 68, 86, 103, 203, 403], 5: [11, 11, 11, 12, 12, 12], 7: [7] * 6, 13: [3, 5, 5, 5, 5, 5],
           11: [6, 16, 20, 30, 57, 94], 29: [4, 9, 11, 13, 28, 54]}
HOR = (20, 65, 83, 100, 200, 400)

def E0_at(r, T):
    return max(r["S"][t] + r["maxv"][t] for t in range(T)) + 1

def boundary(p, T, E0, exp):
    a = run_v3(p, T, E0, expect=exp); b = run_v3(p, T, E0 - 1, expect=exp)
    return a["ok"], b["ok"], (None if b["ok"] else b["step"])

def trace(p, T, e=400):
    """first T steps: shift k and the seven valuations (nd0 nd1 nd2 nJ0 nJ1 nJ2 D) after the step, before the shift"""
    p = mpz(p); ecur = e; m = p ** ecur
    nd, nJ, D = lane_start(m)
    print("   step | shift k | valuations after the step, before the shift (nd0 nd1 nd2 nJ0 nJ1 nJ2 D; '-' = zero mod p^e)")
    for t in range(1, T + 1):
        nd, nJ, D = hstep(nd, nJ, D, m)
        ent = nd + nJ + [D]
        vals = [None if x == 0 else int(gmpy2.remove(x, p)[1]) for x in ent]
        k = min(v for v in vals if v is not None)
        print("   %4d | %7d | %s" % (t, k, " ".join("-" if v is None else str(v) for v in vals)))
        pk = p ** k; ecur -= k; m = p ** ecur
        nd = [(x // pk) % m for x in nd]; nJ = [(x // pk) % m for x in nJ]; D = (D // pk) % m

def main():
    print("=" * 112); print("I0  Why 2 and 3 pay every step: the first 8 steps, valuation vector and shift"); print("=" * 112)
    for p in (2, 3):
        print(" p = %d" % p); trace(p, 8)

    print(); print("=" * 112); print("I1  Closed-form laws read off T <= 400, run at horizons they were NOT fitted on"); print("=" * 112)
    laws = {2: (lambda T: 2 * T + 8, "E0 = 2T + 8"), 3: (lambda T: T + 7, "E0 = T + 7"),
            5: (lambda T: 12 if T >= 91 else 11, "E0 = 11 for T<91, 12 from step 91"), 7: (lambda T: 6, "E0 = 6"),
            13: (lambda T: 4 if T >= 51 else 2, "E0 = 2 for T<51, 4 from step 51")}
    hold = {2: (1000, 2000), 3: (1000, 2000, 3000), 5: (1000, 2000, 3000), 7: (1000, 2000, 3000), 13: (1000, 2000, 3000)}
    for p in (2, 3, 5, 7, 13):
        Tmax = max(hold[p]); ebig = 2 * Tmax + 200 if p in (2, 3) else 600
        r = run_v3(p, Tmax, ebig); assert r["ok"]
        fn, txt = laws[p]
        print(" p = %2d  law: %s" % (p, txt))
        for T in hold[p]:
            E0 = E0_at(r, T); a, b, st = boundary(p, T, E0, r["vals"])
            print("    T = %4d : law %d ; derived %d ; difference %d ; start E0 digits pass = %s ; start E0-1 digits pass = %s%s" % (
                T, fn(T), E0, E0 - fn(T), a, b, "" if b else " (refused at step %d)" % st))

    print(); print("=" * 112); print("I2  The growing primes: pole depth, digits spent, and how the earlier plain budget relates"); print("=" * 112)
    series = {}
    for p in (11, 29):
        r3 = run_v3(p, 3000, 6000); assert r3["ok"]
        r2 = run_v2(p, 3000, 6000); assert r2["ok"]
        S = r3["S"]; poles = []; cur = 0
        for t in range(3000):
            mv = r2["minv"][t]
            if mv is not None and -mv > cur: cur = -mv
            poles.append(cur)
        series[p] = (r3, S, poles)
        print(" p = %d" % p)
        print("   T      S(T)   pole(T)  E0(T)   E0-S-pole")
        for T in list(range(100, 1001, 100)) + [1500, 2000, 2500, 3000]:
            E0 = E0_at(r3, T)
            print("   %4d  %5d  %6d  %6d  %6d" % (T, S[T - 1], poles[T - 1], E0, E0 - S[T - 1] - poles[T - 1]))
        print("   earlier plain-lane budget B(T) against pole(T):  T = %s" % (list(HOR),))
        print("     B(T)         = %s" % EARLIER[p])
        print("     pole(T)      = %s" % [poles[T - 1] for T in HOR])
        print("     B - pole     = %s" % [EARLIER[p][i] - poles[HOR[i] - 1] for i in range(6)])
        print("     E0 - B       = %s" % [E0_at(r3, HOR[i]) - EARLIER[p][i] for i in range(6)])
        print("     S(T)         = %s" % [S[T - 1] for T in HOR])

    print(); print("=" * 112); print("I3  Growth of S(T) for p = 11 and 29: block rates, and what a straight-line forecast does"); print("=" * 112)
    for p in (11, 29):
        r3, S, poles = series[p]
        blocks = [(a, b, S[b - 1] - (S[a - 1] if a > 0 else 0)) for a, b in ((0, 500), (500, 1000), (1000, 1500), (1500, 2000), (2000, 2500), (2500, 3000))]
        print(" p = %d  digits spent per 500-step block (steps a..b): %s" % (p, [("%d-%d" % (a, b), d) for a, b, d in blocks]))
        print("        pole depth per 500-step block end: %s" % [poles[b - 1] for a, b, d in blocks])
        Sat = lambda T: 0 if T == 0 else S[T - 1]          # S(0) = 0 (fixes a wrap-around index when T0 - L = 0)
        for T0, L in ((1000, 1000), (1500, 500)):
            slope = Sat(T0) - Sat(T0 - L)
            row = []
            for T in (T0 + 500, T0 + 1000, 3000):
                if T <= T0 or T > 3000: continue
                pred = Sat(T0) + slope * (T - T0) // L
                row.append("T=%d: pred %d, derived %d, diff %d" % (T, pred, S[T - 1], S[T - 1] - pred))
            print("        straight line from the last %d steps before T0=%d : %s" % (L, T0, " ; ".join(row)))
        # exact boundary for the growing primes at three horizons
        r_exp = r3["vals"]
        for T in (1000, 3000):
            E0 = E0_at(r3, T); a, b, st = boundary(p, T, E0, r_exp)
            print("        boundary T=%d: E0=%d pass=%s ; E0-1 pass=%s%s" % (T, E0, a, b, "" if b else " (refused at step %d)" % st))

if __name__ == "__main__":
    main()
