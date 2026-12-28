"""t5_k13_next.py -- node T5, test T5-d: the six rows at K = 13 whose error shrank by a factor above 0.75 between s = 2^-8 and 2^-9.
Next test, run at once: the same rows at s = 2^-10, 2^-11, 2^-12 (the error constant grows with K, so the ratio reaches 1/2 later).
Numbers are baseline (IEEE 754); L is exact in the field of the root."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from math import gcd
import mpmath as mp
import t5_base as B
import t5_verify as V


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
    say('T5-d: K_X = 13, h = 1, the six rows with halving ratio above 0.75 at s = 2^-8, 2^-9; now at s = 2^-10, 2^-11, 2^-12 (baseline (IEEE 754) errors against the exact L)')
    for name in ['f0', 'f1', 'phi0', 'phi1', 'psi0', 'psi1']:
        F = V.FORMS[name]
        sg, kappa, c, sh, a, m, eps, e, expo = F
        KX, hX = 13, 1
        if sg == -1:
            num, den = 2 * hX + KX, 2 * KX
            g0 = gcd(num, den)
            Ky, hy = den // g0, (num // g0) % (den // g0)
        else:
            Ky, hy = KX, hX
        cl = V.classify(Ky, hy, a, m)
        LX, detail, nt = V.exact_part(Ky, hy, F, cl)
        res = V.baseline_ieee754_row(name, F, Ky, hy, cl, LX, (10, 11, 12))
        er = res['errs']
        rat = [er[i + 1] / er[i] for i in range(len(er) - 1)]
        say(f"   {name:<5} K_X=13 (form root order {Ky}) {cl['case']}: errors " + ' ; '.join(f"s=2^-{s}: {mp.nstr(x, 5)}" for s, x in zip((10, 11, 12), er))
            + '  halving ratios ' + ', '.join(mp.nstr(r, 4) for r in rat) + f"  -> {'PASS' if (rat[-1] < 0.75 and all(er[i + 1] < er[i] for i in range(len(er) - 1))) else 'FAIL'}")
    with open(os.path.join(out_dir, 't5_k13_next_log.txt'), 'w') as fh:
        fh.write('\n'.join(lines) + '\n')


if __name__ == '__main__':
    baseline_ieee754_main(sys.argv[1] if len(sys.argv) > 1 else 'sumT5')
