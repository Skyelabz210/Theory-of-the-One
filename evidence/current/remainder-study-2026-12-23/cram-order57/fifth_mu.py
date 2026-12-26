"""Exploration (Claude's, added on the fly): does the seventh-order square-locus law have a fifth-order analogue?
For each fifth-order family (A: d = 10, B and C: d = 5) and each absent prime l < 400 (l split in Q(sqrt d)), each cell
X <- Y in the family with integer r = l^2 (t + d_Y) - d_X, t in {0, 1}: select off-locus points (l does not divide
N_Y = den (n + t + d_Y)) where a or b is nonzero and N_Y has no prime factor p != l with (d/p) = 1 outside den
(the "split part 1" selection of the seventh-order law, transposed). Read the cell multiplier lanewise exactly as in
mul.py (unit inversion on lanes 5, 11, 13, 17, 19 where they are units; one value per lane across all points), and
test a - m b = 0 on every selected point through the trays.
Usage: python3 -I fifth_mu.py"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import lift, DSH, FAMS, isp, present, leg
import trays as T
from configs import cfg_coef, cfg_index, locus_primes
from mul import sieve

LANES = (7, 11, 13, 17, 19)
DFAM = {'A': 10, 'B': 5, 'C': 5}
for _a in sys.argv[1:]:
    _f, _d = _a.split("=")
    DFAM[_f] = int(_d)
FAMRUN = [f for f in ("A", "B", "C") if not sys.argv[1:] or f in [a.split("=")[0] for a in sys.argv[1:]]]


def jacobi(a, n):
    """Jacobi symbol by reciprocity (exact integers)."""
    a %= n; res = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5):
                res = -res
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3:
            res = -res
        a %= n
    return res if n == 1 else 0



def main():
    cfg = cfg_coef(); res = []
    for fam in FAMRUN:
        mem = FAMS[fam]; den = max(DSH[x].denominator for x in mem); dd = DFAM[fam]
        tr = {Z: T.Trays.ingest(cfg, lift(Z), Z, np.arange(len(lift(Z)), dtype=np.int64)) for Z in mem}
        ci = cfg_index(locus_primes(fam))
        Nmax = den * (len(lift(mem[0])) // 49 + 4) + den
        spf = sieve(Nmax)
        sq = {}
        def split(p):
            # (d/p) through the lane square set of p would cost O(p); for p up to Nmax use the residue of d read on
            # the p-lane: d is a square mod p iff its p-lane reading lies in the image of the Q operator; computed here
            # by quadratic reciprocity for d = 5 and d = 10 (exact, integer).
            if den % p == 0 or dd % p == 0:
                return False
            return jacobi(dd, p) == 1
        # off the locus l does not divide N, so "no split prime other than l" is "no split prime at all":
        # one flag per N, built from the smallest-prime-factor sieve on the boundary read
        nosplit = np.ones(Nmax + 1, dtype=bool)
        primes = np.nonzero(spf == np.arange(Nmax + 1))[0]
        for p in primes.tolist():
            if p >= 2 and split(p):
                nosplit[p::p] = False
        for l in [p for p in range(7, 400) if isp(p) and den % p and not present(fam, p)]:
            for X in mem:
                for Y in mem:
                    for t in (0, 1):
                        rr = l * l * (t + DSH[Y]) - DSH[X]
                        if rr.denominator != 1 or rr < 0:
                            continue
                        rr = int(rr); K = min((len(lift(X)) - 1 - rr) // (l * l) + 1, len(lift(Y)) - t)
                        if K < 8:
                            continue
                        n = np.arange(K, dtype=np.int64)
                        A = tr[X].take(l * l * n + rr); B = tr[Y].take(n + t)
                        NY = den * (n + t) + int(den * DSH[Y])
                        sN = T.Trays.ingest(ci, NY, "N", n)
                        off = sN.transduce(l) != 0
                        act = off & ~(A.zero() & B.zero())
                        Nb = sN.boundary_X()
                        sel = act & (Nb > 0) & nosplit[np.clip(Nb, 0, Nmax)]
                        if sel.sum() < 2:
                            continue
                        lane_mu = {}; ok = True
                        for p in LANES:
                            ra, rb = A.read[p][sel], B.read[p][sel]
                            u = rb != 0
                            if (~u).any() and (ra[~u] != 0).any():
                                ok = False
                            inv = np.array([0] + [pow(x, -1, p) for x in range(1, p)], dtype=np.int64)
                            lane_mu[p] = sorted(set(np.mod(ra[u] * inv[rb[u]], p).tolist()))
                        cand = [m for m in range(-12, 13) if all(len(v) == 1 and m % p == v[0] for p, v in lane_mu.items() if v)]
                        m = cand[0] if (len(cand) == 1 and ok) else None
                        viol = None
                        if m is not None:
                            viol = int((sel & ~A.combine(B, -m, "D", event=n).zero()).sum())
                        res.append(dict(fam=fam, l=l, X=X, Y=Y, t=t, K=K, points=int(sel.sum()), m=m, violations=viol,
                                        lanes_single_valued=all(len(v) <= 1 for v in lane_mu.values())))
        fr = [r for r in res if r['fam'] == fam]
        good = [r for r in fr if r['m'] is not None and r['violations'] == 0]
        print(fam, 'cells with >= 2 selected points:', len(fr), '| cells where the lanes give one multiplier and it holds at every point:',
              len(good), '| primes covered by such a cell:', sorted({r['l'] for r in good}), flush=True)
        for r in good[:40]:
            print('   ', r, flush=True)
    return res


if __name__ == "__main__":
    t0 = time.time()
    res = main()
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fifth_mu_out" + "".join("_" + a.replace("=", "") for a in sys.argv[1:]) + ".json"), "w"), indent=0)
    print('seconds', int(time.time() - t0))
