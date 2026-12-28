"""Residue structure in Ramanujan's coefficients (my observations, not his results).

Part 1: congruences his own identities force (each is a one-line consequence of a letter
        identity; we confirm them coefficient by coefficient).
Part 2: a blind scan over the Safe Basis primes {2,3,5,7,11,13}: for each function and each
        progression A n + B (A <= 60), does every coefficient a(A n + B), n up to depth,
        vanish mod ell? Reported only when the progression has >= 30 terms, the
        coefficients are not all exactly zero, and no smaller A dividing it already explains it.
Integers only.
"""
import sys
from qseries import *
from mock import *

N = int(sys.argv[1]) if len(sys.argv) > 1 else 2000


def cmp_mod(a, b, m, start=0):
    bad = [i for i in range(start, len(a)) if (a[i] - b[i]) % m]
    return len(a) - start - len(bad), len(a) - start, bad[:5]


print(f"== Part 1: congruences forced by the letter's identities (q^0..q^{N})")
f, ch = f3(N), chi3(N)
p = inv_poch_inf(1, 1, N)
g, n_, b = cmp_mod(f, p, 2)
print(f"a_f(n) = p(n) mod 2 (partition numbers): {g}/{n_} coefficients agree")
e1, e2 = euler(N, 1), euler(N, 2)
target = mul(mul(mul(e1, e1), e1), inverse(mul(e2, e2)))  # (q;q)^3/(q^2;q^2)^2 = theta4(q)/(-q;q)_inf
g, n_, b = cmp_mod(f, target, 4)
print(f"a_f(n) = coeff of (q;q)^3/(q^2;q^2)^2 mod 4 (from f + 4psi(-q) = theta4/(-q;q)): {g}/{n_}")
g, n_, b = cmp_mod(f, ch, 3)
print(f"a_f(n) = a_chi(n) mod 3 (from 4chi - f = 3*...): {g}/{n_}")
g, n_, b = cmp_mod(f0(N), G_RR(N), 2)
print(f"a_f0(n) = coeff of Rogers-Ramanujan G(q) mod 2 (from 2phi(-q^2) - f(q) = theta4 G): {g}/{n_}")
g, n_, b = cmp_mod(f1(N), H_RR(N), 2)
print(f"a_f1(n) = coeff of Rogers-Ramanujan H(q) mod 2 (from the recovered group-2 theta relation): {g}/{n_}")
g, n_, b = cmp_mod(chi0(N), neg_q(phi0(N)), 2)
print(f"a_chi0(n) = a_phi0(n) mod 2 (from phi(-q) + chi(q) = 2F(q)): {g}/{n_}")

print(f"\n== Part 2: blind scan, Safe Basis primes, progressions A n + B with A <= 60, depth q^{N}")
fams = {"f (3rd)": f, "phi (3rd)": phi3(N), "psi (3rd)": psi3(N), "chi (3rd)": ch,
        "omega (Watson)": omega3(N), "nu (Watson)": nu3(N),
        "f0": f0(N), "f1": f1(N), "phi0": phi0(N), "phi1": phi1(N), "psi0": psi0(N), "psi1": psi1(N),
        "chi0": chi0(N), "chi1": chi1(N), "F0": F0(N), "F1": F1(N),
        "7th (i)": F7_0(N), "7th (ii)": F7_1(N), "7th (iii)": F7_2(N)}
print("  mod 2 first: how many coefficients are odd (a thin set means the series is a lacunary,")
print("  theta-like series mod 2, and every progression avoiding that set is trivially 0 mod 2)")
for name, a in fams.items():
    odd = [i for i in range(N + 1) if a[i] % 2]
    print(f"  {name:>14}: {len(odd):>5} odd coefficients of {N+1}; first ones at q^{odd[:10]}")
print("\n  odd Safe Basis primes 3, 5, 7, 11, 13:")
found = []
for name, a in fams.items():
    for ell in (3, 5, 7, 11, 13):
        hits = {}
        for A in range(1, 61):
            for B in range(A):
                idx = list(range(B, N + 1, A))
                if len(idx) < 30:
                    continue
                vals = [a[i] for i in idx]
                if all(v == 0 for v in vals):
                    continue
                if all(v % ell == 0 for v in vals):
                    if any(A % A2 == 0 and B % A2 == B2 for (A2, B2) in hits):
                        continue
                    hits[(A, B)] = len(idx)
        for (A, B), cnt in hits.items():
            found.append((name, ell, A, B, cnt))
            print(f"  {name:>14}: a({A}n+{B}) = 0 mod {ell}   for all {cnt} terms to q^{N}")
if not found:
    print("  none")
