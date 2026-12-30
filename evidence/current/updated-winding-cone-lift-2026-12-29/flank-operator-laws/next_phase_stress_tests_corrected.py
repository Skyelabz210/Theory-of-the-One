#!/usr/bin/env python3
"""
PREREGISTERED: Next Phase Stress Tests (Zero Floats) -- corrected copy (29 Dec 2026).
Tests the exact algebraic patches for Gravity, Quantum, and Entropy.

Report 1's script with its two small errors corrected (marked CORRECTED below); everything else as given.
1. Gravity: the box B = {-r..r} is reduced mod V before membership is tested. As given, the sites -1, -2, -3
   were never seen as inside the box, five interior edges were counted as boundary and the flux came out 48/37.
   The test now runs every centred box, not only r = 3.
2. Quantum: the winding sum carries its sign (-1)^(d + wN), as the report's own text writes it. As given, the
   test omitted the sign and passed only because N = 8 and d = 4 are both even; an odd ring is added where the
   sign matters.
"""
from fractions import Fraction
import math


def test_gravity_flux():
    """Patch 1: Gravity as the Discrete Fredholm Alternative."""
    V = 37
    G = [Fraction(d * (V - d), 2 * V) - Fraction(V * V - 1, 12 * V) for d in range(V)]
    L_G = [-2 * G[i] + G[(i - 1) % V] + G[(i + 1) % V] for i in range(V)]
    target = [Fraction(1) - Fraction(1, V) if i == 0 else Fraction(-1, V) for i in range(V)]
    assert L_G == target, "Gravity Patch 1 Failed"

    for r in range(V // 2 + 1):  # every centred box (the report tested r = 3 only)
        B = {x % V for x in range(-r, r + 1)}  # CORRECTED: the box is a set of sites of Z/V
        flux = sum(G[nb] - G[x] for x in B for nb in ((x - 1) % V, (x + 1) % V) if nb not in B)
        assert flux == Fraction(1) - Fraction(len(B), V), "Gravity Patch 2 Failed"
    print("PASS: Gravity is exact box flux 1 - |B|/V")


def test_quantum_winding():
    """Patch 2: Quantum as the Exact Winding Sum."""
    for N, k, d in ((8, 10, 4), (7, 10, 3)):  # CORRECTED: an odd ring added, where the sign matters
        H = [[Fraction(2) if i == j else Fraction(-1) if (i - j) % N in (1, N - 1) else Fraction(0)
              for j in range(N)] for i in range(N)]
        Hk = [[Fraction(1) if i == j else Fraction(0) for j in range(N)] for i in range(N)]
        for _ in range(k):
            Hk = [[sum(Hk[i][m] * H[m][j] for m in range(N)) for j in range(N)] for i in range(N)]

        amp_sum = sum((-1) ** ((d + w * N) % 2) * Fraction(math.comb(2 * k, k + d + w * N))  # CORRECTED: the sign
                      for w in range(-5, 6) if 0 <= k + d + w * N <= 2 * k)
        assert Hk[0][d] == amp_sum, "Quantum Patch Failed"
    print("PASS: Quantum amplitude is exact integer winding sum")


def test_entropy_current():
    """Patch 3: Entropy as the Archimedean Defect."""
    M, n = 10, 4
    P = [[Fraction(0)] * n for _ in range(n)]
    for c_in in range(n):
        dp = [Fraction(0)] * (n * M + n)
        dp[c_in] = Fraction(1)
        for _ in range(n):
            dp = [sum(dp[s - d] * Fraction(1, M) for d in range(M) if 0 <= s - d < len(dp)) for s in range(len(dp))]
        for s, count in enumerate(dp):
            if s // M < n:
                P[c_in][s // M] += count

    pi = [Fraction(1, 24), Fraction(11, 24), Fraction(11, 24), Fraction(1, 24)]
    J02 = pi[0] * P[0][2] - pi[2] * P[2][0]
    assert J02 == Fraction(M * M - 1, 144 * M * M * M), "Entropy Patch Failed"
    print("PASS: Entropy production is exact algebraic defect")


if __name__ == "__main__":
    test_gravity_flux()
    test_quantum_winding()
    test_entropy_current()
