"""t5_tables.py -- node T5: (i) the w = 1 rows again at higher precision (T5-e), (ii) tables read back from the verification CSV."""
import os, sys, csv
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from collections import Counter, defaultdict
import mpmath as mp
import t5_base as B
import t5_verify as V


def baseline_ieee754_w1_precision(name, KX, hX, s_list, dps):
    mp.mp.dps = dps
    F = V.FORMS[name]
    sg, kappa, c, sh, a, m, eps, e, expo = F
    out = []
    for s in s_list:
        sv = mp.mpf(2) ** (-s)
        t = 1 - sv
        q = t * B.baseline_ieee754_unit(hX, KX)
        x, Q = q ** a, q ** m
        g, n = B.baseline_ieee754_g(x, Q)
        C = B.baseline_ieee754_C(x, Q)
        Mg = t ** (mp.mpf(a * a) / m) * C / (x * (1 - x))
        out.append((s, abs(C), g - Mg, abs(g - Mg + 1)))
    return out


def baseline_ieee754_main(out_dir='sumT5'):
    try:
        os.nice(10)
    except Exception:
        pass
    lines = []

    def say(x):
        print(x, flush=True)
        lines.append(x)
    say('T5-e: the w = 1 rows at 100 digits (baseline (IEEE 754)): g - |q|^(a^2/m) C/(x(1-x)) against the predicted finite part -1/w = -1')
    for name, KX, hX in [('G2', 3, 1), ('f1', 4, 1), ('psi1', 4, 1)]:
        res = baseline_ieee754_w1_precision(name, KX, hX, (8, 9, 10, 11), 100)
        say(f"   {name} K={KX} h={hX}: " + '; '.join(f"s=2^-{s}: |C|={mp.nstr(Ca, 3)}, value {mp.nstr(v, 9)}, |value + 1| = {mp.nstr(d, 4)}" for s, Ca, v, d in res))
    say('')
    say('Tables read back from t5_verification_table.csv')
    rows = list(csv.DictReader(open(os.path.join(out_dir, 't5_verification_table.csv'))))
    say(f"   rows in the CSV: {len(rows)}")
    cnt = Counter((r['K_X'], r['case'], r['verdict']) for r in rows)
    say('   by K_X (case/verdict: count):')
    byk = defaultdict(list)
    for (k, cs, vd), n in cnt.items():
        byk[int(k)].append(f"{cs}/{vd}: {n}")
    for k in sorted(byk):
        say(f"      K_X={k:<2}  " + '; '.join(sorted(byk[k])))
    say('   orders 5 and 7, h = 1: series | case | exact finite part L_X in Q(x), x = e(1/K_form), power basis | numeric | verdict | product term')
    for r in rows:
        if r['K_X'] in ('5', '7') and r['h_X'] == '1':
            say(f"      {r['series']:<5} K_X={r['K_X']} (form root order {r['K_form']}, h={r['h_form']}) {r['case']:<6} L = {r['L_exact']}  = {r['L_value']}  {r['verdict']}  product term {r['P_trend'] or '-'}")
    say('   order 7, other primitive roots (h = 2, 3): series | case | verdict')
    for r in rows:
        if r['K_X'] == '7' and r['h_X'] in ('2', '3'):
            say(f"      {r['series']:<5} h={r['h_X']} {r['case']:<6} {r['verdict']}  {r['note'][:110]}")
    say('   order 5, h = 2: series | case | verdict | product term')
    for r in rows:
        if r['K_X'] == '5' and r['h_X'] == '2':
            say(f"      {r['series']:<5} h=2 {r['case']:<6} {r['verdict']} product term {r['P_trend'] or '-'}")
    say('   GROW and W1 rows:')
    for r in rows:
        if r['case'] in ('GROW', 'TURN', 'W1'):
            say(f"      {r['series']} K_X={r['K_X']} h={r['h_X']} {r['case']} {r['verdict']} {r['note']}")
    say('   POLE rows whose U has min(c, p-c) terms (record 3.8b rule), where the rule applies:')
    ok = sum(1 for r in rows if 'min(c,p-c)' in r['detail'] and r['detail'].endswith('True'))
    tot = sum(1 for r in rows if 'min(c,p-c)' in r['detail'])
    say(f"      {ok} of {tot}")
    with open(os.path.join(out_dir, 't5_orders_5_7_summary.txt'), 'w') as fh:
        fh.write('\n'.join(lines) + '\n')


if __name__ == '__main__':
    baseline_ieee754_main(sys.argv[1] if len(sys.argv) > 1 else 'sumT5')
