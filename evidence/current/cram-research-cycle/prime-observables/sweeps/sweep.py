"""Driver: chart runs, independent-oracle cross-checks, exact-rational cross-checks, refusal-vs-N sweeps.
Exact integers only. Set CRAM_P before launch. Run with: CRAM_P=11 python3 -I sweep.py <mode> ...
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pchart as C          # noqa: E402
import oracle as O          # noqa: E402
import exact as X           # noqa: E402

P = C.P


def run_chart(cap, w, seed, steps, shape=4, keep=False):
    """Same loop as chart.main(), plus refusal reason. Returns dict."""
    c = C.Chart(cap, shape, seed)
    rows = []
    reason = None
    while True:
        if c.a < w or c.contrast_depth < w:
            reason = "depth<width"
            break
        vals = c.fields(w)
        if keep:
            rows.append((c.t, c.e, vals, c.last_beta,
                         [v % P ** w for v in c.contrast], c.a))
        if c.t >= steps:
            reason = "horizon"
            break
        try:
            c.advance()
        except ArithmeticError as ex:
            reason = "raise:" + str(ex)
            break
    return dict(refusal=c.t, a=c.a, cd=c.contrast_depth, e=c.e, reason=reason, rows=rows)


def gate():
    """Parametrized copy at P=11, original seed must give the delivered traces line for line."""
    assert P == 11
    ok = {}
    for cap, w in ((252, 6), (390, 144)):
        res = run_chart(cap, w, (1, -1, 0, 0), 2200, keep=True)
        lines = [json.dumps([t, e, [str(v) for v in vals], b, [str(v) for v in con], a]) + '\n'
                 for t, e, vals, b, con, a in res['rows']]
        delivered = open(os.path.join(os.environ.get('CRAM_BUNDLE', '../bundle'), 'results', f'trace-{w}.jsonl')).read()
        ok[w] = (''.join(lines) == delivered, res['refusal'], len(lines))
    print(json.dumps(ok))
    assert all(v[0] for v in ok.values())


def oracle_cross(seed, rows, w, W1, cap):
    """Compare fields and scales to two finite rings. The last three digit-loss
    fields retain their archived names and measure observed agreement of the rings."""
    T = len(rows) - 1
    o1 = O.run(P, seed, W1, T, C.BACK)
    o2 = O.run(P, seed, W1 + 16, T, C.BACK)
    if len(o1) < T + 1 or o1[-1] is None or o2[-1] is None:
        return dict(status="oracle-unresolved")
    mism, minknown, escale = 0, 10 ** 9, 0
    dmin, dmax, dlast = 10 ** 9, -10 ** 9, None
    for (t, e, vals, b, con, a), (e1, s1), (e2, s2) in zip(rows, o1, o2):
        k = O.agree(s1, s2, P, W1)
        minknown = min(minknown, k)
        if e1 != e or e2 != e:
            escale += 1
        diff = (cap - a) - (W1 - k)      # chart depth spent minus observed two-ring loss
        dmin, dmax, dlast = min(dmin, diff), max(dmax, diff), diff
        ref = [s1[0] % P ** w, s1[3] % P ** w, s1[1] % P ** w, s1[4] % P ** w,
               s1[2] % P ** w, s1[5] % P ** w]
        if ref != vals:
            mism += 1
    return dict(status="ok", steps=T + 1, field_mismatch_steps=mism, scale_mismatch_steps=escale,
                oracle_min_known_digits=minknown, true_consumption_final=W1 - k,
                chart_minus_true_consumption=[dmin, dmax, dlast])


def exact_cross(seed, rows, w, T0):
    ex = X.run(P, seed, min(T0, len(rows) - 1), C.BACK)
    bad = 0
    for (t, e, vals, b, con, a), (e2, st) in zip(rows[:T0 + 1], ex):
        ref = [X.modp(st[i], P, w) for i in (0, 3, 1, 4, 2, 5)]
        if ref != vals or e2 != e:
            bad += 1
    return dict(exact_steps=min(T0 + 1, len(rows)), exact_mismatch_steps=bad)


SEEDS = [(1, -1, 0, 0), (1, 0, 0, 0), (2, -1, 0, 0), (1, 1, 0, 0), (3, -2, 0, 0), (2, 2, 0, 0),
         (-1, 2, 0, 0), (1, -1, 1, 0), (1, -1, 0, 1), (0, 0, 1, -1), (1, 0, 1, 0), (2, -1, 1, 1),
         (1, -1, 2, -1)]


def pulses(cap, w, steps, W1, T0, which=None):
    for seed in (SEEDS if which is None else [SEEDS[i] for i in which]):
        res = run_chart(cap, w, seed, steps, keep=True)
        rows = res.pop('rows')
        rec = dict(p=P, seed=seed, cap=cap, w=w, **res)
        if len(rows) > 1:
            rec.update(exact_cross(seed, rows, w, T0))
            W = W1
            while True:
                oc = oracle_cross(seed, rows, w, W, cap)
                if oc['status'] == 'ok' and oc['oracle_min_known_digits'] >= w + 8:
                    break
                if W > 8 * W1:
                    break
                W *= 2
            rec['oracle_W'] = W
            rec.update(oc)
        print(json.dumps(rec), flush=True)


def seeds_mode(cap, w, steps, W1, T0, seeds):
    for seed in seeds:
        res = run_chart(cap, w, seed, steps, keep=True)
        rows = res.pop('rows')
        rec = dict(p=P, seed=seed, cap=cap, w=w, **res)
        if len(rows) > 1:
            rec.update(exact_cross(seed, rows, w, T0))
            W = W1
            while True:
                oc = oracle_cross(seed, rows, w, W, cap)
                if oc['status'] == 'ok' and oc['oracle_min_known_digits'] >= w + 8:
                    break
                if W > 8 * W1:
                    break
                W *= 2
            rec['oracle_W'] = W
            rec.update(oc)
        print(json.dumps(rec), flush=True)


def nsweep(w, lo, hi, step, seed, steps):
    for cap in range(lo, hi + 1, step):
        r = run_chart(cap, w, seed, steps)
        print(json.dumps(dict(p=P, seed=seed, cap=cap, w=w, refusal=r['refusal'], a=r['a'],
                              cd=r['cd'], reason=r['reason'])), flush=True)


if __name__ == "__main__":
    m = sys.argv[1]
    if m == "gate":
        gate()
    elif m == "pulses":
        cap, w, steps, W1, T0 = map(int, sys.argv[2:7])
        which = None if len(sys.argv) < 8 else [int(x) for x in sys.argv[7].split(',')]
        pulses(cap, w, steps, W1, T0, which)
    elif m == "seeds":
        cap, w, steps, W1, T0 = map(int, sys.argv[2:7])
        seeds = [tuple(int(x) for x in t.split(',')) for t in sys.argv[7].split(';')]
        seeds_mode(cap, w, steps, W1, T0, seeds)
    elif m == "pairs":
        seed = tuple(int(x) for x in sys.argv[2].split(','))
        steps = int(sys.argv[3])
        for pr in sys.argv[4:]:
            cap, w = map(int, pr.split(':'))
            r = run_chart(cap, w, seed, steps)
            print(json.dumps(dict(p=P, seed=seed, cap=cap, w=w, refusal=r['refusal'], a=r['a'],
                                  cd=r['cd'], e=r['e'], reason=r['reason'])), flush=True)
    elif m == "nsweep":
        w, lo, hi, step, steps = map(int, sys.argv[2:7])
        seed = tuple(int(x) for x in sys.argv[7].split(',')) if len(sys.argv) > 7 else (1, -1, 0, 0)
        nsweep(w, lo, hi, step, seed, steps)
