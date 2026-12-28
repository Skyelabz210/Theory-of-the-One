"""t5_gaussian_factor.py -- node T5, test T5-b: the moving-w correction of the crank-product companion.

Claim (Claude's, from measurement): for g(x;Q) with x = q^a, Q = q^m, q = t xi, xi = e(h/K), gcd(K,m)=1,
    R(x;Q) = (1-x)(1 + x g(x;Q)) = phi |q|^(a^2/m) C(x;Q) + L + O(s),   s = 1 - t,
with phi the FOR phase, L = -(1-w)(1-1/w) U(w;eta)  (w = xi^a, eta = xi^m).
Without the factor |q|^(a^2/m) the relative error (R/(phi C) - 1)/s tends to -a^2/m, which times C (exponentially large) is not bounded.
All numbers below are baseline (IEEE 754) numbers; the exact L is computed in the field of the root (Fractions) and compared."""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mpmath as mp
import t5_base as B
import t5_verify as V
from math import gcd
from fractions import Fraction as Fr


def baseline_ieee754_gaussian_row(a, m, K, h, s_list):
    ph, aw, b = B.for_phase(h, K, a, m)
    phi = B.baseline_ieee754_unit(ph.numerator, ph.denominator)
    cl = V.classify(K, h, a, m)
    Fl = V.field(K)
    U, nt = V.U_exact(Fl, cl['u'], cl['v'])
    w = Fl.z(cl['u'])
    Lex = Fl.mul(Fl.mul(Fl.sub(Fl.one, w), Fl.sub(Fl.one, Fl.z(-cl['u']))), U)
    Lex = tuple(-x for x in Lex)                                    # -(1-w)(1-1/w) U, exact
    Ln = V.baseline_ieee754_field_value(K, Lex)
    out = []
    rho = mp.mpf(a * a) / m
    for s in s_list:
        sv = mp.mpf(2) ** (-s)
        t = 1 - sv
        q = t * B.baseline_ieee754_unit(h, K)
        x, Q = q ** a, q ** m
        g, n = B.baseline_ieee754_g(x, Q)
        R = (1 - x) * (1 + x * g)
        C = B.baseline_ieee754_C(x, Q)
        d_plain = (R / (phi * C) - 1) / sv
        d_gauss = (R / (phi * t ** rho * C) - 1)
        out.append((s, abs(C), d_plain, abs(d_gauss), abs(R - phi * t ** rho * C - Ln)))
    return nt, Ln, out


def baseline_ieee754_main(out_dir='sumT5'):
    mp.mp.dps = 40
    try:
        os.nice(10)
    except Exception:
        pass
    lines = []

    def say(x):
        print(x, flush=True)
        lines.append(x)
    say('T5-b: relative correction of R/(phi C) in the moving-w case (baseline (IEEE 754) numbers, exact L from the field of the root)')
    say('   columns: s | |C| | (R/(phi C) - 1)/s  [plain companion] | |R/(phi |q|^(a^2/m) C) - 1|  [with the factor] | |R - phi |q|^(a^2/m) C - L|')
    cases = [(1, 4, 5, 1), (1, 5, 3, 1), (2, 5, 4, 1), (1, 7, 3, 1), (2, 7, 5, 1), (3, 7, 4, 1), (2, 10, 3, 1), (4, 10, 7, 1)]
    for (a, m, K, h) in cases:
        nt, Ln, out = baseline_ieee754_gaussian_row(a, m, K, h, (9, 10, 11))
        say(f"   (a,m)=({a},{m}) K={K} h={h}: a^2/m = {a * a}/{m} = {mp.nstr(mp.mpf(a * a) / m, 8)}; U has {nt} term(s); exact L = {mp.nstr(Ln, 10)}")
        for s, Cabs, dp, dg, e in out:
            say(f"      s=2^-{s}: |C| = {mp.nstr(Cabs, 4)}   plain: {mp.nstr(dp, 8)}   with factor: {mp.nstr(dg, 4)}   |R - M - L| = {mp.nstr(e, 4)}")
    with open(os.path.join(out_dir, 't5_gaussian_factor_log.txt'), 'w') as fh:
        fh.write('\n'.join(lines) + '\n')


if __name__ == '__main__':
    baseline_ieee754_main(sys.argv[1] if len(sys.argv) > 1 else 'sumT5')
