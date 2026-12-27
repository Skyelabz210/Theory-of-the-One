"""Small, dependency-free exact reference for CRAM generalized inverses and Ramanujan cascade coordinates."""
from fractions import Fraction
from math import comb, gcd, isqrt, lcm


class NoSolution(ValueError):
    pass


def generalized_inverse(multiplier, anchor, difference):
    """Return (K mod A/g, A/g, g), or refuse; g=gcd(multiplier, anchor)."""
    if any(isinstance(x, bool) or not isinstance(x, int)
           for x in (multiplier, anchor, difference)) or anchor <= 0:
        raise ValueError("expected integer M,B and positive integer A")
    g = gcd(multiplier, anchor)
    if difference % g:
        raise NoSolution("gcd(M,A) does not divide the observed difference")
    modulus = anchor // g
    if modulus == 1:
        return 0, 1, g
    m, b = multiplier // g, difference // g
    old_r, r, old_s, s = abs(m), modulus, 1, 0
    while r:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_s, s = s, old_s - q * s
    if old_r != 1:
        raise NoSolution("reduced multiplier is not invertible")
    inverse = (old_s if m >= 0 else -old_s) % modulus
    return (b * inverse) % modulus, modulus, g


def merge_congruences(left, right):
    """Merge two possibly non-coprime congruences into a class modulo their LCM."""
    a, m = left
    b, n = right
    if min(m, n) <= 0:
        raise ValueError("moduli must be positive")
    a, b = a % m, b % n
    g = gcd(m, n)
    if (b - a) % g:
        raise NoSolution("residues disagree on a shared factor")
    nr = n // g
    if nr == 1:
        return a % lcm(m, n), lcm(m, n)
    mr = m // g
    old_r, r, old_s, s = mr, nr, 1, 0
    while r:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_s, s = s, old_s - q * s
    step = ((b - a) // g * old_s) % nr
    modulus = lcm(m, n)
    return (a + m * step) % modulus, modulus


def _mul(a, b, n):
    out = [0] * (n + 1)
    for i, x in enumerate(a[:n + 1]):
        for j, y in enumerate(b[:n + 1 - i]):
            out[i + j] += x * y
    return out


def _inv(a, n):
    if a[0] not in (1, -1):
        raise ValueError("unit constant term required")
    out = [0] * (n + 1)
    out[0] = a[0]
    for k in range(1, n + 1):
        out[k] = -a[0] * sum(a[j] * out[k - j]
                             for j in range(1, min(k, len(a) - 1) + 1))
    return out


def _pow(a, e, n):
    if e < 0:
        return _pow(_inv(a, n), -e, n)
    out, base = [1] + [0] * n, a[:n + 1]
    while e:
        if e & 1:
            out = _mul(out, base, n)
        e >>= 1
        if e:
            base = _mul(base, base, n)
    return out


def _factor(step, exponent, n):
    out = [1] + [0] * n
    for stride in range(step, n + 1, step):
        factor = [0] * (n + 1)
        for k in range(n // stride + 1):
            if exponent >= 0:
                factor[k * stride] = (-1 if k & 1 else 1) * comb(exponent, k) if k <= exponent else 0
            else:
                factor[k * stride] = comb(-exponent + k - 1, k)
        out = _mul(out, factor, n)
    return out


def theta(n):
    out = [0] * (n + 1)
    out[0] = 1
    for k in range(1, isqrt(n) + 1):
        out[k * k] = 2
    return out


def hauptmodul(n):
    if n == 0:
        return [0]
    m = n - 1
    inner = _mul(_mul(_factor(1, 24, m), _factor(4, 24, m), m),
                 _factor(2, -48, m), m)
    return [0] + inner[:n]


def _compose(f, g, n):
    if g and g[0] != 0:
        raise ValueError("inner series must have zero constant term")
    out, power = [0] * (n + 1), [1] + [0] * n
    for c in f[:n + 1]:
        if c:
            for j, v in enumerate(power):
                out[j] += c * v
        power = _mul(power, g, n)
    return out


def inverse_hauptmodul(n):
    rho = [0] * (n + 1)
    if n:
        rho[1] = 1
    t = hauptmodul(n)
    for k in range(2, n + 1):
        rho[k] = -_compose(t[:k + 1], rho[:k + 1], k)[k]
    return rho


def _weight_exponent(s):
    if isinstance(s, bool) or type(s).__name__ == "float":
        raise ValueError("s must be an exact integer or rational")
    value = Fraction(s)
    twice = 2 * value
    if twice.denominator != 1:
        raise ValueError("this integer implementation requires s in (1/2)Z")
    return twice.numerator


def cascade_coordinates(s, target, degree):
    """Return k_0..k_d from A(q)^(-s) F(q), with A=theta^2 and q=rho(t)."""
    f = list(target[:degree + 1]) + [0] * max(0, degree + 1 - len(target))
    normalized = _mul(_pow(theta(degree), -_weight_exponent(s), degree), f, degree)
    return _compose(normalized, inverse_hauptmodul(degree), degree)


def universal_multipliers(s, degree):
    """Return u_0..u_d for q*A(q)^(-s)=sum_{j>=1}u_j(s)t^j."""
    a = _pow(theta(degree), -_weight_exponent(s), degree)
    q_a = [0] + a[:degree]
    return _compose(q_a, inverse_hauptmodul(degree), degree)


def binomial_structure(degree):
    rho = inverse_hauptmodul(degree)
    alpha = _compose(_pow(theta(degree), -2, degree), rho, degree)
    alpha[0] -= 1
    rows, power = [], [1] + [0] * degree
    for _ in range(degree):
        rows.append(_mul(rho, power, degree))
        power = _mul(power, alpha, degree)
    return rows


def _choose(s, i):
    value = Fraction(1)
    for k in range(i):
        value *= (s - k) / (k + 1)
    return value


def binomial_multipliers(s, degree):
    s = Fraction(s)
    out = [Fraction(0)] * (degree + 1)
    for i, row in enumerate(binomial_structure(degree)):
        c = _choose(s, i)
        for j in range(1, degree + 1):
            out[j] += c * row[j]
    if any(x.denominator != 1 for x in out):
        raise ArithmeticError("nonintegral coefficient for a half-integral s")
    return [int(x) for x in out]


def transfer_matrix(sigma, dimension):
    a = _pow(theta(dimension), _weight_exponent(sigma), dimension)
    return [[a[i - j] if i >= j else 0 for j in range(1, dimension + 1)]
            for i in range(1, dimension + 1)]


def _matmul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(len(b)))
             for j in range(len(b[0]))] for i in range(len(a))]


def basis_matrix(s, dimension):
    t, A = hauptmodul(dimension), _pow(theta(dimension), _weight_exponent(s), dimension)
    cols, power = [], [1] + [0] * dimension
    for _ in range(dimension):
        power = _mul(power, t, dimension)
        cols.append(_mul(A, power, dimension))
    return [[cols[j][i] for j in range(dimension)] for i in range(1, dimension + 1)]


def inverse_basis_matrix(s, dimension):
    rho = inverse_hauptmodul(dimension)
    A = _pow(theta(dimension), -_weight_exponent(s), dimension)
    rows = []
    for i in range(1, dimension + 1):
        q_i = [0] * (dimension + 1)
        q_i[i] = 1
        rows.append(_compose(_mul(q_i, A, dimension), rho, dimension)[1:])
    return [[rows[j][i] for j in range(dimension)] for i in range(dimension)]
