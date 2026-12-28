"""Ramanujan's mock theta functions, built term by term in his own Eulerian form.

Each function is a sum of terms T_n; T_n is obtained from T_{n-1} by a shift q^d and a
few exact multiplications/divisions by (1 +- q^k)-type factors. Integers only.
Names follow the letter of 12 January 1920 (third, fifth, seventh order) with the
modern subscripts (f0, f1, ...) added only as labels; Watson's additions (omega, nu, rho)
are marked as his.
"""
from qseries import *


def _sum_terms(N, T, step, n0):
    """T: starting term (series); step(T, n) -> next term; stop when the term is zero."""
    S = T[:]
    n = n0
    while True:
        n += 1
        T = step(T, n)
        if not any(T):
            return S
        S = add(S, T)


# ---------------- third order (letter) ----------------

def f3(N):
    """f(q) = 1 + q/(1+q)^2 + q^4/((1+q)^2(1+q^2)^2) + ..."""
    def step(T, n):
        T = shift(T, 2 * n - 1)
        T = div_1pm(T, n, +1)
        return div_1pm(T, n, +1)
    return _sum_terms(N, one(N), step, 0)


def phi3(N):
    """phi(q) = 1 + q/(1+q^2) + q^4/((1+q^2)(1+q^4)) + ..."""
    def step(T, n):
        return div_1pm(shift(T, 2 * n - 1), 2 * n, +1)
    return _sum_terms(N, one(N), step, 0)


def psi3(N):
    """psi(q) = q/(1-q) + q^4/((1-q)(1-q^3)) + ..."""
    T = div_1pm(shift(one(N), 1), 1, -1)

    def step(T, n):
        return div_1pm(shift(T, 2 * n - 1), 2 * n - 1, -1)
    return _sum_terms(N, T, step, 1)


def chi3(N):
    """chi(q) = 1 + q/(1-q+q^2) + q^4/((1-q+q^2)(1-q^2+q^4)) + ..."""
    def step(T, n):
        return div_cyc3(shift(T, 2 * n - 1), n, -1)
    return _sum_terms(N, one(N), step, 0)


# Watson 1936 additions (not in the letter)
def omega3(N):
    """omega(q) = sum q^{2n(n+1)} / (q;q^2)_{n+1}^2  [Watson]"""
    T = div_1pm(div_1pm(one(N), 1, -1), 1, -1)

    def step(T, n):
        T = shift(T, 4 * n)
        T = div_1pm(T, 2 * n + 1, -1)
        return div_1pm(T, 2 * n + 1, -1)
    return _sum_terms(N, T, step, 0)


def nu3(N):
    """nu(q) = sum q^{n(n+1)} / (-q;q^2)_{n+1}  [Watson]"""
    T = div_1pm(one(N), 1, +1)

    def step(T, n):
        return div_1pm(shift(T, 2 * n), 2 * n + 1, +1)
    return _sum_terms(N, T, step, 0)


def rho3(N):
    """rho(q) = sum q^{2n(n+1)} (q;q^2)_{n+1}/(q^3;q^6)_{n+1}  [Watson]"""
    T = div_cyc3(one(N), 1, +1)

    def step(T, n):
        return div_cyc3(shift(T, 4 * n), 2 * n + 1, +1)
    return _sum_terms(N, T, step, 0)


# ---------------- fifth order, first group (letter) ----------------

def f0(N):
    """1 + q/(1+q) + q^4/((1+q)(1+q^2)) + ...  = sum q^{n^2}/(-q;q)_n"""
    return _sum_terms(N, one(N), lambda T, n: div_1pm(shift(T, 2 * n - 1), n, +1), 0)


def phi0(N):
    """1 + q(1+q) + q^4(1+q)(1+q^3) + ... = sum q^{n^2}(-q;q^2)_n"""
    return _sum_terms(N, one(N), lambda T, n: mul_1pm(shift(T, 2 * n - 1), 2 * n - 1, +1), 0)


def psi0(N):
    """q + q^3(1+q) + q^6(1+q)(1+q^2) + ... = sum q^{(n+1)(n+2)/2}(-q;q)_n"""
    return _sum_terms(N, shift(one(N), 1), lambda T, n: mul_1pm(shift(T, n + 1), n, +1), 0)


def chi0(N):
    """1 + q/(1-q^2) + q^2/((1-q^3)(1-q^4)) + ... = sum q^n/(q^{n+1};q)_n"""
    def step(T, n):
        T = shift(T, 1)
        T = mul_1pm(T, n, -1)
        T = div_1pm(T, 2 * n - 1, -1)
        return div_1pm(T, 2 * n, -1)
    return _sum_terms(N, one(N), step, 0)


def F0(N):
    """1 + q^2/(1-q) + q^8/((1-q)(1-q^3)) + ... = sum q^{2n^2}/(q;q^2)_n"""
    return _sum_terms(N, one(N), lambda T, n: div_1pm(shift(T, 4 * n - 2), 2 * n - 1, -1), 0)


