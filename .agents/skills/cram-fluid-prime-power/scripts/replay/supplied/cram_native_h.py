# cram_native_h.py -- like-for-like digit budget on the homogeneous prime-power lane, and its exact boundary.
# G3 in cram_native_g.py compared two different accounts (digits spent on the common scale versus digits a variable needs to stay readable).
# Here the account is the earlier one: a variable survives while its unit part still has at least one known digit.
#   entries known mod p^ecur (all seven share one modulus), so entry i keeps a unit digit iff valuation(entry_i) < ecur.
#   minimum start digits  E0(T) = max over t <= T of ( S_t + max_i valuation_i(t) ) + 1,   S_t = digits spent by step t.
# Read from ONE long run; then checked at its boundary: start with E0 digits -> survives, start with E0 - 1 -> refused.
import gmpy2
from gmpy2 import mpz
from cram_native_f import hstep
from cram_native_g import lane_start

def run_v3(p, T, e, expect=None):
    """expect = per-step list of 7 valuations from a long run (None = exact zero); strict mode refuses if a nonzero entry loses its unit digit."""
    p = mpz(p); ecur = e; m = p ** ecur
    nd, nJ, D = lane_start(m)
    S = 0; Slist = []; maxv = []; vals_hist = []
    for t in range(1, T + 1):
        nd, nJ, D = hstep(nd, nJ, D, m)
        ent = nd + nJ + [D]
        vals = [None if x == 0 else int(gmpy2.remove(x, p)[1]) for x in ent]
        known = [v for v in vals if v is not None]
        if not known: return dict(ok=False, step=t)
        k = min(known)
        if ecur - k < 1: return dict(ok=False, step=t)
        pk = p ** k; ecur -= k; m = p ** ecur; S += k
        nd = [(x // pk) % m for x in nd]; nJ = [(x // pk) % m for x in nJ]; D = (D // pk) % m
        ent = nd + nJ + [D]
        vals = [None if x == 0 else int(gmpy2.remove(x, p)[1]) for x in ent]
        if expect is not None:
            for i in range(7):
                if expect[t - 1][i] is not None and vals[i] is None:
                    return dict(ok=False, step=t)                  # a nonzero entry has lost its last unit digit
        kn = [v for v in vals if v is not None]
        Slist.append(S); maxv.append(max(kn)); vals_hist.append(vals)
    return dict(ok=True, step=T, S=Slist, maxv=maxv, vals=vals_hist)

def main():
    earlier = {2: [11, 11, 11, 11, 11, 11], 3: [23, 68, 86, 103, 203, 403], 5: [11, 11, 11, 12, 12, 12], 7: [7] * 6, 13: [3, 5, 5, 5, 5, 5],
               11: [6, 16, 20, 30, 57, 94], 29: [4, 9, 11, 13, 28, 54]}
    Ts = (20, 65, 83, 100, 200, 400)
    print("=" * 112); print("G3b  Like-for-like budget E0(T) = max_t (S_t + max valuation) + 1 from one run, against the earlier trial-and-error budget"); print("=" * 112)
    print("p  | T=20            | T=65            | T=83            | T=100           | T=200           | T=400            (cell: derived E0 / earlier budget)")
    big = {}
    for p in (2, 3, 5, 7, 11, 13, 29):
        r = run_v3(p, 400, 3000); assert r["ok"]; big[p] = r
        row = []
        for T, ear in zip(Ts, earlier[p]):
            E0 = max(r["S"][t] + r["maxv"][t] for t in range(T)) + 1
            row.append("%5d / %-5d %s" % (E0, ear, "ok " if E0 == ear else "!= "))
        print("%2d | %s" % (p, " | ".join(row)))
    print(); print("=" * 112); print("G4b  Exact boundary of E0 (strict: refused when any nonzero entry loses its last unit digit)"); print("=" * 112)
    for p in (2, 3, 5, 7, 11, 13, 29):
        r = big[p]; out = []
        for T in Ts:
            E0 = max(r["S"][t] + r["maxv"][t] for t in range(T)) + 1
            exp = r["vals"]
            a = run_v3(p, T, E0, expect=exp); b = run_v3(p, T, E0 - 1, expect=exp)
            out.append("T=%d: E0=%d pass=%s, E0-1 pass=%s%s" % (T, E0, a["ok"], b["ok"], "" if b["ok"] else " (step %d)" % b["step"]))
        print("p = %2d | %s" % (p, " ; ".join(out)))

if __name__ == "__main__":
    main()
