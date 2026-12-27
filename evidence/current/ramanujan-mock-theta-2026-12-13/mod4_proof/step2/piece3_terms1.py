"""psi1 A-half pieces:  q G1(q^2) = Y1(q) - E(q^2)/rho(q^2) - U5[q^-1 F(q^2)],  F = Theta_m + P + 4 E_CG."""
import sys; sys.path.insert(0, '.')
from pf import PF, poch, jfun, to_geneta
from theta13 import theta13
from piece3_terms import theta_m, Pterm, Eterm, sub, J
def Y1_terms():
    Jb = jfun(-1, 0, 30); th4 = jfun(1, 1, 2); den = Jb * th4
    return [PF(1, 0) * t / den for t in theta13(1, 2, 1, 3, 2)] + [PF(1, 1) * t / den for t in theta13(1, 4, 1, 5, 2)]
def Erho_inv2():
    E = J(2, 3) * J(3, 2) * J(5, 1) * J(1, -4) * J(6, -1)
    rho = poch(5, 1) * poch(5, 4) * poch(5, 2, -1) * poch(5, 3, -1)
    return PF(-1, 0) * sub(E / rho, 2)
def A1_terms(): return Y1_terms() + [Erho_inv2()]
def B1_terms(): return [PF(1, -1) * sub(t, 2) for t in theta_m()] + [PF(1, -1) * sub(Pterm(), 2), PF(4, -1) * sub(Eterm(), 2)]
if __name__ == "__main__":
    for name, L_ in (("A1", A1_terms()), ("B1", B1_terms())):
        print(name, len(L_), "offsets", set(to_geneta(t)[1] for t in L_))
