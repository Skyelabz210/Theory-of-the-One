"""Generalized Dedekind eta quotients (Robins 1994), exact rational arithmetic only.
eta_{d,g}(tau) = q^{d P2(g/d)/2} prod_{m == g (d)} (1-q^m) prod_{m == -g (d)} (1-q^m),  0 < g < d;  eta_{d,0} := eta(d tau)^2.
P2(t) = {t}^2 - {t} + 1/6.
A quotient f = prod eta_{d,g}^{r} is stored as {(d,g): r} with g in 0..d//2 (g = d/2 allowed: then the two products coincide).
Robins: f is a modular function on Gamma1(N) when  sum d P2(g/d) r == 0 (mod 2)  and  sum (N/d) P2(0) r == 0 (mod 2).
Order at the cusp a/c (gcd(a,c)=1), in the local variable of Gamma1(N):  width(a/c) * sum r * gcd(d,c)^2/(2d) * P2(a g / gcd(d,c)).
"""
from fractions import Fraction as Fr
from math import gcd
def frac(t): return t - (t.numerator // t.denominator)
def P2(t): t = frac(Fr(t)); return t*t - t + Fr(1, 6)
def weight(f): return Fr(sum(r for (d, g), r in f.items() if g == 0), 1)   # eta_{d,0} = eta^2 has weight 1
def q_order(f): return sum(Fr(d, 2)*P2(Fr(g, d))*r for (d, g), r in f.items())
def robins(f, N):
    s1 = sum(d*P2(Fr(g, d))*r for (d, g), r in f.items())
    s2 = sum(Fr(N, d)*P2(0)*r for (d, g), r in f.items())
    return s1.denominator == 1 and s1.numerator % 2 == 0 and s2.denominator == 1 and s2.numerator % 2 == 0
def cusps_gamma1(N):
    """Representatives a/c of the cusps of Gamma1(N), with their widths. (a,c) ~ +-(a + j c, c) mod N."""
    seen = set(); reps = []
    for c in range(0, N):
        for a in range(0, N):
            if gcd(gcd(a, c), N) != 1: continue
            key = None
            orb = set()
            for s in (1, -1):
                for j in range(N):
                    orb.add(((s*(a + j*c)) % N, (s*c) % N))
            k = min(orb)
            if k in seen: continue
            seen.add(k)
            # lift to coprime integers (a0, c0) with these residues
            c0 = c if c else N
            a0 = a
            while gcd(a0, c0) != 1: a0 += N
            # width: least h > 0 with gamma = [[1 - a c h, a^2 h], [-c^2 h, 1 + a c h]] in +-Gamma1(N)
            h = 1
            while True:
                A, B, C, D = 1 - a0*c0*h, a0*a0*h, -c0*c0*h, 1 + a0*c0*h
                if C % N == 0 and ((A % N == 1 % N and D % N == 1 % N) or (A % N == (-1) % N and D % N == (-1) % N)): break
                h += 1
            reps.append((a0, c0, h))
    return reps
def order_at(f, a, c, h):
    return h * sum(r * Fr(gcd(d, c)**2, 2*d) * P2(Fr(a*g, gcd(d, c))) for (d, g), r in f.items())
def mul(f, g, s=1):
    o = dict(f)
    for k, r in g.items(): o[k] = o.get(k, 0) + s*r
    return {k: r for k, r in o.items() if r}
def eta_plain(d, r): return {(d, 0): Fr(r, 2)}   # eta(d tau)^r  (fractional r/2 on eta_{d,0}; weight r/2)
def series(f, n):
    """q-expansion of prod parts (without the q^{order} prefactor), length n, exact ints. Needs integral exponents on products."""
    s = [0]*n; s[0] = 1
    def mulfac(m, pw):
        for _ in range(abs(pw)):
            if pw > 0:
                for i in range(n-1, m-1, -1): s[i] -= s[i-m]
            else:
                for i in range(m, n): s[i] += s[i-m]
    for (d, g), r in f.items():
        if g == 0:
            pw = r*2
            assert pw.denominator == 1; pw = int(pw)
            m = d
            while m < n: mulfac(m, pw); m += d
        else:
            assert Fr(r).denominator == 1; pw = int(r)
            gs = {g % d, (-g) % d}
            if g*2 == d: gs = {g}; pw_eff = 2*pw   # eta_{d,d/2}: both products are the same set m == d/2 (d)
            else: pw_eff = pw
            for res in gs:
                m = res
                while m < n: mulfac(m, pw_eff); m += d
    return s
