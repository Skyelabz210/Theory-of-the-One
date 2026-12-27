"""Check every identity Ramanujan stated (letter of 12 Jan 1920 + lost-notebook mock theta
conjectures) coefficient by coefficient, in exact integers, to depth N.

Run:  python3 check_identities.py [N]
"""
import sys
import json
from qseries import *
from mock import *

N = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
results = []


def report(name, lhs, rhs, source):
    m = first_mismatch(lhs, rhs)
    ok = m is None
    results.append({"identity": name, "source": source, "depth": N,
                    "coefficients_checked": N + 1,
                    "coefficients_matching": (N + 1) if ok else m,
                    "holds": ok})
    print(f"[{'HOLDS' if ok else 'FAILS at q^%d' % m}] {name}  (q^0..q^{N}, {N+1} coefficients)  -- {source}")
    return ok


print(f"depth N = {N}")
f, ph, ps, ch = f3(N), phi3(N), psi3(N), chi3(N)
th4 = theta4(N)

# ---- third order, the letter ----
rhsA = mul(th4, inv_poch_inf(1, 1, N, +1))           # (1-2q+2q^4-...)/((1+q)(1+q^2)...)
report("2phi(-q) - f(q) = f(q) + 4psi(-q)",
       sub(scal(2, neg_q(ph)), f), add(f, scal(4, neg_q(ps))), "letter 1920")
report("2phi(-q) - f(q) = (1-2q+2q^4-...)/((1+q)(1+q^2)(1+q^3)...)",
       sub(scal(2, neg_q(ph)), f), rhsA, "letter 1920")
th4_3 = dilate(th4, 3)
sq = mul(th4_3, th4_3)
over_euler = mul(sq, inv_poch_inf(1, 1, N, -1))
report("4chi(q) - f(q) = 3 (1-2q^3+2q^12-...)^2/((1-q)(1-q^2)...)",
       sub(scal(4, ch), f), scal(3, over_euler), "letter 1920 (factor 3: see notes)")
report("[control] 4chi(q) - f(q) = (1-2q^3+2q^12-...)^2/((1-q)(1-q^2)...)  (no factor 3)",
       sub(scal(4, ch), f), over_euler, "control: the reading without the 3")

# ---- fifth order, first group, the letter ----
F0_, f0_, ph0, ps0, ch0 = F0(N), f0(N), phi0(N), psi0(N), chi0(N)
report("phi(-q) + chi(q) = 2F(q)", add(neg_q(ph0), ch0), scal(2, F0_), "letter 1920, 5th order group 1")
lhs = sub(add(neg_q(f0_), scal(2, dilate(F0_, 2))), scal(2, one(N)))
report("f(-q) + 2F(q^2) - 2 = phi(-q^2) + psi(-q)", lhs,
       add(dilate(neg_q(ph0), 2), neg_q(ps0)), "letter 1920, 5th order group 1")
report("2phi(-q^2) - f(q) = (1-2q+2q^4-...)/((1-q)(1-q^4)(1-q^6)(1-q^9)...)",
       sub(scal(2, dilate(neg_q(ph0), 2)), f0_), mul(th4, G_RR(N)), "letter 1920, 5th order group 1")
rhs = shift(mul(dilate(psi_R(N), 2), dilate(H_RR(N), 4)), 1)
report("psi(q) - F(q^2) + 1 = q(1+q^2+q^6+q^12+...)/((1-q^8)(1-q^12)(1-q^28)(1-q^32)...)",
       add(sub(ps0, dilate(F0_, 2)), one(N)), rhs, "letter 1920, 5th order group 1")

# ---- 5th order group 1: a further relation the coefficients force (not written in the letter) ----
report("[recovered] f(q) = phi(-q^2) - psi(-q)   (group 1)", f0_, sub(dilate(neg_q(ph0), 2), neg_q(ps0)),
       "recovered from coefficients (discover_relations.py)")

