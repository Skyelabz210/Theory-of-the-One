"""Ramanujan's two analytic claims about f(q) in the 1920 letter, tested in integer fixed point.

(1) As q = -e^{-t}, t -> 0:   f(q) + sqrt(pi/t) * exp(pi^2/(24t) - t/24)  ->  4.
    Companion (theta form): f(q) + b(q), b(q) = (1-q)(1-q^3)(1-q^5)... (1-2q+2q^4-2q^9+...).
(2) Coefficient of q^n in f(q) = (-1)^(n-1) exp(pi sqrt(n/6 - 1/144)) / (2 sqrt(n - 1/24))
    + O( exp(pi/2 sqrt(n/6 - 1/144)) / sqrt(n - 1/24) ).

No floats: reals are ints scaled by 10^P; each run is repeated at a higher P and only
agreeing digits are reported.
"""
import sys
from fixedpoint import FP
from mock import f3


def radial(P, M):
    """t = 1/M, q = -x with x = e^{-t}. Returns (f(q), asym, b(q)) as fixed-point ints."""
    F = FP(P)
    S = F.S
    x = F.exp(-F.frac(1, M))
    # f(q) = sum q^{n^2} / prod_{k<=n} (1+q^k)^2,  q = -x
    total, T, n = S, S, 0
    qk = S  # q^n tracked as signed fixed point
    q = -x
    qpow_2n_1 = None
    while True:
        n += 1
        # q^{2n-1}
        e = 2 * n - 1
        # compute q^{2n-1} incrementally: keep q^(2n-1) = q^(2n-3) * q^2
        if qpow_2n_1 is None:
            qpow_2n_1 = q
        else:
            qpow_2n_1 = F.mul(F.mul(qpow_2n_1, q), q)
        qk = F.mul(qk, q)          # q^n
        d = S + qk
        T = F.mul(T, qpow_2n_1)
        T = F.div(F.div(T, d), d)
        total += T
        if abs(T) == 0 and abs(qpow_2n_1) < 10:
            break
    fval = total
    pi = F.pi()
    t = F.frac(1, M)
    asym = F.mul(F.sqrt(F.div(pi, t)), F.exp(F.div(F.mul(pi, pi), 24 * t) - F.frac(1, 24 * M)))
    # b(q) = (q;q^2)_inf * theta4(q); theta4(-x) = 1 + 2 sum x^{n^2}
    prod, xp, k = S, x, 1  # (1 - q^{2k-1}) with q=-x -> (1 + x^{2k-1})
    x2 = F.mul(x, x)
    while xp > 0:
        prod = F.mul(prod, S + xp)
        xp = F.mul(xp, x2)
    th, j = S, 1
    xn2, step = x, F.mul(x, x2)  # x^{1}, then multiply by x^{2j+1}
    while xn2 > 0:
        th += 2 * xn2
        xn2 = F.mul(xn2, step)
        step = F.mul(step, x2)
    b = F.mul(prod, th)
    return F, fval, asym, b


def agree(a_str, b_str):
    k = 0
    for c1, c2 in zip(a_str, b_str):
        if c1 != c2:
            break
        k += 1
    return a_str[:k]


print("== (1) q = -e^{-t}: f(q) + sqrt(pi/t) exp(pi^2/(24t) - t/24)  and  f(q) + b(q)")
print(f"{'t':>7} | {'f(q)':>28} | {'f + sqrt(pi/t)exp(...)':>26} | {'f + b(q)':>26} | {'|b - asym| ~':>14}")
for M in [4, 8, 16, 32, 64, 128, 256]:
    rows = []
    for P in (120, 160):
        F, fv, asym, b = radial(P, M)
        d = b - asym
        mag = f"{'-' if d < 0 else ''}10^-{P - len(str(abs(d)))}" if d else "0"
        rows.append((F.show(fv, 6), F.show(fv + asym, 20), F.show(fv + b, 20), mag))
    r = [agree(rows[0][i], rows[1][i]) for i in range(3)] + [rows[1][3]]
    print(f"{'1/'+str(M):>7} | {r[0]:>28} | {r[1]:>26} | {r[2]:>26} | {r[3]:>14}")

print("\n== (2) coefficients of f(q) against Ramanujan's asymptotic")
N = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
a = f3(N)
signs_ok = sum(1 for n in range(1, N + 1) if a[n] != 0 and (a[n] > 0) == (n % 2 == 1))
zeros = [n for n in range(1, N + 1) if a[n] == 0]
print(f"sign (-1)^(n-1) holds for {signs_ok} of {N} coefficients n=1..{N}; zero coefficients: {zeros}")

F = FP(60)
pi = F.pi()
worst = (0, 0)
samples = []
for n in range(1, N + 1):
    X = F.mul(pi, F.sqrt(F.frac(24 * n - 1, 144)))          # pi sqrt(n/6 - 1/144)
    den = F.sqrt(F.frac(24 * n - 1, 24))                     # sqrt(n - 1/24)
    R = F.div(F.exp(X), 2 * den)                             # main term (unsigned)
    R = R if n % 2 == 1 else -R
    E = F.div(F.exp(X // 2), den)                            # Ramanujan's error scale
    ratio = F.div(a[n] * F.S - R, E)                         # (a - main)/error scale
    rel = F.div(a[n] * F.S - R, abs(R))
    if abs(ratio) > abs(worst[1]) and n > 10:
        worst = (n, ratio)
    if n in (10, 50, 100, 500, 1000, 2000, 3000) and n <= N:
        samples.append((n, a[n], F.show(R, 4), F.show(ratio, 6), F.show(rel, 12)))
print(f"{'n':>5} | {'a(n)':>32} | {'main term':>38} | {'(a-main)/error scale':>20} | {'relative error':>18}")
for n, an, R, ra, rel in samples:
    print(f"{n:>5} | {an:>32} | {R:>38} | {ra:>20} | {rel:>18}")
print(f"largest |(a - main)/error scale| for 10 < n <= {N}: n = {worst[0]}, value {F.show(worst[1], 6)}")
