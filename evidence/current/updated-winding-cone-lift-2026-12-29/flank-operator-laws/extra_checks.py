#!/usr/bin/env python3
"""
Extra exact checks for the formalized report on the two pasted reports (29 Dec 2026).

Route: new code written from the equations (nothing imported from the reports or from verify_patches.py),
a new printed seed, full windows, computed sets compared with predicted sets, and a short proof per claim
written in the preregistration before the run.
Exact integers and fractions only (A1). No Garner, no mixed radix, no Fermat inverse (A2): the sites of the
Safe Basis torus are residue tuples, looked up as tuples, never folded into one combined index.
Standard library only.
Usage: python3 -I extra_checks.py [--seed S] [--as-given PATH_TO_REPORT_1_SCRIPT]
"""
import hashlib
import itertools
import math
import os
import random
import subprocess
import sys
import time
from fractions import Fraction as Fr

PREREG = """PREREGISTERED (29 Dec 2026, written before the run). Extra checks for the formalized report; new code from the equations.
X1. Report 1's two remaining stress tests (quantum, entropy) run as given, in isolation (its gravity test stops the script before them): both pass. Checks: the report's own functions, unchanged.
X2. Report 1's arrow theorem flank by flank, for M >= 2 and c >= 1: the lower flank cM - 1 divides M^2 - 1 exactly when c = 1 or c = M; the upper flank cM + 1 exactly when c = 1; so the statement as written holds exactly when c = 1. Proof: M^2 - 1 = (cM + 1) q gives q + 1 = M (M - c q), so q >= M - 1, and c >= 2 would give M^2 - 1 >= (2M + 1)(M - 1), i.e. M^2 <= M; M^2 - 1 = (cM - 1) q gives q - 1 = M (c q - M) with c q - M >= 0: if it is 0 then q = 1 and c = M, otherwise q >= M + 1 and c >= 2 would give M^2 <= -M. Checks: every M = 2..200, c = 1..200, computed sets against predicted sets.
X3. The Safe Basis torus itself (Z/2 x Z/3 x Z/5 x Z/7 x Z/11 x Z/13, 30030 sites as residue tuples, steps +-e_p): it is connected, so ker L = the constants (b_0 = 1) and rank L = V - 1; the divergence theorem holds for a random integer field on every L-infinity box around 4 centres, r = 0..6; |B| and the boundary-edge count E(r) equal prod_p l_p and sum_p [l_p < p] 2 prod_(q != p) l_q with l_p = min(2r + 1, p); so Gauss's law flux = 1 - |B|/30030 holds through every box containing the source. Proof: f^T L f is minus the sum of squared differences over the edges, so L f = 0 forces f constant on each component; the divergence theorem is summation by parts; Gauss's law is the divergence theorem applied to L G = delta - 1/V.
X4. The open lanes: E(r) = 2 d_u (2r + 1)^(d_u - 1) prod_(p <= 2r + 1) p with d_u = #{p : p > 2r + 1}, the lanes longer than the box, d_u = 6, 4, 3, 2, 2, 1, 0 for r = 0..6. Proof: a lane with p <= 2r + 1 is wrapped (l_p = p) and has no boundary edges; each open lane has 2 boundary edges per line, and the lines number (2r + 1)^(d_u - 1) prod over the wrapped lanes.
X5. The ring past V = 120: L_+ - (1/V) I has negative index 1 for V <= 39, 3 for 40 <= V <= 157, 5 for 158 <= V <= 355 and 7 for 356 <= V <= 400; the index rises exactly at V = 40, 158, 356. Proof: the eigenvalues are 4 sin^2(pi k/V) - 1/V; mode k (with V - k) joins the negative side when 4 V sin^2(pi k/V) < 1, decided by pi in (333/106, 355/113) and x - x^3/6 <= sin x <= x. Checks: enclosures for every V = 2..400; exact congruence (LDL^T over Q) at V = 39, 40, 157, 158, 355, 356.
X6. The spectral gap of the Safe Basis torus: its smallest nonzero eigenvalue is 4 sin^2(pi/13) >= 16/169 > 1/30030, so lam = 1/V lies in the gap there; on the plain ring Z/30030 (steps +-1) it does not. Proof: the eigenvalues are sums over the lanes of 4 sin^2(pi k_p/p), and Jordan's inequality sin x >= 2x/pi on [0, pi/2]; on the ring 4 sin^2(pi/V) <= 4 pi^2/V^2 < 1/V since 4 pi^2 < V.
X7. The coin walk's dispersion: W orthogonal with W + W^-1 = (4/5)(U + U^-1) x I_2 gives cos(omega) = (4/5) cos(theta) in every mode theta = 2 pi k/N, so the characteristic polynomial of W on Z/N is prod_k (x^2 - (8/5) cos(2 pi k/N) x + 1). Proof: W commutes with U; in mode k, W is a 2 x 2 matrix with trace (8/5) cos(2 pi k/N) and determinant 1. Checks: exact characteristic polynomials (Faddeev-LeVerrier over Q) for N = 3, 4, 6, where every cos(2 pi k/N) is rational. Mutants (the massless walk, cos(omega) = cos(theta)) must fail.
X8. The coin walk's Schrodinger limit: near theta = 0 its band is omega(theta) = omega_0 + (2/3) theta^2 - (19/54) theta^4 + O(theta^6) with cos(omega_0) = 4/5, so the walk's Schrodinger effective mass is exactly 3/4 = tan(omega_0) (his record's 'mass 3/4', record node S4) and the leading error of the Schrodinger approximation is -(19/54) theta^4; for every Pythagorean coin (a, s) the effective mass is s/a. Proof: put omega = omega_0 + sum_k d_k theta^(2k) into cos(omega) = a cos(theta) and match powers of theta^2: -s d_1 = -a/2, then -s d_2 - a d_1^2/2 = a/24. Checks: the exact power series over Q to theta^8 with every order matched; the coins (4/5, 3/5), (3/5, 4/5), (12/13, 5/13), (5/13, 12/13), (15/17, 8/17). Mutants (effective mass = sin(omega_0) = 3/5) must fail.
KILL: one exact check off its claim; a computed set different from its predicted set; an enclosure that cannot decide; a mutant passing."""

