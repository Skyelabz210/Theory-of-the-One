#!/usr/bin/env python3
"""Exact-integer / exact-rational audit of the numeric claims in the pasted compendium
"Foundations of Residue Arithmetic Manifolds ..." and the companion note
"Off-by-One Arithmetic, Hidden Carries, and Boundary Transitions in CRAM" (pasted 22 Dec 2026).

GROUP A: pure non-CRAM arithmetic.  No S6 tray is loaded, no sister is added, no K is read through a
CRAM operator here; those runs live in tools/check_compendium_cram_runs.py under the instance contract.
Scope note, stated once: nodes A06, A14, A15*, A21, A23 and A24 recompute the compendium's own K-read arithmetic
on toy or abstract moduli (M=36 with A=37, M=360 with A=13, the tropical argmin on Z with Q=30030, M=30 with A=31,
the abstract tower rungs P_t, A_t) as plain integer arithmetic with Python integers.  None of them loads the S6
tray or runs an operator of the kernel.  Their S6 counterparts (K reads on A = 30031, 60061, 30029, 60059 and on
overlapping sisters, signed-domain reads, the order-34 chain, the T03f +1 matrix, the tower path) are group B nodes
B02, B05, B06, B09, B11, B12 and B13.
A1: no float literal, no float(), no true division in this file (self-gate below).  The only
analytic comparison (node A22) imports the separately named baseline module tools/baseline_hl.py.

Usage:  python3 -I tools/check_compendium_claims.py [--receipt PATH] [--skip-slow]
Every result row says whether the arithmetic MATCHES the number the compendium states (matches=True/False),
the stated value, and the computed value.  Interpretation (confirmed / relabel / scope) is in the review doc.
"""
import ast
import hashlib
import importlib.util
import itertools
import json
import os
import sys
from fractions import Fraction
from math import gcd, comb

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = []


def rec(node, claim, matches, stated, computed, note=""):
    RESULTS.append({"id": node, "claim": claim, "matches": bool(matches),
                    "stated": stated, "computed": computed, "note": note})
    tag = "MATCH " if matches else "DIFFER"
    print(f"[{tag}] {node}  {claim}")
    print(f"         stated  : {stated}")
    print(f"         computed: {computed}")
    if note:
        print(f"         note    : {note}")


def self_gate():
    """A1 self-gate on this file: no float literal, no float(), no true division."""
    with open(__file__, "r", encoding="utf-8") as fh:
        src = fh.read()
    tree = ast.parse(src)
    for nd in ast.walk(tree):
        if isinstance(nd, ast.Constant) and type(nd.value).__name__ == "float":
            raise SystemExit(f"A1 self-gate FAIL: float literal {nd.value!r}")
        if isinstance(nd, ast.Name) and nd.id == "float":
            raise SystemExit("A1 self-gate FAIL: float name")
        if isinstance(nd, ast.BinOp) and isinstance(nd.op, ast.Div):
            raise SystemExit("A1 self-gate FAIL: true division")
    return hashlib.sha256(src.encode("utf-8")).hexdigest()


def rnd_div(num, den):
    """Round-half-up integer division for non-negative num, positive den."""
    return (2 * num + den) // (2 * den)


def fdiv(a, b):
    """Exact rational quotient (no true division operator, so the A1 self-gate stays strict)."""
    a, b = Fraction(a), Fraction(b)
    return Fraction(a.numerator * b.denominator, a.denominator * b.numerator)


def dec(fr, digits):
    """Exact decimal string of a Fraction rounded half-up to `digits` places."""
    sign = "-" if fr < 0 else ""
    fr = abs(fr)
    scaled = rnd_div(fr.numerator * 10 ** digits, fr.denominator)
    s = str(scaled).rjust(digits + 1, "0")
    return sign + s[:-digits] + "." + s[-digits:] if digits else sign + s


def is_prime(n):
    if n < 2:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True


def primes_upto(n):
    sv = bytearray([1]) * (n + 1)
    sv[0:2] = b"\x00\x00"
    for i in range(2, _isqrt(n) + 1):
        if sv[i]:
            sv[i * i::i] = bytearray(len(sv[i * i::i]))
    return [i for i in range(n + 1) if sv[i]]


def _isqrt(n):
    from math import isqrt
    return isqrt(n)


def phi(n):
    r, m, p = n, n, 2
    while p * p <= m:
        if m % p == 0:
            while m % p == 0:
                m //= p
            r -= r // p
        p += 1
    if m > 1:
        r -= r // m
    return r


def factorize(n):
    out, p = {}, 2
    while p * p <= n:
        while n % p == 0:
            out[p] = out.get(p, 0) + 1
            n //= p
        p += 1
    if n > 1:
        out[n] = out.get(n, 0) + 1
    return out


