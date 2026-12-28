"""wf_f6_sigma_step.py -- WF-F6: the step 21 on lane 37 found from sigma readings alone (no Bernoulli number on the sigma route).
Usage: python3 -I wf_f6_sigma_step.py out.json
Exact integers only (numpy int64 below 2^63 is used as an integer array; no floats). Inverses by extended Euclid (pow(a, -1, m)); no Fermat inverse.

The sigma route. For even w >= 4 the Eisenstein series  c + sum_{n>=1} sigma_(w-1)(n) q^n  is a modular form of weight w exactly when c = -B_w/(2w).
For w = 12 m + 8 (every w = 32 + 36 K) the space has dimension k = m + 1 with the triangular basis f_i = Delta^i E4^(3(m-i)+2), f_i = q^i + ... (i = 0..m).
A form F = sum_i x_i f_i is fixed by its coefficients at q^0 .. q^(k-1); the coefficient at q^k is then determined, and equating it with sigma_(w-1)(k) is ONE linear equation for c.
Only readings of sigma_(w-1)(n), n = 1..k, mod 37^3 enter, together with E4 = 1 + 240 sum sigma_3 q^n and Delta = q (q;q)^24 (tau by the recurrence from sigma_1), all mod 37^3.
The pivot is S_B, the closure coefficient of the form with constant 1 and zero coefficients at q^1..q^(k-1); it must be a unit mod 37 for the route to read on lane 37 alone.
The reading: R_s = ((-2c) / 37^s) mod 37, which is ((B_w/w) / 37^s) mod 37.
The Bernoulli route (comparison only): tangent numbers by Seidel's triangle, |B_w|/w = T_(w/2) / (2^w (2^w - 1)), B_w/w < 0 for w = 0 mod 4."""
import json, sys, time
import numpy as np
from fractions import Fraction

P = 37
M3 = P ** 3

def inv(a, m):
    return pow(a % m, -1, m)

def sigma_table(nmax, e, mod):
    """sigma_e(n) mod `mod` for n = 1..nmax, by divisors"""
    s = [0] * (nmax + 1)
    for d in range(1, nmax + 1):
        v = pow(d, e, mod)
        for n in range(d, nmax + 1, d):
            s[n] = (s[n] + v) % mod
    return s

