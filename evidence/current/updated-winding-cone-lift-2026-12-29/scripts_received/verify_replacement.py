#!/usr/bin/env python3
"""
Preregistered zero-float verification of the Einstein-lambda finite replacement
(Tests 1-5) under CRAM axioms A1 (exact integers/rationals only) and A2.
"""
from fractions import Fraction
import hashlib
import math

PREREG = """PREREGISTERED: Einstein lambda replacement audit (zero floats).
C1 (Test 1): On Z/V (V in {35, 36, 37, 73}), col sums of L_- are 0, rank = V - 1.
C2 (Test 2): Closed-form G(d) = (d*(V-d)/2 - (V^2-1)/12)/V satisfies L_- G = delta_0 - 1/V,
             sum G = 0, and flux_{partial B} G = 1 - |B|/V for every centered box B.
C3 (Test 3/4): (L_- - lam*I) phi = delta_0 at lam = 1/V has unique exact solution with
             mean(phi) = -1, L_-(phi - G) = lam * (phi - mean(phi)), and flux = 1 + lam*sum_B phi.
C4 (Test 5a): Modular flank inverse M*c = +1 mod (cM-1) and M*(-c) = +1 mod (cM+1) for M=36, 30030, c=1,2,3.
C5 (Test 5b kill): On Z/37, L_- - (-1)*I = L_- + I is indefinite: v1^T(L_-+I)v1 = +37 > 0,
             v2^T(L_-+I)v2 = -107 < 0 (killed as a screened operator).
MUTANT: Setting lam = 0 in (L_- - lam*I) phi = delta_0 must fail (singular).
KILL: Any exact rational mismatch or passing mutant."""


def build_ring_laplacian(v: int):
    """Negative-semidefinite 1D ring Laplacian L_- (entries in Fraction)."""
    L = [[Fraction(0) for _ in range(v)] for _ in range(v)]
    for i in range(v):
        L[i][i] = Fraction(-2)
        L[i][(i - 1) % v] += Fraction(1)
        L[i][(i + 1) % v] += Fraction(1)
    return L


def solve_exact(A, b):
    """Exact Gaussian elimination over Q. Returns None if singular."""
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        pivot = None
        for r in range(col, n):
            if M[r][col] != 0:
                pivot = r
                break
        if pivot is None:
            return None
        M[col], M[pivot] = M[pivot], M[col]
        pv = M[col][col]
        M[col] = [x / pv for x in M[col]]
        for r in range(n):
            if r != col and M[r][col] != 0:
                factor = M[r][col]
                M[r] = [M[r][c] - factor * M[col][c] for c in range(n + 1)]
    return [M[i][n] for i in range(n)]


def matrix_rank_exact(A):
    n = len(A)
    M = [row[:] for row in A]
    rank = 0
    for col in range(n):
        pivot = None
        for r in range(rank, n):
            if M[r][col] != 0:
                pivot = r
                break
        if pivot is None:
            continue
        M[rank], M[pivot] = M[pivot], M[rank]
        pv = M[rank][col]
        for r in range(rank + 1, n):
            if M[r][col] != 0:
                factor = M[r][col] / pv
                for c in range(col, n):
                    M[r][c] -= factor * M[rank][c]
        rank += 1
    return rank


def matvec(A, x):
    return [sum(A[i][j] * x[j] for j in range(len(x))) for i in range(len(A))]


def ring_box_flux(vec, v, half_side):
    """Outward flux sum_{x in B, y not in B} (vec[y] - vec[x]) for B = {-r..r} mod V."""
    B = {(i % v) for i in range(-half_side, half_side + 1)}
    flux = Fraction(0)
    for x in B:
        for nb in ((x - 1) % v, (x + 1) % v):
            if nb not in B:
                flux += vec[nb] - vec[x]
    return flux, len(B)


