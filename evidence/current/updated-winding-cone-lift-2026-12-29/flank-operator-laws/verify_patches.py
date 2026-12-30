#!/usr/bin/env python3
"""
verify_patches.py: zero-float audit of two pasted reports (29 Dec 2026)
  (1) "Profinite Lorentzian Operator Algebra": patches A to C, its stress tests and its Lean directives;
  (2) the exact-arithmetic pass on Tests 1 to 6 (verify_replacement.py).
Route: new code written from the equations (nothing imported from either report), a new printed seed,
full windows, other shells, computed sets compared as sets, a short proof per claim in the preregistration.
Exact integers and fractions only (A1); no Garner, no mixed radix, no Fermat inverse (A2).
Standard library only.   Usage: python3 -I verify_patches.py [--seed S]
"""
import hashlib, itertools, os, random, sys, time
from fractions import Fraction
from math import comb, gcd


class Route:
    def __init__(self, seed=None):
        self.seed = seed if seed is not None else int.from_bytes(os.urandom(4), "big")
        self.rng = random.Random(self.seed)
        self.claims, self.kills, self.lines = [], [], []
        self.t0 = time.monotonic_ns()

    def claim(self, cid, text, proof, checks, mutants=""):
        self.claims.append((cid, text, proof, checks, mutants))

    def prereg(self, kill):
        rows = ["PREREGISTERED (29 Dec 2026, written before the run). Audit of two pasted reports by new code written from the "
                "equations, a new seed, full windows, other shells, computed sets and a short proof per claim."]
        for cid, t, p, c, m in self.claims:
            rows.append(f"{cid}. {t} Proof: {p} Checks: {c}" + (f" Mutants ({m}) must fail." if m else ""))
        rows += ["KILL: " + kill, f"seed: {self.seed}"]
        text = "\n".join(rows)
        self.out(text)
        self.out("sha256 of preregistration: " + hashlib.sha256(text.encode()).hexdigest())

    def out(self, s=""):
        self.lines.append(s)
        print(s, flush=True)

    def section(self, s):
        self.out(f"\n== {s} ==")

    def kill_if(self, cond, label):
        if cond:
            self.kills.append(label)

    def ms(self):
        return (time.monotonic_ns() - self.t0) // 1_000_000

    def finish(self):
        self.out(f"\nKILL conditions hit: {len(self.kills)} {self.kills}   ({self.ms()} ms)")
        print("sha256 of this output (all lines above): " + hashlib.sha256("\n".join(self.lines).encode()).hexdigest())
        return 0 if not self.kills else 1


# ------------------------------------------------------------ exact helpers, written from the equations
def inertia(A):
    """(positive, negative, zero) of a symmetric rational matrix by exact congruence (Sylvester's law of inertia)."""
    A = [[Fraction(x) for x in row] for row in A]
    active, pos, neg = list(range(len(A))), 0, 0
    while active:
        piv = next((i for i in active if A[i][i] != 0), None)
        if piv is None:
            pair = next(((i, j) for i in active for j in active if i < j and A[i][j] != 0), None)
            if pair is None:
                break
            i, j = pair
            for k in active:
                A[k][i] += A[k][j]
            for k in active:
                A[i][k] += A[j][k]
            piv = i
        d = A[piv][piv]
        pos, neg = pos + (d > 0), neg + (d < 0)
        rest = [k for k in active if k != piv]
        for r in rest:
            if A[r][piv] != 0:
                f = A[r][piv] / d
                row_p = A[piv]
                row_r = A[r]
                for c in rest:
                    row_r[c] -= f * row_p[c]
        for r in rest:
            A[r][piv] = A[piv][r] = Fraction(0)
        active = rest
    return pos, neg, len(active)


def det_exact(A):
    A = [[Fraction(x) for x in row] for row in A]
    n, det = len(A), Fraction(1)
    for c in range(n):
        p = next((r for r in range(c, n) if A[r][c] != 0), None)
        if p is None:
            return Fraction(0)
        if p != c:
            A[c], A[p], det = A[p], A[c], -det
        det *= A[c][c]
        for r in range(c + 1, n):
            if A[r][c] != 0:
                f = A[r][c] / A[c][c]
                for k in range(c, n):
                    A[r][k] -= f * A[c][k]
    return det


def rank_exact(A):
    A = [[Fraction(x) for x in row] for row in A]
    rows, cols, rk = len(A), len(A[0]) if A else 0, 0
    for c in range(cols):
        p = next((r for r in range(rk, rows) if A[r][c] != 0), None)
        if p is None:
            continue
        A[rk], A[p] = A[p], A[rk]
        for r in range(rk + 1, rows):
            if A[r][c] != 0:
                f = A[r][c] / A[rk][c]
                for k in range(c, cols):
                    A[r][k] -= f * A[rk][k]
        rk += 1
    return rk


def rank_mod(A, q):
    A = [[x % q for x in row] for row in A]
    rows, cols, rk = len(A), len(A[0]), 0
    for c in range(cols):
        p = next((r for r in range(rk, rows) if A[r][c]), None)
        if p is None:
            continue
        A[rk], A[p] = A[p], A[rk]
        iv = pow(A[rk][c], -1, q)   # extended Euclid (no Fermat); a judge-side rank certificate, not a CRAM read path
        for r in range(rk + 1, rows):
            if A[r][c]:
                f = A[r][c] * iv % q
                for k in range(c, cols):
                    A[r][k] = (A[r][k] - f * A[rk][k]) % q
        rk += 1
    return rk


def solve_exact(A, b):
    n = len(A)
    m = [[Fraction(x) for x in row] + [Fraction(y)] for row, y in zip(A, b)]
    for c in range(n):
        p = next(r for r in range(c, n) if m[r][c] != 0)
        m[c], m[p] = m[p], m[c]
        iv = 1 / m[c][c]
        m[c] = [x * iv for x in m[c]]
        for r in range(n):
            if r != c and m[r][c] != 0:
                f = m[r][c]
                m[r] = [x - f * y for x, y in zip(m[r], m[c])]
    return [m[r][n] for r in range(n)]


def matmul(A, B):
    n, k, m = len(A), len(B), len(B[0])
    return [[sum(A[i][t] * B[t][j] for t in range(k) if A[i][t]) for j in range(m)] for i in range(n)]


def chebT(V, y):
    t0, t1 = Fraction(1), Fraction(y)
    if V == 0:
        return t0
    for _ in range(V - 1):
        t0, t1 = t1, 2 * y * t1 - t0
    return t1


def det_ring_minus(V, lam):
    """det(L_- - lam I) on Z/V by the Chebyshev product prod_k (x - 2 cos(2 pi k / V)) = 2 (T_V(x/2) - 1), x = 2 + lam."""
    return (-1) ** V * 2 * (chebT(V, Fraction(2 + lam, 1) / 2) - 1)


def ring_minus(V, lam=0):
    L = [[Fraction(0)] * V for _ in range(V)]
    for i in range(V):
        L[i][i] -= 2 + Fraction(lam)
        L[i][(i + 1) % V] += 1
        L[i][(i - 1) % V] += 1
    return L


PI_LO, PI_HI = Fraction(333, 106), Fraction(355, 113)


