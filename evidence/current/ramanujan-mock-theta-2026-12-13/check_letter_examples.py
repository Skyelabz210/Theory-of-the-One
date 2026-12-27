"""The letter's opening claims about (A), (B), (C), tested in integer fixed point (A1: no floats).

q = e^{-t}, t = 1/M.
(A) = 1 + q/(1-q)^2 + q^4/((1-q)^2(1-q^2)^2) + ...  claimed  sqrt(t/2pi) exp(pi^2/6t - t/24) + o(1)
(B) = 1 + q/(1-q) + q^4/((1-q)(1-q^2)) + ...         claimed  exp(pi^2/15t - t/60)/sqrt((5-sqrt5)/2) + o(1)
(C) = 1 + q/(1-q)^2 + q^3/((1-q)^2(1-q^2)^2) + ...  claimed  sqrt(t/(2 sqrt5)) exp(pi^2/5t + a1 t + ...),
      a1 = 1/(8 sqrt5).  Tested as R = (C)/(sqrt(t/(2 sqrt5)) exp(pi^2/5t)): R -> 1 and (R-1)/t -> a1.
Each value is computed at two precisions; only agreeing digits are kept.
"""
from fixedpoint import FP


def eulerian(F, x, expo_step, power):
    """sum_n x^{e(n)} / prod_{k<=n} (1-x^k)^power, e(n)-e(n-1) = expo_step(n)."""
    S = F.S
    total, T, xk, n = S, S, S, 0
    peak = 0
    while True:
        n += 1
        xk = F.mul(xk, x)                       # x^n
        d = S - xk
        # x^{expo_step(n)}
        xe = S
        for _ in range(expo_step(n)):
            xe = F.mul(xe, x)
        T = F.mul(T, xe)
        for _ in range(power):
            T = F.div(T, d)
        total += T
        peak = max(peak, T)
        if T == 0:
            break
    return total


def run(P, M):
    F = FP(P)
    S = F.S
    t = F.frac(1, M)
    x = F.exp(-t)
    pi = F.pi()
    pi2 = F.mul(pi, pi)
    s5 = F.sqrt(5 * S)
    A = eulerian(F, x, lambda n: 2 * n - 1, 2)
    B = eulerian(F, x, lambda n: 2 * n - 1, 1)
    C = eulerian(F, x, lambda n: n, 2)
    mA = F.mul(F.sqrt(F.div(t, 2 * pi)), F.exp(F.div(pi2, 6 * t) - F.frac(1, 24 * M)))
    mB = F.div(F.exp(F.div(pi2, 15 * t) - F.frac(1, 60 * M)), F.sqrt((5 * S - s5) // 2))
    mC = F.mul(F.sqrt(F.div(t, 2 * s5)), F.exp(F.div(pi2, 5 * t)))
    R = F.div(C, mC)
    Rp = F.mul(R, F.sqrt(pi))   # R * sqrt(pi): tests the constant sqrt(t/(2 pi sqrt5))
    return F, A - mA, B - mB, R, F.div(Rp - S, t), F.div(S, 8 * s5), Rp


if __name__ == "__main__":
    out = []
    for M in (4, 8, 16, 32, 64, 128):
        P = 60 + (2 * M)           # main terms reach ~exp(2M) at most
        r1 = run(P, M)
        r2 = run(P + 20, M)
        F = r1[0]; F2 = r2[0]
        def agree(a, b, F, F2):
            sa, sb = F.show(a, 14), F2.show(b, 14)
            k = 0
            while k < min(len(sa), len(sb)) and sa[k] == sb[k]:
                k += 1
            return sa[:k]
        line = (f"t=1/{M}: (A)-main = {agree(r1[1], r2[1], F, F2)} | (B)-main = {agree(r1[2], r2[2], F, F2)}"
                f" | (C) ratio R = {agree(r1[3], r2[3], F, F2)} | R*sqrt(pi) = {agree(r1[6], r2[6], F, F2)} | (R*sqrt(pi)-1)/t = {agree(r1[4], r2[4], F, F2)}"
                f" | 1/(8 sqrt5) = {F.show(r1[5], 10)}")
        print(line, flush=True)
        out.append(line)
    open("results_letter_examples.txt", "w").write("\n".join(out) + "\n")
