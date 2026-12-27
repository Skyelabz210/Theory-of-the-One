"""PF (product) forms of every piece of the psi0 A-half identity
   G(q^2) = Ye(q^2) - U5[ F(q^2) ],  Ye(q^2) = Y0(q) + q E(q^2) rho(q^2),  F = Theta_m + P + 4 E_CG,
Theta_m = theta part of H-M Theorem 2.5 for m(q, q^3, q) at n = 5, z' = -1:
   -(J15^3 / (J1 j(-1;q^75) j(-q^35;q^15))) sum_{r<5} (-1)^r q^{3C(r,2)+2r} j(-q^{36+3r};q^15) j(-q^{15r+5};q^75) / j(q^{3r+1};q^15)."""
import sys; sys.path.insert(0, '.')
from fractions import Fraction as Fr
from pf import PF, poch, jfun, series, to_geneta
from theta13 import theta13
def C2(n): return n*(n-1)//2
def J(d, p=1): return poch(d, d, p)
def theta_m():
    pre = PF(-1, 0) * J(15, 3) / (J(1) * jfun(-1, 0, 75) * jfun(-1, 35, 15))
    out = []
    for r in range(5):
        t = PF((-1)**r, 3*C2(r) + 2*r) * jfun(-1, 36 + 3*r, 15) * jfun(-1, 15*r + 5, 75) / jfun(1, 3*r + 1, 15)
        out.append(pre * t)
    return out
def Pterm(): return PF(1, 1) * J(6, 6) * J(2, -2) * J(3, -3)
def Eterm(): return PF(1, 1) * J(1, 2) * J(4, 8) * J(6, 2) * J(2, -10) * J(3, -1)
def sub(pf, k):   # q -> q^k
    return PF(pf.c, pf.e * k, {(v*k, u*k): p for (v, u), p in pf.fac.items()})
def Y0_terms():
    Jb = jfun(-1, 0, 30); th4 = jfun(1, 1, 2); den = Jb * th4
    return [PF(-1, 2) * t / den for t in theta13(1, 5, 1, 6, 2)] + [PF(-1, 1) * t / den for t in theta13(1, 8, 1, 3, 2)]
def Erho2():
    E = J(2, 3) * J(3, 2) * J(5, 1) * J(1, -4) * J(6, -1)
    rho = poch(5, 1) * poch(5, 4) * poch(5, 2, -1) * poch(5, 3, -1)
    return PF(1, 1) * sub(E * rho, 2)
def A_terms(): return Y0_terms() + [Erho2()]                          # Ye(q^2)
def B_terms():                                                          # F(q^2)
    return [sub(t, 2) for t in theta_m()] + [sub(Pterm(), 2), PF(4, 0) * sub(Eterm(), 2)]
if __name__ == "__main__":
    from hm35 import hm35
    T = 150
    al, th = hm35(1, 1, 3, 1, 1, -1, 0, 5, T)
    tot = {}
    for t in theta_m():
        s = series(t, T + 40)
        for i, x in enumerate(s):
            k = int(t.e) + i
            if k <= T and x: tot[k] = tot.get(k, 0) + x
    print("Theta_m product form == H-M Theorem 2.5 theta part through q^%d:" % T, all(th.coef(k) == tot.get(k, 0) for k in range(-20, T + 1)))
    for name, L_ in (("A (Ye(q^2))", A_terms()), ("B (F(q^2))", B_terms())):
        offs = set(); bad = 0
        for t in L_:
            g, s = to_geneta(t)
            if g is None: bad += 1; continue
            offs.add(s)
        print(name, ": terms", len(L_), "unpaired", bad, "q-offsets", offs)