def tau_table(nmax):
    """exact: (q;q)^24 = sum a(n) q^n by n a(n) = -24 sum_{k=1..n} sigma_1(k) a(n-k); Delta = q (q;q)^24 so tau(n) = a(n-1)"""
    sig1 = [0] * (nmax + 1)
    for d in range(1, nmax + 1):
        for n in range(d, nmax + 1, d):
            sig1[n] += d
    a = [1]
    for n in range(1, nmax + 1):
        s = sum(sig1[k] * a[n - k] for k in range(1, n + 1))
        assert (-24 * s) % n == 0
        a.append(-24 * s // n)
    return a                                           # a[n] = tau(n + 1)

def mul(a, b, deg, mod):
    return np.convolve(a, b)[:deg + 1] % mod

def series_E4(deg, mod):
    s3 = sigma_table(deg, 3, mod)
    return np.array([1] + [240 * s3[n] % mod for n in range(1, deg + 1)], dtype=np.int64)

def basis(m, mod, E4, delta):
    """F[i][n] = [q^n] Delta^i E4^(3(m-i)+2), n = 0..k, k = m + 1, as an int64 matrix (zero below the diagonal)"""
    k = m + 1
    E43 = mul(mul(E4, E4, k, mod), E4, k, mod)
    Pw = [None] * (m + 1)
    Pw[m] = mul(E4, E4, k, mod)
    for i in range(m - 1, -1, -1):
        Pw[i] = mul(Pw[i + 1], E43, k, mod)
    F = np.zeros((m + 1, k + 1), dtype=np.int64)
    dpow = np.zeros(k + 1, dtype=np.int64); dpow[0] = 1     # delta^i, delta = Delta / q
    for i in range(m + 1):
        row = mul(dpow, Pw[i], k - i, mod)                  # [q^(n-i)] delta^i P_i
        F[i, i:] = row[:k - i + 1]
        dpow = mul(dpow, delta, k, mod)
    return F

def solve_c(w, mod, tau_a, want_exact=False):
    """c = constant of the weight-w Eisenstein series read from sigma_(w-1)(1..k) mod `mod`; returns (c, pivot S_B)"""
    assert w % 12 == 8
    m = (w - 8) // 12
    k = m + 1
    E4 = series_E4(k, mod)
    delta = np.array([tau_a[n] % mod for n in range(k + 1)], dtype=np.int64)
    F = basis(m, mod, E4, delta)
    sg = sigma_table(k, w - 1, mod)
    def tri(b):
        x = np.zeros(k, dtype=np.int64)
        for n in range(k):
            x[n] = (b[n] - int(np.dot(x[:n], F[:n, n]) % mod)) % mod if n else b[0] % mod
        return x
    bA = [0] + [sg[n] for n in range(1, k)]
    bB = [1] + [0] * (k - 1)
    xA, xB = tri(bA), tri(bB)
    SA = int(np.dot(xA, F[:k, k]) % mod)
    SB = int(np.dot(xB, F[:k, k]) % mod)
    if SB % P == 0:
        return None, SB
    c = (sg[k] - SA) * inv(SB, mod) % mod
    return c, SB

def tangent_numbers(wmax):
    A, row = [1], [1]
    for _ in range(wmax):
        new = [0]
        for x in reversed(row):
            new.append(new[-1] + x)
        row = new
        A.append(row[-1])
    return A

def bern_reading(A, w, s):
    """((B_w / w) / 37^s) mod 37 from the tangent number, B_w/w = -T/u, u = 2^w (2^w - 1), 37 does not divide u"""
    T = A[w - 1]
    u = pow(2, w) * (pow(2, w) - 1)
    assert u % P
    assert T % P ** s == 0, 'lane 37 does not read 0 to depth s on this weight'
    return (-(T // P ** s)) % P * inv(u, P) % P

def sigma_reading(c, s):
    v = (-2 * c) % M3
    if v % P ** s:
        return None
    return (v // P ** s) % P

if __name__ == '__main__':
    t0 = time.time()
    KMAX = 36
    wl1 = [32 + 36 * K for K in range(KMAX + 1)]
    wl2 = [284 + 1332 * j for j in range(3)]
    tau_a = tau_table(260)
    A = tangent_numbers(max(wl2))
    print(f'tangent numbers to index {max(wl2) - 1} and tau to 260 built: {round(time.time() - t0, 1)} s', flush=True)
    # method check in exact rationals at w = 32, 68, 104 (same elimination, no modulus): c must be -B_w/(2w)
    ok_exact = []
    for w in (32, 68, 104):
        m = (w - 8) // 12; k = m + 1
        # exact series with Python ints
        def smul(a, b, deg):
            r = [0] * (deg + 1)
            for i, x in enumerate(a):
                if x:
                    for j, y in enumerate(b):
                        if i + j > deg: break
                        r[i + j] += x * y
            return r
        sig = lambda e, n: sum(d ** e for d in range(1, n + 1) if n % d == 0)
        E4 = [1] + [240 * sig(3, n) for n in range(1, k + 1)]
        dl = [tau_a[n] for n in range(k + 1)]
        E43 = smul(smul(E4, E4, k), E4, k)
        Pw = [None] * (m + 1); Pw[m] = smul(E4, E4, k)
        for i in range(m - 1, -1, -1): Pw[i] = smul(Pw[i + 1], E43, k)
        Fm = [[0] * (k + 1) for _ in range(m + 1)]
        dp = [1] + [0] * k
        for i in range(m + 1):
            row = smul(dp, Pw[i], k - i)
            for n in range(i, k + 1): Fm[i][n] = row[n - i]
            dp = smul(dp, dl, k)
        sg = [0] + [sig(w - 1, n) for n in range(1, k + 1)]
        def trie(b):
            x = [0] * k
            for n in range(k):
                x[n] = b[n] - sum(x[i] * Fm[i][n] for i in range(n))
            return x
        xA, xB = trie([0] + sg[1:k]), trie([1] + [0] * (k - 1))
        SA = sum(xA[i] * Fm[i][k] for i in range(k)); SB = sum(xB[i] * Fm[i][k] for i in range(k))
        c = Fraction(sg[k] - SA, SB)
        T = A[w - 1]
        bw_over_w = -Fraction(T, pow(2, w) * (pow(2, w) - 1))
        ok_exact.append(c == -bw_over_w / 2)
    print('method check, exact rationals at w = 32, 68, 104: constant from sigma readings equals -B_w/(2w):', ok_exact, flush=True)
    # lift 1: w = 32 + 36 K, K = 0..36; reading s = 1
    r1s, r1b, piv1 = [], [], []
    for K, w in enumerate(wl1):
        c, SB = solve_c(w, M3, tau_a)
        piv1.append(SB % P)
        r1s.append(None if c is None else sigma_reading(c, 1))
        r1b.append(bern_reading(A, w, 1) if w - 1 <= len(A) else None)
    print('lift 1, w = 32 + 36 K, K = 0..36, reading ((B_w/w)/37) mod 37')
    print('  sigma route   :', r1s)
    print('  Bernoulli route:', r1b)
    print('  pivot S_B mod 37 (nonzero = unit):', piv1)
    readable1 = [K for K in range(KMAX + 1) if r1s[K] is not None]
    same1 = all(r1s[K] == r1b[K] for K in readable1)
    steps1 = {(r1s[b] - r1s[a]) * inv(b - a, P) % P for a, b in zip(readable1, readable1[1:])}
    k1 = (-r1s[0]) * inv((r1s[1] - r1s[0]) % P, P) % P
    print(f'  readable weights {len(readable1)} of {KMAX + 1}; the two routes equal at every readable K: {same1} | step per lap between consecutive readable K (sigma route): {steps1} | winding from K = 0, 1 alone: -{r1s[0]} x {(r1s[1] - r1s[0]) % P}^-1 = {k1} (mod 37)', flush=True)
    # lift 2: w = 284 + 1332 j, j = 0, 1, 2; reading s = 2
    r2s, r2b, piv2 = [], [], []
    for j, w in enumerate(wl2):
        c, SB = solve_c(w, M3, tau_a)
        piv2.append(SB % P)
        r2s.append(None if c is None else sigma_reading(c, 2))
        r2b.append(bern_reading(A, w, 2))
    print('lift 2, w = 284 + 1332 j, j = 0, 1, 2, reading ((B_w/w)/37^2) mod 37')
    print('  sigma route   :', r2s, '| Bernoulli route:', r2b, '| pivot S_B mod 37:', piv2)
    same2 = r2s == r2b and None not in r2s
    steps2 = {(r2s[j + 1] - r2s[j]) % P for j in range(2)} if None not in r2s else None
    k2 = (-r2s[0]) * inv((r2s[1] - r2s[0]) % P, P) % P if None not in r2s[:2] else None
    print(f'  equal at every j: {same2} | steps: {steps2} | winding from j = 0, 1 alone: -{r2s[0]} x {(r2s[1] - r2s[0]) % P}^-1 = {k2} (mod 37)', flush=True)
    gate = ok_exact == [True] * 3 and same1 and steps1 == {21} and k1 == 7 and same2 and steps2 == {21} and k2 == 28
    print('WF-F6 gate (sigma route equals Bernoulli route where the pivot is a unit; step 21 at lifts 1 and 2; windings 7 and 28 from the first two weights):', gate)
    print('weights whose pivot is not a unit mod 37 (not readable on lane 37 alone):', [w for w, p in zip(wl1, piv1) if p == 0] + [w for w, p in zip(wl2, piv2) if p == 0])
    print('total', round(time.time() - t0, 1), 's')
    json.dump(dict(r1s=r1s, r1b=r1b, r2s=r2s, r2b=r2b, piv1=piv1, piv2=piv2, gate=gate), open(sys.argv[1], 'w'))