def main():
    print(PREREG)
    print("sha256:", hashlib.sha256(PREREG.encode()).hexdigest(), "\n")

    for v in (35, 36, 37, 73):
        L = build_ring_laplacian(v)
        col_sums_zero = all(sum(L[r][c] for r in range(v)) == 0 for c in range(v))
        rk = matrix_rank_exact(L)
        delta = [Fraction(1) if i == 0 else Fraction(0) for i in range(v)]
        mutant_unscreened = solve_exact(L, delta)  # MUST be None

        # Closed-form exact mean-zero Green function G
        G = [Fraction(d * (v - d), 2 * v) - Fraction(v * v - 1, 12 * v) for d in range(v)]
        LG = matvec(L, G)
        target_G = [delta[i] - Fraction(1, v) for i in range(v)]
        g_ok = (LG == target_G) and (sum(G) == 0)

        # Exact flux on all centered boxes
        flux_ok = True
        for r in range(0, v // 2):
            fl, size_b = ring_box_flux(G, v, r)
            if fl != 1 - Fraction(size_b, v):
                flux_ok = False

        # Screened equation (L_- - (1/V)*I) phi = delta_0
        lam = Fraction(1, v)
        A_scr = [[L[i][j] - (lam if i == j else 0) for j in range(v)] for i in range(v)]
        phi = solve_exact(A_scr, delta)
        mean_phi = sum(phi) / v
        psi = [phi[i] - mean_phi for i in range(v)]
        diff_lhs = matvec(L, [phi[i] - G[i] for i in range(v)])
        diff_rhs = [lam * psi[i] for i in range(v)]
        diff_ok = (diff_lhs == diff_rhs) and any(x != 0 for x in diff_lhs)

        # Screened flux check at half-side r = 3
        fl_phi, _ = ring_box_flux(phi, v, 3)
        B3 = {(i % v) for i in range(-3, 4)}
        scr_flux_ok = (fl_phi == 1 + lam * sum(phi[x] for x in B3))

        print(
            f"V={v:2d} | col_sum=0: {col_sums_zero} | rank={rk}==V-1: {rk == v - 1} "
            f"| mutant_singular: {mutant_unscreened is None} | G_exact: {g_ok} "
            f"| flux_G_exact: {flux_ok} | mean_phi={mean_phi} "
            f"| L(phi-G)=lam*psi: {diff_ok} | flux_phi_exact: {scr_flux_ok}"
        )
        assert col_sums_zero and rk == v - 1 and mutant_unscreened is None
        assert g_ok and flux_ok and mean_phi == -1 and diff_ok and scr_flux_ok

    print("\n== C4: Modular flank inverse M^-1 = +-c mod (cM -+ 1) ==")
    for M in (36, 30030):
        for c in (1, 2, 3):
            lo, up = c * M - 1, c * M + 1
            ok_lo = (M * c) % lo == 1
            ok_up = (M * (-c)) % up == 1
            cop = math.gcd(lo, up) == 1
            print(f"M={M:5d}, c={c}: lo={lo} (+c ok: {ok_lo}), up={up} (-c ok: {ok_up}), coprime: {cop}")
            assert ok_lo and ok_up and cop

    print("\n== C5: Exact integer kill certificate for rational lam = -1 on Z/37 ==")
    v = 37
    L37 = build_ring_laplacian(v)
    A_upper = [[L37[i][j] + (1 if i == j else 0) for j in range(v)] for i in range(v)]
    v1 = [Fraction(1)] * v
    v2 = [Fraction(1 if i % 2 == 0 else -1) for i in range(v)]
    q1 = sum(v1[i] * x for i, x in enumerate(matvec(A_upper, v1)))
    q2 = sum(v2[i] * x for i, x in enumerate(matvec(A_upper, v2)))
    print(f"v1^T (L_- + I) v1 = {q1} (> 0) | v2^T (L_- + I) v2 = {q2} (< 0) -> indefinite: {q1 > 0 and q2 < 0}")
    assert q1 == 37 and q2 == -107

    print("\nALL PREREGISTERED CHECKS PASSED; KILL CONDITIONS HIT: 0")


if __name__ == "__main__":
    main()