OUT = []
KILLED = []


def say(line=""):
    OUT.append(line)
    print(line, flush=True)


def check(tag, ok):
    if not ok:
        KILLED.append(tag)
    return ok


# ---------------------------------------------------------------- X1
def x1(path):
    say("== X1 report 1's quantum and entropy tests, as given, in isolation ==")
    code = ("import runpy, sys; ns = runpy.run_path(sys.argv[1], run_name='as_given'); "
            "ns['test_quantum_winding'](); ns['test_entropy_current']()")
    p = subprocess.run([sys.executable, "-I", "-c", code, path], capture_output=True, text=True,
                       cwd="/tmp", timeout=600)
    say(f"exit {p.returncode}")
    for line in (p.stdout + p.stderr).strip().splitlines():
        say("  " + line)
    check("X1", p.returncode == 0 and "PASS: Quantum" in p.stdout and "PASS: Entropy" in p.stdout)


# ---------------------------------------------------------------- X2
def x2():
    say("== X2 report 1's arrow theorem, flank by flank ==")
    win = [(M, c) for M in range(2, 201) for c in range(1, 201)]
    lo = {(M, c) for M, c in win if (M * M - 1) % (c * M - 1) == 0}
    up = {(M, c) for M, c in win if (M * M - 1) % (c * M + 1) == 0}
    lo_pred = {(M, c) for M, c in win if c in (1, M)}
    up_pred = {(M, c) for M, c in win if c == 1}
    both = lo & up
    say(f"window M = 2..200, c = 1..200 ({len(win)} pairs): the lower flank cM - 1 divides M^2 - 1 on {len(lo)}; "
        f"computed set = predicted set (c = 1 or c = M): {lo == lo_pred}")
    say(f"the upper flank cM + 1 divides M^2 - 1 on {len(up)}; computed set = predicted set (c = 1): {up == up_pred}")
    say(f"both (report 1's statement as written): {len(both)} pairs, exactly the c = 1 pairs: {both == up_pred}; "
        f"(M, c) = (2, 2): lower flank 3 divides 3: {3 % 3 == 0}, upper flank 5 divides 3: {3 % 5 == 0}")
    check("X2", lo == lo_pred and up == up_pred and both == up_pred)


