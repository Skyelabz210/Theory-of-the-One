"""Item 3 control (exact): the cylinder's asymptotic coefficients for the weight w_c = sgn(b)(12/b)(b/7), a = 1 mod 6, b = 1, 13 mod 42,
i.e. F0's cone with the factor (12/a) dropped, at z = 1. Prints, as exact rationals, the cell sums that carry
the 1/eps part (sum w), the two 1/sqrt(eps) parts (sum w B1(x1), sum w B1(x2)) and the constant part (sum w Z0), at periods 84 and 168.
Written after the exact run returned 0 everywhere, to check that the cylinder method is not vacuous. Run: python3 -I item3_control_exact.py"""
from fractions import Fraction
def is_prime(n):
    if n < 2: return False
    i = 2
    while i * i <= n:
        if n % i == 0: return False
        i += 1
    return True
def field(k):
    while True:
        p = 120120 * k + 1
        if is_prime(p): return p
        k += 1
def prim_root_of_order(p, n):
    fac = [q for q in range(2, n + 1) if n % q == 0 and is_prime(q)]
    x = 2
    while True:
        w = pow(x, (p - 1) // n, p)
        if all(pow(w, n // q, p) != 1 for q in fac): return w
        x += 1
def kron12(n):
    r = n % 12
    return 1 if r in (1, 11) else (-1 if r in (5, 7) else 0)
def leg7(n):
    r = n % 7
    return 0 if r == 0 else (1 if r in (1, 2, 4) else -1)
COMP = [({1, 13}, 1, 1), ({5, 19}, -3, -1), ({11, 17}, 9, -1)]   # b classes mod 42, address shift a_j', component sign
PIECES = [((3, 7), (1, 0)), ((3, -7), (1, 0)), ((-3, 7), (-1, 0)), ((-3, -7), (-1, 0))]

def cells(d, j, P_, signed=True):
    """yield (w, n, X1, X2, D) over the points y of the fundamental parallelograms of the four pieces (nonzero weight only);
    the fractional coordinates are x1 = X1/D, x2 = X2/D with D = 7P."""
    bset, aj, _ = COMP[j]
    D = 7 * P_
    for (v1, v2) in PIECES:
        e1 = 1 if v1[0] > 0 else -1; f1 = 1 if v1[1] > 0 else -1; e2 = v2[0]
        for bb in range(1, D):
            b = f1 * bb
            if b % 42 not in bset: continue
            kb = kron12(b); lb = leg7(b)
            if kb == 0 or lb == 0: continue
            t = 3 * e1 * bb                        # x2 = e2 (7a - t) / D
            if e2 > 0:
                amin = -((-t) // 7)                # ceil(t/7)
                amax = (t + D - 1) // 7            # 7a - t <= D - 1
            else:
                amax = t // 7
                amin = -((-(t - D + 1)) // 7)      # 7a - t >= -(D - 1)
            a = amin + ((1 - amin) % 6)
            while a <= amax:
                ka = 1 if CONTROL else kron12(a)
                if ka:
                    X2 = e2 * (7 * a - t)
                    w = (1 if (b > 0 or not signed) else -1) * ka * kb * lb
                    num = 7 * a * a - b * b - 6 * aj
                    yield w, num // 168, bb, X2, D
                a += 6

def Z0N(X1, X2, D, swap=False):
    """8 D^2 Z0 as an integer: Z0 = B1(x1)B1(x2) + (3/4)B2(x2) + (3/2)B2(x1)."""
    u = 2 * (2 * X1 - D) * (2 * X2 - D)
    b2 = 6 * X2 * X2 - 6 * X2 * D + D * D; b1 = 6 * X1 * X1 - 6 * X1 * D + D * D
    return u + (2 * b2 + b1 if swap else b2 + 2 * b1)


def Z0N(X1, X2, D, swap=False):
    """8 D^2 Z0 as an integer: Z0 = B1(x1)B1(x2) + (3/4)B2(x2) + (3/2)B2(x1)."""
    u = 2 * (2 * X1 - D) * (2 * X2 - D)
    b2 = 6 * X2 * X2 - 6 * X2 * D + D * D; b1 = 6 * X1 * X1 - 6 * X1 * D + D * D
    return u + (2 * b2 + b1 if swap else b2 + 2 * b1)


CONTROL = True
for Pd in (84, 168):
    S0 = 0; S1 = Fraction(0); S2 = Fraction(0); Z = Fraction(0)
    for w, n, X1, X2, D in cells(1, 0, Pd):
        S0 += w; S1 += Fraction(w * (2 * X1 - D), 2 * D); S2 += Fraction(w * (2 * X2 - D), 2 * D); Z += Fraction(w * Z0N(X1, X2, D), 8 * D * D)
    print('period %d: sum w = %d ; sum w B1(x1) = %s ; sum w B1(x2) = %s ; sum w Z0 = %s ; sum w / P^2 = %s' % (Pd, S0, S1, S2, Z, Fraction(S0, Pd * Pd)))
CONTROL = False
S0 = 0; Z = Fraction(0)
for w, n, X1, X2, D in cells(1, 0, 84):
    S0 += w; Z += Fraction(w * Z0N(X1, X2, D), 8 * D * D)
print('the real weight (with (12/a)), period 84: sum w = %d ; sum w Z0 = %s' % (S0, Z))
