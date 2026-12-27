"""Theta parts of Psi0 and Psi1 (Hickerson-Mortenson Thm 0.4, a=c=2, b=8) and the closed-form targets, as PF terms.
psi0: odd part:  Y0(q) - Y0(-q) = -2 q E(q^2) rho(q^2),   Y0 = (q^2 th(q^5,q^6) + q th(q^8,q^3)) / (Jbar^2 theta4)
psi1: even part: Y1(q) + Y1(-q) =  2 E(q^2) / rho(q^2),   Y1 = -(th(q^2,q^3) + q th(q^4,q^5)) / (Jbar^2 theta4)
E = J2^3 J3^2 J5 / (J1^4 J6),  rho = (q,q^4;q^5)/(q^2,q^3;q^5)."""
import sys; sys.path.insert(0, '.')
from pf import PF, poch, jfun
from theta282 import theta282
def build(which):
    Jb = jfun(-1, 0, 30); th4 = jfun(1, 1, 2)
    den = Jb * Jb * th4
    if which == 0:
        Y = [PF(1, 2) * t / den for t in theta282(1, 5, 1, 6)] + [PF(1, 1) * t / den for t in theta282(1, 8, 1, 3)]
        T = PF(-2, 1) * poch(4, 4, 3) * poch(6, 6, 2) * poch(10, 10, 1) * poch(2, 2, -4) * poch(12, 12, -1) \
            * poch(10, 2) * poch(10, 8) * poch(10, 4, -1) * poch(10, 6, -1)
        sign = -1          # Y(q) + sign*Y(-q)
    else:
        Y = [PF(-1, 0) * t / den for t in theta282(1, 2, 1, 3)] + [PF(-1, 1) * t / den for t in theta282(1, 4, 1, 5)]
        T = PF(2, 0) * poch(4, 4, 3) * poch(6, 6, 2) * poch(10, 10, 1) * poch(2, 2, -4) * poch(12, 12, -1) \
            * poch(10, 2, -1) * poch(10, 8, -1) * poch(10, 4) * poch(10, 6)
        sign = 1
    return Y, T, sign
