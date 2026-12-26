"""Ramanujan, Appendix II of the 1927 Collected Papers: further extracts from his letters to Hardy
(the 12 Jan 1920 'mock theta' letter). Exact integer coefficient checks of each stated relation.

Every q-series is an exact integer coefficient list up to q^N (N = 1000 by default); truncating a q-series
at a declared order is the exact coefficient list, nothing is rounded. Stdlib only, no floating point.
Third order: f, phi, psi, chi. Fifth order, first family: f0, phi0, psi0, chi0, F0; second family: f1, phi1, psi1, chi1, F1
(these labels are Watson's later names for the two lists in the letter; the letter itself calls both lists f, phi, psi, chi, F).
"""
import json

N_DEFAULT = 1000


class PS:
    def __init__(self, N):
        self.N = N

    def one(self):
        a = [0] * (self.N + 1); a[0] = 1; return a

    def zero(self):
        return [0] * (self.N + 1)

    def m1(self, a, k, s):          # * (1 + s q^k)
        b = a[:]
        for i in range(self.N, k - 1, -1):
            b[i] += s * a[i - k]
        return b

    def d1(self, a, k, s):          # / (1 + s q^k)
        b = a[:]
        for i in range(k, self.N + 1):
            b[i] -= s * b[i - k]
        return b

    def add(self, a, b, s=1):
        return [x + s * y for x, y in zip(a, b)]

    def scal(self, a, c):
        return [c * x for x in a]

    def shift(self, a, e):
        b = [0] * (self.N + 1)
        if e >= 0:
            for i in range(self.N + 1 - e):
                b[i + e] = a[i]
        else:
            for i in range(-e, self.N + 1):
                b[i + e] = a[i]
        return b

    def negq(self, a):
        return [x if i % 2 == 0 else -x for i, x in enumerate(a)]

    def sub(self, a, m):            # q -> q^m
        b = [0] * (self.N + 1)
        for i in range(self.N // m + 1):
            b[i * m] = a[i]
        return b

    def mul(self, a, b):
        N = self.N; c = [0] * (N + 1)
        nzb = [(j, y) for j, y in enumerate(b) if y]
        for i, x in enumerate(a):
            if x:
                for j, y in nzb:
                    if i + j > N:
                        break
                    c[i + j] += x * y
        return c

    def prod_div(self, a, ks):      # a / prod (1 - q^k)
        for k in ks:
            a = self.d1(a, k, -1)
        return a

    def prod_mul(self, a, ks, s=-1):
        for k in ks:
            a = self.m1(a, k, s)
        return a


# ------------------------------------------------------------------ third order
def third_f(P):        # 1 + q/(1+q)^2 + q^4/((1+q)^2(1+q^2)^2) + ...
    tot = P.zero(); t = P.one(); n = 0
    while n * n <= P.N:
        tot = P.add(tot, P.shift(t, n * n)); n += 1
        t = P.d1(P.d1(t, n, 1), n, 1)
    return tot


def third_phi(P):      # 1 + q/(1+q^2) + q^4/((1+q^2)(1+q^4)) + ...
    tot = P.zero(); t = P.one(); n = 0
    while n * n <= P.N:
        tot = P.add(tot, P.shift(t, n * n)); n += 1
        t = P.d1(t, 2 * n, 1)
    return tot


def third_psi(P):      # q/(1-q) + q^4/((1-q)(1-q^3)) + q^9/((1-q)(1-q^3)(1-q^5)) + ...
    tot = P.zero(); t = P.one(); n = 1
    while n * n <= P.N:
        t = P.d1(t, 2 * n - 1, -1)
        tot = P.add(tot, P.shift(t, n * n)); n += 1
    return tot


def third_chi(P):      # 1 + q/(1-q+q^2) + q^4/((1-q+q^2)(1-q^2+q^4)) + ...;  1-x+x^2 = (1+x^3)/(1+x)
    tot = P.zero(); t = P.one(); n = 0
    while n * n <= P.N:
        tot = P.add(tot, P.shift(t, n * n)); n += 1
        t = P.d1(P.m1(t, n, 1), 3 * n, 1)
    return tot


def theta4(P, m=1):    # sum_{n in Z} (-1)^n q^{m n^2}
    a = P.zero(); n = 0
    while m * n * n <= P.N:
        a[m * n * n] += 1 if n == 0 else 2 * (-1) ** n
        n += 1
    return a


# ------------------------------------------------------------------ fifth order, first family
def f0(P):     # 1 + q/(1+q) + q^4/((1+q)(1+q^2)) + ...
    tot = P.zero(); t = P.one(); n = 0
    while n * n <= P.N:
        tot = P.add(tot, P.shift(t, n * n)); n += 1; t = P.d1(t, n, 1)
    return tot


def phi0(P):   # 1 + q(1+q) + q^4(1+q)(1+q^3) + q^9(1+q)(1+q^3)(1+q^5) + ...
    tot = P.zero(); t = P.one(); n = 0
    while n * n <= P.N:
        tot = P.add(tot, P.shift(t, n * n)); t = P.m1(t, 2 * n + 1, 1); n += 1
    return tot


def psi0(P):   # q + q^3(1+q) + q^6(1+q)(1+q^2) + q^10(1+q)(1+q^2)(1+q^3) + ...
    tot = P.zero(); t = P.one(); n = 1
    while n * (n + 1) // 2 <= P.N:
        tot = P.add(tot, P.shift(t, n * (n + 1) // 2)); t = P.m1(t, n, 1); n += 1
    return tot


def chi0(P):   # 1 + q/(1-q^2) + q^2/((1-q^3)(1-q^4)) + q^3/((1-q^4)(1-q^5)(1-q^6)) + ...
    tot = P.zero(); t = P.one(); n = 0   # t_n = 1/(q^{n+1};q)_n
    while n <= P.N:
        tot = P.add(tot, P.shift(t, n))
        # t_{n+1} = t_n (1-q^{n+1}) / ((1-q^{2n+1})(1-q^{2n+2}))
        t = P.m1(t, n + 1, -1)
        t = P.d1(P.d1(t, 2 * n + 1, -1), 2 * n + 2, -1)
        n += 1
    return tot


def F0(P):     # 1 + q^2/(1-q) + q^8/((1-q)(1-q^3)) + ...
    tot = P.zero(); t = P.one(); n = 0
    while 2 * n * n <= P.N:
        tot = P.add(tot, P.shift(t, 2 * n * n)); t = P.d1(t, 2 * n + 1, -1); n += 1
    return tot


# ------------------------------------------------------------------ fifth order, second family
def f1(P):     # 1 + q^2/(1+q) + q^6/((1+q)(1+q^2)) + q^12/((1+q)(1+q^2)(1+q^3)) + ...
    tot = P.zero(); t = P.one(); n = 0
    while n * (n + 1) <= P.N:
        tot = P.add(tot, P.shift(t, n * (n + 1))); n += 1; t = P.d1(t, n, 1)
    return tot


def phi1(P):   # q + q^4(1+q) + q^9(1+q)(1+q^3) + ...
    tot = P.zero(); t = P.one(); n = 0
    while (n + 1) ** 2 <= P.N:
        tot = P.add(tot, P.shift(t, (n + 1) ** 2)); t = P.m1(t, 2 * n + 1, 1); n += 1
    return tot


def psi1(P):   # 1 + q(1+q) + q^3(1+q)(1+q^2) + q^6(1+q)(1+q^2)(1+q^3) + ...
    tot = P.zero(); t = P.one(); n = 0
    while n * (n + 1) // 2 <= P.N:
        tot = P.add(tot, P.shift(t, n * (n + 1) // 2)); n += 1; t = P.m1(t, n, 1)
    return tot


def chi1(P):   # 1/(1-q) + q/((1-q^2)(1-q^3)) + q^2/((1-q^3)(1-q^4)(1-q^5)) + ...
    tot = P.zero(); t = P.d1(P.one(), 1, -1); n = 0   # t_n = 1/(q^{n+1};q)_{n+1}
    while n <= P.N:
        tot = P.add(tot, P.shift(t, n))
        t = P.m1(t, n + 1, -1)
        t = P.d1(P.d1(t, 2 * n + 2, -1), 2 * n + 3, -1)
        n += 1
    return tot


def F1(P):     # 1/(1-q) + q^4/((1-q)(1-q^3)) + q^12/((1-q)(1-q^3)(1-q^5)) + ...
    tot = P.zero(); t = P.d1(P.one(), 1, -1); n = 0
    while 2 * n * (n + 1) <= P.N:
        tot = P.add(tot, P.shift(t, 2 * n * (n + 1))); n += 1; t = P.d1(t, 2 * n + 1, -1)
    return tot


def psiR(P, m=1):      # Ramanujan's psi: sum q^{m n(n+1)/2}... here sum_{n>=0} q^{m n(n+1)}  (1+q^2+q^6+q^12+... for m=1)
    a = P.zero(); n = 0
    while m * n * (n + 1) <= P.N:
        a[m * n * (n + 1)] += 1; n += 1
    return a


def res(holds, tested, detail):
    return {"holds": bool(holds), "tested": tested, "detail": detail}


_cache = {}
def series(name, N=N_DEFAULT):
    key = (name, N)
    if key not in _cache:
        P = PS(N)
        _cache[key] = {"f": third_f, "phi": third_phi, "psi": third_psi, "chi": third_chi,
                       "f0": f0, "phi0": phi0, "psi0": psi0, "chi0": chi0, "F0": F0,
                       "f1": f1, "phi1": phi1, "psi1": psi1, "chi1": chi1, "F1": F1}[name](P)
    return _cache[key]


def first_diff(a, b):
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i
    return None


# ======================================================================
def r04(N=N_DEFAULT):
    """2 phi(-q) - f(q) = f(q) + 4 psi(-q) = theta4(0,q) / prod (1+q^n)"""
    P = PS(N)
    f, ph, ps = series("f", N), series("phi", N), series("psi", N)
    A = P.add(P.scal(P.negq(ph), 2), f, -1)
    B = P.add(f, P.scal(P.negq(ps), 4))
    C = theta4(P)
    for n in range(1, N + 1):
        C = P.d1(C, n, 1)
    ok = A == B == C
    return res(ok, "coefficients q^0..q^%d" % N, "first differences A/B: %s, B/C: %s; head %s" % (first_diff(A, B), first_diff(B, C), A[:12]))


def r05(N=N_DEFAULT):
    """4 chi(q) - f(q) = 3 theta4(0,q^3)^2 / prod (1-q^n)"""
    P = PS(N)
    f, ch = series("f", N), series("chi", N)
    A = P.add(P.scal(ch, 4), f, -1)
    t = theta4(P, 3)
    C = P.scal(P.prod_div(P.mul(t, t), range(1, N + 1)), 3)
    return res(A == C, "coefficients q^0..q^%d" % N, "first difference: %s; head %s" % (first_diff(A, C), A[:12]))


def r07(N=N_DEFAULT):
    """phi(-q) + chi(q) = 2 F(q)   (fifth order, first family)"""
    P = PS(N)
    A = P.add(P.negq(series("phi0", N)), series("chi0", N))
    B = P.scal(series("F0", N), 2)
    return res(A == B, "coefficients q^0..q^%d" % N, "first difference: %s; head %s" % (first_diff(A, B), B[:12]))


def r08(N=N_DEFAULT):
    """f(-q) + 2F(q^2) - 2 = phi(-q^2) + psi(-q) = 2 phi(-q^2) - f(q) = (1-2q+2q^4-2q^9+...)/((1-q)(1-q^4)(1-q^6)(1-q^9)...)"""
    P = PS(N)
    f, ph, ps, Fq = series("f0", N), series("phi0", N), series("psi0", N), series("F0", N)
    A = P.add(P.add(P.negq(f), P.scal(P.sub(Fq, 2), 2)), P.scal(P.one(), -2))
    B = P.add(P.sub(P.negq(ph), 2), P.negq(ps))
    C = P.add(P.scal(P.sub(P.negq(ph), 2), 2), f, -1)
    D = P.prod_div(theta4(P), [n for n in range(1, N + 1) if n % 5 in (1, 4)])
    ok = A == B == C == D
    return res(ok, "coefficients q^0..q^%d" % N,
               "first differences A/B %s, B/C %s, C/D %s; numerator theta4(0,q)=1-2q+2q^4-...; head %s"
               % (first_diff(A, B), first_diff(B, C), first_diff(C, D), A[:12]))


def r09(N=N_DEFAULT):
    """psi(q) - F(q^2) + 1 = q (1+q^2+q^6+q^12+...)/((1-q^8)(1-q^12)(1-q^28)(1-q^32)...)"""
    P = PS(N)
    A = P.add(P.add(series("psi0", N), P.sub(series("F0", N), 2), -1), P.one())
    B = P.prod_div(P.shift(psiR(P), 1), [n for n in range(1, N + 1) if n % 20 in (8, 12)])
    return res(A == B, "coefficients q^0..q^%d" % N, "first difference: %s; head %s" % (first_diff(A, B), A[:14]))


def r11a(N=N_DEFAULT):
    """second family, 'similar relations': chi(q) - q^{-1} phi(-q) = 2F(q)"""
    P = PS(N)
    A = P.add(series("chi1", N), P.shift(P.negq(series("phi1", N)), -1), -1)
    B = P.scal(series("F1", N), 2)
    M = N - 1
    return res(A[:M] == B[:M], "coefficients q^0..q^%d" % (M - 1), "first difference: %s; head %s" % (first_diff(A[:M], B[:M]), B[:12]))


def r11b(N=N_DEFAULT):
    """f(-q) - 2qF(q^2) = q^{-1}phi(-q^2) + psi(-q) = f(q) + 2q^{-1}phi(-q^2) = 2psi(-q) - f(q) = theta4(0,q)/prod_{n = +-2 mod 5}(1-q^n)"""
    P = PS(N)
    f, ph, ps, Fq = series("f1", N), series("phi1", N), series("psi1", N), series("F1", N)
    phm = P.shift(P.sub(P.negq(ph), 2), -1)               # q^{-1} phi(-q^2)
    A = P.add(P.negq(f), P.scal(P.shift(P.sub(Fq, 2), 1), 2), -1)
    B = P.add(phm, P.negq(ps))
    C = P.add(f, P.scal(phm, 2))
    E = P.add(P.scal(P.negq(ps), 2), f, -1)
    D = P.prod_div(theta4(P), [n for n in range(1, N + 1) if n % 5 in (2, 3)])
    M = N - 1
    ok = A[:M] == B[:M] == C[:M] == D[:M] == E[:M]
    return res(ok, "coefficients q^0..q^%d" % (M - 1), "first differences %s; head %s" % ([first_diff(X[:M], D[:M]) for X in (A, B, C, E)], D[:12]))


def r11c(N=N_DEFAULT):
    """psi(q) - qF(q^2) = (1+q^2+q^6+q^12+...)/((1-q^4)(1-q^16)(1-q^24)(1-q^36)...)"""
    P = PS(N)
    A = P.add(series("psi1", N), P.shift(P.sub(series("F1", N), 2), 1), -1)
    B = P.prod_div(psiR(P), [n for n in range(1, N + 1) if n % 20 in (4, 16)])
    return res(A == B, "coefficients q^0..q^%d" % N, "first difference: %s; head %s" % (first_diff(A, B), A[:14]))


CHECKS = {
    "APP2-R04": r04, "APP2-R05": r05, "APP2-R07": r07, "APP2-R08": r08, "APP2-R09": r09,
    "APP2-R11a": r11a, "APP2-R11b": r11b, "APP2-R11c": r11c,
}


def _seq(name):
    def g(n):
        N = max(n, 300)
        N = 300 if N <= 300 else 1000 if N <= 1000 else N
        return series(name, N)[n]
    return g


SEQUENCES = {
    "APP2-R02": (_seq("f"), 200),
    "APP2-R03-phi": (_seq("phi"), 200),
    "APP2-R03-psi": (_seq("psi"), 200),
    "APP2-R03-chi": (_seq("chi"), 200),
    "APP2-R06-f0": (_seq("f0"), 200),
    "APP2-R06-phi0": (_seq("phi0"), 200),
    "APP2-R06-psi0": (_seq("psi0"), 200),
    "APP2-R06-chi0": (_seq("chi0"), 200),
    "APP2-R06-F0": (_seq("F0"), 200),
    "APP2-R10-f1": (_seq("f1"), 200),
    "APP2-R10-phi1": (_seq("phi1"), 200),
    "APP2-R10-psi1": (_seq("psi1"), 200),
    "APP2-R10-chi1": (_seq("chi1"), 200),
    "APP2-R10-F1": (_seq("F1"), 200),
}

if __name__ == "__main__":
    import sys
    out = []
    for rid, fn in CHECKS.items():
        try:
            r = fn()
        except Exception as ex:
            r = {"holds": False, "tested": "exception", "detail": repr(ex)}
        r = {"id": rid, **r}
        out.append(r)
        print(json.dumps(r))
        sys.stdout.flush()
    if len(sys.argv) > 1:
        with open(sys.argv[1], "w") as fh:
            json.dump(out, fh, indent=1)