# ---- 5th order group 2: the letter says 'similar relations as above' and writes none ----
# series that get divided by q are built two terms deeper and cut back to q^N afterwards,
# so the q^N coefficient is not lost to the shift (a truncation artefact, not the identity)
N2 = N + 2
cut = lambda s: s[:N + 1]
f1_, ph1, ps1, ch1, F1_ = [cut(g(N2)) for g in (f1, phi1, psi1, chi1, F1)]
ph1_deep = phi1(N2)
qinv_ph1_neg = cut(shift(neg_q(ph1_deep), -1))            # q^-1 phi1(-q)
qinv_ph1_neg_sq = cut(shift(dilate(neg_q(ph1_deep), 2), -1))  # q^-1 phi1(-q^2)
report("[recovered] chi1(q) = 2F1(q) + q^-1 phi1(-q)      (analogue of phi(-q)+chi(q)=2F(q))",
       ch1, add(scal(2, F1_), qinv_ph1_neg), "recovered from coefficients")
report("[recovered] f1(-q) - 2q F1(q^2) = q^-1 phi1(-q^2) + psi1(-q)   (analogue of f(-q)+2F(q^2)-2 = phi(-q^2)+psi(-q))",
       sub(neg_q(f1_), scal(2, shift(dilate(F1_, 2), 1))), add(qinv_ph1_neg_sq, neg_q(ps1)),
       "recovered from coefficients")
report("[recovered] q^-1 phi1(-q^2) + psi1(-q) = (1-2q+2q^4-...)/((1-q^2)(1-q^3)(1-q^7)(1-q^8)...)   (analogue of the theta relation)",
       add(qinv_ph1_neg_sq, neg_q(ps1)), mul(th4, H_RR(N)), "recovered from coefficients")
report("[recovered] psi1(q) - q F1(q^2) = (1+q^2+q^6+q^12+...)/((1-q^4)(1-q^16)(1-q^24)(1-q^36)...)   (analogue of psi(q)-F(q^2)+1 = ...)",
       sub(ps1, shift(dilate(F1_, 2), 1)), mul(dilate(psi_R(N), 2), dilate(G_RR(N), 4)), "recovered from coefficients")
report("[recovered] f1(q) = psi1(-q) - q^-1 phi1(-q^2)   (group 2)", f1_, sub(neg_q(ps1), qinv_ph1_neg_sq),
       "recovered from coefficients")

# ---- letter opening examples ----
report("(A) 1 + q/(1-q)^2 + q^4/((1-q)^2(1-q^2)^2) + ... = 1/((1-q)(1-q^2)...)",
       ex_A(N), inv_poch_inf(1, 1, N, -1), "letter opening example (A)")
report("(B) 1 + q/(1-q) + q^4/((1-q)(1-q^2)) + ... = 1/((1-q)(1-q^4)(1-q^6)(1-q^9)...)",
       ex_B(N), G_RR(N), "letter opening example (B), Rogers-Ramanujan")

# ---- lost notebook: the two core mock theta conjectures (Andrews-Garvan form) ----
th4_5 = dilate(th4, 5)
report("f0(q) = -2q^2 M(1/5,q^10) + theta4(q^5) G(q)",
       f0_, add(scal(-2, shift(M10(N, 1), 2)), mul(th4_5, G_RR(N))), "lost notebook (Andrews-Garvan 1989 statement)")
report("f1(q) = -2q^3 M(2/5,q^10) + theta4(q^5) H(q)",
       f1_, add(scal(-2, shift(M10(N, 2), 3)), mul(th4_5, H_RR(N))), "lost notebook (Andrews-Garvan 1989 statement)")

# ---- Watson's third order (not Ramanujan's letter), one relation ----
om, nu = omega3(N), nu3(N)
q4 = euler(N, 4)
q2inv2 = inverse(mul(euler(N, 2), euler(N, 2)))
report("[Watson] nu(-q) = q omega(q^2) + (q^4;q^4)^3/(q^2;q^2)^2",
       neg_q(nu), add(shift(dilate(om, 2), 1), mul(mul(mul(q4, q4), q4), q2inv2)), "Watson 1936 (his addition)")

json.dump(results, open(f"results_identities_N{N}.json", "w"), indent=1)
