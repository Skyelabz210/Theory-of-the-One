"""psi1: cone N1 = f282(q^2,q^3,q) + q f282(q^4,q^5,q); Hickerson-Mortenson Thm 0.4 gives
Psi1 = -q^-1 m(q^8,q^30,-1) + q^-3 m(q^2,q^30,-1) - (theta282(q^2,q^3) + q theta282(q^4,q^5)) / (Jbar_{0,30}^2 theta4)."""
import sys; sys.path.insert(0, '.')
from lseries import *
import stageA as SA
T = 200
N1 = SA.N1
chk = N1 - SA.f282(2, 3, T) - L.mono(1, 1, T)*SA.f282(4, 5, T)
print("cone N1 == f282(q^2,q^3,q) + q f282(q^4,q^5,q):", all(x == 0 for x in chk.c))
AL1 = L.mono(-3, 1, T)*mfun(1, 2, 30, -1, 0, T) - L.mono(-1, 1, T)*mfun(1, 8, 30, -1, 0, T)
print("Appell-Lerch part of Psi1 has only odd powers:", all(AL1.coef(k) == 0 for k in range(-4, T-10) if k % 2 == 0))
D1 = SA.Psi1 - AL1
print("Psi1 - AL1 (theta part):", D1.intlist(-4, 30))