# ---------------- fifth order, second group (letter) ----------------

def f1(N):
    """1 + q^2/(1+q) + q^6/((1+q)(1+q^2)) + ... = sum q^{n(n+1)}/(-q;q)_n"""
    return _sum_terms(N, one(N), lambda T, n: div_1pm(shift(T, 2 * n), n, +1), 0)


def phi1(N):
    """q + q^4(1+q) + q^9(1+q)(1+q^3) + ... = sum q^{(n+1)^2}(-q;q^2)_n"""
    return _sum_terms(N, shift(one(N), 1), lambda T, n: mul_1pm(shift(T, 2 * n + 1), 2 * n - 1, +1), 0)


def psi1(N):
    """1 + q(1+q) + q^3(1+q)(1+q^2) + ... = sum q^{n(n+1)/2}(-q;q)_n"""
    return _sum_terms(N, one(N), lambda T, n: mul_1pm(shift(T, n), n, +1), 0)


def chi1(N):
    """1/(1-q) + q/((1-q^2)(1-q^3)) + ... = sum q^n/(q^{n+1};q)_{n+1}"""
    def step(T, n):
        T = shift(T, 1)
        T = mul_1pm(T, n, -1)
        T = div_1pm(T, 2 * n, -1)
        return div_1pm(T, 2 * n + 1, -1)
    return _sum_terms(N, div_1pm(one(N), 1, -1), step, 0)


def F1(N):
    """1/(1-q) + q^4/((1-q)(1-q^3)) + ... = sum q^{2n(n+1)}/(q;q^2)_{n+1}"""
    return _sum_terms(N, div_1pm(one(N), 1, -1),
                      lambda T, n: div_1pm(shift(T, 4 * n), 2 * n + 1, -1), 0)


# ---------------- seventh order (letter (i),(ii),(iii)) ----------------

def F7_0(N):
    """(i) 1 + q/(1-q^2) + q^4/((1-q^3)(1-q^4)) + ... = sum q^{n^2}/(q^{n+1};q)_n"""
    def step(T, n):
        T = shift(T, 2 * n - 1)
        T = mul_1pm(T, n, -1)
        T = div_1pm(T, 2 * n - 1, -1)
        return div_1pm(T, 2 * n, -1)
    return _sum_terms(N, one(N), step, 0)


def F7_1(N):
    """(ii) q/(1-q) + q^4/((1-q^2)(1-q^3)) + ... = sum_{n>=1} q^{n^2}/(q^n;q)_n"""
    def step(T, n):
        T = shift(T, 2 * n - 1)
        T = mul_1pm(T, n - 1, -1)
        T = div_1pm(T, 2 * n - 2, -1)
        return div_1pm(T, 2 * n - 1, -1)
    return _sum_terms(N, div_1pm(shift(one(N), 1), 1, -1), step, 1)


def F7_2(N):
    """(iii) 1/(1-q) + q^2/((1-q^2)(1-q^3)) + ... = sum q^{n(n+1)}/(q^{n+1};q)_{n+1}"""
    def step(T, n):
        T = shift(T, 2 * n)
        T = mul_1pm(T, n, -1)
        T = div_1pm(T, 2 * n, -1)
        return div_1pm(T, 2 * n + 1, -1)
    return _sum_terms(N, div_1pm(one(N), 1, -1), step, 0)


# ---------------- the letter's opening examples (A), (B), (C) ----------------

def ex_A(N):
    """1 + q/(1-q)^2 + q^4/((1-q)^2(1-q^2)^2) + ..."""
    def step(T, n):
        T = shift(T, 2 * n - 1)
        return div_1pm(div_1pm(T, n, -1), n, -1)
    return _sum_terms(N, one(N), step, 0)


def ex_B(N):
    """1 + q/(1-q) + q^4/((1-q)(1-q^2)) + ..."""
    return _sum_terms(N, one(N), lambda T, n: div_1pm(shift(T, 2 * n - 1), n, -1), 0)


def ex_C(N):
    """1 + q/(1-q)^2 + q^3/((1-q)^2(1-q^2)^2) + q^6/... (triangular exponents)"""
    def step(T, n):
        T = shift(T, n)
        return div_1pm(div_1pm(T, n, -1), n, -1)
    return _sum_terms(N, one(N), step, 0)


# ---------------- lost notebook: M(r, q^10) for the mock theta conjectures ----------------

def M10(N, a):
    """M(a/5, q^10) = sum_{n>=1} q^{10 n(n-1)} / ((q^{2a};q^10)_n (q^{10-2a};q^10)_n)"""
    lo, hi = 2 * a, 10 - 2 * a
    T = div_1pm(div_1pm(one(N), lo, -1), hi, -1)

    def step(T, n):
        T = shift(T, 20 * (n - 1))
        T = div_1pm(T, lo + 10 * (n - 1), -1)
        return div_1pm(T, hi + 10 * (n - 1), -1)
    return _sum_terms(N, T, step, 1)
