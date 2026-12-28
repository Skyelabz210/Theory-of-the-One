"""Step 3 proof, finite part. Exact integers only.
O = Z[sqrt15]; elements a + b sqrt15 kept mod 60 as pairs (a, b).
psi0: cone term (n, j, branch) -> u = 30n - 3 (branch q^Q) / 30n + 3 (branch q^(Q+n)), v = 6j + 1, u^2 - 15 v^2 = 6M, M = 60m - 1.
psi1: u = 30n + 9 (branch q^Q) / 30n + 21 (branch q^(Q+2n+1)),           v = 6j + 1, M = 60m + 11.
sel bit (from three_steps.py): psi0: j == n (mod 2);  psi1: (branch 0 and j != n) or (branch 1 and j == n).
Checks, all over finite residue sets:
 (A) sel bit is a function of (u mod 60, v mod 12) on the cone residues  -> gives F on cone reps
 (B) a formula Fx(alpha mod 60) agrees with +1/-1 = sel/not sel on every cone residue
 (C) Fx is invariant under alpha -> -alpha, (4+sqrt15) alpha, conj(alpha) on its whole domain mod 60
 (D) with alpha = (3+sqrt15) beta, Fx(alpha) = c * chi(beta) for a quadratic character chi of (O/60O)^*
 (E) chi on rational integers p coprime to 30 with (60/p) = 1 equals (p/5) = eps(p)
"""
import itertools
MOD = 60
def mul(x, y): return ((x[0]*y[0] + 15*x[1]*y[1]) % MOD, (x[0]*y[1] + x[1]*y[0]) % MOD)
def nrm(x): return (x[0]*x[0] - 15*x[1]*x[1])
from math import gcd
G = [(a, b) for a in range(MOD) for b in range(MOD) if gcd(nrm((a, b)) % MOD, 30) == 1]
print("|G| =", len(G))
Gset = set(G)
# quadratic characters of G: basis of G/G^2
sq = set(mul(x, x) for x in G)
def closure(gens):
    H = {(1, 0)}; frontier = [(1, 0)]
    while frontier:
        new = []
        for h in frontier:
            for g in gens:
                z = mul(h, g)
                if z not in H: H.add(z); new.append(z)
        frontier = new
    return H
basis = []; H = closure(list(sq))
for x in G:
    if x not in H:
        basis.append(x); H = closure(list(sq) + basis)
print("rank of G/G^2 =", len(basis), " basis", basis)
# coordinates of each g in G/G^2: precompute by enumerating products of basis subsets times squares
coord = {}
sqH = closure(list(sq))
for bits in itertools.product((0, 1), repeat=len(basis)):
    rep = (1, 0)
    for bt, x in zip(bits, basis):
        if bt: rep = mul(rep, x)
    for s in sqH: coord[mul(rep, s)] = bits
assert len(coord) == len(G)
chars = list(itertools.product((0, 1), repeat=len(basis)))
def chi(ch, x): return -1 if sum(a*b for a, b in zip(ch, coord[x])) % 2 else 1

