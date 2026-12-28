"""Ramanujan's root-of-unity picture for f(q), tested exactly where possible.

Ramanujan's definition of a mock theta function is about its behaviour as q approaches
every root of unity. For f(q) he gave the case q -> -1. Here we go radially to other
even-order roots zeta (order 2k): q = zeta * e^{-t}, and compute
        f(q) - (-1)^k b(q),   b(q) = (q;q^2)_inf (1 - 2q + 2q^4 - ...),
in complex integer fixed point (Gaussian ints scaled by 10^P, no floats), for shrinking t.

The limiting constant is then compared with an exact element of Z[zeta]
(computed as a residue modulo the cyclotomic polynomial):
        L(zeta) = -4 * sum_{n>=0} (-zeta;zeta)_n^2 zeta^{n+1}
The sum is FINITE: (-zeta;zeta)_n contains the factor 1 + zeta^k = 0 once n >= k.
(This closed form is my identification from the numbers; the theorem of this shape is
Folsom-Ono-Rhoades 2013. It is not in Ramanujan's letter.)
"""
from fixedpoint import FP, rdiv
from math import isqrt


class CFP:
    def __init__(self, P):
        self.F = FP(P)
        self.S = self.F.S

    def mul(self, a, b):
        S = self.S
        return (rdiv(a[0] * b[0] - a[1] * b[1], S), rdiv(a[0] * b[1] + a[1] * b[0], S))

    def div(self, a, b):
        S = self.S
        d = b[0] * b[0] + b[1] * b[1]
        re = rdiv((a[0] * b[0] + a[1] * b[1]) * S, d)
        im = rdiv((a[1] * b[0] - a[0] * b[1]) * S, d)
        return (re, im)

    def add(self, a, b):
        return (a[0] + b[0], a[1] + b[1])

    def small(self, a, tol=10):
        return abs(a[0]) < tol and abs(a[1]) < tol


