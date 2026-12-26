"""Residue-native runs: Ramanujan's algorithms executed tray by tray on CRAM, the integer never formed.
Each tray (primary 30030, every sister, the star pair 30031/30029 and the star rung picked from a declared public
magnitude bound) runs the same algorithm with its own modulus: heterogeneous, lanewise, no number-line totals.
The readings of one coefficient across all trays form a contract State (admit(): phase lock, SameSource, defect
check), then targets are read by lazy K and transduction. The number-line value is computed separately as an
oracle only, to count agreement. Integers only."""
import sys, os, json, time
from math import gcd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cram_contract as C
from cram_match import SISTERS            # same configuration as the pattern run
ROOT = sys.argv[1]
M = C.M

# ---- algorithms, each parameterized by a modulus m (m = 0 means the exact oracle on the number line) ----
def md(x, m): return x % m if m else x
def series_mul(a, b, N, m):
    out = [0] * N
    for i, x in enumerate(a):
        if x:
            for j in range(N - i):
                out[i + j] += x * b[j]
    return [md(v, m) for v in out]
def series_inv(a, N, m):                  # a[0] = 1, exact inverse of a unit power series
    inv = [1] + [0] * (N - 1)
    for n in range(1, N):
        inv[n] = md(-sum(a[k] * inv[n - k] for k in range(1, n + 1)), m)
    return inv
def partitions(N, m):                     # Euler's pentagonal recurrence: additions and subtractions only
    p = [1] + [0] * (N - 1)
    for n in range(1, N):
        s, k = 0, 1
        while True:
            g1 = k * (3 * k - 1) // 2
            if g1 > n: break
            sg = 1 if k % 2 else -1
            s += sg * p[n - g1]
            g2 = k * (3 * k + 1) // 2
            if g2 <= n: s += sg * p[n - g2]
            k += 1
        p[n] = md(s, m)
    return p
def euler_E(N, m):                        # prod (1 - q^k) = sum over k in Z of (-1)^k q^{k(3k-1)/2}
    e = [0] * N; k = 0
    while k * (3 * k - 1) // 2 < N:
        for kk in ((k, -k) if k else (0,)):
            g = kk * (3 * kk - 1) // 2
            if g < N: e[g] = md(1 if kk % 2 == 0 else -1, m)
        k += 1
    return e
def tau(N, m):                            # q * prod (1-q^k)^24 by repeated squaring of the series
    E = euler_E(N, m); P2 = series_mul(E, E, N, m); P4 = series_mul(P2, P2, N, m); P8 = series_mul(P4, P4, N, m)
    P16 = series_mul(P8, P8, N, m); P24 = series_mul(P16, P8, N, m)
    return [0] + P24[:N - 1]
def rr_G(N, m):                           # G(q) = sum q^{n^2} / (q;q)_n, the Rogers-Ramanujan sum side
    out = [0] * N; n = 0; den = [1] + [0] * (N - 1)
    while n * n < N:
        if n: den = series_mul(den, [1] + [0] * (n - 1) + [-1] + [0] * (N - n - 1), N, m)
        inv = series_inv(den, N, m)
        for i in range(N - n * n): out[n * n + i] += inv[i]
        n += 1
    return [md(v, m) for v in out]
def mock_f(N, m):                         # third-order f(q) = sum q^{n^2} / (-q;q)_n^2, 1920 letter
    out = [0] * N; n = 0; den = [1] + [0] * (N - 1)
    while n * n < N:
        if n:
            fac = [1] + [0] * (n - 1) + [1] + [0] * (N - n - 1)
            den = series_mul(series_mul(den, fac, N, m), fac, N, m)
        inv = series_inv(den, N, m)
        for i in range(N - n * n): out[n * n + i] += inv[i]
        n += 1
    return [md(v, m) for v in out]
def sigma11(N, m):
    return [0] + [md(sum(d ** 11 for d in range(1, n + 1) if n % d == 0), m) for n in range(1, N)]

