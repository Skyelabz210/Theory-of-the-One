"""Exact coefficients of psi0, psi1 mod 4 far past the Eulerian range, from Andrews' double sums.
Proof of the reduction used (all exact):
  theta4(q) psi0(q) = -S0(q), theta4(q) psi1(q) = S1(q)            (Andrews; Wang (5.10), (5.15))
  theta4 = 1 + 2X, X = sum_{k>=1} (-1)^k q^{k^2}; (1+2X)(1-2X) = 1 - 4X^2, so 1/theta4 == 1 - 2X == theta3 (mod 4)
  hence c(psi0; m) == -(s0(m) + 2 sum_{k>=1} s0(m-k^2)) and c(psi1; m) == s1(m) + 2 sum_{k>=1} s1(m-k^2)  (mod 4).
numpy is used only as an exact integer array (int64); no floating point.
"""
import numpy as np

def S_array(N, which):
    s = np.zeros(N + 1, dtype=np.int64)
    n = 1 if which == 0 else 0
    while True:
        if which == 0:
            js = np.arange(-n, n, dtype=np.int64); base = n * (5 * n - 1) // 2; shift = n
        else:
            js = np.arange(-n, n + 1, dtype=np.int64); base = n * (5 * n + 3) // 2; shift = 2 * n + 1
        e = base - js * (3 * js + 1) // 2
        if e.min() > N: break
        sg = np.where(js % 2 == 0, 1, -1).astype(np.int64)
        ok = e <= N; np.add.at(s, e[ok], sg[ok])
        e2 = e + shift; ok = e2 <= N; np.add.at(s, e2[ok], -sg[ok])
        n += 1
    return s

def c_mod4(N, which):
    s = S_array(N, which)
    t = s.copy()
    k = 1
    while k * k <= N:
        t[k * k:] += 2 * s[:N + 1 - k * k]
        k += 1
    sign = -1 if which == 0 else 1
    return (sign * t) % 4
