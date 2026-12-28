"""Step 3, the finite checks that finish the proof of the product formula for W (exact integers only).
Setting: O = Z[sqrt15] (maximal order), eps0 = 4 + sqrt15 (fundamental unit, norm +1), class number 2.
Every cone term gives alpha = u + v sqrt15 with N(alpha) = 6M; alpha = (3+sqrt15) beta, N(beta) = -M,
beta coprime to 30. F(alpha) = (12/v)(-4/u) lam(u)  [lam(u) = +1 for u = 1,2 mod 5, -1 for u = 3,4 mod 5].
g(beta) := F((3+sqrt15) beta) depends on beta mod 60. G = (O/60O)^*.
 (1) F agrees with the selection bit on every cone residue, psi0 and psi1             (ray_character.py (A)(B))
 (2) F invariant under -1, eps0, conjugation                                            (ray_character.py (C))
 (3) S = {beta in G : N(beta) = 1 mod 60} is a subgroup of index 2 (N(G) = {1, 49}); g is a homomorphism S -> {+-1}
 (4) on the other coset S' = {N = 49}: g(b0 s) = g(b0) g(s) for all b0 in S', s in S  (so g = c * chi on S' for any
     extension chi of g|S to G; psi1 uses S', psi0 uses S)
 (5) h(pi) := g(conj(pi) / pi) is a function of N(pi) mod 60 on G: h = +1 on N = 1, h = -1 on N = 49, i.e. h(pi) = (N(pi)/5)
 (6) r_7 := g(7 / (8 + sqrt15)) = -1 = (7/5)    [(8+sqrt15) generates P7^2, P7 a prime above 7, non-principal]
"""
MOD = 60
from math import gcd
def mul(x, y): return ((x[0]*y[0] + 15*x[1]*y[1]) % MOD, (x[0]*y[1] + x[1]*y[0]) % MOD)
def nrm(x): return (x[0]*x[0] - 15*x[1]*x[1]) % MOD
def conj(x): return (x[0], (-x[1]) % MOD)
G = [(a, b) for a in range(MOD) for b in range(MOD) if gcd(nrm((a, b)), 30) == 1]
inv = {}
for x in G:
    for y in G:
        if mul(x, y) == (1, 0): inv[x] = y; break
def kron_m4(u): return 0 if u % 2 == 0 else (1 if u % 4 == 1 else -1)
def kron12(v): return {1: 1, 11: 1, 5: -1, 7: -1}[v % 12]
def lam(u): return {1: 1, 2: 1, 3: -1, 4: -1}[u % 5]
def F(al): u, v = al; return kron12(v) * kron_m4(u) * lam(u)
def g(b): return F(mul((3, 1), b))
out = []
norms = sorted(set(nrm(x) for x in G)); out.append(f"|G| = {len(G)}, N(G) mod 60 = {norms}")
S = [x for x in G if nrm(x) == 1]; S2 = [x for x in G if nrm(x) == 49]
out.append(f"|S| = {len(S)}, |S'| = {len(S2)}")
b3 = sum(1 for x in S for y in S if g(mul(x, y)) != g(x) * g(y))
out.append(f"(3) g hom on S: violations {b3} of {len(S)**2}; g(1) = {g((1,0))}")
b4 = sum(1 for b0 in S2 for s in S if g(mul(b0, s)) != g(b0) * g(s))
out.append(f"(4) g(b0 s) = g(b0) g(s), b0 in S', s in S: violations {b4} of {len(S2)*len(S)}")
def leg5(n): return {1: 1, 4: 1, 2: -1, 3: -1}[n % 5]
b5 = [(x, nrm(x)) for x in G if g(mul(conj(x), inv[x])) != leg5(nrm(x))]
out.append(f"(5) h(pi) = g(conj(pi)/pi) = (N(pi)/5) on all of G: violations {len(b5)} of {len(G)}")
gam7 = (8, 1); assert (64 - 15) == 49
x7 = mul((7, 0), inv[gam7]); out.append(f"(6) r_7 = g(7/(8+sqrt15)) = {g(x7)}  (N = {nrm(x7)} mod 60, in S)")
# also: no element of norm +-7, +-2, +-3 in O (so P7, P2, P3 are non-principal): squares mod 5 are 0, 1, 4
out.append("    P7, P2, P3 non-principal: a^2 - 15 b^2 = +-7, +-2, +-3 has no solution mod 5 (a^2 in {0,1,4})")
print("\n".join(out)); open("step3_proof_out.txt", "w").write("\n".join(out) + "\n")
