"""t5_xtrend.py -- node T5, test T5-h: does X itself have a radial limit at the order-5 and order-7 roots?
For each of the fourteen series at K_X = 5 and 7 (h = 1): |X(t xi)| at s = 2^-8, 2^-9, 2^-10 from the form (baseline (IEEE 754)), and the exact finite part L_X
where the case is SETTLE (then X -> L_X exactly when the product term decays).  A bounded |X| next to a growing companion means the two growing parts cancel."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from math import gcd
import mpmath as mp
import t5_base as B
import t5_verify as V


def baseline_ieee754_x_abs(name, Ky, hy, s_list):
    F = V.FORMS[name]
    sg, kappa, c, sh, a, m, eps, e, expo = F
    out = []
    for s in s_list:
        sv = mp.mpf(2) ** (-s)
        t = 1 - sv
        q = t * B.baseline_ieee754_unit(hy, Ky)
        x, Q = q ** a, q ** m
        g, n = B.baseline_ieee754_g(x, Q)
        P = B.baseline_ieee754_prod(expo, q) if eps else mp.mpc(0)
        X = kappa + c * q ** sh * g + eps * (q ** e if e else 1) * P
        out.append(X)
    return out


def baseline_ieee754_main(out_dir='sumT5'):
    mp.mp.dps = 36
    try:
        os.nice(10)
    except Exception:
        pass
    lines = []

    def say(x):
        print(x, flush=True)
        lines.append(x)
    say('T5-h: |X(t xi)| at s = 2^-8, 2^-9, 2^-10 (baseline (IEEE 754)); X from the verified form; xi of order K_X (h = 1); L_X exact where the case is SETTLE')
    for KX in (5, 7):
        for name, F in V.FORMS.items():
            sg, kappa, c, sh, a, m, eps, e, expo = F
            if sg == -1:
                num, den = 2 * 1 + KX, 2 * KX
                g0 = gcd(num, den)
                Ky, hy = den // g0, (num // g0) % (den // g0)
            else:
                Ky, hy = KX, 1
            cl = V.classify(Ky, hy, a, m)
            xs = baseline_ieee754_x_abs(name, Ky, hy, (8, 9, 10))
            ab = [abs(v) for v in xs]
            r = ab[2] / ab[1]
            trend = 'bounded' if 0.8 < r < 1.25 else ('grows' if r >= 1.25 else 'decays')
            extra = ''
            if cl['case'] == 'SETTLE':
                LX, d, nt = V.exact_part(Ky, hy, F, cl)
                Ln = V.baseline_ieee754_field_value(Ky, LX)
                extra = f"  L_X = {mp.nstr(Ln, 8)}; |X - L_X| at s=2^-10: {mp.nstr(abs(xs[2] - Ln), 4)}"
            say(f"   K_X={KX} {name:<5} {cl['case']:<6} |X| = {' ; '.join(mp.nstr(v, 5) for v in ab)}  -> {trend}{extra}")
    with open(os.path.join(out_dir, 't5_xtrend_log.txt'), 'w') as fh:
        fh.write('\n'.join(lines) + '\n')


if __name__ == '__main__':
    baseline_ieee754_main(sys.argv[1] if len(sys.argv) > 1 else 'sumT5')