def legendre(a, p):
    a %= p
    if a == 0:
        return 0
    return 1 if pow(a, (p - 1) // 2, p) == 1 else -1


# ----------------------------------------------------------------------------- partitions
def partitions_exact(N):
    pent = []
    k = 1
    while True:
        g1 = k * (3 * k - 1) // 2
        if g1 > N:
            break
        sg = 1 if k % 2 else -1
        pent.append((g1, sg))
        g2 = k * (3 * k + 1) // 2
        if g2 <= N:
            pent.append((g2, sg))
        k += 1
    p = [0] * (N + 1)
    p[0] = 1
    for n in range(1, N + 1):
        s = 0
        for g, sg in pent:
            if g > n:
                break
            if sg > 0:
                s += p[n - g]
            else:
                s -= p[n - g]
        p[n] = s
    return p


def partitions_mod(m, N):
    pent = []
    k = 1
    while True:
        g1 = k * (3 * k - 1) // 2
        if g1 > N:
            break
        sg = 1 if k % 2 else -1
        pent.append((g1, sg))
        g2 = k * (3 * k + 1) // 2
        if g2 <= N:
            pent.append((g2, sg))
        k += 1
    p = [0] * (N + 1)
    p[0] = 1 % m
    for n in range(1, N + 1):
        s = 0
        for g, sg in pent:
            if g > n:
                break
            if sg > 0:
                s += p[n - g]
            else:
                s -= p[n - g]
        p[n] = s % m
    return p


def crt2(r1, m1, r2, m2):
    for t in range(m2):
        x = r1 + m1 * t
        if x % m2 == r2 % m2:
            return x % (m1 * m2)
    raise ValueError


def crt_list(rs, ms):
    x, m = rs[0] % ms[0], ms[0]
    for r, mm in zip(rs[1:], ms[1:]):
        x = crt2(x, m, r % mm, mm)
        m *= mm
    return x, m


# ----------------------------------------------------------------------------- Holte chain
def chain(n, M):
    dist = [1]
    for _ in range(n):
        new = [0] * (len(dist) + M - 1)
        for i, c in enumerate(dist):
            if c:
                for d in range(M):
                    new[i + d] += c
        dist = new
    tot = M ** n
    P = [[Fraction(0)] * n for _ in range(n)]
    for i in range(n):
        for s, c in enumerate(dist):
            j = (i + s) // M
            P[i][j] += Fraction(c, tot)
    return P


def eulerian_row(n):
    A = {(1, 0): 1}
    for m in range(2, n + 1):
        for j in range(m):
            A[(m, j)] = (j + 1) * A.get((m - 1, j), 0) + (m - j) * A.get((m - 1, j - 1), 0)
    return [A[(n, j)] for j in range(n)]


def det(mat):
    n = len(mat)
    a = [row[:] for row in mat]
    d = Fraction(1)
    for c in range(n):
        piv = None
        for r in range(c, n):
            if a[r][c] != 0:
                piv = r
                break
        if piv is None:
            return Fraction(0)
        if piv != c:
            a[c], a[piv] = a[piv], a[c]
            d = -d
        d *= a[c][c]
        for r in range(c + 1, n):
            f = fdiv(a[r][c], a[c][c])
            if f:
                for k in range(c, n):
                    a[r][k] -= f * a[c][k]
    return d


def lagrange(xs, ys, x):
    tot = Fraction(0)
    for i, xi in enumerate(xs):
        term = Fraction(ys[i])
        for j, xj in enumerate(xs):
            if i != j:
                term *= Fraction(x - xj, xi - xj)
        tot += term
    return tot


def currents(n, M):
    P = chain(n, M)
    fact = 1
    for k in range(2, n + 1):
        fact *= k
    pi = [Fraction(a, fact) for a in eulerian_row(n)]
    J = [[pi[i] * P[i][j] - pi[j] * P[j][i] for j in range(n)] for i in range(n)]
    return P, pi, J


# ----------------------------------------------------------------------------- the checks
def main():
    src_hash = self_gate()
    print("A1 self-gate on this file: PASS (no float literal, no float(), no true division)")
    print("source sha256:", src_hash)
    print("python:", sys.version.split()[0])
    skip_slow = "--skip-slow" in sys.argv

    # ---- A01 unit density table (compendium 1.2)
    stated = {11: 1000, 13: 1000, 35: 706, 36: 343, 37: 1000, 49: 875, 73: 1000, 30030: 192}
    got = {m: rnd_div(1000 * phi(m), m - 1) for m in stated}
    rec("A01", "unit-density table phi(m)/(m-1) in per-mille", got == stated, stated, got)

    # ---- A02 field iff prime (exhaustive m=2..300)
    bad = []
    for m in range(2, 301):
        field = all(gcd(x, m) == 1 for x in range(1, m))
        if field != is_prime(m):
            bad.append(m)
    rec("A02", "Z/mZ has all nonzero elements invertible iff m prime (m=2..300)", not bad,
        "iff prime", f"violations: {bad}")

    # ---- A03 rails and void
    M = 30030
    rails = sum(1 for x in range(M) if gcd(x, M) == 1)
    void = M - rails
    ok = (phi(M) == 5760 == rails and void == 24270)
    rec("A03", "rails=phi(30030)=5760 (19.1808%), void=24270 (80.8192%)", ok,
        {"rails": 5760, "void": 24270, "rails_pct": "19.1808", "void_pct": "80.8192"},
        {"rails": rails, "void": void, "rails_pct": dec(Fraction(rails * 100, M), 4),
         "void_pct": dec(Fraction(void * 100, M), 4)})
    plist = primes_upto(M - 1)
    primes_on_void = [p for p in plist if gcd(p, M) > 1]
    comp_on_rails = sum(1 for x in range(4, M) if gcd(x, M) == 1 and not is_prime(x))
    rec("A03b", "'any integer on the void is composite' (compendium 2.1)", primes_on_void == [],
        "no primes on the void", {"primes_on_void_in_[0,30030)": primes_on_void,
                                   "zero_on_void": (gcd(0, M) > 1),
                                   "composites_on_rails_in_[4,30030)": comp_on_rails},
        "the void holds the six Safe Basis primes themselves and 0; composites also sit on the rails")

    # ---- A04 tri-tray
    t = (6, 35, 143)
    ok = (t[0] * t[1] * t[2] == M and all(gcd(t[i], t[j]) == 1 for i in range(3) for j in range(i + 1, 3)))
    plus = [factorize(x + 1) for x in t]
    minus = [factorize(x - 1) for x in t]
    rec("A04", "Tri-Tray 6*35*143=30030, T+1 -> {7, 2^2 3^2, 2^4 3^2}, T-1 -> {5, 2*17, 2*71}",
        ok and plus == [{7: 1}, {2: 2, 3: 2}, {2: 4, 3: 2}] and minus == [{5: 1}, {2: 1, 17: 1}, {2: 1, 71: 1}],
        "as stated", {"plus1": plus, "minus1": minus, "71_73_twin": is_prime(71) and is_prime(73),
                      "365=5*73": 365 == 5 * 73, "584=8*73": 584 == 8 * 73})

    # ---- A05 star numbers
    stars = {n: 6 * n * (n - 1) + 1 for n in range(1, 8)}
    shells = {n: 12 * (n * (n - 1) // 2) for n in range(1, 8)}
    ok = all(stars[n] == shells[n] + 1 for n in stars) and (stars[2], stars[3], stars[4]) == (13, 37, 73)
    rec("A05", "star numbers S_n=6n(n-1)+1 = 12*T(n-1)+1 ; S_2,S_3,S_4 = 13,37,73", ok,
        {"S2": 13, "S3": 37, "S4": 73, "ladder": [13, 37, 73, 181]},
        {"S": stars, "star_primes": [v for v in stars.values() if is_prime(v) and v > 1]},
        "n=5 gives 121=11^2, so the prime ladder skips it: 13,37,73,181")

    # ---- A06 [DC] fixture
    x = 1001
    r, s = x % 36, x % 37
    K = (r - s) % 37
    ok = (r, s, K) == (29, 2, 27) and 27 * 36 + 29 == 1001
    mism = sum(1 for n in range(5000) if (n % 37) != ((n % 36) - (n // 36)) % 37)
    rec("A06", "[DC] fixture X=1001: r=29, s=2, K=27, 27*36+29=1001; v_37=(r-K) mod 37 on [0,5000)",
        ok and mism == 0, {"r": 29, "s": 2, "K": 27, "mismatches": 0},
        {"r": r, "s": s, "K": K, "mismatches": mism},
        "arithmetic identity N=36K+r only; K-Elimination itself is not re-tested here")

    # ---- A07 pullback 77 x 143 over 11, and Z/1001
    pairs = [(a, b) for a in range(77) for b in range(143) if (a - b) % 11 == 0]
    img = {(x % 77, x % 143) for x in range(1001)}
    rec("A07", "pullback Z/77 x_(Z/11) Z/143 has 77*143/11=1001 states and is the image of Z/1001",
        len(pairs) == 1001 and img == set(pairs) and 77 * 143 // 11 == 1001, 1001, len(pairs))
    rec("A07b", "2730=2*3*5*7*13, 2730 mod 11 = 2, 2^-1 mod 11 = 6",
        factorize(2730) == {2: 1, 3: 1, 5: 1, 7: 1, 13: 1} and 2730 % 11 == 2 and pow(2, -1, 11) == 6,
        "as stated", {"2730": factorize(2730), "mod11": 2730 % 11, "inv2": pow(2, -1, 11)})

    # ---- A08 Ramanujan first-order congruences and the Ono/boundary claims
    NMAX = 20000
    P = partitions_exact(NMAX)
    cong = {5: 4, 7: 5, 11: 6}
    c_ok = {l: all(P[l * n + d] % l == 0 for n in range(501)) for l, d in cong.items()}
    rec("A08a", "p(5n+4)=0 mod 5, p(7n+5)=0 mod 7, p(11n+6)=0 mod 11 for n in [0,500]", all(c_ok.values()),
        "all n in [0,500], no exception", c_ok)
    d_nec = {l: [d for d in range(l) if (24 * d - 1) % l == 0][0] for l in (5, 7, 11, 13, 23, 73)}
    rec("A08b", "delta with 24*delta=1 mod l : l=5,7,11,13,23,73", d_nec == {5: 4, 7: 5, 11: 6, 13: 6, 23: 1, 73: 70},
        {5: 4, 7: 5, 11: 6, 13: 6, 23: 1, 73: 70}, d_nec)
    s13 = sum(1 for n in range(200) if P[13 * n + 6] % 13 == 0)
    rates = {d: sum(1 for n in range(100) if P[13 * n + d] % 13 == 0) for d in range(13)}
    best = max(rates, key=lambda d: rates[d])
    rec("A08c", "l=13: p(13n+6) mod 13 successes in n in [0,199]", s13 == 21, "21 of 200 (10.5%)",
        f"{s13} of 200 ({dec(Fraction(s13 * 100, 200), 1)}%)")
    rec("A08d", "l=13: best shift over delta in [0,12], n in [0,99]", (best, rates[best]) == (6, 13),
        "max 13% at delta=6", {"best_delta": best, "successes_of_100": rates[best], "all": rates})
    s23 = sum(1 for n in range(20) if P[23 * n + 1] % 23 == 0)
    s73 = sum(1 for n in range(20) if P[73 * n + 70] % 73 == 0)
    rec("A08e", "l=23 delta=1 and l=73 delta=70 successes in n in [0,19]", (s23, s73) == (0, 0),
        "0 and 0", {"l23": s23, "l73": s73})
    # scan: any shift with full success n<30 for primes 13..97
    scan = {}
    for l in [q for q in primes_upto(100) if q >= 5]:
        full = [d for d in range(l) if all(P[l * n + d] % l == 0 for n in range(30))]
        scan[l] = full
    only_known = {l: v for l, v in scan.items() if v}
    rec("A08f", "prime l in [5,97]: shifts d with p(l n+d)=0 mod l for all n<30",
        set(only_known) == {5, 7, 11} and all(only_known[l] == [d_nec[l]] for l in only_known),
        "only l=5,7,11, each only at the 24d=1 shift", only_known,
        "consistent with the necessary condition 24d=1 (mod l); finite scan, not a proof for all l")
    # cusp form dimension mechanism
    def dimS(k):
        if k % 2 or k < 4:
            return 0
        dm = k // 12 + (0 if k % 12 == 2 else 1)
        return dm - 1
    dims = {l: dimS(l - 1) for l in primes_upto(100) if l >= 5}
    zero = [l for l, v in dims.items() if v == 0]
    rec("A08g", "dim S_{l-1}(SL2(Z)) = 0 exactly for l in {5,7,11} among primes 5..97 (l=13: dim 1)",
        zero == [5, 7, 11] and dims[13] == 1, {"zero_at": [5, 7, 11], "dim_13": 1},
        {"zero_at": zero, "dim_13": dims[13]},
        "finite match with the compendium's cusp-form narrative; the narrative is not a proof (theorem: Ahlgren-Boylan)")
    # composite lifting rows
    rows = []
    for Mm, ls in ((35, (5, 7)), (55, (5, 11)), (77, (7, 11)), (385, (5, 7, 11)), (65, (5, 13)), (91, (7, 13))):
        Dl, _ = crt_list([cong.get(l, d_nec.get(l)) for l in ls], list(ls))
        succ = sum(1 for n in range(50) if P[Mm * n + Dl] % Mm == 0)
        rows.append((Mm, Dl, succ))
    printed_delta = {35: 19, 55: 39, 77: 61, 385: 369, 65: 24, 91: 19}
    crt_delta = {r_[0]: r_[1] for r_ in rows}
    rec("A08h", "composite lifting table: printed Delta column vs the CRT offset built from delta_5=4, delta_7=5, delta_11=6, delta_13=6",
        printed_delta == crt_delta, printed_delta, crt_delta,
        "row M=65 prints Delta=24 but the CRT offset is 19 (24 mod 13 = 11, not 6); 24 is the best-scoring Delta of the scan below")
    scan_rows = {}
    for Mm in (65, 91):
        best_d, best_s = None, -1
        for Dl in range(Mm):
            sc = sum(1 for n in range(50) if P[Mm * n + Dl] % Mm == 0)
            if sc > best_s:
                best_d, best_s = Dl, sc
        scan_rows[Mm] = (best_d, best_s)
    best819 = (None, -1)
    for Dl in range(819):
        sc = sum(1 for n in range(20) if P[819 * n + Dl] % 819 == 0)
        if sc > best819[1]:
            best819 = (Dl, sc)
    s65_24 = sum(1 for n in range(50) if P[65 * n + 24] % 65 == 0)
    s65_19 = [r_ for r_ in rows if r_[0] == 65][0][2]
    s91_19 = [r_ for r_ in rows if r_[0] == 91][0][2]
    full_rows = {r_[0]: r_[2] for r_ in rows if r_[0] in (35, 55, 77, 385)}
    rec("A08i", "rows M=35,55,77,385 reproduce 50/50 at their CRT Delta; rows M=65 and M=91 reproduce '8/50 (16%)' at their "
        "printed Delta (65 -> 24, 91 -> 19)",
        s65_24 == 8 and s91_19 == 8 and all(v == 50 for v in full_rows.values()),
        {"35,55,77,385 at CRT Delta": "50/50 each", "65@Delta=24": "8/50", "91@Delta=19": "8/50"},
        {"35,55,77,385 at CRT Delta": {k_: f"{v_}/50" for k_, v_ in full_rows.items()},
         "65@Delta=24": f"{s65_24}/50", "65@CRT Delta=19": f"{s65_19}/50", "65 best Delta of scan": scan_rows[65],
         "91@CRT Delta=19": f"{s91_19}/50", "91 best Delta of scan": scan_rows[91]},
        "the printed numbers are reproduced; the Delta column mixes two conventions: row 65 shows the best-scoring "
        "Delta of a scan (24), row 91 shows the CRT offset (19; the best scan Delta for 91 is 54 with 10/50)")
    rec("A08j", "scan every Delta in [0,M): best success of p(Mn+Delta)=0 mod M (n<50; 819 uses n<20)",
        all(v[1] < 50 for v in scan_rows.values()) and best819[1] < 20,
        "no Delta gives a full congruence for 65, 91, 819", {"65": scan_rows[65], "91": scan_rows[91], "819": best819},
        "finite scan over the stated range; the (=>) direction of 4.3 needs the sub-progression argument below")
    print("         ... computing p(n) mod 13 up to 52,200 for Atkin's progression (a few seconds)")
    P13 = partitions_mod(13, 52200)
    atk = [P13[17303 * n + 237] for n in range(4)]
    rec("A08k", "Atkin-type sub-progression: p(17303 n + 237) = 0 mod 13, n=0..3 (17303 = 11^3 * 13)",
        atk == [0, 0, 0, 0] and 17303 == 11 ** 3 * 13, "congruence mod 13 on a progression of difference 17303",
        {"residues_mod_13": atk, "17303=11^3*13": 17303 == 11 ** 3 * 13},
        "four data points only; the congruence is Atkin (1968).  It shows a mod-13 congruence on a thin progression "
        "exists although p(13n+6) mod 13 has none, which is the gap in the (=>) step of 4.3")

    spec_b = importlib.util.spec_from_file_location("baseline_hl", os.path.join(HERE, "baseline_hl.py"))
    bl = importlib.util.module_from_spec(spec_b)
    spec_b.loader.exec_module(bl)

    # ---- A09 prime gaps
    pr = primes_upto(2000)
    gap_after = {p: nxt - p for p, nxt in zip(pr, pr[1:])}
    g_le11 = [gap_after[p] for p in (2, 3, 5, 7, 11)]
    p_hi = [p for p in pr if 11 < p <= 100]
    g_hi = [gap_after[p] for p in p_hi]
    m_lo, m_hi = Fraction(sum(g_le11), 5), Fraction(sum(g_hi), len(g_hi))
    rec("A09a", "gaps after 2,3,5,7,11 = 1,2,2,4,2 (mean 2.20); 20 primes in (11,100] mean 4.40; ratio 2",
        g_le11 == [1, 2, 2, 4, 2] and len(p_hi) == 20 and m_hi == Fraction(22, 5) and fdiv(m_hi, m_lo) == 2,
        {"mean_le11": "11/5", "mean_hi": "22/5", "ratio": 2},
        {"gaps_le11": g_le11, "n_hi": len(p_hi), "sum_hi": sum(g_hi), "mean_hi": str(m_hi),
         "ratio": str(fdiv(m_hi, m_lo))})
    g_cong = [gap_after[p] for p in (5, 7, 11)]
    g_fail = [gap_after[p] for p in (13, 23, 73)]
    rec("A09b", "congruence primes {5,7,11} gaps {2,4,2} mean 8/3; candidates {13,23,73} gaps {4,6,6} mean 16/3; ratio 2",
        g_cong == [2, 4, 2] and g_fail == [4, 6, 6] and fdiv(Fraction(sum(g_fail), 3), Fraction(sum(g_cong), 3)) == 2,
        "ratio 2.00", {"gaps_cong": g_cong, "gaps_fail": g_fail})
    # selection null: all 3-subsets of the 20 primes in (11,100]
    subs = list(itertools.combinations(p_hi, 3))
    ge = sum(1 for sub in subs if sum(gap_after[q] for q in sub) >= 16)
    rec("A09c", "null for A09b: how special is the hand-picked triple {13,23,73} among all 3-subsets of primes in (11,100]?",
        True, "ratio 2.00 presented as a boundary effect",
        {"subsets": len(subs), "with_mean_gap_>=16/3": ge, "fraction": str(Fraction(ge, len(subs)))},
        "every prime l>=5 has a delta with 24 delta=1 (mod l), so {13,23,73} is a selection, not the set of candidates")
    # boundary-rank null: ratio mean(next 20 gaps)/mean(previous 5 gaps) at every boundary index
    ratios = {}
    for k in range(5, 60):
        before = [gap_after[pr[i]] for i in range(k - 5, k)]
        after = [gap_after[pr[i]] for i in range(k, k + 20)]
        ratios[pr[k - 1]] = Fraction(sum(after) * 5, 20 * sum(before))
    rank = sorted(ratios.values(), reverse=True).index(ratios[11]) + 1
    rec("A09d", "null for the 'doubling at 11': ratio of mean(next 20 gaps)/mean(previous 5 gaps) at every boundary prime",
        True, "2.00 at the boundary prime 11",
        {"ratio_at_11": str(ratios[11]), "rank_among_boundaries(1=largest)": f"{rank} of {len(ratios)}",
         "first_boundaries": {p: dec(v, 3) for p, v in list(ratios.items())[:8]}},
        "small primes always sit on a rising trend; the rank says how unusual 11 is against the other boundaries")
    twin_one = [(p, p + 2) for p in pr if is_prime(p + 2) and ((p in (5, 7, 11)) != ((p + 2) in (5, 7, 11)))]
    cousin_both = [(p, p + 4) for p in pr if is_prime(p + 4) and p in (5, 7, 11) and (p + 4) in (5, 7, 11)]
    rec("A09e", "(11,13) is the unique twin pair with exactly one congruence prime; (7,11) the unique cousin pair with both",
        twin_one == [(11, 13)] and cousin_both == [(7, 11)], {"twin_exactly_one": [(11, 13)], "cousin_both": [(7, 11)]},
        {"twin_exactly_one": twin_one, "cousin_both": cousin_both},
        "(3,5) also has exactly one element (5) in {5,7,11}: the scope is 'twin pairs with both members >= 5'")
    null = bl.gap_growth_null(pr, 5, 60)
    rec("A09f", "model null for the doubling: observed boundary ratio vs the ln(p) growth model ln(mean prime after)/ln(mean prime before)",
        True, "ratio 2.00 presented as a boundary effect of the congruence set",
        null, "measured baseline from tools/baseline_hl.py (mpmath); q = observed/model.  If q at the boundary 11 sits "
        "inside the range of q at the other boundaries, the doubling is what ordinary prime-gap growth predicts")

    # ---- A10 rank and crank for n = 6
    def parts(n, mx=None):
        mx = n if mx is None else mx
        if n == 0:
            yield ()
            return
        for k in range(min(n, mx), 0, -1):
            for rest in parts(n - k, k):
                yield (k,) + rest
    pl = list(parts(6))
    def crank(pi):
        w = sum(1 for a in pi if a == 1)
        if w == 0:
            return max(pi)
        return sum(1 for a in pi if a > w) - w
    cr = sorted(crank(pi) for pi in pl)
    cr_mod = sorted(c % 11 for c in cr)
    rk = sorted(max(pi) - len(pi) for pi in pl)
    rk_mod = {c % 11 for c in rk}
    rec("A10", "n=6: 11 partitions; crank hits every class mod 11 once; rank mod 11 misses exactly {4,7}",
        len(pl) == 11 and cr_mod == list(range(11)) and set(range(11)) - rk_mod == {4, 7},
        {"crank_mod_11": "each class once", "rank_empty": [4, 7]},
        {"cranks": cr, "crank_mod_11": cr_mod, "ranks": rk, "rank_empty_classes": sorted(set(range(11)) - rk_mod)})

    # ---- A11 QR_11 and shadow-support classes (convention check)
    qr = sorted({x * x % 11 for x in range(1, 11)})
    ms = [m for m in range(-3000, 3001) if m % 6 == 1]
    deg_support = sorted({m * m % 11 for m in ms})
    deg_vanish = sorted(set(range(11)) - set(deg_support))
    sec_support = sorted({(-m * m) % 11 for m in ms})
    sec_vanish = sorted(set(range(11)) - set(sec_support))
    sec_hol = sorted({(24 * n - 1) % 11 for n in range(0, 40)})
    rec("A11", "shadow of f vanishes on 'm^2 mod 11 in {1,3,4,5,9}' (compendium 5.3, as labelled)",
        deg_vanish == [1, 3, 4, 5, 9],
        {"label": "m^2 mod 11", "vanishing_set": [1, 3, 4, 5, 9]},
        {"QR_11": qr, "shadow_degree_classes_m2_mod_11_with_support": deg_support,
         "shadow_degree_classes_empty": deg_vanish,
         "completion_sector_index_e=-m^2_mod_11_with_support": sec_support,
         "completion_sector_index_empty": sec_vanish,
         "holomorphic_part_sectors_(24n-1)_mod_11": sec_hol},
        "the set {1,3,4,5,9} is right as the empty COMPLETION sectors (Lean: MockCompletion.lean:55-66, "
        "xiHalf_project11_mockCompletion_eq_zero_iff, r.val in [1,3,4,5,9]); in the shadow's own degree classes "
        "m^2 mod 11 the empty set is {2,6,7,8,10} and {1,3,4,5,9} is where it is supported")

    # ---- A12 Legendre graph on the odd Safe Basis primes
    odd = (3, 5, 7, 11, 13)
    cls = {"attract": [], "repel": [], "asym": []}
    arcs = []
    for p, q in itertools.combinations(odd, 2):
        a, b = legendre(p, q), legendre(q, p)
        if a == 1 and b == 1:
            cls["attract"].append((p, q))
        elif a == -1 and b == -1:
            cls["repel"].append((p, q))
        else:
            cls["asym"].append((p, q))
            # arc u->v when v is a quadratic residue mod u
            arcs.append((p, q) if legendre(q, p) == 1 else (q, p))
    nodes = sorted({v for a_ in arcs for v in a_})
    # cycle detection by repeated removal of sources
    remaining, arcs_left = set(nodes), list(arcs)
    while True:
        srcs = [v for v in remaining if all(b != v for _, b in arcs_left)]
        if not srcs:
            break
        v = srcs[0]
        remaining.discard(v)
        arcs_left = [(a_, b_) for a_, b_ in arcs_left if a_ != v]
    rec("A12", "Legendre pairs among 3,5,7,11,13: attract {(3,13),(5,11)}, repel five, asymmetric {(3,7),(3,11),(7,11)}",
        cls["attract"] == [(3, 13), (5, 11)] and cls["asym"] == [(3, 7), (3, 11), (7, 11)] and len(cls["repel"]) == 5,
        {"attract": [(3, 13), (5, 11)], "asym": [(3, 7), (3, 11), (7, 11)], "repel": 5}, cls)
    rec("A12b", "asymmetric pairs form the directed chain 3 -> 7 -> 11 (arc u->v when v is a QR mod u)",
        sorted(arcs) == [(3, 7), (7, 11)], {"arcs": [(3, 7), (7, 11)]},
        {"arcs": sorted(arcs), "acyclic": not remaining, "nodes_on_a_directed_cycle": sorted(remaining)},
        "the third asymmetric pair gives 11 -> 3, so the three arcs close a directed 3-cycle (no linear order); "
        "10 pairs are the pairs among the five odd primes, S6 itself has 15")

    # ---- A13 carry separation (exhaustive p < 400)
    def separates(p, k):
        I = {pow(x, k, p) for x in range(1, p)}
        N = set(range(1, p)) - I
        if not N:
            return False
        a = sum(1 for v in I if 2 * v >= p)
        b = sum(1 for v in N if 2 * v >= p)
        return a * len(N) != b * len(I)
    bad_sep, count_sep, tested = [], 0, 0
    for p in [q for q in primes_upto(400) if q > 2]:
        for k in range(1, p):
            g = gcd(k, p - 1)
            pred = (g > 1) and (((p - 1) // g) % 2 == 1)
            got_sep = separates(p, k)
            tested += 1
            if pred != got_sep:
                bad_sep.append((p, k))
            count_sep += got_sep
    rec("A13a", "General Carry Separation: separates iff g>1 and (p-1)/g odd (odd primes p<400, every k in [1,p-1])",
        not bad_sep, "iff", {"cases": tested, "separating_cases": count_sep, "violations": bad_sep[:5]},
        "'separates' = carry-1 frequency of the image I differs from that of its complement; parity of |I|=(p-1)/g "
        "is the reason: odd |I| cannot split evenly across the two halves")
    sq = [p for p in primes_upto(400) if p > 2 and separates(p, 2)]
    rec("A13b", "squaring separates iff p = 3 mod 4", all((p % 4 == 3) == (p in sq) for p in primes_upto(400) if p > 2),
        "iff p=3 mod 4", {"separating_primes_below_60": [p for p in sq if p < 60]})
    sepk = {p: separates(p, 2 ** factorize(p - 1).get(2, 0)) for p in primes_upto(400) if p > 2}
    rec("A13c", "every odd prime has a separating power k=2^v2(p-1)", all(sepk.values()), "every prime",
        {"primes_checked": len(sepk), "failures": [p for p, v in sepk.items() if not v]})
    def reducible(p):
        res = {1: set(), -1: set()}
        for x in range(1, p):
            res[legendre(x, p)].add(1 if 2 * (x * x % p) >= p else 0)
        return all(len(v) <= 1 for v in res.values())
    red = [p for p in primes_upto(400) if p > 2 and reducible(p)]
    rec("A13d", "carry(x^2 mod p) is not a function of the Legendre symbol for p>=7",
        red == [3, 5], {"reducible_primes": [3, 5]}, {"reducible_primes": red},
        "p=5: carry(x^2 mod 5) = [x is a non-residue]; p=3: constant.  Irreducible for 7<=p<400")

    # ---- A14 K-read example M=360, A=13 and window edge
    inv9 = pow(9, -1, 13)
    rows_k = [(X, X % 360, X % 13, ((X % 13 - X % 360) * inv9) % 13, X // 360) for X in (4679, 4680, 4681)]
    alias_first = next(X for X in range(0, 3 * 4680) if (((X % 13 - X % 360) * inv9) % 13) != (X // 360))
    rec("A14", "M=360, A=13, 360=9 mod 13, 9^-1=3: X=4680 gives r=0,s=0,K_read=0 'recovering the exact quotient'",
        inv9 == 3 and rows_k[1][3] == 0 and rows_k[1][4] == 13,
        {"X": 4680, "K_read": 0, "K_true": "exact quotient"}, {"inv": inv9, "rows(X,r,s,K_read,K_true)": rows_k,
                                                          "first_alias": alias_first},
        "4680=M*A is the window edge: K_read=K_true mod 13 always, and equals K_true exactly only for X<M*A=4680; "
        "X=4679 (r=359, s=12, K=12) is the last exact case")

    # ---- A15 tropical theta: argmin and the floor/centered conventions
    viol_c, viol_f, tie, ham = 0, 0, 0, 0
    for Q in (3, 5, 7, 9, 31):
        for z in range(-3 * Q * Q, 3 * Q * Q + 1):
            g_ = ((z + (Q - 1) // 2) % Q) - (Q - 1) // 2
            Kc = (z - g_) // Q
            span = abs(z) // Q + 3
            vals = {n: Q * n * n + 2 * n * z for n in range(-span, span + 1)}
            mn = min(vals.values())
            am = [n for n, v in vals.items() if v == mn]
            if am != [-Kc] or mn != -2 * Kc * g_ - Q * Kc * Kc:
                viol_c += 1
    for Q in (2, 4, 6, 8, 30, 36):
        for z in range(-3 * Q * Q, 3 * Q * Q + 1):
            K = z // Q
            r_ = z - Q * K
            b = 1 if 2 * r_ >= Q else 0
            span = abs(z) // Q + 3
            vals = {n: Q * n * n + 2 * n * z for n in range(-span, span + 1)}
            mn = min(vals.values())
            am = [n for n, v in vals.items() if v == mn]
            ok = (-(K + b) in am) and (2 * r_ != Q or sorted(am) == [-K - 1, -K]) and (2 * r_ == Q or am == [-(K + b)])
            if not ok:
                viol_f += 1
            if 2 * r_ == Q:
                tie += 1
            if (2 * z) // Q - z // Q != K + b:
                ham += 1
    rec("A15", "tropical theta: argmin_n (Q n^2 + 2 n z) = -K and T_Q(z) = -2Kg - QK^2 for centered g (odd Q)",
        viol_c == 0, "K = -argmin", {"odd_Q_violations (centered g, Q in 3,5,7,9,31)": viol_c})
    rec("A15b", "with the Euclidean floor winding K=floor(z/Q): argmin = -(K+b), b=[2r>=Q]; Hermite floor(2z/Q)-floor(z/Q)=K+b",
        viol_f == 0 and ham == 0, "(off-by-one note) -(K+b)",
        {"even_Q_floor_violations (Q in 2,4,6,8,30,36)": viol_f, "hermite_violations": ham, "ties_2r=Q": tie},
        "the compendium's K = -argmin is the centered winding; for the floor winding the minimizer is -(K+b); "
        "at a tie 2r=Q the minimizers are {-K-1,-K}")
    Qh = 30030
    ham_bad, ham_n, tie_h = 0, 0, 0
    for z in range(0, 2 * Qh):
        K = z // Qh
        r_ = z - Qh * K
        b = 1 if 2 * r_ >= Qh else 0
        ham_n += 1
        if (2 * z) // Qh - z // Qh != K + b:
            ham_bad += 1
        cand = {n: Qh * n * n + 2 * n * z for n in (-K - 2, -K - 1, -K, -K + 1)}
        mn = min(cand.values())
        am = sorted(n for n, v in cand.items() if v == mn)
        if (2 * r_ != Qh and am != [-(K + b)]) or (2 * r_ == Qh and am != [-K - 1, -K]):
            ham_bad += 1
        tie_h += 1 if 2 * r_ == Qh else 0
    rec("A15c", "off-by-one note: Hermite identity and minimizer -(K+b) with 0 violations across 60,060 cases (Q=30030, z in [0,2Q))",
        ham_n == 60060 and ham_bad == 0, "0 violations across 60,060 cases",
        {"cases": ham_n, "violations": ham_bad, "ties_2r=Q": tie_h},
        "the second note states the b term; the first note's K = -argmin is the centered winding")

    # ---- A16 Holte chain suite
    ok_pi, ok_eig, ok_flux4, ok_dob, ok_rev = True, True, True, True, True
    fails = []
    for n in range(2, 8):
        for M_ in range(2, 10):
            Pm, pi, J = currents(n, M_)
            for j in range(n):
                if sum(pi[i] * Pm[i][j] for i in range(n)) != pi[j]:
                    ok_pi = False
                    fails.append(("stationary", n, M_))
            xs = [Fraction(t, 5) + 3 for t in range(n + 2)]
            for xv in xs:
                lhs = det([[(xv if i == j else Fraction(0)) - Pm[i][j] for j in range(n)] for i in range(n)])
                rhs = Fraction(1)
                for rr in range(n):
                    rhs *= xv - Fraction(1, M_ ** rr)
                if lhs != rhs:
                    ok_eig = False
                    fails.append(("eigen", n, M_))
                    break
            if n in (2, 3):
                if any(J[i][j] != 0 for i in range(n) for j in range(n)):
                    ok_rev = False
            if n >= 4 and all(J[i][j] == 0 for i in range(n) for j in range(n)):
                ok_rev = False
    rec("A16a", "Holte chain: stationary law pi_j=A(n,j)/n! (n=2..7, M=2..9); char poly = prod(x - M^-r)", ok_pi and ok_eig,
        "exact", {"stationary": ok_pi, "eigenvalues_M^-r": ok_eig, "failures": fails[:3]})
    rec("A16b", "n=2,3 reversible (all J=0); n>=4 has nonzero current for every M in 2..9", ok_rev, "dichotomy",
        {"reversible_n<=3_and_irreversible_n>=4": ok_rev})
    P36 = chain(2, 36)
    rec("A16c", "[DC] chain M=36, n=2: P = [[37/72,35/72],[35/72,37/72]], eigenvalues {1,1/36}",
        [[str(v) for v in row] for row in P36] == [["37/72", "35/72"], ["35/72", "37/72"]],
        [["37/72", "35/72"], ["35/72", "37/72"]], [[str(v) for v in row] for row in P36],
        "eigenvalues: trace=37/36=1+1/36, det=(37^2-35^2)/72^2=1/36")
    f4 = True
    flux = {}
    for M_ in range(2, 21):
        _, _, J = currents(4, M_)
        f = Fraction(M_ * M_ - 1, 144 * M_ ** 3)
        want = {(0, 1): -f, (1, 3): -f, (0, 2): f, (2, 3): f, (0, 3): 0, (1, 2): 0}
        if any(J[i][j] != v for (i, j), v in want.items()):
            f4 = False
        C = sum(abs(J[i][j]) for i in range(4) for j in range(i + 1, 4))
        if C != Fraction(M_ * M_ - 1, 36 * M_ ** 3):
            f4 = False
        flux[M_] = str(J[0][1])
    rec("A16d", "n=4 currents: J01=J13=-(M^2-1)/(144 M^3), J02=J23=+, J03=J12=0; circulation (M^2-1)/(36 M^3); M=2,3,5,10",
        f4 and flux[2] == "-1/384" and flux[3] == "-1/486" and flux[5] == "-1/750"
        and sum(abs(currents(4, 10)[2][i][j]) for i in range(4) for j in range(i + 1, 4)) == Fraction(11, 4000),
        {"J01": {2: "-1/384", 3: "-1/486", 5: "-1/750"}, "C(10,4)": "11/4000"},
        {"M=2..20 formulas hold": f4, "J01": {m: flux[m] for m in (2, 3, 5)}})
    circ = {n: str(sum(abs(currents(n, 10)[2][i][j]) for i in range(n) for j in range(i + 1, n))) for n in range(2, 7)}
    pos_lt = {n: str(sum(v for i in range(n) for j in range(i + 1, n) for v in [currents(n, 10)[2][i][j]] if v > 0))
              for n in range(2, 7)}
    rec("A16e", "total circulation C(n,10) = sum_{i<j}|J_ij| for n=2..6 = 0, 0, 11/4000, 231/200000, 119251/60000000",
        [circ[n] for n in range(2, 7)] == ["0", "0", "11/4000", "231/200000", "119251/60000000"],
        ["0", "0", "11/4000", "231/200000", "119251/60000000"], circ,
        f"the slip named in the note (positive currents over i<j only) gives {pos_lt}: half of the total at n=4")
    dob_ok, dob = True, {}
    forms = {2: lambda M_: Fraction(1, M_), 3: lambda M_: Fraction(1, M_),
             4: lambda M_: Fraction(2 * M_ ** 2 - 1, M_ ** 3), 5: lambda M_: Fraction(11 * M_ ** 2 - 5, 6 * M_ ** 3),
             6: lambda M_: Fraction(11 * M_ ** 4 - 15 * M_ ** 2 + 8, 4 * M_ ** 5)}
    for n, f_ in forms.items():
        for M_ in range(2, 10):
            Pm = chain(n, M_)
            d_ = Fraction(1, 2) * max(sum(abs(Pm[i][j] - Pm[k][j]) for j in range(n)) for i in range(n) for k in range(n))
            if d_ != f_(M_):
                dob_ok = False
                dob[(n, M_)] = (str(d_), str(f_(M_)))
    rec("A16f", "Dobrushin coefficient formulas n=2..6 (M=2..9)", dob_ok, "closed forms", {"mismatches": dob})
    # polynomial laws via exact interpolation (T18-T20r; compendium 3.2)
    def poly_coeffs(xs, ys):
        """Exact coefficients (low to high) of the polynomial through the points (xs, ys)."""
        m_pts = len(xs)
        coeffs = [Fraction(0)] * m_pts
        for i in range(m_pts):
            basis, denom = [Fraction(1)], Fraction(1)
            for j in range(m_pts):
                if i == j:
                    continue
                nb = [Fraction(0)] * (len(basis) + 1)
                for k, c in enumerate(basis):
                    nb[k + 1] += c
                    nb[k] -= xs[j] * c
                basis = nb
                denom *= xs[i] - xs[j]
            fct = fdiv(ys[i], denom)
            for k, c in enumerate(basis):
                coeffs[k] += fct * c
        while coeffs and coeffs[-1] == 0:
            coeffs.pop()
        return coeffs

    def poly_eval(cs, x):
        v = Fraction(0)
        for c in reversed(cs):
            v = v * x + c
        return v

    def int_roots_at_least_2(cs):
        cs = list(cs)
        while cs and cs[0] == 0:
            cs.pop(0)
        if len(cs) < 2:
            return []
        bound = 1 + max(abs(fdiv(c, cs[-1])) for c in cs[:-1])
        return [m for m in range(2, int(bound) + 2) if poly_eval(cs, m) == 0]

    laws = {"stationary pi=A(n,j)/n! at every fitted and held-out M": True,
            "degree<=n and 6 held-out M": True,
            "(M^2-1) divides M^(n-1)J_ij, n=4,5,6": True,
            "centrosymmetry J_{n-1-i,n-1-j}=J_ij": True,
            "anti-diagonal J_{i,n-1-i}=0": True,
            "reflection law n=4..10": True, "reflection law n=11,12 (extra)": True}
    polys, n_reflect, n_poly = {}, 0, 0
    for n in range(4, 13):
        Ms = list(range(2, n + 3))
        hold = list(range(n + 3, n + 9))
        cur = {M_: currents(n, M_) for M_ in Ms + hold}
        for M_, (Pm, pi, Jm) in cur.items():
            if any(sum(pi[i] * Pm[i][j] for i in range(n)) != pi[j] for j in range(n)):
                laws["stationary pi=A(n,j)/n! at every fitted and held-out M"] = False
            if any(Jm[n - 1 - i][n - 1 - j] != Jm[i][j] for i in range(n) for j in range(n)):
                laws["centrosymmetry J_{n-1-i,n-1-j}=J_ij"] = False
            if any(Jm[i][n - 1 - i] != 0 for i in range(n)):
                laws["anti-diagonal J_{i,n-1-i}=0"] = False
        for i in range(n):
            for j in range(i + 1, n):
                ys = [cur[M_][2][i][j] * M_ ** (n - 1) for M_ in Ms]
                cs = poly_coeffs(Ms, ys)
                polys[(n, i, j)] = cs
                n_poly += 1
                if len(cs) > n + 1 or any(poly_eval(cs, M_) != cur[M_][2][i][j] * M_ ** (n - 1) for M_ in hold):
                    laws["degree<=n and 6 held-out M"] = False
                if n <= 6 and cs and (poly_eval(cs, 1) != 0 or poly_eval(cs, -1) != 0):
                    laws["(M^2-1) divides M^(n-1)J_ij, n=4,5,6"] = False
        sgn = (-1) ** (n - 1)
        for j in range(1, n - 1):
            same = all(poly_eval(polys[(n, 0, j)], x) == sgn * poly_eval(polys[(n, 0, n - 1 - j)], -x)
                       for x in range(-12, 13))
            key = "reflection law n=4..10" if n <= 10 else "reflection law n=11,12 (extra)"
            n_reflect += 1 if n <= 10 else 0
            if not same:
                laws[key] = False
    rec("A16g", "compendium 3.2 laws on exact interpolated polynomials M^(n-1)J_ij (n=4..12): " + "; ".join(laws),
        all(laws.values()) and n_reflect == 35, "four laws, reflection law in 35 cases",
        {"laws": laws, "reflection_cases_n4-10": n_reflect, "interpolated_polynomials": n_poly},
        "exact polynomial identity on interpolated forms (fit on n+1 points, 6 held-out points); "
        "not a symbolic proof for all n (the note's own verification-status table says: general-n symbolic proof open)")
    zeros = {n: int_roots_at_least_2(polys[(n, 0, n - 2)]) for n in range(5, 13)}
    want_z = {n: list(range(2, (n - 1) // 2 + 1)) for n in range(5, 13)}
    rec("A16h", "resonance locus: integer zeros M>=2 of J_{0,n-2} are exactly {2..floor((n-1)/2)}, n=5..10 (and 11,12)",
        zeros == want_z, want_z, zeros,
        "exact integer roots of the interpolated polynomial (Cauchy bound), not a scan to a fixed M")
    rec("A16i", "(M-2) is an exact factor of J_03 at n=5 and of J_04 at n=6 (binary-base resonance)",
        poly_eval(polys[(5, 0, 3)], 2) == 0 and poly_eval(polys[(6, 0, 4)], 2) == 0, "both vanish at M=2",
        {"J03(n=5) at M=2": str(poly_eval(polys[(5, 0, 3)], 2)), "J04(n=6) at M=2": str(poly_eval(polys[(6, 0, 4)], 2))})
    j01_5 = {M_: currents(5, M_)[2][0][1] for M_ in range(2, 9)}
    rec("A16j", "T16: n=5 J01 = -(M^2-1)(M+2)/(480 M^4), M=2..8",
        all(j01_5[M_] == -Fraction((M_ * M_ - 1) * (M_ + 2), 480 * M_ ** 4) for M_ in j01_5), "closed form",
        {M_: str(v) for M_, v in j01_5.items()})
    lead = {2: Fraction(1), 3: Fraction(1), 4: Fraction(2), 5: Fraction(11, 6), 6: Fraction(11, 4)}
    eul = {}
    for n in lead:
        fct = 1
        for k in range(2, n - 1):
            fct *= k
        eul[n] = Fraction(eulerian_row(n - 1)[(n - 2) // 2], fct)
    rec("A16k", "Dobrushin asymptotics: lim M*delta(P_{M,n}) = A(n-1, floor((n-2)/2))/(n-2)! for n=2..6",
        lead == eul, {n: str(v) for n, v in lead.items()}, {n: str(v) for n, v in eul.items()},
        "left: leading coefficient of the closed forms checked in A16f; right: Eulerian formula")

    # ---- A17 order-34 chain constants and the stated radius
    A = 60061
    ok = (A == 2 * 30030 + 1 and A == 17 * 3533 and is_prime(3533) and gcd(30030, A) == 1 and 30030 % 34 == 8
          and gcd(30030, 34) == 2 and 34 // gcd(30030, 34) == 17)
    rec("A17a", "A=60061=2M+1=17*3533, 30030 = 8 mod 34, gcd(30030,34)=2, h_34=17", ok, "as stated",
        {"A": A, "3533_prime": is_prime(3533), "M_mod_34": 30030 % 34, "gcd": gcd(30030, 34), "h": 17})
    rho = Fraction(4, 5) + 3 * Fraction(2, 10 ** 12)
    rec("A17b", "radius 0.800000000006 = 4/5 + three Arb allowances of 2/10^12", rho == Fraction(400000000003, 500000000000)
        and dec(rho, 12) == "0.800000000006", "0.800000000006",
        {"fraction": str(rho), "decimal": dec(rho, 12), "greater_than_4/5": rho > Fraction(4, 5)},
        "the two statements '< 4/5' (Lean truncation bound) and 'rho=0.800000000006' (Arb-certified total) are "
        "different quantities and are consistent")
    from math import isqrt
    D = 4267
    sq34 = isqrt(24 * D + 1)
    D1 = 2457600
    rec("A17c", "period-route bound 7680/floor(sqrt(24D+1)) of ShadowPeriod.lean: D=4267 gives 24; D=2,457,600 n^2 gives 1/n",
        sq34 == 320 and Fraction(7680, sq34) == 24 and isqrt(24 * D1 + 1) == 7680 and 24 * D1 + 1 == 7680 ** 2 + 1,
        {"D=4267": 24, "n=1": "D=2,457,600 -> floor sqrt = 7680"},
        {"floor_sqrt(24*4267+1)": sq34, "bound": str(Fraction(7680, sq34)), "floor_sqrt(24*2457600+1)": isqrt(24 * D1 + 1)},
        "this is the translated-endpoint bound (docs/reviews/2026-11-22-cram-shadow-period.md:36-43), a different "
        "quantity from the native truncation bound 4/5 at D=4,267")

    # ---- A18 Dresden arithmetic identities (pure arithmetic; station data not supplied)
    d_ok = (11960 == 46 * 260 and factorize(11960) == {2: 3, 5: 1, 13: 1, 23: 1}
            and 9 * 148 + 52 * 177 + 8 * 178 == 11960 and 9 + 52 + 8 == 69
            and 18 * 177 + 2 * 178 + 3 * 148 == 3986 and 18 + 2 + 3 == 23 and 3 * 3986 == 11958
            and 9 * 148 + 54 * 177 + 6 * 178 == 11958 and 3 * 36 * 37 - 3986 == 10
            and 11959 // 260 == 45 and 11960 // 260 == 46 and 11959 // 23 == 519 and 11960 // 23 == 520
            and 11959 % 5 == 4 and 11960 % 5 == 0)
    rec("A18", "Dresden identities: 11960=46*260=2^3*5*13*23; 9*148+52*177+8*178=11960 (69 stations); "
        "3*3986=11958; 3*36*37-3986=10; K_260 45->46; K_23 519->520; 11959 = 4 mod 5",
        d_ok, "as stated", {"all_identities": d_ok},
        "arithmetic only.  The station table, the 148 shift, K_36 isolation of the six 178 stations and the F74 "
        "counts need the station data, which was not supplied: reported, not run")

    # ---- A19 off-by-one note scalars
    rec("A19", "7105*177=1,257,585; 7106*177=1,257,762 (diff 177); 70/9,699,690=1/138,567; C8/19=510,510; Hamming-1 ball 1+69=70",
        7105 * 177 == 1257585 and 7106 * 177 == 1257762 and Fraction(70, 9699690) == Fraction(1, 138567)
        and 9699690 // 19 == 510510 and 1 + sum(p - 1 for p in (2, 3, 5, 7, 11, 13, 17, 19)) == 70
        and 9699690 == 2 * 3 * 5 * 7 * 11 * 13 * 17 * 19, "as stated",
        {"70/323": dec(Fraction(70, 323) * 100, 2) + "%", "70/9699690": "1/138567"})

    # ---- A20 order-3 clock integrality and prime count
    pl5 = [p for p in primes_upto(10 ** 5) if p >= 5]
    integral = all((p * p + 5) % 6 == 0 for p in pl5)
    m0 = {p: (p * p + 5) // 6 for p in (5, 7, 11, 13, 17)}
    rec("A20", "(l^2+5)/6 is an integer for the 9,590 primes 5<=l<=10^5; M0 = 5, 9, 21, 29, 49 at l=5,7,11,13,17",
        integral and len(pl5) == 9590 and m0 == {5: 5, 7: 9, 11: 21, 13: 29, 17: 49},
        {"primes": 9590, "M0": {5: 5, 7: 9, 11: 21, 13: 29, 17: 49}}, {"primes": len(pl5), "M0": m0},
        "the 'one step later at l=5' statement needs the order-3 psi coefficients, not supplied: reported")

    # ---- A21 universal projection identity (compendium 3.6) and reduced winding (3.4)
    # X = r + M K  =>  X mod a = ((r mod a) + (K mod a)(M mod a)) mod a for every a >= 1, every integer K (floor
    # quotient, negative K included).  The same output depends on K only through K mod h, h = a / gcd(M, a).
    big_m = 30030
    bad_proj, bad_red, bad_lit, n_proj, n_red = 0, 0, 0, 0, 0
    for a in range(1, 401):
        h = a // gcd(big_m, a)
        for r in range(0, big_m, 997):
            for kk in range(-30, 31):
                x = r + big_m * kk
                n_proj += 1
                if x % a != ((r % a) + (kk % a) * (big_m % a)) % a:
                    bad_proj += 1
                n_red += 1
                if ((r % a) + ((kk + h) % a) * (big_m % a)) % a != ((r % a) + (kk % a) * (big_m % a)) % a:
                    bad_red += 1
                if ((r % a) + (big_m % a) * (kk % h)) % a != x % a:
                    bad_lit += 1
    rec("A21", "3.6 projection identity X mod a = ((r mod a) + (K mod a)(M mod a)) mod a for every a >= 1 (no coprimality, no inverse), "
        "and 3.4 the output depends on K only through K mod h, h = a/gcd(M,a); M=30030, a in [1,400], r stride 997, K in [-30,30]",
        bad_proj == 0 and bad_red == 0 and bad_lit == 0, "holds for every a >= 1; K enters only mod h_b",
        {"identity_cases": n_proj, "identity_violations": bad_proj, "reduced_winding_cases": n_red,
         "reduced_winding_violations": bad_red, "literal_form_with_K_mod_h_violations": bad_lit},
        "plain integer arithmetic over a finite range; the identity is ordinary modular arithmetic of X = r + M K and "
        "holds for negative K as well (floor quotient).  Wording: the compendium says 'carried identity (r, K)'; in the "
        "owner's terms nothing is carried: r is the reading and K is derived at the read (S6 counterpart: group B B06, B09)")

    # ---- A22 Hardy-Littlewood ratios (baseline module; measured baseline)
    if skip_slow:
        print("[SKIP ] A22 Hardy-Littlewood ratios (--skip-slow)")
    else:
        import numpy as np
        out, counts_by_n = {}, {}
        for N in (10 ** 5, 10 ** 6, 10 ** 7):
            sv = np.ones(N + 21, dtype=np.bool_)
            sv[:2] = False
            for i in range(2, _isqrt(N + 20) + 1):
                if sv[i]:
                    sv[i * i::i] = False
            row, counts = {}, {}
            for g in range(2, 22, 2):
                cnt = int(np.count_nonzero(sv[2:N + 1] & sv[2 + g:N + 1 + g]))
                counts[g] = cnt
                ri, rc = bl.ratio_strings(g, N, cnt)
                row[g] = (cnt, ri, rc)
            out[N] = row
            counts_by_n[N] = counts
        summary = {}
        for N in out:
            summary[N] = {kind: {"range_over_ten_gaps": bl.ratio_range_strings(counts_by_n[N], N, kind),
                                 "all_ten_in_1.18..1.22": all(bl.in_band(bl.ratio_mpf(g, N, c, kind))
                                                              for g, c in counts_by_n[N].items())}
                          for kind in ("crude", "integral")}
        stable = {kind: all(summary[N][kind]["all_ten_in_1.18..1.22"] for N in out) for kind in ("crude", "integral")}
        rec("A22", "Hardy-Littlewood correction 'invariant 1.20 +- 0.02' over ten gaps (g=2,4,..,20): actual pair count / prediction, "
            "pairs counted exactly (p and p+g both prime, p<=N), prediction = measured baseline in two standard forms",
            out[10 ** 7][2][0] == 58980 and any(stable.values()),
            "1.20 +- 0.02 for ten gaps at the tested N (N not stated in the note)",
            {"per_N": summary, "stable_in_band_at_all_three_N": stable,
             "table (gap: pairs, actual/integral_HL, actual/crude_N_over_ln2N)":
                 {str(N): {g: v for g, v in row.items()} for N, row in out.items()}},
            "ratio columns are a measured baseline from tools/baseline_hl.py (mpmath, 40 digits), not CRAM; "
            "'matches' is True only if some baseline form puts all ten gaps in the band at all three N")

    # ---- A23 T03f defect mutant on the toy tray (M=30, A=31), note section 6
    t_m, t_a = 30, 31
    auth_ok, refused, mutants, pairs, window_form = True, 0, 0, set(), True
    for x in range(t_m * t_a):
        g_, s_ = x % t_m, x % t_a
        pairs.add((g_, s_))
        kap = (g_ - s_) % t_m
        if s_ + t_a * kap != x:
            window_form = False
        for a_ in (4, 6, 10, 12):
            ra = x % a_
            if (ra - s_ - t_a * (kap % a_)) % a_ != 0:
                auth_ok = False
            for wrong in range(a_):
                if wrong == ra:
                    continue
                mutants += 1
                if (wrong - s_ - t_a * (kap % a_)) % a_ != 0:
                    refused += 1
    rec("A23", "T03f defect D_a = (r_a - s - A (kappa mod a)) mod a with kappa = (g - s) mod M on (M=30, A=31, a in {4,6,10,12}): "
        "authentic readings give D_a = 0, every pair (g, s) is realized (so (g, s) alone is never inauthentic), "
        "and 26,040 of 26,040 wrong r_a are refused",
        auth_ok and window_form and len(pairs) == 930 and mutants == 26040 and refused == 26040,
        {"inauthentic_triples": 26040, "refused": 26040, "pairs_(g,s)_realized": 930},
        {"authentic_D_a_is_zero": auth_ok, "X = s + A*kappa on [0, M*A)": window_form, "pairs_(g,s)_realized": len(pairs),
         "inauthentic_triples": mutants, "refused": refused, "26040 = 930*(3+5+9+11)": 26040 == 930 * (3 + 5 + 9 + 11)},
        "toy tray, plain integers, S6 not loaded.  On [0, M*A) the quotient of X by A equals kappa, so D_a is exactly "
        "(r_a - X mod a) mod a and every wrong r_a is refused by construction; the count is 930 states times the (a-1) wrong "
        "values for each a.  S6 counterpart: group B node B02 (2,062 authentic states per +1 mutant) and the kernel's 2,062/2,062")

    # ---- A24 carry tower and the 'epoch counter' (note section 4.2)
    def lcg_stream(seed, count, bound):
        st, out = seed, []
        for _ in range(count):
            st = (6364136223846793005 * st + 1442695040888963407) % (1 << 64)
            out.append((st * bound) >> 64)
        return out

    mm = 30030
    p_t = [mm]
    for _ in range(3):
        p_t.append(p_t[-1] * (p_t[-1] + 1))
    a_t = [q_ + 1 for q_ in p_t]
    rows24, bad24 = {}, 0
    for t in range(3):
        c_t, window = p_t[t] // mm, mm * a_t[t]
        xs = lcg_stream(1000 + t, 3000, window) + [0, 1, window - 1, window - 2, mm - 1, mm, mm + 1,
                                                    a_t[t] - 1, a_t[t], a_t[t] + 1]
        xs = [x for x in xs if 0 <= x < window]
        bad_t = sum(1 for x in xs if (c_t * ((x % mm) - (x % a_t[t]))) % a_t[t] != x // mm)
        bad24 += bad_t
        rows24[f"rung {t}: P_t={p_t[t]}, A_t={a_t[t]}, c_t={c_t}"] = {"states": len(xs), "K_read_mismatches": bad_t}
    win_e = p_t[1] * a_t[1]
    xs_e = lcg_stream(77, 5000, win_e) + [0, 1, p_t[1] - 1, p_t[1], p_t[1] + 1, win_e - 1, win_e - 2]
    bad_e = sum(1 for x in xs_e if (x % p_t[1] - x % a_t[1]) % a_t[1] != x // (mm * a_t[0]))
    rec("A24", "4.2 carry tower: A_t = P_t + 1, P_{t+1} = P_t A_t, c_t = P_t/M; rung t reads K = c_t (r - s_t) mod A_t on [0, M A_t); "
        "the 'epoch' E = floor(X/(M A)) is the next rung's winding (X mod P_1 - X mod A_1) mod A_1; rung-0 window M(M+1) = 901,830,930",
        bad24 == 0 and bad_e == 0 and mm * (mm + 1) == 901830930 and p_t[1] == mm * a_t[0],
        {"window_M(M+1)": 901830930, "mismatches": 0},
        {"window_M(M+1)": mm * (mm + 1), "P_1": p_t[1], "A_1": a_t[1], "P_2": p_t[2], "rungs": rows24,
         "E_states": len(xs_e), "E_mismatches": bad_e, "E_window_P1*A1": win_e},
        "plain integers on abstract moduli, S6 not loaded; fixed-seed integer sample plus both window edges and the multiples of M "
        "and A_t at the edges (not every state of a 10^17..10^22 window).  S6 counterpart on the kernel: group B nodes B12 and B13")

    # ---- A25 half-LSB display shift (note section 6)
    half_bad, half_n = 0, 0
    for s_ in range(1, 101):
        for x in range(0, 2001):
            y_, r_ = divmod(x, s_)
            half_n += 1
            if rnd_div(x, s_) != y_ + (1 if 2 * r_ >= s_ else 0):
                half_bad += 1
    share = {s_: str(Fraction(s_ // 2, s_)) for s_ in (2, 3, 4, 5, 7, 36, 37, 94, 95)}
    rec("A25", "6: nearest-integer quotient (half up) = floor quotient + [2r >= s]; the share of pixels that differ by 1 LSB is the share with 2r >= s",
        half_bad == 0, "identity holds; observed share 49.47% to 50.06% on the pipeline's pixels",
        {"cases": half_n, "violations": half_bad, "structural_share_floor(s/2)/s_for_uniform_r": share},
        "the identity is arithmetic and holds.  For uniformly distributed r the share is exactly 1/2 for even s and 1/2 - 1/(2s) "
        "for odd s; the observed 49.47%..50.06% depend on the image-filter pipeline and its pixel data, which were not supplied: reported")

    # ---- A26 squaring image sizes (compendium 2.2 of the note)
    sq_bad = []
    sizes = {}
    for q_ in primes_upto(400):
        if q_ == 2:
            continue
        counts = {}
        for x in range(1, q_):
            counts[(x * x) % q_] = counts.get((x * x) % q_, 0) + 1
        classes = len(counts) + 1
        sizes[q_] = classes
        if classes != (q_ + 1) // 2 or any(v != 2 for v in counts.values()):
            sq_bad.append(q_)
    rec("A26", "note 2.2: squaring mod an odd prime p is 2-to-1 on nonzero residues and hits (p+1)/2 classes (7 of 13 mod 13, 19 of 37 mod 37)",
        not sq_bad and sizes[13] == 7 and sizes[37] == 19, {13: 7, 37: 19},
        {"violations_for_odd_primes_below_400": sq_bad, 13: sizes[13], 37: sizes[37]},
        "classes counted include 0")

    # ---- A27 invisibility of additive digits (note 2.1) and the biased witness
    base_, n_ops, n_dig = 36, 2, 3
    wgt = {}
    for a_ in range(base_):
        for b_ in range(base_):
            wgt[a_ + b_] = wgt.get(a_ + b_, 0) + 1
    states = {((), 0): 1}
    for _ in range(n_dig):
        nxt = {}
        for (hist, c_), cnt in states.items():
            for s_, w_ in wgt.items():
                v_ = c_ + s_
                key = (hist + (v_ % base_,), v_ // base_)
                nxt[key] = nxt.get(key, 0) + cnt * w_
        states = nxt
    triple = {}
    for (hist, c_), cnt in states.items():
        triple[hist] = triple.get(hist, 0) + cnt
    per_triple = base_ ** (n_ops * n_dig) // base_ ** n_dig
    uniform = len(triple) == base_ ** n_dig and all(v == per_triple for v in triple.values())
    pd = [Fraction(2, 5), Fraction(1, 10), Fraction(1, 10), Fraction(2, 5)]
    dist = [Fraction(1), Fraction(0), Fraction(0), Fraction(0)]
    for _ in range(3):
        nd = [Fraction(0)] * 4
        for i_ in range(4):
            for j_ in range(4):
                nd[(i_ + j_) % 4] += dist[i_] * pd[j_]
        dist = nd
    biased_nonuniform = any(v != Fraction(1, 4) for v in dist)
    rec("A27", "2.1 Invisibility, [DC] base 36, two operands per digit: the emitted triple (d0, d1, d2) has probability exactly 1/36^3 on all 46,656 triples; "
        "a biased operand ensemble (base 4, arity 3, bias (2/5,1/10,1/10,2/5)) gives a non-uniform first digit",
        uniform and biased_nonuniform,
        {"triples": 46656, "deviation": 0},
        {"triples_seen": len(triple), "count_per_triple_(of 36^6)": sorted(set(triple.values())), "expected": per_triple,
         "biased_first_digit_distribution": [str(v) for v in dist]},
        "exact integer counts over all 36^6 operand tuples by dynamic programming on the carry (a + b has 71 possible sums with multiplicities); "
        "this is the additive channel only: the squaring exception and the heterogeneous Fifth Operator's emission profile are other statements "
        "(the compendium lists the latter as open)")

    # ---- A28 small exact items of the Dresden and [DC] paragraphs
    stations = [6, 14, 29, 37, 52, 60]
    steps = [b_ - a_ for a_, b_ in zip(stations, stations[1:])]
    shells = {n_: (0 - n_ // 36) % 37 for n_ in (36, 72, 108, 144)}
    dc_ok = (178 == 2 * 89 and is_prime(89) and 89 % 12 == 5
             and all(6 * n_ * (n_ - 1) + 1 != 89 for n_ in range(1, 40))
             and all((6 * n_ * (n_ - 1) + 1) % 12 == 1 for n_ in range(1, 200))
             and steps == [8, 15, 8, 15, 8] and sorted(set(x % 23 for x in stations)) == [6, 14]
             and (72 * 5, 73 * 5, 72 * 8, 73 * 8) == (360, 365, 576, 584) and 5 * 584 == 8 * 365 == 2920
             and shells == {36: 36, 72: 35, 108: 34, 144: 33} and 37 % 37 == 0 and 36 * 36 % 37 == 1
             and all(x % 5 == 4 for x in (584, 364, 819, 11959))
             and is_prime(71) and is_prime(73) and 73 - 71 == 2 and 365 == 5 * 73 and 584 == 8 * 73
             and 143 == 12 * 12 - 1 and 2920 == 5 * 8 * 73)
    rec("A28", "Dresden and [DC] side arithmetic: 178 = 2*89 with 89 = 5 mod 12 not a star number; stations 6,14,29,37,52,60 step +8/+15 and sit at {6,14} mod 23; "
        "(72,73) x 5 = (360,365), x 8 = (576,584), 5*584 = 8*365 = 2920 = 5*8*73 with 73 | 365 and 73 | 584 and (71,73) a twin pair; 143 = 12^2 - 1; closed shells N = 36,72,108,144 read v_37 = 36,35,34,33 and N = 37 reads 0; "
        "584, 364, 819, 11959 = 4 mod 5",
        dc_ok, "as stated", {"all_identities": dc_ok, "station_steps": steps, "v_37_on_closed_shells": shells},
        "arithmetic only; the 69-station table, the 148 shift, the K_36 isolation of the six 178 stations and the F74 counts need the station data, not supplied")

    # ---- A29 Exact Fiber Observability Criterion (compendium 1.3)
    def tuples(n_dom, n_cod):
        return itertools.product(range(n_cod), repeat=n_dom)

    crit_bad, n_pairs = 0, 0
    for n_dom in range(1, 5):
        for n_s in range(1, 4):
            for n_y in range(1, 4):
                for obs in tuples(n_dom, n_s):
                    for tgt in tuples(n_dom, n_y):
                        n_pairs += 1
                        fibre = {}
                        for x in range(n_dom):
                            fibre.setdefault(obs[x], set()).add(tgt[x])
                        constant = all(len(v) == 1 for v in fibre.values())
                        image = sorted(fibre)
                        decoder = any(all(g[image.index(obs[x])] == tgt[x] for x in range(n_dom))
                                      for g in itertools.product(range(n_y), repeat=len(image)))
                        if decoder != constant:
                            crit_bad += 1
    big_l = 360
    divs = [d_ for d_ in range(1, big_l + 1) if big_l % d_ == 0]
    lin_bad = 0
    for a_ in divs:
        for b_ in divs:
            fibre = {}
            for x in range(big_l):
                fibre.setdefault(x % a_, set()).add(x % b_)
            if all(len(v) == 1 for v in fibre.values()) != (a_ % b_ == 0):
                lin_bad += 1
    rec("A29", "1.3 Exact Fiber Observability: a decoder G with G(O(x)) = F(x) exists iff F is constant on every fibre of O "
        "(all pairs of maps on domains of size 1..4 into codomains of size <= 3, decoder found by exhaustive search) "
        "and, for O = x mod a, F = x mod b on Z/360, iff b divides a (ker O inside ker F)",
        crit_bad == 0 and lin_bad == 0, "iff, in both forms",
        {"map_pairs": n_pairs, "criterion_violations": crit_bad, "divisor_pairs_of_360": len(divs) ** 2, "kernel_form_violations": lin_bad},
        "finite exhaustive check of a set-theoretic statement the compendium proves in two lines; it adds no content to the proof")

    # ---- A30 Dirichlet characters of the third-order shadow (compendium 5.3)
    def jacobi(a_, n_):
        a_ %= n_
        res = 1
        while a_:
            while a_ % 2 == 0:
                a_ //= 2
                if n_ % 8 in (3, 5):
                    res = -res
            a_, n_ = n_, a_
            if a_ % 4 == 3 and n_ % 4 == 3:
                res = -res
            a_ %= n_
        return res if n_ == 1 else 0

    chi4 = lambda m: jacobi(-1, m)
    chi12 = lambda m: jacobi(3, m)
    sgn6 = lambda m: 1 if m % 6 == 1 else (-1 if m % 6 == 5 else 0)
    char_bad = [m for m in range(1, 3000) if m % 2 and m % 3 and sgn6(m) != chi4(m) * chi12(m)]
    bound = 200
    signed_all = {}
    for m in range(-6 * bound, 6 * bound + 1):
        if m % 6 == 1 and abs(m) <= bound:
            signed_all[m * m] = signed_all.get(m * m, 0) + m
    folded = {}
    for k in range(1, bound + 1):
        if sgn6(k):
            folded[k * k] = folded.get(k * k, 0) + sgn6(k) * k
    rec("A30", "5.3 shadow S_f = 4 sum over m = 1 (mod 6), m in Z, of m q^(m^2): the sum over all integers m = 1 mod 6 equals the sum over k >= 1 of "
        "sign_6(k) k q^(k^2), and sign_6(k) = chi_4(k) chi_12(k) for gcd(k,6) = 1 (chi_4 = (-4/.), chi_12 = (12/.))",
        not char_bad and signed_all == folded, "sign_6 = chi_4 * chi_12; signed sum over Z = folded sum",
        {"k_below_3000_with_sign_6_different_from_chi_4_chi_12": char_bad, "exponents_compared_(|m|<=200)": len(folded),
         "signed_sum_equals_folded_sum": signed_all == folded},
        "the repo's weights 2m sign_6(m) (order-34 documents) are the same signed sum; the compendium's two factors chi_12(m) and chi_4(m) multiply to sign_6(m)")

    # ---- A31 the carry bit is a polynomial over Z/pZ of the maximal degree p - 1
    repro_bad, deg_bad, deg_seen = [], [], {}
    for q_ in primes_upto(80):
        if q_ == 2:
            continue
        f = [1 if 2 * v >= q_ else 0 for v in range(q_)]
        coef = [0] * q_
        coef[0] = f[0]
        for k in range(1, q_):
            coef[k] = (-sum(f[a_] * (a_ ** (q_ - 1 - k)) for a_ in range(q_))) % q_
        if not all(sum(coef[k] * (x ** k) for k in range(q_)) % q_ == f[x] for x in range(q_)):
            repro_bad.append(q_)
        deg = max(k for k in range(q_) if coef[k])
        deg_seen[q_] = deg
        if deg != q_ - 1 or coef[q_ - 1] != (q_ + 1) // 2:
            deg_bad.append(q_)
    rec("A31", "6.1 'the step function carry(v,p) = [2v >= p] cannot be expressed as a polynomial over Z/pZ'",
        bool(repro_bad), "not a polynomial over Z/pZ",
        {"odd_primes_below_80_checked": len(deg_seen), "interpolating_polynomial_fails_to_reproduce_carry_at": repro_bad,
         "degree_is_p_minus_1_with_top_coefficient_(p+1)/2_for_all": not deg_bad, "exceptions": deg_bad},
        "every function on Z/pZ is a polynomial of degree at most p - 1 (Lagrange); here the degree is exactly p - 1 and the top coefficient is "
        "-(p-1)/2, so the carry bit IS a polynomial, of maximal degree.  What holds is that it is not additive or multiplicative and not of low "
        "degree.  Corrected scope, not a refusal of 6.1: the separation theorem (A13a to A13d) does not use the sentence")

    # ---- summary
    n_match = sum(1 for r_ in RESULTS if r_["matches"])
    print()
    print(f"SUMMARY: {len(RESULTS)} nodes, {n_match} match the stated value, {len(RESULTS) - n_match} differ (see notes)")
    if "--receipt" in sys.argv:
        path = sys.argv[sys.argv.index("--receipt") + 1]
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        doc = {"script": "tools/check_compendium_claims.py", "source_sha256": src_hash,
               "python": sys.version.split()[0], "command": "python3 -I tools/check_compendium_claims.py --receipt <path>",
               "nodes": len(RESULTS), "matching": n_match, "results": RESULTS}
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(doc, fh, indent=1, sort_keys=False, default=str)
            fh.write("\n")
        print("receipt written:", path)


if __name__ == "__main__":
    main()
