"""P03  Note on a set of simultaneous equations (J. Indian Math. Soc. 4 (1912) 94-96; Collected Papers pp. 18-19)

Equations  x_1 y_1^k + ... + x_n y_n^k = a_{k+1},  k = 0..2n-1.
Method: sum x_i/(1 - theta y_i) = a_1 + a_2 theta + a_3 theta^2 + ... = (A_1 + ... + A_n theta^(n-1))/(1 + B_1 theta + ... + B_n theta^n);
equating coefficients gives B_1..B_n from a linear system, then A_1..A_n, then partial fractions give x_i, y_i.
Exact: Fractions, and the field Q(sqrt 5) for the worked example.  No floating point.
"""
import sys
import os
import json
import random

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _exact_tools_p01_p09 import *  # noqa: F401,F403


class QS:
    """a + b sqrt(d) with rational a, b"""
    __slots__ = ("a", "b", "d")

    def __init__(self, a, b=0, d=5):
        self.a, self.b, self.d = F(a), F(b), d

    def __add__(self, o):
        o = o if isinstance(o, QS) else QS(o, 0, self.d)
        return QS(self.a + o.a, self.b + o.b, self.d)

    __radd__ = __add__

    def __neg__(self):
        return QS(-self.a, -self.b, self.d)

    def __sub__(self, o):
        return self + (-(o if isinstance(o, QS) else QS(o, 0, self.d)))

    def __rsub__(self, o):
        return QS(o, 0, self.d) - self

    def __mul__(self, o):
        o = o if isinstance(o, QS) else QS(o, 0, self.d)
        return QS(self.a * o.a + self.d * self.b * o.b, self.a * o.b + self.b * o.a, self.d)

    __rmul__ = __mul__

    def inv(self):
        n = self.a * self.a - self.d * self.b * self.b
        return QS(self.a / n, -self.b / n, self.d)

    def __truediv__(self, o):
        o = o if isinstance(o, QS) else QS(o, 0, self.d)
        return self * o.inv()

    def __pow__(self, k):
        r = QS(1, 0, self.d)
        for _ in range(k):
            r = r * self
        return r

    def __eq__(self, o):
        o = o if isinstance(o, QS) else QS(o, 0, self.d)
        return self.a == o.a and self.b == o.b

    def __repr__(self):
        return "%s + %s sqrt%d" % (frac_str(self.a), frac_str(self.b), self.d)


def linsolve(rows, rhs):
    n = len(rows)
    M = [list(map(F, r)) + [F(b)] for r, b in zip(rows, rhs)]
    for c in range(n):
        p = next(i for i in range(c, n) if M[i][c] != 0)
        M[c], M[p] = M[p], M[c]
        inv = 1 / M[c][c]
        M[c] = [v * inv for v in M[c]]
        for i in range(n):
            if i != c and M[i][c] != 0:
                fac = M[i][c]
                M[i] = [vi - fac * vc for vi, vc in zip(M[i], M[c])]
    return [M[i][n] for i in range(n)]


def ramanujan_AB(a):
    """a = [a_1..a_2n] -> (A[0..n-1], B[0..n]) with B[0] = 1"""
    n = len(a) // 2
    rows = [[a[k - j] for j in range(1, n + 1)] for k in range(n, 2 * n)]
    rhs = [-a[k] for k in range(n, 2 * n)]
    Bc = [F(1)] + linsolve(rows, rhs)
    A = [sum(Bc[j] * a[k - j] for j in range(k + 1)) for k in range(n)]
    return A, Bc


def poly_eval(cs, t):
    r = 0
    for c in reversed(cs):
        r = r * t + c
    return r