def zeta_fp(F, m):
    """e^{2 pi i/m} in fixed point via exp of i*2pi/m using power series (ints only)."""
    G = 10 ** 15
    S = F.S * G
    th = F.pi() * G * 2 // m
    # cos and sin series
    c, s = S, 0
    term = S
    n = 0
    re, im = 0, 0
    # e^{i th} = sum (i th)^n / n!
    term_re, term_im = S, 0
    while term_re or term_im:
        re += term_re
        im += term_im
        n += 1
        # multiply by i*th/n
        term_re, term_im = rdiv(-term_im * th, S * n), rdiv(term_re * th, S * n)
    return (re // G, im // G)


def radial(P, m, M):
    C = CFP(P)
    F = C.F
    S = C.S
    z = zeta_fp(F, m)
    r = F.exp(-F.frac(1, M))
    q = (rdiv(z[0] * r, S), rdiv(z[1] * r, S))
    # f(q)
    total, T = (S, 0), (S, 0)
    qn = (S, 0)
    q2n1 = None
    n = 0
    while True:
        n += 1
        q2n1 = q if q2n1 is None else C.mul(C.mul(q2n1, q), q)
        qn = C.mul(qn, q)
        d = (S + qn[0], qn[1])
        T = C.div(C.div(C.mul(T, q2n1), d), d)
        total = C.add(total, T)
        if C.small(T) and C.small(q2n1, 10 ** 3):
            break
    # b(q) = (q;q^2)_inf * theta4(q)
    prod = (S, 0)
    qp = q
    q2 = C.mul(q, q)
    while not C.small(qp):
        prod = C.mul(prod, (S - qp[0], -qp[1]))
        qp = C.mul(qp, q2)
    th = (S, 0)
    qn2, step, sgn = q, C.mul(q, q2), -1   # q^{n^2}: q^1, then times q^{2n+1}
    while not C.small(qn2):
        th = C.add(th, (2 * sgn * qn2[0], 2 * sgn * qn2[1]))
        qn2 = C.mul(qn2, step)
        step = C.mul(step, q2)
        sgn = -sgn
    b = C.mul(prod, th)
    k = m // 2
    sgnk = 1 if k % 2 == 0 else -1
    val = (total[0] - sgnk * b[0], total[1] - sgnk * b[1])
    return F, val


# ---- exact side: polynomials in x modulo the m-th cyclotomic polynomial ----

def cyclotomic(m):
    """integer coefficients of Phi_m(x), lowest degree first"""
    def polydiv(a, b):
        a = a[:]
        out = [0] * (len(a) - len(b) + 1)
        for i in range(len(a) - len(b), -1, -1):
            c = a[i + len(b) - 1] // b[-1]
            out[i] = c
            for j, bj in enumerate(b):
                a[i + j] -= c * bj
        return out
    p = [-1] + [0] * (m - 1) + [1]  # x^m - 1
    for d in range(1, m):
        if m % d == 0:
            p = polydiv(p, cyclotomic(d))
    return p


def pmod(a, phi):
    a = a[:]
    n = len(phi) - 1
    for i in range(len(a) - 1, n - 1, -1):
        c = a[i]
        if c:
            for j in range(n + 1):
                a[i - n + j] -= c * phi[j]
    return (a + [0] * n)[:n]


def pmul(a, b, phi):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return pmod(out, phi)


def L_exact(m):
    """-4 * sum_n (-z;z)_n^2 z^{n+1} as a residue in Z[x]/Phi_m(x)"""
    phi = cyclotomic(m)
    n = len(phi) - 1
    xp = lambda e: pmod([0] * e + [1], phi)
    total = [0] * n
    P = pmod([1], phi)
    for j in range(0, m + 1):
        term = pmul(pmul(P, P, phi), xp(j + 1), phi)
        total = [u + v for u, v in zip(total, term)]
        P = pmul(P, pmod([1] + [0] * (j) + [1], phi), phi)  # times (1 + x^{j+1})
        if not any(P):
            break
    return [-4 * c for c in total], phi


def eval_fp(poly, z, C):
    S = C.S
    acc, zp = (0, 0), (S, 0)
    for c in poly:
        acc = (acc[0] + c * zp[0], acc[1] + c * zp[1])
        zp = C.mul(zp, z)
    return acc


def agree(a, b):
    k = 0
    for x, y in zip(a, b):
        if x != y:
            break
        k += 1
    return a[:k]


def main():
  for m in (2, 4, 6, 8, 10, 12):
      poly, phi = L_exact(m)
      C = CFP(80)
      z = zeta_fp(C.F, m)
      Le = eval_fp(poly, z, C)
      print(f"\n== zeta = e^(2 pi i/{m}), order {m}; exact L(zeta) in Z[x]/Phi_{m}: coeffs {poly}  (Phi_{m} = {phi})")
      print(f"   L(zeta) = {C.F.show(Le[0], 12)} + {C.F.show(Le[1], 12)} i")
      vals = []
      Ms = (16, 64, 256, 1024) if m <= 4 else (16, 64, 256, 1024, 4096)
      for M in Ms:
          outs, raw = [], []
          P0 = 90 + (M // 5 if m == 2 else 0)   # f(q) ~ e^{pi^2/(24t)} near q=-1 needs more digits
          for P in (P0, P0 + 30):
              F, v = radial(P, m, M)
              outs.append((F.show(v[0], 14), F.show(v[1], 14)))
              raw.append((v, F.P))
          re = agree(*[o[0] for o in outs]); im = agree(*[o[1] for o in outs])
          v, P = raw[0]
          vals.append((rdiv(v[0], 10 ** (P - 90)), rdiv(v[1], 10 ** (P - 90))))
          print(f"   t = 1/{M:<4}  f(q) - (-1)^k b(q) = {re} + {im} i", flush=True)
      # Richardson extrapolation in t (ratio 4), exact integer arithmetic on the P=90 values
      F90 = FP(90)
      def rich(seq, p):
          return [((4 ** p) * b[0] - a[0], (4 ** p) * b[1] - a[1]) for a, b in zip(seq, seq[1:])], 4 ** p - 1
      r1, d1 = rich(vals, 1)
      r1 = [(x // d1, y // d1) for x, y in r1]
      r2, d2 = rich(r1, 2)
      r2 = [(x // d2, y // d2) for x, y in r2]
      e = r2[-1]
      print(f"   extrapolated t -> 0 (Richardson, 2 levels): {F90.show(e[0], 8)} + {F90.show(e[1], 8)} i   vs exact {C.F.show(Le[0], 8)} + {C.F.show(Le[1], 8)} i")


if __name__ == '__main__':
    main()
