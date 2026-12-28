"""Integer fixed-point arithmetic (A1: no floats). A real number x is held as the int
round(x * 10^P). Every routine works on ints only; results are checked by running at two
precisions and keeping the digits that agree.
"""
from math import isqrt


def rdiv(n, d):
    """n/d truncated toward zero. Floor division drifts toward -infinity and can freeze a
    decaying negative quantity at -1, -16, ...; truncation makes |x*r| < |x| for |r| < 1,
    so decaying powers reach exactly 0."""
    if d < 0:
        n, d = -n, -d
    return n // d if n >= 0 else -((-n) // d)


class FP:
    def __init__(self, P):
        self.P = P
        self.S = 10 ** P

    def mul(self, a, b):
        return rdiv(a * b, self.S)

    def div(self, a, b):
        return rdiv(a * self.S, b)

    def frac(self, num, den):
        return (num * self.S) // den

    def sqrt(self, a):
        return isqrt(a * self.S)

    def pi(self):
        # Machin: pi = 16 atan(1/5) - 4 atan(1/239), with guard digits
        S = self.S * 10 ** 10

        def atan_inv(x):
            total, term, n, sign = 0, S // x, 1, 1
            x2 = x * x
            while term:
                total += sign * (term // n)
                term //= x2
                n += 2
                sign = -sign
            return total
        return (16 * atan_inv(5) - 4 * atan_inv(239)) // 10 ** 10

    def exp(self, a):
        """exp(a) for fixed-point a (any sign)."""
        G = 10 ** 15
        S = self.S * G
        x = a * G
        r = 0
        while abs(x) > S // 4:
            x //= 2  # floor halving; error absorbed by guard digits
            r += 1
        total, term, n = S, S, 1
        while term:
            term = term * x // (S * n)
            total += term
            n += 1
        for _ in range(r):
            total = total * total // S
        return total // G

    def show(self, a, digits=12):
        sgn = "-" if a < 0 else ""
        a = abs(a)
        ip, fp = divmod(a, self.S)
        fs = str(fp).rjust(self.P, "0")[:digits]
        return f"{sgn}{ip}.{fs}"
