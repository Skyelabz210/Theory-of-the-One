# cram_native_g.py -- prime-power lanes on the division-free form: derive the digit budget and the valuation growth instead of assuming them.
#
# The division-free step F (cram_native_f.hstep) is a HOMOGENEOUS polynomial map of degree 4 on the seven integers (n_d[0..2], n_J[0..2], D):
#     F(lambda * x) = lambda^4 * F(x).
# So a common power of p can be divided out of all seven entries at once (exact division by a non-unit, the "nonunit reduction" of the universal
# theorem), and the lane keeps only the unit part: a floating p-adic state.  Precision is spent only at that division:
#     entries known mod p^e_cur  ->  F is exact mod p^e_cur  ->  divide all seven by p^k (k = min valuation)  ->  known mod p^(e_cur - k).
# The total spent S(T) = sum of the k's is therefore the digit budget, DERIVED from the run and not measured by trial and error.
# A1: integers only (timings are not used here).  A2: no Garner, no mixed radix, no inverse; the only division is exact division by p^k.
import sys
from math import isqrt
import gmpy2
from gmpy2 import mpz
from cram_native_f import hstep

def lane_start(m):
    return [mpz(1) % m, mpz(-1) % m, mpz(0)], [mpz(0)] * 3, mpz(1) % m