def rung_for(bound):
    """Declared public bound |X| <= bound: the tower rung P whose star pair (P, P+1) holds it (StarLift order)."""
    P = M
    while not (bound // P < P // 2): P *= P + 1
    return P

def state_from_trays(cfg, T, n, tag, P):
    """Build a contract State from one coefficient's tray readings. No integer is formed."""
    R = lambda mod: C.Reading(mod, T[mod][n], tag, n)
    lanes = {p: C.Reading(p, T[M][n] % p, tag, n) for p in C.S6}     # primary lanes are views of the 30030 tray
    star = () if P == M else (R(P), R(P + 1), R(P - 1))
    st = C.State(cfg, lanes, R(M), {a: R(a) for a in cfg.sisters}, R(C.A_ADJ), R(C.A_LOW), tag, n, star)
    st.admit()
    return st

def run(name, alg, N, bound_note, bound_fn, targets, cfg):
    t0 = time.time()
    P = rung_for(bound_fn(N))
    mods = [M, C.A_ADJ, C.A_LOW] + list(cfg.sisters) + ([P, P + 1, P - 1] if P != M else [])
    T = {mm: alg(N, mm) for mm in mods}                         # each tray runs on its own modulus
    exact = alg(N, 0)                                           # oracle only
    reads = agree = 0; tbl = {}
    for n in range(N):
        st = state_from_trays(cfg, T, n, name, P)
        for b in targets:
            v = st.transduce(b); reads += 1; agree += (v == exact[n] % b)
            tbl.setdefault(b, []).append(v)
        if st.boundary_X() != exact[n]:
            raise SystemExit(f"KILL {name}: boundary read disagrees at n={n}")
    return dict(name=name, N=N, trays=len(mods), star_rung_digits=len(str(P)), bound=bound_note,
                reads=reads, agree=agree, seconds=int(time.time() - t0)), tbl

def lanes_c30030():
    """Ramanujan's sum at the Safe Basis modulus: c_30030(n) from his formula sum_{d|(n,q)} mu(q/d) d, against the
    product of one value per lane, c_p(n mod p) = p-1 if p | n else -1, over every address 0..30029."""
    mu = {}
    def mob(k):
        if k in mu: return mu[k]
        r, x, p = 1, k, 2
        while p * p <= x:
            if x % p == 0:
                x //= p
                if x % p == 0: mu[k] = 0; return 0
                r = -r
            p += 1
        if x > 1: r = -r
        mu[k] = r; return r
    divs = [d for d in range(1, M + 1) if M % d == 0]
    bad = 0
    for n in range(M):
        g = gcd(n, M)
        direct = sum(mob(M // d) * d for d in divs if g % d == 0)
        lanewise = 1
        for p in C.S6: lanewise *= (p - 1) if n % p == 0 else -1
        bad += direct != lanewise
    return dict(addresses=M, disagreements=bad)

if __name__ == "__main__":
    cfg = C.Config(SISTERS)
    res = {}; tabs = {}
    jobs = [
      ("p(n) Euler recurrence [P25,P28,P30,P36]", partitions, 900, "p(n) <= 2^n", lambda N: 2 ** N,
       (5, 7, 11, 25, 49, 121, 125, 343, 13, 17, 19, 23, 691)),
      ("tau(n) = [q^n] q prod(1-q^k)^24 [P18,P28,P30]", tau, 700, "|tau(n)| <= (n+1)^12 16^n (Deligne-based, loose)",
       lambda N: (N + 1) ** 12 * 16 ** N, (2, 3, 5, 7, 11, 13, 23, 25, 49, 691)),
      ("sigma_11(n) [P30 691 congruence partner]", sigma11, 700, "sigma_11(n) <= n^12", lambda N: N ** 12 + 1, (691, 5, 7, 11, 13)),
      ("Rogers-Ramanujan G(q) sum side [P26,P29]", rr_G, 400, "coeff <= p(n) <= 2^n", lambda N: 2 ** N, (2, 3, 5, 7, 11, 13, 25)),
      ("third-order mock theta f(q) [APP2, 1920 letter]", mock_f, 400, "|coeff| <= 16^n", lambda N: 16 ** N, (2, 3, 4, 5, 7, 8, 11, 13, 25)),
    ]
    for name, alg, N, bn, bf, tg in jobs:
        r, tbl = run(name, alg, N, bn, bf, tg, cfg); res[name] = r; tabs[name] = tbl
        print(r, flush=True)
    # His congruences read through the CRAM targets of the residue-native runs
    pt = tabs[jobs[0][0]]; tt = tabs[jobs[1][0]]; st11 = tabs[jobs[2][0]]
    def prog(tbl, b, L, c): return all(tbl[b][n] == 0 for n in range(c, len(tbl[b]), L))
    res["his congruences read from trays"] = {
      "p(5n+4)=0 mod 5": prog(pt, 5, 5, 4), "p(7n+5)=0 mod 7": prog(pt, 7, 7, 5), "p(11n+6)=0 mod 11": prog(pt, 11, 11, 6),
      "p(25n+24)=0 mod 25": prog(pt, 25, 25, 24), "p(49n+47)=0 mod 49": prog(pt, 49, 49, 47),
      "p(121n+116)=0 mod 121": prog(pt, 121, 121, 116), "p(125n+99)=0 mod 125": prog(pt, 125, 125, 99),
      "p(343n+243)=0 mod 343 (his 7^3 case; expected to fail)": prog(pt, 343, 343, 243),
      "tau(n)=sigma_11(n) mod 691": all(tt[691][n] == st11[691][n] for n in range(1, 700)),
      "tau(23n+nu)=0 mod 23, nu non-residue": all(tt[23][n] == 0 for n in range(1, 700) if pow(n, 11, 23) == 22),
    }
    res["c_30030 lane separability"] = lanes_c30030()
    print(json.dumps(res["his congruences read from trays"], indent=1), res["c_30030 lane separability"])
    json.dump(res, open(os.path.join(ROOT, "outputs", "lanewise_native.json"), "w"), indent=1)
