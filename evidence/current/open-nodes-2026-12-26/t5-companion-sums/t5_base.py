"""t5_base.py -- node T5 helpers.  Everything named baseline_ieee754_* is the labelled floating-point cross-check
(mpmath, arbitrary-precision binary floats); every number it prints is a 'baseline (IEEE 754)' number.
Exact parts (cyclotomic field of the root, rational coefficients) are in the Field class of mt_fields.py.
Usage: import t5_base as B  (after sys.path.insert(0, '<this folder>'))."""
import sys
from fractions import Fraction as Fr
from math import gcd
import mpmath as mp

# ----------------------------------------------------------------------------------------------- baseline (IEEE 754)
def baseline_ieee754_unit(num, den):
    """e(num/den) = exp(2 pi i num/den) as an mpmath complex."""
    return mp.expjpi(mp.mpf(2) * mp.mpf(num) / mp.mpf(den))


def baseline_ieee754_g(x, Q, dps=None):
    """g(x;Q) = sum_{n>=0} Q^(n(n+1)) / ((x;Q)_(n+1) (Q/x;Q)_(n+1)), summed until terms are negligible."""
    eps = mp.mpf(10) ** (-(dps or mp.mp.dps) - 5)
    Qn = mp.mpf(1)          # Q^n
    term = 1 / ((1 - x) * (1 - Q / x))
    tot = term
    n = 0
    small = 0
    Qn = Q ** 0
    while True:
        n += 1
        Qn = Qn * Q
        term = term * Qn * Qn / ((1 - x * Qn) * (1 - Qn * Q / x))
        tot += term
        if abs(term) < eps * max(1, abs(tot)):
            small += 1
            if small > 6 and n > 10:
                break
        else:
            small = 0
        if n > 400000:
            raise RuntimeError('g did not converge')
    return tot, n


def baseline_ieee754_C(x, Q, dps=None):
    """crank product C(x;Q) = (Q;Q)_inf / ((xQ;Q)_inf (Q/x;Q)_inf); numerator and denominator are multiplied up separately, one division at the end."""
    eps = mp.mpf(10) ** (-(dps or mp.mp.dps) - 5)
    jmax = int(mp.log(eps) / mp.log(abs(Q))) + 6
    num = mp.mpc(1)
    den = mp.mpc(1)
    xi = 1 / x
    Qj = mp.mpc(1)
    for j in range(1, jmax + 1):
        Qj = Qj * Q
        num = num * (1 - Qj)
        den = den * ((1 - x * Qj) * (1 - Qj * xi))
    return num / den


def baseline_ieee754_prod(expo, q, dps=None):
    """prod_{n>=1} (1 - q^n)^e(n), e periodic with the listed period (e(1) first); exponents of size 1 or 2 only."""
    eps = mp.mpf(10) ** (-(dps or mp.mp.dps) - 5)
    per = len(expo)
    nmax = int(mp.log(eps) / mp.log(abs(q))) + 6
    num = mp.mpc(1)
    den = mp.mpc(1)
    qn = mp.mpc(1)
    for n in range(1, nmax + 1):
        qn = qn * q
        e = expo[(n - 1) % per]
        if e:
            f = 1 - qn
            if e > 0:
                num = num * f
                if e > 1:
                    num = num * f
            else:
                den = den * f
                if e < -1:
                    den = den * f
    return num / den


def baseline_ieee754_U(w, eta):
    """U(w;eta) = sum_{n>=0} eta^(n+1) prod_{j=1..n} (1 - w eta^j)(1 - eta^j/w), summed until a factor is (numerically) 0."""
    tot = mp.mpc(0)
    prod = mp.mpc(1)
    n = 0
    while True:
        if n:
            f = (1 - w * eta ** n) * (1 - eta ** n / w)
            prod = prod * f
            if abs(f) < mp.mpf(10) ** (-(mp.mp.dps // 2)):
                return tot, n
        tot += eta ** (n + 1) * prod
        n += 1
        if n > 5000:
            return None, n


def for_phase(h, K, a, m):
    """FOR phase e(-a_w^2 h' K / b^2) for w = e(h a/K) = e(a_w/b) (reduced) and eta = e(h m/K) = e(h_eta/K), h h' = -1 mod K.
    Returns (Fraction exponent mod 1 or None when w = 1, a_w, b)."""
    u = (h * a) % K
    if u == 0:
        return None, 0, 1
    g0 = gcd(u, K)
    b, aw = K // g0, u // g0
    heta = (h * m) % K
    hp = (-pow(heta, -1, K)) % K
    ex = -Fr(aw * aw * hp * K, b * b)          # the phase is e(-a^2 h' K / b^2): the minus sign belongs in the exponent
    return ex - (ex.numerator // ex.denominator), aw, b
