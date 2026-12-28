"""Identify R = U_{5,r}(E24) / Psi-part (weight 1) exactly in the span of binary theta series (exact rational solve)."""
import sys; sys.path.insert(0, '.')
from fractions import Fraction as Fr
exec(open('stageB2.py').read().split("for name, Psi, par, r in")[0])
def theta_form(a, b, c, n):
    s = [0]*n; X = 1
    while True:
        if 4*a*c - b*b <= 0: raise ValueError
        # bound: Q(x,y) >= (D/(4c)) x^2 ... brute
        X += 1
        if X > 80: break
    for x in range(-80, 81):
        for y in range(-80, 81):
            v = a*x*x + b*x*y + c*y*y
            if v < n: s[v] += 1
    return s
def reduced_forms(D):   # D < 0
    out = []
    a = 1
    while 3*a*a <= -D:
        for b in range(-a+1, a+1):
            if (b*b - D) % (4*a) == 0:
                c = (b*b - D)//(4*a)
                if c >= a and not (b < 0 and (a == c)):
                    out.append((a, b, c))
        a += 1
    return out
n = 120
basis = {}
for D in (-3, -4, -7, -8, -11, -12, -15, -16, -19, -20, -24, -27, -28, -35, -36, -40, -48, -51, -52, -55, -56, -60, -75, -80, -84, -100, -120, -135, -140, -180, -195, -240, -255, -300, -360, -375, -420, -435, -480, -540, -600, -900):
    for f in reduced_forms(D):
        th = theta_form(*f, n)
        basis[f"Q{f}"] = th
names = list(basis)
def solve(target):
    # least: Gaussian elimination over Q for target in span of columns
    cols = [basis[k] for k in names]
    rows = n
    M = [[Fr(cols[j][i]) for j in range(len(cols))] + [Fr(target[i])] for i in range(rows)]
    piv = []; r = 0
    for cidx in range(len(cols)):
        p = next((i for i in range(r, rows) if M[i][cidx] != 0), None)
        if p is None: continue
        M[r], M[p] = M[p], M[r]
        inv = 1 / M[r][cidx]; M[r] = [x*inv for x in M[r]]
        for i in range(rows):
            if i != r and M[i][cidx] != 0:
                f = M[i][cidx]; M[i] = [x - f*y for x, y in zip(M[i], M[r])]
        piv.append(cidx); r += 1
    if any(M[i][-1] != 0 for i in range(r, rows)): return None
    return {names[c]: M[i][-1] for i, c in enumerate(piv) if M[i][-1] != 0}
for name, Psi, par, r in (("psi0 odd m", Psi0, 1, 2), ("psi1 even m", Psi1, 0, 0)):
    P = [int(Psi.coef(2*k+par)) for k in range(K+1)]
    U = [E24[5*k+r] for k in range(K+1)]
    ratio = [Fr(0)]*(K+1)
    for i in range(K+1):
        ratio[i] = (Fr(U[i]) - sum(ratio[j]*P[i-j] for j in range(i))) / P[0]
    print(name, "R =", [int(x) for x in ratio[:40]])
    sol = solve(ratio[:n]); print("   in span of binary theta series:", sol)