# ---------------------------------------------------------------- X3, X4
LANES = (2, 3, 5, 7, 11, 13)


def x3_x4(rng):
    say("== X3 the Safe Basis torus itself: 30030 sites as residue tuples ==")
    t0 = time.time()
    V = math.prod(LANES)
    sites = list(itertools.product(*[range(p) for p in LANES]))
    where = {s: i for i, s in enumerate(sites)}

    def moved(s, j, e):
        t = list(s)
        t[j] = (t[j] + e) % LANES[j]
        return tuple(t)

    nb = [[where[moved(s, j, e)] for j in range(len(LANES)) for e in (1, -1)] for s in sites]
    seen = bytearray(V)
    seen[0] = 1
    stack = [0]
    while stack:
        x = stack.pop()
        for y in nb[x]:
            if not seen[y]:
                seen[y] = 1
                stack.append(y)
    connected = sum(seen) == V
    f = [rng.randrange(-10 ** 6, 10 ** 6 + 1) for _ in range(V)]
    Lf = [sum(f[y] for y in nb[x]) - len(nb[x]) * f[x] for x in range(V)]
    say(f"V = {V} sites, 12 steps each (lane 2's steps +1 and -1 are two parallel edges); connected: {connected}, "
        f"so ker L = the constants (b_0 = 1) and rank L = V - 1 = {V - 1}; sum of L f over the torus: {sum(Lf)}")
    check("X3 connected", connected and sum(Lf) == 0)

    centres = [sites[0]] + [sites[rng.randrange(V)] for _ in range(3)]
    n_ok_div = n_ok_E = n_ok_B = n_boxes = 0
    source_rows = []
    for ci, c in enumerate(centres):
        for r in range(7):
            inB = [all(min((s[j] - c[j]) % p, (c[j] - s[j]) % p) <= r for j, p in enumerate(LANES)) for s in sites]
            size = sum(inB)
            sum_L = 0
            flux = 0
            E = 0
            for x in range(V):
                if inB[x]:
                    sum_L += Lf[x]
                    for y in nb[x]:
                        if not inB[y]:
                            flux += f[y] - f[x]
                            E += 1
            l = [min(2 * r + 1, p) for p in LANES]
            size_pred = math.prod(l)
            E_pred = sum(2 * math.prod(l[:j] + l[j + 1:]) for j, p in enumerate(LANES) if l[j] < p)
            n_boxes += 1
            n_ok_div += sum_L == flux
            n_ok_E += E == E_pred
            n_ok_B += size == size_pred
            if ci == 0:
                source_rows.append((r, size, E))
    say(f"centres {centres}")
    say(f"divergence theorem (sum of L f over B = sum of f(out) - f(in) over the boundary edges): {n_ok_div} of {n_boxes} boxes; "
        f"|B| = prod l_p: {n_ok_B} of {n_boxes}; E = sum_p [l_p < p] 2 prod_(q != p) l_q: {n_ok_E} of {n_boxes}")
    check("X3 boxes", n_ok_div == n_ok_E == n_ok_B == n_boxes)

    say("== X4 Gauss's law and the open lanes, the box around the source (the zero tuple) ==")
    ok4 = True
    for r, size, E in source_rows:
        open_lanes = [p for p in LANES if p > 2 * r + 1]
        d_u = len(open_lanes)
        wrapped = math.prod([p for p in LANES if p <= 2 * r + 1])
        E_closed = 2 * d_u * (2 * r + 1) ** (d_u - 1) * wrapped if d_u else 0
        flux_G = 1 - Fr(size, V)
        mean = flux_G / E if E else None
        ok4 &= E == E_closed and size == (2 * r + 1) ** d_u * wrapped
        say(f"r = {r}: open lanes {open_lanes} (d_u = {d_u}), |B| = {size}, E = {E} = 2 d_u (2r+1)^(d_u-1) x {wrapped}: "
            f"{E == E_closed}; flux of G = 1 - |B|/V = {flux_G}; mean outward field flux/E = {mean}")
    say(f"({int((time.time() - t0) * 1000)} ms)")
    check("X4", ok4)