def leg(a, p):
    a %= p
    if a == 0: return 0
    return 1 if pow(a, (p-1)//2, p) == 1 else -1
def kron_m4(u): return 0 if u % 2 == 0 else (1 if u % 4 == 1 else -1)
def kron12(v):   # (12/v) for v odd, coprime to 3: = (3/v) * (4/v) = (3/|v|) Jacobi with sign rule
    v %= 12
    return {1: 1, 11: 1, 5: -1, 7: -1}[v]
def lam(u): return {1: 1, 2: 1, 3: -1, 4: -1}.get(u % 5, 0)   # psi0 uses u = 2,3 mod 5; psi1 uses u = 1,4 mod 5
def F0(al): u, v = al; return kron12(v) * kron_m4(u) * lam(u)

EPS = (4, 1)
def report(name, cone_res, Fx, target_norm):
    # (A),(B)
    clash = {}
    for (u, v), s in cone_res.items():
        if Fx((u % 60, v % 60)) != s: return print(name, "(B) FAILS at", (u, v))
    print(name, "(A)(B): formula matches the sel bit on all", len(cone_res), "cone residues (u mod 60, v mod 12)")
    # domain of Fx: alpha = (3+sqrt15) beta, beta in G, N(beta) == target_norm mod 60
    dom_beta = [b for b in G if nrm(b) % 60 == target_norm % 60]
    dom = [mul((3, 1), b) for b in dom_beta]
    for al in dom:
        for img in (((-al[0]) % 60, (-al[1]) % 60), mul(EPS, al), (al[0], (-al[1]) % 60)):
            if Fx(img) != Fx(al): return print(name, "(C) FAILS at", al, img)
    print(name, "(C): invariant under -1, 4+sqrt15, conjugation on all", len(dom), "domain residues")
    hits = []
    for ch in chars:
        vals = set(Fx(mul((3, 1), b)) * chi(ch, b) for b in dom_beta)
        if len(vals) == 1: hits.append((ch, vals.pop()))
    print(name, "(D): quadratic characters chi with F = c*chi on the domain:", len(hits))
    for ch, c in hits[:4]:
        bad = []
        for p in range(7, 60):
            if gcd(p, 30) == 1 and leg(15, p) in (1,) or False: pass
        # (E) on every residue a mod 60 coprime to 30 with (60/a) = 1, i.e. (15/a) = 1 via (3/a)(5/a)
        ok = True; tab = []
        for a in range(1, 60):
            if gcd(a, 30) != 1: continue
            # split residues: (60/p) = (15/p) for odd p; (15/p) = (p/3)(p/5) * (-1)^((p-1)/2) ... compute by quadratic reciprocity
            s15 = (leg(a, 3) * leg(a, 5) * (1 if a % 4 == 1 else -1))
            if s15 != 1: continue
            x = chi(ch, (a, 0)); e = leg(a, 5)
            tab.append((a, x, e)); ok = ok and (x == e)
        print(name, "(E) chi on split residues a mod 60 vs (a/5):", "agree" if ok else "DIFFER", tab, " c =", c,
              " chi(-1) =", chi(ch, (59, 0)), " chi(eps) =", chi(ch, EPS))

def cone_residues(which, NMAX=400):
    res = {}
    for n in range(0 if which else 1, NMAX):
        js = range(-n, n) if which == 0 else range(-n, n+1)
        for j in js:
            for br in (0, 1):
                if which == 0: u = 30*n - 3 if br == 0 else 30*n + 3; sel = (j - n) % 2 == 0
                else: u = 30*n + 9 if br == 0 else 30*n + 21; sel = ((j - n) % 2 != 0) if br == 0 else ((j - n) % 2 == 0)
                v = 6*j + 1
                key = (u % 60, v % 12)
                s = 1 if sel else -1
                if key in res and res[key] != s: raise SystemExit(f"(A) fails: sel not a function of residues at {key}")
                res[key] = s
    return res
r0 = cone_residues(0); print("psi0 cone residues (u mod 60, v mod 12) -> sel:", r0)
report("psi0", r0, F0, 1)     # N(beta) = -M = 1 mod 60
r1 = cone_residues(1); print("psi1 cone residues (u mod 60, v mod 12) -> sel:", r1)
# search a psi1 formula among products  (12/v)^a (-4/u)^b lam(u)^c (u mod 60 class sign)...: try the psi0 formula times simple factors
cands = {
 "F0": F0,
 "-F0": lambda al: -F0(al),
 "F0*(-4/v)": lambda al: F0(al) * kron_m4(al[1]),
 "-F0*(-4/v)": lambda al: -F0(al) * kron_m4(al[1]),
}
for nm, f in cands.items():
    if all(f((u % 60, v % 60)) == s for (u, v), s in r1.items()):
        print("psi1 formula found:", nm); report("psi1 [" + nm + "]", r1, f, 49)   # N(beta) = -M = 49 mod 60; break
else:
    print("psi1: none of the simple candidates fits; table above")