def sin_interval(x_lo, x_hi):
    """Rational enclosure of sin on [x_lo, x_hi] inside [0, pi/2] by alternating Taylor bounds."""
    lo = x_lo - x_lo ** 3 / 6 + x_lo ** 5 / 120 - x_lo ** 7 / 5040
    hi = x_hi - x_hi ** 3 / 6 + x_hi ** 5 / 120
    return max(lo, Fraction(0)), hi


def ring_negatives_predicted(V):
    """#{k : mu_k = 4 sin^2(pi k/V) < 1/V}, decided by rational enclosures (None if an enclosure straddles)."""
    count = 1
    for k in range(1, V):
        kk = min(k, V - k)
        if 2 * kk == V:
            continue
        lo, hi = sin_interval(PI_LO * kk / V, PI_HI * kk / V)
        if 4 * V * hi * hi < 1:
            count += 1
        elif 4 * V * lo * lo > 1:
            pass
        else:
            return None
    return count


def eulerian(n):
    A = [1]
    for m in range(2, n + 1):
        A = [(j + 1) * (A[j] if j < len(A) else 0) + (m - j) * (A[j - 1] if j >= 1 else 0) for j in range(m)]
    return A


def count_matrix(n, b):
    ways = [1]
    for _ in range(n):
        new = [0] * (len(ways) + b - 1)
        for s, w in enumerate(ways):
            for d in range(b):
                new[s + d] += w
        ways = new
    C = [[0] * n for _ in range(n)]
    for i in range(n):
        for s, w in enumerate(ways):
            C[i][(i + s) // b] += w
    return C


def count_df(n, b, i, j):
    """Diaconis-Fulman / Holte closed form (RECALL, checked here against direct counts): valid for b > i."""
    return sum((-1) ** r * comb(n + 1, r) * comb(n - 1 - i + (j + 1 - r) * b, n) for r in range(j + 1))


def currents(n, b):
    C, A, fact = count_matrix(n, b), eulerian(n), 1
    for m in range(2, n + 1):
        fact *= m
    pi = [Fraction(a, fact) for a in A]
    P = [[Fraction(C[i][j], b ** n) for j in range(n)] for i in range(n)]
    J = [[pi[i] * P[i][j] - pi[j] * P[j][i] for j in range(n)] for i in range(n)]
    return C, pi, P, J


def interpolate(xs, ys):
    """Coefficients (low to high) of the polynomial through the points, exact over Q."""
    n = len(xs)
    coef = [Fraction(0)] * n
    for i in range(n):
        basis, denom = [Fraction(1)], Fraction(1)
        for j in range(n):
            if j != i:
                basis = [Fraction(0)] + basis
                for t in range(len(basis) - 1):
                    basis[t] -= xs[j] * basis[t + 1]
                denom *= xs[i] - xs[j]
        for t in range(n):
            coef[t] += ys[i] * basis[t] / denom
    while len(coef) > 1 and coef[-1] == 0:
        coef.pop()
    return coef


def peval(c, x):
    return sum(ci * x ** i for i, ci in enumerate(c))


def pdivmod(num, den):
    num, q = num[:], [Fraction(0)] * max(1, len(num) - len(den) + 1)
    while len(num) >= len(den) and any(num):
        shift, f = len(num) - len(den), num[-1] / den[-1]
        q[shift] = f
        for t, d in enumerate(den):
            num[t + shift] -= f * d
        num.pop()
    return q, num


def main():
    seed = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else None
    R = Route(seed)
    rng = R.rng
    R.claim("F1", "On the flank trays of any shell multiple, M c = 1 mod (cM - 1) and M (-c) = 1 mod (cM + 1): the inverse of M is c on the lower "
            "flank and -c on the upper (report 1 section 1 and its Lean theorem flank_lorentzian_signature; report 2 Test 5a).",
            "cM - (cM - 1) = 1 and -cM - (-(cM + 1)) = 1.", "every shell M = 2..200 with c = 1..12; M = 30030 with c = 1..50")
    R.claim("F2", "The two flanks are coprime exactly when cM is even, so together they are the one tray c^2 M^2 - 1 exactly then "
            "(report 1, deep pattern 3, stated without the condition).", "gcd(cM - 1, cM + 1) divides their difference 2, and both are odd iff cM is even.",
            "computed set against predicted set on M = 2..200, c = 1..12")
    R.claim("F3", "Report 2's modular operator congruence, corrected sign: M (L - cI) = ML - I mod (cM - 1) AND M (L + cI) = ML - I mod (cM + 1); "
            "the printed upper-flank form ML + I is off by the sign of I.", "Mc = cM = +1 on the lower flank; Mc = cM = -1 on the upper, so M(L + cI) = ML + cM I = ML - I.",
            "40 random 5 x 5 integer matrices from the seed, M in {36, 30030}, c = 1..5", "the printed form M(L + cI) = ML + I")
    R.claim("F4", "Report 1's Lean theorem arrow_inter_flank_shear ((M^2 - 1) = 0 in ZMod (cM - 1) and in ZMod (cM + 1)) holds for c = 1 and fails for c >= 2 "
            "except where (cM - 1) and (cM + 1) both divide c^2 - 1; the corrected statement for every c uses B = cM: B^2 - 1 = 0 mod (B - 1) and mod (B + 1).",
            "on the lower flank M = 1/c, so M^2 - 1 = (1 - c^2)/c^2, zero iff (cM - 1) | (c^2 - 1); the same on the upper flank; B^2 - 1 = (B - 1)(B + 1).",
            "computed set against predicted set on M = 2..60, c = 1..60; the corrected statement on the same window")
    R.claim("C1", "The flank reads are the null coordinates of the cone (report 1 section 1, corrected): for X = g + MK inside the window "
            "0 <= K <= g <= M - 2 - K, u = X mod (M - 1) = g + K and v = X mod (M + 1) = g - K, so the interval is u v = g^2 - K^2 (not the shell M), "
            "and g = (u + v)/2, K = (u - v)/2.", "X = (g + K) + K (M - 1) = (g - K) + K (M + 1), with 0 <= g + K <= M - 2 and 0 <= g - K <= M.",
            "every (g, K) of every shell M = 3..60, both parities; 20000 window points at M = 30030; outside the window the two failure sets "
            "{g + K >= M - 1} and {g < K} computed as sets", "the interval equal to the shell M")
    R.claim("C2", "The Descartes form Q_n(k) = (sum k)^2 - n sum k^2 on n + 2 curvatures has signature (1, n + 1) (report 1 section 1); Apollonian "
            "quadruples are its null vectors.", "Q_n = J - n I with J the all-ones matrix: eigenvalue (n + 2) - n = 2 on the all-ones vector, -n on its "
            "(n + 1)-dimensional complement; the Apollonian reflection k_i -> 2 sum_(j != i) k_j - k_i is the other root of Q_2 = 0 in k_i.",
            "exact inertia for n = 1..12; 2000 quadruples reached from (-1, 2, 2, 3) by random reflections from the seed",
            "the reflection k_i -> sum_(j != i) k_j - k_i")
    R.claim("A1", "Report 1's gravity stress test fails as written because its box B = {-3..3} is not reduced mod V: the sites -1, -2, -3 are never "
            "seen as inside, so five interior edges are counted as boundary; their sum telescopes to G(1) - G(0) = (V - 1)/(2V), so the printed flux "
            "is 1 - 7/37 + 18/37 = 48/37. With B reduced mod V the flux is 1 - |B|/V on every centred box of every ring.",
            "the spurious terms are (G36 - G0) + (G35 - G36) + (G34 - G35) + (G36 - G35) + (G35 - G34) = G36 - G0 = G(1) - G(0).",
            "the report's code line, then every centred box on every ring V = 2..80")
    R.claim("A2", "On the lanewise torus of the shell 210 (lanes 2, 3, 5, 7, steps +-e_p) the discrete divergence theorem holds for EVERY field f: the "
            "sum over a box of L f equals the sum of f(out) - f(in) over its boundary edges.", "L f(x) is the sum of f(y) - f(x) over the edges at x; "
            "an edge with both ends in the box appears once with each sign.", "a random integer field from the seed, every centre, every L-infinity "
            "radius 0..3, and 200 random sets")
    R.claim("A3", "Patch A's 'Euler characteristic defect' is the zero-mode obstruction of the Fredholm alternative: the columns of L sum to 0, so "
            "L phi = delta has no solution; rank L = V - 1, the zero modes are the constants (one component, b_0 = 1); the mean-zero source "
            "delta - 1/V (background density 1/V) has the potential G, and the box flux is 1 - |B|/V.", "1^T L = 0; the torus is connected; "
            "Gauss's law is A2 applied to G.", "the shell 210: rank by a large-prime rank certificate, G by a solver on the orbits of the lane "
            "reflections checked at every site, the flux through every box around the source")
    R.claim("A4", "The boundary-edge count of an L-infinity box on the lane torus is sum_p [l_p < p] 2 prod_(q != p) l_q with l_p = min(2r + 1, p); "
            "report 1's 2d(2r + 1)^(d - 1) is the case where no lane wraps, which on the Safe Basis is only r = 0.", "an arc of l < p cells has two "
            "boundary edges per line in its own direction and none when it is the whole lane.", "direct counts on the shells 210 and 30030, r = 0..7")
    R.claim("A5", "Pointwise, the field on the boundary is not uniform: the inverse-power reading holds as the mean over the boundary edges, "
            "flux/E, exactly, not edge by edge (his record's open node S1, the distance law at points).", "the mean is flux/E by definition; "
            "uniformity is a separate claim.", "the box r = 1 around the source on the shell 210: mean, minimum, maximum, number of distinct values")
    R.claim("A6", "The source is the carry wrap: (U + U^-1 - U^M - U^-M) K = [g = M - 1] - [g = 0] with K = floor(X/M), g = X mod M.",
            "K(X +- M) = K(X) +- 1, K(X + 1) - K(X) = [g = M - 1], K(X) - K(X - 1) = [g = 0].", "every X in [-3M, 3M) at M = 30030; every X in "
            "[-5M, 5M) at every shell M = 2..80", "[g = M - 1] + [g = 0]")
    R.claim("Q1", "Patch B's winding sum needs its sign: (2 - U - U^-1)^k [0, d] = sum_w (-1)^(d + wN) C(2k, k + d + wN) on Z/N. Report 1's test omits "
            "the sign and passes only because N = 8 and d = 4 are both even; the unsigned sum is right exactly on the computed set where every "
            "contributing d + wN is even.", "2 - U - U^-1 = -(U^(1/2) - U^(-1/2))^2, so on the line its k-th power has coefficient (-1)^d C(2k, k + d) at U^d; "
            "on Z/N add the windings d + wN.", "every N = 2..14, k = 0..14, every d", "the unsigned sum, compared as a set")
    R.claim("Q2", "Patch B's 'Schrodinger equation' (U + U^-1)^k = (U^M + U^-M)^k holds on flank fields only: as matrices on Z/(M - 1) and Z/(M + 1); "
            "not on Z/M or Z/(M + 2); on the flanks of a multiple c >= 2 the winding hop is U^(+-1/c), so the equality holds exactly at c = 1.",
            "U^M = U^1 on Z/(M - 1) and U^-1 on Z/(M + 1); on Z/(cM -+ 1), M = +-1/c.", "matrices for M = 3..40; exponent sets for c = 1..6",
            "the shell itself and the next tray M + 2")
    R.claim("Q3", "The coined walk with the Pythagorean coin (4/5, 3/5) is exactly orthogonal over Q, and W + W^T = (4/5)(U + U^-1) x I_2; the "
            "uniform mode turns by the angle with cosine 4/5 and sine 3/5 (tan 3/4, his record's 'mass 3/4', node S4). Its continuum limit is the Dirac "
            "equation (each component Klein-Gordon), not Proca (report 1, deep pattern 3).", "W = S C with S = diag(U, U^-1), C a rotation; W^-1 = C^T S^-1, "
            "and the 2 x 2 blocks of W + W^-1 are a(U + U^-1) on the diagonal and 0 off it.", "every ring N = 3..24", "the coin (1/2, 1/2)")
    R.claim("Q4", "The wave law's solution space on the tray M^2 - 1 has dimension 2M - gcd(M - 1, M + 1): 2M - 1 for even M, where it is exactly the "
            "flank fields F(u) + H(v), and 2M - 2 for odd M.", "in mode k the symbol is -z^(-Mk)(z^((M-1)k) - 1)(z^((M+1)k) - 1); count the k that "
            "kill a factor.", "exact rank for M = 3..8; random flank fields from the seed")
    R.claim("E1", "Patch C's carry chain (n numbers added in base b, carry 0..n-1): the stationary law is Eulerian/n! in every base; the current "
            "J_ij = pi_i P_ij - pi_j P_ji vanishes for n = 2, 3 and is nonzero from n = 4; for n = 4 it is one 4-cycle 0 -> 2 -> 3 -> 1 -> 0 carrying "
            "(b^2 - 1)/(144 b^3), for every base b >= 2.", "pi P = pi is Holte's theorem; for b >= n each count is a polynomial in b of degree <= n "
            "(the closed form, checked against direct counts), so agreement at 5 bases b >= 4 proves the n = 4 formula for all b >= 4; b = 2, 3 directly.",
            "direct counts for n = 2..6, b = 2..40; the closed form against direct counts for b = n..30", "")
    R.claim("E2", "Report 1's formula J_ij = (M^2 - 1) q_ij(M)/(n! M^(n-1)) holds with q_ij a polynomial of degree <= n - 3 with RATIONAL "
            "coefficients (n = 4: q = +-1/6 or 0).", "for b >= n, J n! b^n is a polynomial of degree <= n; divide exactly by b^3 - b.",
            "interpolation on n + 1 bases, checked on the rest up to 40, n = 4, 5, 6")
    R.claim("E3", "'n = 4 is the threshold' (report 1, garbled as 'the dimension of the circulation space'): the circulations invariant under the "
            "complement symmetry i -> n - 1 - i form a space of dimension d_n = (C(n - 1, 2) + 1 - ceil(n/2))/2: 0 for n = 2, 3 and 1 at n = 4.",
            "the symmetry acts on the cycle space with trace 1 - ceil(n/2) (each pair edge {i, n-1-i} reverses; the vertex part removes 1 - (n mod 2)).",
            "exact rank for n = 2..10; the actual currents lie in that space, n = 4..6")
    R.claim("E4", "'The current vanishes on the flanks' holds on the base's own flanks b - 1, b + 1 whenever n! is prime to that flank (his record's "
            "condition, missing in the report): there J_ij is defined mod the flank and is 0. Where the condition fails it can be nonzero.",
            "J (n! b^(n-1) den(q)) = (b^2 - 1) times an integer, and the denominator is a unit mod b -+ 1 when n! is.",
            "n = 4..6, b = 2..40, both flanks; M = 30030", "")
    R.claim("E5", "Report 1's 'entropy production is log2 of the fiber size of the dropped carry' is his shadow entropy, a different quantity from the "
            "carry chain's current: dropping the carry X -> X mod b on the carry window [0, n b) is exactly n-to-1 (H_shadow = log2 n bits), while "
            "the current measures the chain's departure from detailed balance.", "the window holds g, g + b, ..., g + (n - 1) b for every residue g.",
            "n = 2..6, b = 2..20")
    R.claim("S1", "Report 2 Test 3: L -+ (1/V) I is invertible on every ring (rational root theorem: L is an integer matrix, so a rational "
            "eigenvalue is an integer).", "the characteristic polynomial is monic with integer coefficients.", "det by the Chebyshev product for "
            "V = 2..200, both signs; Gaussian determinant for V = 2..25 as the second route")
    R.claim("S2", "Report 2 Test 3, corrected: L_+ - (1/V) I is indefinite for EVERY V >= 2 (the constant mode gives -1/V); at V = 40 the modes "
            "k = +-1 join it, so its negative index goes from 1 to 3 (the next rise is at V = 158). The screened form L_- - lam I is negative definite.",
            "mu_k = 4 sin^2(pi k/V); 4 V sin^2(pi/V) decreases through 1 between V = 39 and 40, decided by rational enclosures of sin and pi.",
            "exact inertia for V = 2..60 and 80, 100, 120 against the enclosure count")
    R.claim("S3", "Report 2 Test 3, 2D: on the square torus R x R, L_+ - (1/R^2) I has exactly one negative eigenvalue for every R >= 2.",
            "Jordan's inequality sin x >= 2x/pi on [0, pi/2] gives mu_min = 4 sin^2(pi/R) >= 16/R^2 > 1/R^2.", "exact inertia for R = 2..10")
    R.claim("S4", "Report 2 Test 5: for integer lam, L_- - lam I is singular on Z/V exactly when lam = 0, or lam = -4 and 2 | V, lam = -3 and 3 | V, "
            "lam = -2 and 4 | V, lam = -1 and 6 | V.", "the eigenvalues are 2 cos(2 pi k/V) - 2, rational only at orders 1, 2, 3, 4, 6 (Niven).",
            "the Chebyshev determinant for V = 2..200, lam = -6..2; exact rank for V = 2..20 as the second route")
    R.claim("S5", "Report 2 Test 4 (its formulas were lost in the paste), reconstructed: with psi = phi - mean(phi), (L_- - lam) psi = L_- G, i.e. "
            "every nonzero mode of psi is G's mode times mu/(mu + lam); mean(phi) = -1/(V lam); psi != G for lam > 0.",
            "(L_- - lam)(phi - mean) = delta + lam mean = delta - 1/V = L_- G.", "rings V = 5..24, lam in {1/V, 1/100, 2}")
    R.prereg("one exact check off its claim; a computed set different from its predicted set; a mutant passing everywhere it is tried; "
             "an enclosure that cannot decide", )

    # ---------------------------------------------------------------- F
    R.section("F1 flank inverses")
    cases = bad = 0
    for M in list(range(2, 201)) + [30030]:
        for c in range(1, 51 if M == 30030 else 13):
            lo, up = c * M - 1, c * M + 1
            cases += 2
            bad += (M * c) % lo != 1 % lo
            bad += (M * -c) % up != 1 % up
    R.out(f"{cases} flank cases (M = 2..200 with c = 1..12; M = 30030 with c = 1..50): M c = 1 on cM - 1 and M (-c) = 1 on cM + 1 off on {bad}")
    R.kill_if(bad, "F1")
    R.section("F2 coprime flanks exactly when cM is even")
    comp = {(M, c) for M in range(2, 201) for c in range(1, 13) if gcd(c * M - 1, c * M + 1) == 1}
    pred = {(M, c) for M in range(2, 201) for c in range(1, 13) if (c * M) % 2 == 0}
    R.out(f"coprime pairs {len(comp)} of {199 * 12}; equal to the set with cM even: {comp == pred}; M = 30030 always even: every c coprime")
    R.kill_if(comp != pred, "F2")
    R.section("F3 the operator congruence, corrected sign")
    ok = tot = mut = mtot = 0
    for _ in range(40):
        L = [[rng.randint(-50, 50) for _ in range(5)] for _ in range(5)]
        for M in (36, 30030):
            for c in range(1, 6):
                lo, up = c * M - 1, c * M + 1
                for i in range(5):
                    for j in range(5):
                        d = int(i == j)
                        tot += 2
                        ok += (M * (L[i][j] - c * d) - (M * L[i][j] - d)) % lo == 0
                        ok += (M * (L[i][j] + c * d) - (M * L[i][j] - d)) % up == 0
                        if d:
                            mtot += 1
                            mut += (M * (L[i][j] + c * d) - (M * L[i][j] + d)) % up == 0
    R.out(f"M(L - cI) = ML - I mod (cM - 1) and M(L + cI) = ML - I mod (cM + 1): {ok} of {tot} entries; printed form ML + I on the upper flank: "
          f"holds on {mut} of {mtot} diagonal entries")
    R.kill_if(ok != tot, "F3"); R.kill_if(mut == mtot, "F3 mutant")
    R.section("F4 the arrow factor on the flanks of a multiple")
    comp = {(M, c) for M in range(2, 61) for c in range(1, 61) if (M * M - 1) % (c * M - 1) == 0 and (M * M - 1) % (c * M + 1) == 0}
    pred = {(M, c) for M in range(2, 61) for c in range(1, 61) if c == 1 or ((c * c - 1) % (c * M - 1) == 0 and (c * c - 1) % (c * M + 1) == 0)}
    corr = all(((c * M) ** 2 - 1) % (c * M - 1) == 0 and ((c * M) ** 2 - 1) % (c * M + 1) == 0 for M in range(2, 61) for c in range(1, 61))
    R.out(f"report 1's statement holds on {len(comp)} of {59 * 60} (M, c); computed set = predicted set: {comp == pred}; it holds for c >= 2 at: "
          f"{sorted(x for x in comp if x[1] > 1)[:6]}; first failure (2, 2): (2^2 - 1) mod 5 = {(4 - 1) % 5}")
    R.out(f"corrected statement (B = cM): B^2 - 1 = 0 mod (B - 1) and mod (B + 1) on every (M, c): {corr}")
    R.kill_if(comp != pred or not corr, "F4")

    # ---------------------------------------------------------------- C
    R.section("C1 flank reads as null coordinates; the interval")
    okw = nwin = 0
    fail_u_ok = fail_v_ok = True
    mut = 0
    for M in range(3, 61):
        for K in range(M):
            for g in range(M):
                X = g + M * K
                u, v = X % (M - 1), X % (M + 1)
                if K <= g <= M - 2 - K:
                    nwin += 1
                    okw += u == g + K and v == g - K and u * v == g * g - K * K and u + v == 2 * g and u - v == 2 * K
                    mut += u * v == M
                fail_u_ok &= (u != g + K) == (g + K >= M - 1)
                fail_v_ok &= (v != g - K) == (g < K)
    big = 0
    for _ in range(20000):
        M = 30030
        K = rng.randrange(0, (M - 2) // 2 + 1)
        g = rng.randrange(K, M - 1 - K)
        X = g + M * K
        u, v = X % (M - 1), X % (M + 1)
        big += u == g + K and v == g - K and u * v == g * g - K * K
    R.out(f"window points of every shell 3..60: {nwin}; u = g + K, v = g - K, uv = g^2 - K^2, g = (u+v)/2, K = (u-v)/2 on {okw}; M = 30030: {big} of 20000")
    R.out(f"outside the window: u misses exactly on {{g + K >= M - 1}}: {fail_u_ok}; v misses exactly on {{g < K}}: {fail_v_ok}; mutant 'interval = M' true on {mut} of {nwin}")
    R.kill_if(okw != nwin or big != 20000 or not (fail_u_ok and fail_v_ok), "C1"); R.kill_if(mut == nwin, "C1 mutant")
    R.section("C2 the Descartes form: signature and its null vectors")
    sig = []
    for n in range(1, 13):
        Q = [[1 - (n if i == j else 0) for j in range(n + 2)] for i in range(n + 2)]
        sig.append(inertia(Q) == (1, n + 1, 0))
        one = [sum(Q[i]) for i in range(n + 2)]
        e = [Q[i][0] - Q[i][1] for i in range(n + 2)]
        sig[-1] &= all(x == 2 for x in one) and e == [-n if i == 0 else (n if i == 1 else 0) for i in range(n + 2)]
    Q2 = lambda k: sum(k) ** 2 - 2 * sum(x * x for x in k)
    null_ok = mut_null = 0
    for _ in range(2000):
        k, km = [-1, 2, 2, 3], [-1, 2, 2, 3]
        for _ in range(rng.randint(1, 12)):
            i = rng.randrange(4)
            k[i] = 2 * (sum(k) - k[i]) - k[i]
            km[i] = (sum(km) - km[i]) - km[i]
        null_ok += Q2(k) == 0
        mut_null += Q2(km) == 0
    R.out(f"signature (1, n + 1) with eigenvectors 1 (eigenvalue 2) and e_0 - e_1 (eigenvalue -n), n = 1..12: {sum(sig)} of 12")
    R.out(f"2000 Apollonian quadruples from (-1, 2, 2, 3): Q_2 = 0 on {null_ok}; mutant reflection keeps Q_2 = 0 on {mut_null} "
          f"(it is an involution, so walks whose mutant steps cancel return to a null vector)")
    R.kill_if(sum(sig) != 12 or null_ok != 2000, "C2"); R.kill_if(mut_null == 2000, "C2 mutant")

    # ---------------------------------------------------------------- A
    R.section("A1 report 1's flux test, as written and corrected")
    V = 37
    G = [Fraction(d * (V - d), 2 * V) - Fraction(V * V - 1, 12 * V) for d in range(V)]
    B = set(range(-3, 4))
    flux_as_written = sum(G[nb] - G[x % V] for x in B for nb in ((x - 1) % V, (x + 1) % V) if nb not in B)
    spurious = [(x % V, nb) for x in sorted(B) for nb in ((x - 1) % V, (x + 1) % V) if nb not in B and nb in {y % V for y in B}]
    R.out(f"as written: flux = {flux_as_written}; target 1 - 7/37 = {1 - Fraction(7, 37)}; interior edges counted as boundary {spurious}; "
          f"their sum {sum(G[nb] - G[x] for x, nb in spurious)} = G(1) - G(0) = {G[1] - G[0]}")
    okr = totr = 0
    for V in range(2, 81):
        G = [Fraction(d * (V - d), 2 * V) - Fraction(V * V - 1, 12 * V) for d in range(V)]
        for r in range(0, (V - 1) // 2 + 1):
            Bm = {x % V for x in range(-r, r + 1)}
            if len(Bm) == V:
                continue
            fl = sum(G[nb] - G[x] for x in Bm for nb in ((x - 1) % V, (x + 1) % V) if nb not in Bm)
            totr += 1
            okr += fl == 1 - Fraction(len(Bm), V)
    R.out(f"corrected (B reduced mod V): every centred box of every ring V = 2..80: flux = 1 - |B|/V on {okr} of {totr}")
    R.kill_if(flux_as_written != Fraction(48, 37) or len(spurious) != 5 or okr != totr, "A1")

    R.section("A2 to A5 the lanewise torus of the shell 210")
    lanes = (2, 3, 5, 7)
    sites = list(itertools.product(*[range(p) for p in lanes]))
    idx = {s: i for i, s in enumerate(sites)}
    Vt = len(sites)

    def nbrs(s):
        for t, p in enumerate(lanes):
            for e in (1, -1):
                y = list(s); y[t] = (y[t] + e) % p
                yield tuple(y)

    def Lf(f, s):
        return sum(f[idx[y]] - f[idx[s]] for y in nbrs(s))

    def box(centre, r):
        return {s for s in sites if all((s[t] - centre[t]) % p in {x % p for x in range(-r, r + 1)} for t, p in enumerate(lanes))}

    def bflux(f, Bs):
        return sum(f[idx[y]] - f[idx[s]] for s in Bs for y in nbrs(s) if y not in Bs)

    f = [rng.randint(-1000, 1000) for _ in range(Vt)]
    okd = totd = 0
    for centre in sites:
        for r in range(4):
            Bs = box(centre, r)
            totd += 1
            okd += sum(Lf(f, s) for s in Bs) == bflux(f, Bs)
    for _ in range(200):
        Bs = {s for s in sites if rng.random() < 0.4}
        totd += 1
        okd += sum(Lf(f, s) for s in Bs) == bflux(f, Bs)
    R.out(f"divergence theorem for a random field: {okd} of {totd} boxes and sets (every centre, radii 0..3, 200 random sets)")
    Lmat = [[0] * Vt for _ in range(Vt)]
    for s in sites:
        for y in nbrs(s):
            Lmat[idx[s]][idx[y]] += 1
            Lmat[idx[s]][idx[s]] -= 1
    colsum = all(sum(Lmat[i][j] for i in range(Vt)) == 0 for j in range(Vt))
    rk = rank_mod(Lmat, 1000003)
    orb = {s: tuple(min(x, (-x) % p) for x, p in zip(s, lanes)) for s in sites}
    reps = sorted(set(orb.values()))
    oi = {o: i for i, o in enumerate(reps)}
    size = {o: sum(1 for s in sites if orb[s] == o) for o in reps}
    zero = tuple([0] * 4)
    mat = [[Fraction(0)] * len(reps) for _ in reps]
    rhs = [Fraction(0)] * len(reps)
    for o in reps:
        s = o
        for y in nbrs(s):
            mat[oi[o]][oi[orb[y]]] += 1
            mat[oi[o]][oi[o]] -= 1
        rhs[oi[o]] = Fraction(int(s == zero)) - Fraction(1, Vt)
    mat[oi[zero]] = [Fraction(size[o]) for o in reps]
    rhs[oi[zero]] = Fraction(0)
    sol = solve_exact(mat, rhs)
    Gt = [sol[oi[orb[s]]] for s in sites]
    resid = all(Lf(Gt, s) == Fraction(int(s == zero)) - Fraction(1, Vt) for s in sites)
    fluxes = [(r, bflux(Gt, box(zero, r)), 1 - Fraction(len(box(zero, r)), Vt)) for r in range(4)]
    R.out(f"columns of L sum to 0: {colsum}; rank L = {rk} over GF(1000003), so {rk} over Q (at least that, at most V - 1 = {Vt - 1}); "
          f"orbit solver: {len(reps)} orbits; L G = delta - 1/210 at every site: {resid}; sum G = {sum(Gt)}")
    R.out("Gauss's law through the boxes around the source: " + "; ".join(f"r = {r}: flux {a} = 1 - |B|/210 {a == b_}" for r, a, b_ in fluxes))
    R.kill_if(okd != totd or not colsum or rk != Vt - 1 or not resid or any(a != b_ for _, a, b_ in fluxes), "A2 A3")

    def edges_pred(r, ls):
        out = 0
        for t, p in enumerate(ls):
            lp = min(2 * r + 1, p)
            if lp < p:
                prod = 2
                for u, q in enumerate(ls):
                    if u != t:
                        prod *= min(2 * r + 1, q)
                out += prod
        return out

    def edges_direct(r, ls):
        arcs = [{x % p for x in range(-r, r + 1)} for p in ls]
        count = 0
        for s in itertools.product(*[sorted(a) for a in arcs]):
            for t, p in enumerate(ls):
                for e in (1, -1):
                    if (s[t] + e) % p not in arcs[t]:
                        count += 1
        return count

    rows4, agree = [], {}
    for ls in ((2, 3, 5, 7), (2, 3, 5, 7, 11, 13)):
        d = len(ls)
        for r in range(8):
            dc, pc, zd = edges_direct(r, ls), edges_pred(r, ls), 2 * d * (2 * r + 1) ** (d - 1)
            rows4.append(dc == pc)
            agree[(ls[-1], r)] = dc == zd
            if ls[-1] == 13 and r in (0, 1, 2, 6):
                R.out(f"shell 30030, r = {r}: boundary edges direct {dc}, product formula {pc}, 2d(2r+1)^(d-1) = {zd}")
    R.out(f"product formula = direct count on {sum(rows4)} of {len(rows4)} (shells 210 and 30030, r = 0..7); report 1's count agrees only at "
          f"{sorted(k for k, v in agree.items() if v)} (shell's last lane, r)")
    R.kill_if(sum(rows4) != len(rows4) or sorted(k for k, v in agree.items() if v) != [(7, 0), (13, 0)], "A4")
    B1 = box(zero, 1)
    diffs = [Gt[idx[y]] - Gt[idx[s]] for s in B1 for y in nbrs(s) if y not in B1]
    meanf = sum(diffs) / len(diffs)
    R.out(f"box r = 1 around the source (|B| = {len(B1)}): {len(diffs)} boundary edges; mean outward difference {meanf} = flux/E "
          f"{meanf == bflux(Gt, B1) / len(diffs)}; distinct values {len(set(diffs))}; floor(10^6 x min, mean, max) = "
          f"{[(x * 10 ** 6).numerator // (x * 10 ** 6).denominator for x in (min(diffs), meanf, max(diffs))]}")
    R.kill_if(meanf != bflux(Gt, B1) / len(diffs) or len(set(diffs)) == 1, "A5")
    R.out(f"({R.ms()} ms)")

    R.section("A6 the carry wrap is the source")
    okc = totc = mutc = 0
    for M in list(range(2, 81)) + [30030]:
        span = 3 * M if M == 30030 else 5 * M
        for X in range(-span, span):
            K = lambda y: y // M
            lhs = K(X + 1) + K(X - 1) - K(X + M) - K(X - M)
            g = X % M
            totc += 1
            okc += lhs == int(g == M - 1) - int(g == 0)
            mutc += lhs == int(g == M - 1) + int(g == 0)
    R.out(f"(U + U^-1 - U^M - U^-M) K = [g = M - 1] - [g = 0] on {okc} of {totc} (shells 2..80 on [-5M, 5M), 30030 on [-3M, 3M)); mutant '+' on {mutc}")
    R.kill_if(okc != totc, "A6"); R.kill_if(mutc == totc, "A6 mutant")

    # ---------------------------------------------------------------- Q
    R.section("Q1 the winding sum and its sign")
    okq = totq = 0
    comp_agree, pred_agree = set(), set()
    for N in range(2, 15):
        H = [[0] * N for _ in range(N)]
        for i in range(N):
            H[i][i] += 2
            H[i][(i + 1) % N] -= 1
            H[i][(i - 1) % N] -= 1
        P = [[int(i == j) for j in range(N)] for i in range(N)]
        for k in range(0, 15):
            for d in range(N):
                ws = [w for w in range(-k - 2, k + 3) if 0 <= k + d + w * N <= 2 * k]
                signed = sum((-1) ** ((d + w * N) % 2) * comb(2 * k, k + d + w * N) for w in ws)
                unsigned = sum(comb(2 * k, k + d + w * N) for w in ws)
                totq += 1
                okq += P[0][d] == signed
                if P[0][d] == unsigned:
                    comp_agree.add((N, k, d))
                if all((d + w * N) % 2 == 0 for w in ws):
                    pred_agree.add((N, k, d))
            P = matmul(P, H)
    R.out(f"signed winding sum = (2 - U - U^-1)^k [0, d] on {okq} of {totq} (N = 2..14, k = 0..14, every d)")
    R.out(f"the unsigned sum agrees on {len(comp_agree)} cases; equal to the predicted set (every contributing d + wN even): {comp_agree == pred_agree}; "
          f"report 1's case (N, k, d) = (8, 10, 4) in it: {(8, 10, 4) in comp_agree}; (7, 10, 3) in it: {(7, 10, 3) in comp_agree}")
    R.kill_if(okq != totq or comp_agree != pred_agree, "Q1")
    R.section("Q2 the hop equality lives on flank fields")

    def hop_equal(n, a):
        return sorted([a % n, (-a) % n]) == sorted([1 % n, (-1) % n])

    okf = totf = 0
    mut_shell = mut_next = 0
    for M in range(3, 41):
        for n in (M - 1, M + 1):
            if n < 3:
                continue
            Ua = [[int((y - x + M) % n == 0) + int((y - x - M) % n == 0) for y in range(n)] for x in range(n)]
            U1 = [[int((y - x + 1) % n == 0) + int((y - x - 1) % n == 0) for y in range(n)] for x in range(n)]
            totf += 1
            okf += Ua == U1
        mut_shell += hop_equal(M, M)
        mut_next += hop_equal(M + 2, M)
    compc = {(M, c, s) for M in range(3, 41) for c in range(1, 7) for s in (-1, 1) if c * M + s >= 3 and hop_equal(c * M + s, M)}
    predc = {(M, c, s) for M in range(3, 41) for c in (1,) for s in (-1, 1) if c * M + s >= 3}
    R.out(f"U^M + U^-M = U + U^-1 as matrices on Z/(M - 1) and Z/(M + 1), M = 3..40: {okf} of {totf}; on Z/M: {mut_shell} of 38; on Z/(M + 2): {mut_next} of 38")
    R.out(f"flanks of the multiples c = 1..6: the equality holds exactly at c = 1: {compc == predc}")
    R.kill_if(okf != totf or compc != predc, "Q2"); R.kill_if(mut_shell == 38 or mut_next == 38, "Q2 mutant")
    R.section("Q3 the Pythagorean coin walk")
    a, b = Fraction(4, 5), Fraction(3, 5)

    def walk(N, a, b):
        W = [[Fraction(0)] * (2 * N) for _ in range(2 * N)]
        for x in range(N):
            W[2 * x][2 * ((x - 1) % N)] += a
            W[2 * x][2 * ((x - 1) % N) + 1] += -b
            W[2 * x + 1][2 * ((x + 1) % N)] += b
            W[2 * x + 1][2 * ((x + 1) % N) + 1] += a
        return W

    okw = mutw = 0
    for N in range(3, 25):
        W = walk(N, a, b)
        WT = [list(r) for r in zip(*W)]
        I2 = [[Fraction(int(i == j)) for j in range(2 * N)] for i in range(2 * N)]
        S = [[W[i][j] + WT[i][j] for j in range(2 * N)] for i in range(2 * N)]
        T = [[(a if (i % 2 == j % 2 and ((j // 2 - i // 2) % N in (1, N - 1))) else Fraction(0)) for j in range(2 * N)] for i in range(2 * N)]
        okw += matmul(WT, W) == I2 and S == T
        Wm = walk(N, Fraction(1, 2), Fraction(1, 2))
        WmT = [list(r) for r in zip(*Wm)]
        mutw += matmul(WmT, Wm) == I2
    unif = [a * 1 - b * 0, b * 1 + a * 0]
    R.out(f"W^T W = I and W + W^T = (4/5)(U + U^-1) x I_2 on every ring N = 3..24: {okw} of 22; mutant coin (1/2, 1/2) orthogonal on {mutw} of 22")
    R.out(f"uniform mode: (1, 0) -> {tuple(unif)}: cosine 4/5, sine 3/5, tangent {b / a}")
    R.kill_if(okw != 22, "Q3"); R.kill_if(mutw == 22, "Q3 mutant")
    R.section("Q4 the wave law's solution space on the tray M^2 - 1")
    okk = 0
    rowsq = []
    for M in range(3, 9):
        N = M * M - 1
        Wm = [[int((y - x - 1) % N == 0) + int((y - x + 1) % N == 0) - int((y - x - M) % N == 0) - int((y - x + M) % N == 0) for y in range(N)] for x in range(N)]
        null = N - rank_exact(Wm)
        F = [rng.randint(-9, 9) for _ in range(M - 1)]
        Hh = [rng.randint(-9, 9) for _ in range(M + 1)]
        phi = [F[x % (M - 1)] + Hh[x % (M + 1)] for x in range(N)]
        kills = all(sum(Wm[x][y] * phi[y] for y in range(N)) == 0 for x in range(N))
        want = 2 * M - gcd(M - 1, M + 1)
        okk += null == want and kills
        rowsq.append(f"M = {M}: nullity {null} (predicted {want})")
    R.out("; ".join(rowsq) + f"; flank fields killed every time; all equal: {okk == 6}")
    R.kill_if(okk != 6, "Q4")
    R.out(f"({R.ms()} ms)")

    # ---------------------------------------------------------------- E
    R.section("E1 the carry chain: stationary law, currents, the n = 4 cycle")
    stat = curzero = curnz = n4 = cyc = 0
    df_ok = df_tot = 0
    for n in range(2, 7):
        for bb in range(2, 41):
            C, pi, P, J = currents(n, bb)
            stat += all(sum(pi[i] * P[i][j] for i in range(n)) == pi[j] for j in range(n))
            if n <= 3:
                curzero += all(J[i][j] == 0 for i in range(n) for j in range(n))
            else:
                curnz += any(J[i][j] != 0 for i in range(n) for j in range(n))
            if n == 4:
                t = Fraction(bb * bb - 1, 144 * bb ** 3)
                n4 += J[0][2] == t
                cyc += J[0][2] == t and J[2][3] == t and J[3][1] == t and J[1][0] == t and J[0][3] == 0 and J[1][2] == 0
            if n <= bb <= 30:
                for i in range(n):
                    for j in range(n):
                        df_tot += 1
                        df_ok += count_df(n, bb, i, j) == C[i][j]
    R.out(f"pi P = pi with pi = Eulerian/n!: {stat} of {5 * 39}; current zero for n = 2, 3: {curzero} of 78; nonzero for n = 4..6: {curnz} of 117")
    R.out(f"n = 4: J_02 = (b^2 - 1)/(144 b^3) on {n4} of 39 bases; the whole current is the 4-cycle 0 -> 2 -> 3 -> 1 -> 0 at that rate on {cyc} of 39")
    R.out(f"closed form (Diaconis-Fulman, Holte) = direct count on {df_ok} of {df_tot} entries (n = 2..6, b = n..30)")
    R.kill_if(stat != 195 or curzero != 78 or curnz != 117 or n4 != 39 or cyc != 39 or df_ok != df_tot, "E1")
    R.section("E2 the rational polynomials q_ij")
    qrep = []
    q_store = {}
    for n in range(4, 7):
        fact = 1
        for m in range(2, n + 1):
            fact *= m
        data = {bb: currents(n, bb)[3] for bb in range(n, 41)}
        good = True
        for i in range(n):
            for j in range(n):
                xs = list(range(n, 2 * n + 1))
                ys = [data[bb][i][j] * fact * bb ** n for bb in xs]
                pn = interpolate([Fraction(x) for x in xs], ys)
                good &= all(peval(pn, Fraction(bb)) == data[bb][i][j] * fact * bb ** n for bb in range(n, 41))
                qq, rem = pdivmod(pn + [Fraction(0)] * 4, [Fraction(0), Fraction(-1), Fraction(0), Fraction(1)])
                good &= not any(rem)
                while len(qq) > 1 and qq[-1] == 0:
                    qq.pop()
                q_store[(n, i, j)] = qq
                good &= len(qq) - 1 <= max(0, n - 3)
        dens = sorted({c.denominator for (nn, i, j), qq in q_store.items() if nn == n for c in qq})
        qrep.append(f"n = {n}: polynomial of degree <= n, divisible by b^3 - b, q of degree <= n - 3 on every (i, j): {good}; coefficient denominators {dens}")
        R.kill_if(not good, f"E2 n = {n}")
    R.out("; ".join(qrep))
    R.out(f"n = 4: q_02 = {q_store[(4, 0, 2)]}, q_01 = {q_store[(4, 0, 1)]}, q_03 = {q_store[(4, 0, 3)]}; n = 5: q_01 = {q_store[(5, 0, 1)]}; n = 6: q_01 = {q_store[(6, 0, 1)]}")
    R.section("E3 complement-invariant circulations")
    dims = []
    for n in range(2, 11):
        pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
        pi_ = {p: t for t, p in enumerate(pairs)}

        def var(i, j):
            return (pi_[(i, j)], 1) if i < j else (pi_[(j, i)], -1)

        rows = []
        for i in range(n):
            row = [0] * len(pairs)
            for j in range(n):
                if j != i:
                    t, s = var(i, j); row[t] += s
            rows.append(row)
        for (i, j) in pairs:
            row = [0] * len(pairs)
            t, s = var(i, j); row[t] += s
            t, s = var(n - 1 - i, n - 1 - j); row[t] -= s
            rows.append(row)
        dim = len(pairs) - rank_exact(rows) if pairs else 0
        want = (comb(n - 1, 2) + 1 - (n + 1) // 2) // 2
        dims.append((n, dim, want))
    inv_ok = all(currents(n, 10)[3][i][j] == currents(n, 10)[3][n - 1 - i][n - 1 - j] for n in range(4, 7) for i in range(n) for j in range(n))
    R.out("dimension computed (predicted): " + ", ".join(f"n = {n}: {d} ({w})" for n, d, w in dims) + f"; actual currents invariant, n = 4..6, b = 10: {inv_ok}")
    R.kill_if(any(d != w for _, d, w in dims) or not inv_ok, "E3")
    R.section("E4 the current on the base's own flanks")
    held = viol = undefined = nonzero_free = 0
    examples = []
    for n in range(4, 7):
        fact = 1
        for m in range(2, n + 1):
            fact *= m
        for bb in range(2, 41):
            J = currents(n, bb)[3]
            for fl in (bb - 1, bb + 1):
                if fl < 2:
                    continue
                for i in range(n):
                    for j in range(n):
                        x = J[i][j]
                        defined = gcd(x.denominator, fl) == 1
                        zero = defined and x.numerator % fl == 0
                        if gcd(fact, fl) == 1:
                            held += zero
                            viol += not zero
                        else:
                            undefined += not defined
                            nonzero_free += defined and not zero
                            if defined and not zero and len(examples) < 2 and x != 0:
                                examples.append(f"n = {n}, b = {bb}, flank {fl}, J_{i}{j} = {x}: residue {x.numerator * pow(x.denominator, -1, fl) % fl}")
    R.out(f"where n! is prime to the flank: J defined and 0 on {held}, not on {viol}; where it is not: undefined on {undefined}, defined but nonzero on {nonzero_free}; e.g. {examples}")
    Ms = 30030
    big_ok = []
    for n in range(4, 7):
        fact = 1
        for m in range(2, n + 1):
            fact *= m
        for (nn, i, j), qq in q_store.items():
            if nn == n:
                x = Fraction(Ms * Ms - 1) * peval(qq, Fraction(Ms)) / (fact * Ms ** (n - 1))
                big_ok.append(all(gcd(x.denominator, fl) == 1 and x.numerator % fl == 0 for fl in (Ms - 1, Ms + 1)))
    R.out(f"M = 30030 (flanks 30029 prime and 30031 = 59 x 509): every J_ij of n = 4..6 is 0 on both flanks: {all(big_ok)} ({len(big_ok)} entries)")
    R.kill_if(viol or not all(big_ok), "E4")
    R.section("E5 the dropped carry is n-to-1")
    fib = all(all(sum(1 for X in range(n * bb) if X % bb == g) == n for g in range(bb)) for n in range(2, 7) for bb in range(2, 21))
    R.out(f"X -> X mod b on the carry window [0, n b): every fiber has exactly n points, n = 2..6, b = 2..20: {fib}; shadow entropy log2 n bits per dropped carry, "
          f"while the current (E1) is a separate measure, zero for n = 2, 3 although the fiber is n there too")
    R.kill_if(not fib, "E5")
    R.out(f"({R.ms()} ms)")

    # ---------------------------------------------------------------- S
    R.section("S1 rational root: L -+ (1/V) I is invertible")
    nz = all(det_ring_minus(V, s * Fraction(1, V)) != 0 for V in range(2, 201) for s in (1, -1))
    two = all(det_exact(ring_minus(V, s * Fraction(1, V))) == det_ring_minus(V, s * Fraction(1, V)) for V in range(2, 26) for s in (1, -1))
    R.out(f"det(L_- -+ (1/V) I) != 0 for V = 2..200, both signs: {nz}; Chebyshev product = Gaussian determinant for V = 2..25: {two}")
    R.kill_if(not (nz and two), "S1")
    R.section("S2 inertia of L_+ - (1/V) I on the ring")
    rows2 = []
    ok2 = tot2 = 0
    for V in list(range(2, 61)) + [80, 100, 120]:
        Lp = [[-x for x in row] for row in ring_minus(V)]
        A_ = [[Lp[i][j] - (Fraction(1, V) if i == j else 0) for j in range(V)] for i in range(V)]
        p_, n_, z_ = inertia(A_)
        pred_ = ring_negatives_predicted(V)
        tot2 += 1
        ok2 += n_ == pred_ and z_ == 0
        if V in (2, 39, 40, 41, 60, 120):
            rows2.append(f"V = {V}: negatives {n_} (predicted {pred_})")
    scr = all(inertia(ring_minus(V, Fraction(1, V))) == (0, V, 0) for V in range(2, 31))
    R.out(f"negative index = enclosure count on {ok2} of {tot2}: " + "; ".join(rows2) + f"; screened L_- - (1/V) I negative definite, V = 2..30: {scr}")
    R.kill_if(ok2 != tot2 or not scr, "S2")
    R.section("S3 the square torus R x R")
    ok3 = 0
    for Rr in range(2, 11):
        Vv = Rr * Rr
        A_ = [[Fraction(0)] * Vv for _ in range(Vv)]
        for x in range(Rr):
            for y in range(Rr):
                i = x * Rr + y
                A_[i][i] += 4 - Fraction(1, Vv)
                for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    A_[i][((x + dx) % Rr) * Rr + (y + dy) % Rr] -= 1
        ok3 += inertia(A_) == (Vv - 1, 1, 0)
    R.out(f"L_+ - (1/R^2) I has exactly one negative eigenvalue for R = 2..10: {ok3} of 9")
    R.kill_if(ok3 != 9, "S3")
    R.section("S4 integer lambda: singular exactly by Niven's rule")
    comp = {(V, lam) for V in range(2, 201) for lam in range(-6, 3) if det_ring_minus(V, lam) == 0}
    pred = {(V, lam) for V in range(2, 201) for lam in range(-6, 3)
            if lam == 0 or (lam == -4 and V % 2 == 0) or (lam == -3 and V % 3 == 0) or (lam == -2 and V % 4 == 0) or (lam == -1 and V % 6 == 0)}
    second = all((rank_exact(ring_minus(V, lam)) < V) == ((V, lam) in pred) for V in range(2, 21) for lam in range(-6, 3))
    R.out(f"singular (V, lam) for V = 2..200, lam = -6..2: {len(comp)}; equal to Niven's rule: {comp == pred}; exact rank agrees for V = 2..20: {second}")
    R.kill_if(comp != pred or not second, "S4")
    R.section("S5 Test 4 reconstructed: the screened modes")
    ok5 = tot5 = 0
    for V in range(5, 25):
        G = [Fraction(d * (V - d), 2 * V) - Fraction(V * V - 1, 12 * V) for d in range(V)]
        Lm = ring_minus(V)
        LG = [sum(Lm[i][j] * G[j] for j in range(V)) for i in range(V)]
        for lam in (Fraction(1, V), Fraction(1, 100), Fraction(2)):
            phi = solve_exact(ring_minus(V, lam), [int(i == 0) for i in range(V)])
            mean = sum(phi) / V
            psi = [x - mean for x in phi]
            lhs = [sum(ring_minus(V, lam)[i][j] * psi[j] for j in range(V)) for i in range(V)]
            tot5 += 1
            ok5 += lhs == LG and mean == -1 / (V * lam) and psi != G
    R.out(f"(L_- - lam) psi = L_- G, mean phi = -1/(V lam), psi != G on {ok5} of {tot5} (V = 5..24, lam = 1/V, 1/100, 2)")
    R.kill_if(ok5 != tot5, "S5")
    return R.finish()


if __name__ == "__main__":
    sys.exit(main())
