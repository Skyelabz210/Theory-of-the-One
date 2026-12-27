"""Andrews' Hecke-type double sums for the fifth order psi0, psi1 (as quoted in Wang 2021, (5.10), (5.15)).
Integers only. S0, S1 are the double sums; the identities are
   theta4(q) * psi0(q) = - S0(q),     theta4(q) * psi1(q) = S1(q),
with theta4 = (q;q)^2/(q^2;q^2) = 1 + 2 sum (-1)^k q^(k^2), i.e. (-q;q)/(q;q) = 1/theta4.
"""
def S0(N):
    """sum_{n>=1} sum_{j=-n}^{n-1} (-1)^j (1-q^n) q^{n(5n-1)/2 - j(3j+1)/2}"""
    s = [0] * (N + 1)
    n = 1
    while True:
        lo = n * (5 * n - 1) // 2 - max(j * (3 * j + 1) // 2 for j in (-n, n - 1))
        if lo > N: break
        for j in range(-n, n):
            e = n * (5 * n - 1) // 2 - j * (3 * j + 1) // 2
            sg = -1 if j % 2 else 1
            if e <= N: s[e] += sg
            if e + n <= N: s[e + n] -= sg
        n += 1
    return s

def S1(N):
    """sum_{n>=0} sum_{j=-n}^{n} (-1)^j (1-q^{2n+1}) q^{n(5n+3)/2 - j(3j+1)/2}"""
    s = [0] * (N + 1)
    n = 0
    while True:
        lo = n * (5 * n + 3) // 2 - max(j * (3 * j + 1) // 2 for j in (-n, n))
        if lo > N: break
        for j in range(-n, n + 1):
            e = n * (5 * n + 3) // 2 - j * (3 * j + 1) // 2
            sg = -1 if j % 2 else 1
            if e <= N: s[e] += sg
            if e + 2 * n + 1 <= N: s[e + 2 * n + 1] -= sg
        n += 1
    return s
