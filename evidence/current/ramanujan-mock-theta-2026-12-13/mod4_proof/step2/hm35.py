"""Hickerson-Mortenson Theorem 2.5 (numbered 3.5 in some citations) (n-dissection of m(x,q,z)) as exact series, base Q = q^B:
m(x,Q,z) = sum_{r<n} Q^{-C(r+1,2)} (-x)^r m(-Q^{C(n,2)-nr} (-x)^n, Q^{n^2}, z')
  + z' J_n^3 / (j(xz;Q) j(z';Q^{n^2})) * sum_{r<n} Q^{C(r,2)} (-xz)^r j(-Q^{C(n,2)+r}(-x)^n z z'; Q^n) j(Q^{nr} z^n / z'; Q^{n^2})
        / ( j(-Q^{C(n,2)} (-x)^n z'; Q^{n^2}) j(Q^r z; Q^n) ),   J_n = (Q^n;Q^n).
x = sx q^a, z = sz q^c, z' = szp q^cp (signs +-1). Returns the Appell-Lerch terms (as data) and the theta part (series)."""
import sys; sys.path.insert(0, '.')
from lseries import L, jfun, mfun
def C2(n): return n*(n-1)//2
def hm35(sx, a, B, sz, c, szp, cp, n, T):
    al = []
    for r in range(n):
        pre_s = (-sx)**r; pre_e = -B*C2(r+1) + a*r
        arg_s = -((-sx)**n); arg_e = B*(C2(n) - n*r) + a*n
        al.append((pre_s, pre_e, arg_s, arg_e, B*n*n, szp, cp))
    TT = 2*T + 400
    Jn = jfun(1, 0, 1, TT) if False else None
    from lseries import L as LL
    # J_n^3 = (Q^n;Q^n)^3 = j(Q^n... ) use eta series via jfun: j(q^k;q^{2k}) no; compute directly
    def poch(v, Tm):
        s = [0]*(Tm+1); s[0] = 1
        m = v
        while m <= Tm:
            for i in range(Tm, m-1, -1): s[i] -= s[i-m]
            m += v
        return LL(0, s, Tm)
    J = poch(B*n, TT)
    pref = LL.mono(cp, szp, TT) * J * J * J / (jfun(sx*sz, a+c, B, TT) * jfun(szp, cp, B*n*n, TT))
    tot = LL(0, [0], TT)
    xn_s = (-sx)**n; xn_e = a*n
    for r in range(n):
        t = LL.mono(B*C2(r) + (a+c)*r, (-sx*sz)**r, TT)
        t = t * jfun(-xn_s*sz*szp, B*(C2(n)+r) + xn_e + c + cp, B*n, TT)
        t = t * jfun(sz**n * szp, B*n*r + c*n - cp, B*n*n, TT)
        t = t / (jfun(-xn_s*szp, B*C2(n) + xn_e + cp, B*n, TT) * jfun(sz, B*r + c, B*n, TT))
        tot = tot + t
    th = pref * tot
    return al, L(th.lo, th.c[:T - th.lo + 1], T) if th.lo <= T else th
def al_series(al, T):
    s = L(0, [0], T)
    for (ps, pe, as_, ae, BB, szp, cp) in al:
        s = s + L.mono(pe, ps, T) * mfun(as_, ae, BB, szp, cp, T)
    return s
if __name__ == "__main__":
    T = 150
    for (sx, a, B, sz, c, szp, cp, n) in [(1, 14, 30, -1, 0, -1, 0, 2), (1, 4, 30, -1, 0, -1, 0, 2), (-1, 1, 4, 1, 2, -1, 0, 3), (1, 1, 4, 1, 2, -1, 0, 5)]:
        al, th = hm35(sx, a, B, sz, c, szp, cp, n, T)
        lhs = mfun(sx, a, B, sz, c, T)
        rhs = al_series(al, T) + th
        print("Thm 3.5 check x=%+dq^%d base q^%d z=%+dq^%d z'=%+dq^%d n=%d:" % (sx, a, B, sz, c, szp, cp, n),
              all(lhs.coef(k) == rhs.coef(k) for k in range(-200, T - 60)))