def run_v2(p, T, e, keep=True):
    """floating p-adic lane for the homogeneous map.  Returns a dict with ok, fail step, S (digits spent), shifts, min reduced valuation per step."""
    p = mpz(p)
    ecur = e; m = p ** ecur
    nd, nJ, D = lane_start(m)
    S = 0; ks = []; minv = []; minv_d = []
    for t in range(1, T + 1):
        nd, nJ, D = hstep(nd, nJ, D, m)                 # exact mod p^ecur
        ent = nd + nJ + [D]
        vals = [None if x == 0 else int(gmpy2.remove(x, p)[1]) for x in ent]
        known = [v for v in vals if v is not None]
        if not known:                                    # everything is 0 mod p^ecur: no digit left to name the state
            return dict(ok=False, step=t, S=S, ks=ks, minv=minv, minv_d=minv_d, ecur=ecur)
        k = min(known)
        if ecur - k < 1:
            return dict(ok=False, step=t, S=S, ks=ks, minv=minv, minv_d=minv_d, ecur=ecur)
        pk = p ** k
        ecur -= k; m = p ** ecur; S += k
        nd = [(x // pk) % m for x in nd]; nJ = [(x // pk) % m for x in nJ]; D = (D // pk) % m
        ent = nd + nJ + [D]
        vals = [None if x == 0 else int(gmpy2.remove(x, p)[1]) for x in ent]
        if keep:
            ks.append(k)
            vD = vals[6]
            if vD is None:
                minv.append(None); minv_d.append(None)
            else:
                six = [None if vals[i] is None else vals[i] - vD for i in range(6)]
                kn = [v for v in six if v is not None]
                minv.append(min(kn) if kn else None)
                kd = [v for v in six[:3] if v is not None]
                minv_d.append(min(kd) if kd else None)
    return dict(ok=True, step=T, S=S, ks=ks, minv=minv, minv_d=minv_d, ecur=ecur)

def primes_upto(n):
    s = bytearray([1]) * (n + 1); s[0:2] = b"\x00\x00"
    for i in range(2, isqrt(n) + 1):
        if s[i]:
            s[i * i::i] = bytearray(len(s[i * i::i]))
    return [i for i, f in enumerate(s) if f]

def main():
    import fl
    print("=" * 112); print("G1  The valuation read is exact: derived reduced valuations of d_i, J_i versus the exact oracle, steps 1-9"); print("=" * 112)
    OR = fl.states(9)
    tot = bad = 0
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47):
        res = run_v2(p, 9, 400)
        assert res["ok"]
        for t in range(1, 10):
            truth = [fl.ov(OR[t][0][i], p) for i in range(3)] + [fl.ov(OR[t][1][i], p) for i in range(3)]
            tv = [x for x in truth if x is not None]
            want = min(tv) if tv else None
            tot += 1; bad += (res["minv"][t - 1] != want)
    print("15 primes x 9 steps = %d comparisons of the minimum reduced valuation: %d mismatches" % (tot, bad))

    print(); print("=" * 112); print("G2  Long horizon: derived minimum valuation at step 100 against the recorded values (-103, -28, -12; v3 = -3)"); print("=" * 112)
    for p, rec in ((2, -103), (3, -3), (11, -28), (29, -12)):
        res = run_v2(p, 100, 1500)
        print("p = %2d : derived min over the six at step 100 = %s ; over the three d only = %s ; recorded = %d" % (p, res["minv"][99], res["minv_d"][99], rec))

    print(); print("=" * 112); print("G3  Digit budget derived from the run (S = digits spent) against the budgets found earlier by trial and error"); print("=" * 112)
    earlier = {2: [11, 11, 11, 11, 11, 11], 3: [23, 68, 86, 103, 203, 403], 5: [11, 11, 11, 12, 12, 12], 7: [7] * 6, 13: [3, 5, 5, 5, 5, 5],
               11: [6, 16, 20, 30, 57, 94], 29: [4, 9, 11, 13, 28, 54]}
    Ts = (20, 65, 83, 100, 200, 400)
    print("p  | T=20            | T=65            | T=83            | T=100           | T=200           | T=400            (cell: derived S+1 / earlier budget)")
    for p in (2, 3, 5, 7, 11, 13, 29):
        res = run_v2(p, 400, 3000)
        row = []; cum = 0; cs = []
        for t, k in enumerate(res["ks"], 1):
            cum += k; cs.append(cum)
        for T, ear in zip(Ts, earlier[p]):
            row.append("%5d / %-5d %s" % (cs[T - 1] + 1, ear, "ok " if cs[T - 1] + 1 == ear else "!= "))
        print("%2d | %s" % (p, " | ".join(row)))

    print(); print("=" * 112); print("G4  The budget is exact at its boundary: start with S+1 digits it passes, start with S digits it is refused at a stated step"); print("=" * 112)
    for p, T in ((11, 400), (29, 400), (2, 400), (3, 100)):
        full = run_v2(p, T, 3000)
        S = full["S"]
        ok1 = run_v2(p, T, S + 1, keep=False); ok0 = run_v2(p, T, S, keep=False)
        print("p = %2d, T = %d : S = %d ; start %d digits -> ok = %s ; start %d digits -> ok = %s (refused at step %s)" % (
            p, T, S, S + 1, ok1["ok"], S, ok0["ok"], ok0["step"] if not ok0["ok"] else "-"))

    print(); print("=" * 112); print("G5  The tower increments itself: start far too small, double on refusal, no budget supplied"); print("=" * 112)
    for p, T in ((11, 400), (29, 400), (11, 1000)):
        e = 8; seq = []
        while True:
            r = run_v2(p, T, e, keep=False)
            seq.append((e, r["ok"], r["step"]))
            if r["ok"]: break
            e *= 2
        print("p = %2d, T = %4d : (start digits, passed, step reached) = %s" % (p, T, seq))
        full = run_v2(p, T, e, keep=False)
        print("          final start digits %d ; derived minimum S+1 = %d ; overshoot of the tower = %d digits" % (e, full["S"] + 1, e - (full["S"] + 1)))

    print(); print("=" * 112); print("G6  Which primes grow?  Every prime below 400, T = 100, derived minimum valuation of the six physical values"); print("=" * 112)
    grow = []; lo = None
    for p in primes_upto(400):
        res = run_v2(p, 100, 1500, keep=True)
        v = res["minv"][99]
        if v is not None and v < -4: grow.append((p, v))
        if not res["ok"]: print("  p = %d refused at step %d" % (p, res["step"]))
    print("primes below 400 whose minimum valuation at step 100 is below -4: %s" % grow)
    print("(the earlier white-paper census of 39 identified primes named 2, 11 and 29)")

    print(); print("=" * 112); print("G7  A law, then a held-out check.  Digits spent S(T) for p = 11 and 29 and p = 2, T up to 3000"); print("=" * 112)
    for p in (11, 29, 2):
        res = run_v2(p, 3000, 6000)
        assert res["ok"]
        cs = []; cum = 0
        for k in res["ks"]:
            cum += k; cs.append(cum)
        print("p = %2d  S(T) at T = 100,200,...,3000:" % p)
        print("   " + " ".join("%d" % cs[T - 1] for T in range(100, 3001, 100)))
        # integer linear law from T = 200 and 400 only, predicted at 800, 1600, 3000
        slope_num = cs[399] - cs[199]; slope_den = 200
        print("   law fitted on T = 200 and 400 only: S(T) = S(400) + (S(400) - S(200)) * (T - 400) / 200  (integer division)")
        for T in (800, 1600, 3000):
            pred = cs[399] + slope_num * (T - 400) // slope_den
            print("   T = %4d : predicted %d ; derived %d ; difference %d" % (T, pred, cs[T - 1], cs[T - 1] - pred))
        nz = [t for t, k in enumerate(res["ks"], 1) if k > 0]
        print("   steps with a nonzero shift in the first 3000: %d ; largest single shift %d ; first 40 shifts as (step, k): %s" % (
            len(nz), max(res["ks"]), [(t, res["ks"][t - 1]) for t in nz[:40]]))

if __name__ == "__main__":
    main()
