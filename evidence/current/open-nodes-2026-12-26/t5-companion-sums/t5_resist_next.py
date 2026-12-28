"""t5_resist_next.py -- node T5, test T5-c: the rows that resist (the g-series grows at the root) and the w = 1 rows.

For a GROW row at a root with eta = 1 (K' = 1) the terms of g(x;Q) at Q = t have size exp((-y^2 - F(y))/(m s)), y = m s n,
F(y) = int_0^y ln|1 - w e^(-y')|^2 dy'.  The maximum sits at e^y* = 2 cos(theta), w = e^(i theta), and gives  g ~ exp(c/s)  with
    c = (1/m) [ 2 Re Li2(w) - 2 Re Li2(w e^(-y*)) - y*^2 ]       (Claude's derivation; compared below with the measured growth).
Measured growth: ln|g| - (1/2) ln(1/s) = c/s + const  (the half-log is the width of the Gaussian sum).
Rows with w = 1: g - phi |q|^(a^2/m) C/(x(1-x)) at several s (does a finite part exist?).  All numbers are baseline (IEEE 754)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mpmath as mp
import t5_base as B
import t5_verify as V
from fractions import Fraction as Fr


def baseline_ieee754_growth_fit(a, m, Ky, hy, s_list):
    cl = V.classify(Ky, hy, a, m)
    vals = []
    for s in s_list:
        sv = mp.mpf(2) ** (-s)
        t = 1 - sv
        q = t * B.baseline_ieee754_unit(hy, Ky)
        x, Q = q ** a, q ** m
        g, n = B.baseline_ieee754_g(x, Q)
        vals.append((s, mp.log(abs(g)) - mp.log(1 / sv) / 2, n))
    fits = []
    for i in range(len(vals) - 1):
        s1, l1, _ = vals[i]
        s2, l2, _ = vals[i + 1]
        fits.append((l2 - l1) / (mp.mpf(2) ** s2 - mp.mpf(2) ** s1))
    return cl, vals, fits


def baseline_ieee754_predict(m, Ky, hy, a, cl):
    theta = 2 * mp.pi * mp.mpf(cl['u']) / Ky
    ystar = mp.log(2 * mp.cos(theta))
    w = mp.expj(theta)
    c = (2 * mp.re(mp.polylog(2, w)) - 2 * mp.re(mp.polylog(2, w * mp.exp(-ystar))) - ystar ** 2) / m
    N = 2 - 2 * mp.cos(theta)
    csad = mp.log(N) ** 2 / (4 * m)
    return c, csad


def baseline_ieee754_w1(form, Ky, hy, s_list):
    sg, kappa, c, sh, a, m, eps, e, expo = form
    out = []
    for s in s_list:
        sv = mp.mpf(2) ** (-s)
        t = 1 - sv
        q = t * B.baseline_ieee754_unit(hy, Ky)
        x, Q = q ** a, q ** m
        g, n = B.baseline_ieee754_g(x, Q)
        C = B.baseline_ieee754_C(x, Q)
        Mg = t ** (mp.mpf(a * a) / m) * C / (x * (1 - x))
        out.append((s, g - Mg))
    return out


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
    say('T5-c: rows that resist.  baseline (IEEE 754) numbers.')
    say('   GROW rows (eta = 1): measured c from ln|g| - (1/2) ln(1/s) = c/s + const, between successive s; predicted c (Li2 form) and crude Gaussian value (ln N)^2/(4 m)')
    for name, KX, hX in [('G0', 7, 1), ('G1', 7, 3), ('G2', 7, 2)]:
        F = V.FORMS[name]
        a, m = F[4], F[5]
        cl, vals, fits = baseline_ieee754_growth_fit(a, m, KX, hX, (10, 12, 14, 16))
        cpred, csad = baseline_ieee754_predict(m, KX, hX, a, cl)
        say(f"   {name} at K={KX}, h={hX}: case {cl['case']}, w = e({cl['u']}/{KX}); fits between s=2^-10,-12,-14,-16: " + ', '.join(mp.nstr(f, 7) for f in fits)
            + f"; predicted c = {mp.nstr(cpred, 7)}; crude Gaussian value = {mp.nstr(csad, 7)}")
    say('   w = 1 rows: g - |q|^(a^2/m) C/(x(1-x)) (phase 1) at s = 2^-8 .. 2^-11')
    for name, KX, hX in [('G2', 3, 1), ('f1', 4, 1), ('psi1', 4, 1)]:
        F = V.FORMS[name]
        cl = V.classify(KX, hX, F[4], F[5])
        res = baseline_ieee754_w1(F, KX, hX, (8, 9, 10, 11))
        say(f"   {name} at K={KX}, h={hX}: case {cl['case']}: " + '; '.join(f"s=2^-{s}: {mp.nstr(v, 9)}" for s, v in res))
    with open(os.path.join(out_dir, 't5_resist_next_log.txt'), 'w') as fh:
        fh.write('\n'.join(lines) + '\n')


if __name__ == '__main__':
    baseline_ieee754_main(sys.argv[1] if len(sys.argv) > 1 else 'sumT5')
