"""Look for a closed form of Ye (even part of the psi0 theta part, at q^(1/2)) in terms of E and rho (level 30)."""
import sys; sys.path.insert(0, '.')
from fractions import Fraction as Fr
from lseries import L
from piece1_defs import build
from pf import series, neg_q
K = int(sys.argv[1]) if len(sys.argv) > 1 else 80
Y, Tt, sg = build(0)
ye = {}
for t in Y:
    for tt in (t, neg_q(t)):
        s = series(tt, 2*K + 10)
        for i, x in enumerate(s):
            k = int(tt.e) + i
            if k <= 2*K and x and k % 2 == 0: ye[k//2] = ye.get(k//2, 0) + Fr(x, 2)
Ye = L(0, [ye.get(k - 1, 0) for k in range(K + 1)], K)   # this is q * Ye
print("negative-index entries:", {k: v for k, v in ye.items() if v and k < 0})
def prod(fac, T):   # fac: list of (step, res, power): prod_{n == res mod step, n>0} (1-q^n)^power
    s = [Fr(0)]*(T+1); s[0] = Fr(1)
    for (st, res, p) in fac:
        n = res if res > 0 else st
        while n <= T:
            for _ in range(abs(p)):
                if p > 0:
                    for i in range(T, n-1, -1): s[i] -= s[i-n]
                else:
                    for i in range(n, T+1): s[i] += s[i-n]
            n += st
    return L(0, s, T)
def J(d, p=1): return [(d, d, p)]
E = prod(J(2,3)+J(3,2)+J(5,1)+J(1,-4)+J(6,-1), K)
rho = prod([(5,1,1),(5,4,1),(5,2,-1),(5,3,-1)], K)
f = Ye * E.inv() * 2
rows = []
basis = []
R = [L(0,[1],K)]
ri = rho.inv()
for i in range(1, 9): R.append(R[-1]*rho)
Rn = [L(0,[1],K)]
for i in range(1, 9): Rn.append(Rn[-1]*ri)
cands = {('rho', i): R[i] for i in range(9)}
cands.update({('rho', -i): Rn[i] for i in range(1, 9)})
for sh in (1, 2, 3):
    for i in range(-8, 9):
        base = R[i] if i >= 0 else Rn[-i]
        cands[('q%d rho' % sh, i)] = L.mono(sh, 1, K) * base
keys = list(cands)
# solve f = sum c_k cand_k exactly on coefficients 0..K (Gaussian elimination over Q)
n = len(keys); M = [[cands[k].coef(e) for k in keys] + [f.coef(e)] for e in range(K + 1)]
piv = []; r = 0
for c in range(n):
    p = next((i for i in range(r, len(M)) if M[i][c] != 0), None)
    if p is None: continue
    M[r], M[p] = M[p], M[r]
    inv = Fr(1) / M[r][c]
    M[r] = [x*inv for x in M[r]]
    for i in range(len(M)):
        if i != r and M[i][c] != 0:
            fac = M[i][c]; M[i] = [a - fac*b for a, b in zip(M[i], M[r])]
    piv.append(c); r += 1
cons = all(all(x == 0 for x in row[:-1]) <= (row[-1] == 0) for row in M[r:])
consistent = all(row[-1] == 0 for row in M[r:])
print("rank", r, "of", n, "unknowns; equations", K + 1, "; consistent:", consistent)
if consistent:
    sol = {keys[c]: M[i][-1] for i, c in enumerate(piv) if M[i][-1] != 0}
    print("2 Ye / E =", sol)
from prodexp import prod_exponents, period
c, b = prod_exponents([2*Ye.coef(k) for k in range(K + 1)], K)
print("q*2Ye = ", c, "* prod (1-q^n)^-b_n, b =", [int(x) if x.denominator == 1 else x for x in b[:64]], "period", period(b))