# ---------------------------------------------------------------- X5
PI_LO, PI_HI = Fr(333, 106), Fr(355, 113)


def mode_negative(V, k):
    """Decide 4 V sin^2(pi k/V) < 1 by rational enclosures: True, False, or None if undecided."""
    x_lo, x_hi = PI_LO * k / V, PI_HI * k / V
    s_lo, s_hi = x_lo - x_hi ** 3 / 6, x_hi
    if 4 * V * s_hi * s_hi < 1:
        return True
    if s_lo > 0 and 4 * V * s_lo * s_lo > 1:
        return False
    return None


def neg_index_enclosure(V):
    neg = 1  # the constant mode, eigenvalue -1/V
    for k in range(1, (V - 1) // 2 + 1):  # modes k and V - k; k = V/2 has eigenvalue 4
        d = mode_negative(V, k)
        if d is None:
            return None
        if not d:
            break  # sin^2(pi k/V) increases with k up to V/2
        neg += 2
    return neg


def neg_index_exact(V, lam):
    """Negative index of L_+ - lam I on Z/V by symmetric elimination over Q (Sylvester's law of inertia)."""
    A = [dict() for _ in range(V)]
    for i in range(V):
        A[i][i] = A[i].get(i, Fr(0)) + 2 - lam
        for j in ((i + 1) % V, (i - 1) % V):
            A[i][j] = A[i].get(j, Fr(0)) - 1
    neg = 0
    for k in range(V):
        piv = A[k][k]
        if piv == 0:
            return None
        neg += piv < 0
        nz = [j for j in A[k] if j > k and A[k][j] != 0]
        for i in nz:
            g = A[i][k] / piv
            for j in nz:
                A[i][j] = A[i].get(j, Fr(0)) - g * A[k][j]
            del A[i][k]
    return neg


def x5():
    say("== X5 the ring past V = 120: inertia of L_+ - (1/V) I ==")
    t0 = time.time()
    idx = {V: neg_index_enclosure(V) for V in range(2, 401)}
    undecided = [V for V in idx if idx[V] is None]
    pred = {V: 1 if V <= 39 else 3 if V <= 157 else 5 if V <= 355 else 7 for V in idx}
    rises = [V for V in range(3, 401) if idx[V] != idx[V - 1]]
    say(f"enclosures (pi in (333/106, 355/113), x - x^3/6 <= sin x <= x) for V = 2..400: undecided {undecided}; "
        f"the index rises at V = {rises}; 1 / 3 / 5 / 7 on V <= 39 / 40..157 / 158..355 / 356..400: "
        f"{all(idx[V] == pred[V] for V in idx)}")
    ok = not undecided and rises == [40, 158, 356] and all(idx[V] == pred[V] for V in idx)
    for V in (39, 40, 157, 158, 355, 356):
        ex = neg_index_exact(V, Fr(1, V))
        say(f"V = {V}: exact congruence (LDL^T over Q) negative index {ex}; enclosure count {idx[V]}")
        ok &= ex == idx[V]
    say(f"({int((time.time() - t0) * 1000)} ms)")
    check("X5", ok)


# ---------------------------------------------------------------- X6
def x6():
    say("== X6 the spectral gap of the Safe Basis torus ==")
    lo = 4 * Fr(2, 13) ** 2
    V = 30030
    ring_hi = 4 * (PI_HI / V) ** 2
    say(f"smallest nonzero eigenvalue 4 sin^2(pi/13) >= 4 (2/13)^2 = {lo} (Jordan, pi/13 in [0, pi/2]); "
        f"{lo} > 1/{V}: {lo > Fr(1, V)}")
    say(f"plain ring Z/{V}: 4 sin^2(pi/{V}) <= 4 (355/113/{V})^2 < 1/{V}: {ring_hi < Fr(1, V)} "
        f"(there 1/V is above the first mode)")
    check("X6", lo > Fr(1, V) and ring_hi < Fr(1, V))


# ---------------------------------------------------------------- X7
def matmul(A, B):
    n, m, p = len(A), len(B), len(B[0])
    return [[sum(A[i][k] * B[k][j] for k in range(m) if A[i][k]) for j in range(p)] for i in range(n)]


def charpoly(A):
    """Faddeev-LeVerrier over Q: coefficients c[0..n] of det(x I - A), ascending, c[n] = 1."""
    n = len(A)
    c = [Fr(0)] * (n + 1)
    c[n] = Fr(1)
    Mk = [[Fr(0)] * n for _ in range(n)]
    for k in range(1, n + 1):
        Mk = matmul(A, Mk)
        for i in range(n):
            Mk[i][i] += c[n - k + 1]
        AMk = matmul(A, Mk)
        c[n - k] = -sum(AMk[i][i] for i in range(n)) / k
    return c


def poly_mul(a, b):
    out = [Fr(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def walk_matrix(N, a, b):
    """(W psi)_L(x) = a psi_L(x-1) - b psi_R(x-1); (W psi)_R(x) = b psi_L(x+1) + a psi_R(x+1)."""
    n = 2 * N
    W = [[Fr(0)] * n for _ in range(n)]
    for x in range(N):
        W[x][(x - 1) % N] += a
        W[x][N + (x - 1) % N] -= b
        W[N + x][(x + 1) % N] += b
        W[N + x][N + (x + 1) % N] += a
    return W


def x7():
    say("== X7 the coin walk's dispersion cos(omega) = (4/5) cos(theta) ==")
    cosines = {3: [Fr(1), Fr(-1, 2), Fr(-1, 2)], 4: [Fr(1), Fr(0), Fr(-1), Fr(0)],
               6: [Fr(1), Fr(1, 2), Fr(-1, 2), Fr(-1), Fr(-1, 2), Fr(1, 2)]}
    ok = True
    for N, cs in cosines.items():
        W = walk_matrix(N, Fr(4, 5), Fr(3, 5))
        WT = [list(r) for r in zip(*W)]
        orth = matmul(WT, W) == [[Fr(int(i == j)) for j in range(2 * N)] for i in range(2 * N)]
        cp = charpoly(W)
        pred = [Fr(1)]
        massless = [Fr(1)]
        for cth in cs:
            pred = poly_mul(pred, [Fr(1), -Fr(8, 5) * cth, Fr(1)])
            massless = poly_mul(massless, [Fr(1), -2 * cth, Fr(1)])
        say(f"N = {N}: W^T W = I: {orth}; characteristic polynomial = prod_k (x^2 - (8/5) cos(2 pi k/N) x + 1): "
            f"{cp == pred}; massless mutant prod_k (x^2 - 2 cos x + 1) equal: {cp == massless}")
        ok &= orth and cp == pred and cp != massless
    check("X7", ok)


# ---------------------------------------------------------------- X8
def band_series(a, s, K=4):
    """Coefficients d_1..d_K of omega(theta) - omega_0 in powers t = theta^2, from cos(omega) = a cos(theta),
    cos(omega_0) = a, sin(omega_0) = s; exact over Q. Returns (d, residual series)."""
    def mul(p, q):
        r = [Fr(0)] * (K + 1)
        for i, x in enumerate(p):
            if x:
                for j, y in enumerate(q):
                    if i + j > K:
                        break
                    r[i + j] += x * y
        return r

    def cos_sin(d):
        c, sn = [Fr(0)] * (K + 1), [Fr(0)] * (K + 1)
        power, fact = [Fr(1)] + [Fr(0)] * K, 1
        for m in range(K + 1):
            if m:
                power, fact = mul(power, d), fact * m
            sign = (1, 1, -1, -1)[m % 4]
            target = c if m % 2 == 0 else sn
            for i in range(K + 1):
                target[i] += sign * power[i] / fact
        return c, sn

    cos_theta = [Fr((-1) ** k, math.factorial(2 * k)) for k in range(K + 1)]

    def residual(d):
        c, sn = cos_sin(d)
        return [a * x - s * y - a * z for x, y, z in zip(c, sn, cos_theta)]

    d = [Fr(0)] * (K + 1)
    for k in range(1, K + 1):
        d[k] = residual(d)[k] / s  # at order t^k only -s d_k enters linearly
    return d, residual(d)


def x8():
    say("== X8 the coin walk's Schrodinger limit: the band near theta = 0 ==")
    d, res = band_series(Fr(4, 5), Fr(3, 5))
    mass = 1 / (2 * d[1])
    say(f"coin (4/5, 3/5): omega(theta) - omega_0 = sum d_k theta^(2k) with d_1..d_4 = {[str(x) for x in d[1:]]}; "
        f"every order to theta^8 matched: {all(x == 0 for x in res)}")
    say(f"effective mass 1/(2 d_1) = {mass} = tan(omega_0) = (3/5)/(4/5): {mass == Fr(3, 4)}; leading error of the "
        f"Schrodinger approximation d_2 theta^4 with d_2 = {d[2]}: {d[2] == Fr(-19, 54)}; mutant 'mass = sin(omega_0) = 3/5': {mass == Fr(3, 5)}")
    coins = [(Fr(4, 5), Fr(3, 5)), (Fr(3, 5), Fr(4, 5)), (Fr(12, 13), Fr(5, 13)), (Fr(5, 13), Fr(12, 13)), (Fr(15, 17), Fr(8, 17))]
    rows = []
    ok = all(x == 0 for x in res) and mass == Fr(3, 4) and d[2] == Fr(-19, 54) and mass != Fr(3, 5)
    for a, s in coins:
        dd, rr = band_series(a, s)
        m = 1 / (2 * dd[1])
        rows.append(f"({a}, {s}): mass {m} = s/a {m == s / a}")
        ok &= m == s / a and all(x == 0 for x in rr)
    say("other coins: " + "; ".join(rows))
    check("X8", ok)


def main():
    seed = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else int.from_bytes(os.urandom(4), "big")
    as_given = sys.argv[sys.argv.index("--as-given") + 1] if "--as-given" in sys.argv else None
    rng = random.Random(seed)
    for line in PREREG.splitlines():
        say(line)
    say(f"seed: {seed}")
    say("sha256 of preregistration: " + hashlib.sha256(PREREG.encode()).hexdigest())
    say()
    t = time.time()
    if as_given:
        x1(as_given)
    else:
        say("== X1 not run (no --as-given path given) ==")
    x2()
    x3_x4(rng)
    x5()
    x6()
    x7()
    x8()
    say()
    say(f"KILL conditions hit: {len(KILLED)} {KILLED}   ({int((time.time() - t) * 1000)} ms)")
    print("sha256 of this output (all lines above): " + hashlib.sha256("\n".join(OUT).encode()).hexdigest())


if __name__ == "__main__":
    main()