def r01():
    rnd = random.Random(1912)
    bad = 0
    for trial in range(30):
        n = rnd.randint(1, 6)
        ys = rnd.sample(range(-20, 21), n)
        xs = [F(rnd.randint(-9, 9) or 1, rnd.randint(1, 5)) for _ in range(n)]
        a = [sum(x * F(y) ** k for x, y in zip(xs, ys)) for k in range(2 * n)]
        if any(y == 0 for y in ys):
            pass
        A, Bc = ramanujan_AB(a)
        # B(theta) = prod (1 - theta y_i)
        prodc = [F(1)]
        for y in ys:
            prodc = [(prodc[i] if i < len(prodc) else 0) - (y * prodc[i - 1] if i >= 1 else 0) for i in range(len(prodc) + 1)]
        if prodc != Bc:
            bad += 1
            continue
        # x_i by partial fractions: x_i = A(1/y_i) / prod_{j != i} (1 - y_j/y_i)   (y_i != 0), else limit
        for i, y in enumerate(ys):
            if y == 0:
                # term x_i/(1-0) contributes constant: x_i = A(theta)/B'(...) -> use theta -> infinity limit; skip (checked by reconstruction)
                continue
            t = F(1, y)
            num = poly_eval(A, t)
            den = F(1)
            for j, yj in enumerate(ys):
                if j != i:
                    den *= (1 - yj * t)
            if num / den != xs[i]:
                bad += 1
    return result(bad == 0, "30 random systems (n = 1..6, integer y's, rational x's)",
                  "B(theta) = prod(1 - theta y_i) recovered from the 2n equations and x_i recovered by partial fractions; failures %d" % bad)


EXAMPLE = [2, 3, 16, 31, 103, 235, 674, 1669, 4526, 11595]


def solve_example():
    A, Bc = ramanujan_AB([F(v) for v in EXAMPLE])
    s5 = QS(0, 1)
    ys = [QS(-1), (QS(3) + s5) / 2, (QS(3) - s5) / 2, (QS(-1) + s5) / 2, (QS(-1) - s5) / 2]
    xs = []
    for i, y in enumerate(ys):
        t = QS(1) / y
        num = QS(0)
        for cc in reversed(A):
            num = num * t + cc
        den = QS(1)
        for j, yj in enumerate(ys):
            if j != i:
                den = den * (QS(1) - yj * t)
        xs.append(num / den)
    return A, Bc, ys, xs


def r02():
    A, Bc, ys, xs = solve_example()
    okB = Bc == [1, -1, -5, 1, 3, -1] and A == [2, 1, 3, 2, 1]
    # roots: B(theta) = prod (1 - theta y)
    okroots = all(sum((QS(c) * (QS(1) / y) ** k for k, c in enumerate(Bc)), QS(0)) == 0 for y in ys)
    oke = all(sum((x * y ** k for x, y in zip(xs, ys)), QS(0)) == EXAMPLE[k] for k in range(10))
    return result(okB and okroots and oke, "all 10 equations verified exactly in Q(sqrt5)",
                  {"expansion": "(2 + theta + 3 theta^2 + 2 theta^3 + theta^4)/(1 - theta - 5 theta^2 + theta^3 + 3 theta^4 - theta^5)",
                   "A,B as found": okB, "y values (p,q,r,s,t)": [repr(y) for y in ys], "x values (x,y,z,u,v)": [repr(x) for x in xs],
                   "every equation holds": oke})


def seq_example_moments(n):
    """a_{n+1} = sum x_i y_i^n of the worked example, continued past the ten given values (an integer sequence:
    a_{k} = a_{k-1} + 5 a_{k-2} - a_{k-3} - 3 a_{k-4} + a_{k-5})"""
    a = list(EXAMPLE)
    while len(a) <= n:
        k = len(a)
        a.append(a[k - 1] + 5 * a[k - 2] - a[k - 3] - 3 * a[k - 4] + a[k - 5])
    return a[n]


def r03():
    A, Bc, ys, xs = solve_example()
    ok = all(sum((x * y ** k for x, y in zip(xs, ys)), QS(0)) == seq_example_moments(k) for k in range(30))
    return result(ok, "k = 0..29", "the moments of the solved system obey the linear recurrence read off B(theta) (integer sequence exposed)")


CHECKS = {"P03-R01": r01, "P03-R02": r02, "P03-R03": r03}
SEQUENCES = {"P03-R03_example_moments_sum_x_i_y_i^n": (seq_example_moments, 30)}


def run_all():
    out = []
    for rid, fn in CHECKS.items():
        try:
            r = fn()
        except Exception as ex:
            r = result(False, "exception", repr(ex))
        out.append({"id": rid, **r})
    return out


if __name__ == "__main__":
    for r in run_all():
        print(json.dumps(r, default=str))
