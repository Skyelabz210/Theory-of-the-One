import sys; sys.path.insert(0, '.')
from lseries import *
T = 200
def cone_partner(which, T):
    S = [0]*(T+1); n = 1 if which == 0 else 0
    while True:
        js = range(-n, n) if which == 0 else range(-n, n+1)
        base = n*(5*n-1)//2 if which == 0 else n*(5*n+3)//2
        sh = n if which == 0 else 2*n+1
        if min(base - j*(3*j+1)//2 for j in js) > T: break
        sn = 1 if n % 2 == 0 else -1
        for j in js:
            e = base - j*(3*j+1)//2
            if e <= T: S[e] += sn
            if e + sh <= T: S[e+sh] += (-sn if which == 0 else sn)
        n += 1
    return L(0, S, T)
th4 = jfun(1, 1, 2, T)          # j(q; q^2) = theta4
N0 = cone_partner(0, T); N1 = cone_partner(1, T)
Psi0 = N0 / th4; Psi1 = N1 / th4
# f_{2,8,2} check of the cone:  N0 = -q^2 f(q^5,q^6,q) - q f(q^8,q^3,q)
def f282(ax, ay, T):
    d = {}
    for a in range(-200, 201):
        for b in range(-200, 201):
            if (a >= 0) != (b >= 0): continue
            e = a*a - a + 8*a*b + b*b - b + ax*a + ay*b
            if e > T: continue
            sg = 1 if a >= 0 else -1
            d[e] = d.get(e, 0) + sg * (-1)**((a+b) % 2)
    lo = min(d); return L(lo, [d.get(e, 0) for e in range(lo, T+1)], T)
chk = N0 + L.mono(2, 1, T)*f282(5, 6, T) + L.mono(1, 1, T)*f282(8, 3, T)
print("cone == -q^2 f282(q^5,q^6,q) - q f282(q^8,q^3,q):", all(x == 0 for x in chk.c))
AL0 = mfun(1, 14, 30, -1, 0, T) - L.mono(-2, 1, T) * mfun(1, 4, 30, -1, 0, T)
D0 = Psi0 - AL0
print("Psi0 - AL0:", D0.intlist(-2, 40))
print("theta4*(Psi0 - AL0):", (th4*D0).intlist(-2, 60))
