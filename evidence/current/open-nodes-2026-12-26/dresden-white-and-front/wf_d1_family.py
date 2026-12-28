"""wf_d1_family.py -- WF-D1: rebuild the measurement, check it reproduces the earlier ledger, then vary one threshold at a time and track the headline results H1 to H11.
Usage: python3 -I wf_d1_family.py out.csv
Integers only. Pass conditions (fixed before the run, in PREREG.md and the comments here):
 H1  F29-F45, F51-F60, F61-F74 change side at every fold (38 of 38)           H2  F46-F50 keeps one side (0 of 4 changes)
 H3  the centre turns back at every interior page of those four runs (38 of 38)
 H4  side changes over the 68 folds inside the six runs: at least 45          H5  warmer half changes side over the same 68 folds: at least 45
 H6  warmth falls at more folds than it rises (78 folds)
 H7  pooled units (R|L folds): outer columns redder, outer columns warmer, fold columns whiter, each in a majority of the units
 H8  top third holds more white than the bottom third on at least 55 of 78 pages (70 per cent)
 H9  white-dominant cells (white > half the cell) hold less than half the ink per pixel of the other cells (all 78 pages)
 H10 F51-F60 white written on as much as the rest (ratio at least 4/5) and F46-F50 nearly clear (ratio under 1/5)
 H11 white on both sides of a fold in the same row band (edge cells at least `cell` per mille): R|L folds carry more than 4 times the bands of L|R folds"""
import csv, json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wf_measure as wm

LEDGER = '/home/claude/results/white_gradient_follow_out.csv'
PAGES = json.load(open('/home/claude/agents/whiteFront/work/wdl_pagefiles.json'))
rows = list(csv.DictReader(open(LEDGER)))
order = [int(r['pdf_page']) for r in rows]
runs = {int(r['pdf_page']): r['run'] for r in rows}
LONG = ['pdf 32-48', 'pdf 54-63', 'pdf 65-78']
ONE = 'pdf 49-53'
t00 = time.time()
RGB = {pg: wm.load_rgb(PAGES[str(pg)] if str(pg) in PAGES else PAGES[pg]) for pg in order}
print('pages loaded:', len(RGB), 'sizes:', sorted({v.shape[:2] for v in RGB.values()}), round(time.time() - t00, 1), 's', flush=True)

def stats_at(p):
    return {pg: wm.measure(wm.roi(RGB[pg], p), p) for pg in order}

def run_pages(name):
    return [pg for pg in order if runs[pg] == name]

def evaluate(st, p):
    n = len(order)
    side = {pg: ('R' if st[pg]['cx'] > p['mid'] else 'L') for pg in order}
    folds = [(order[i], order[(i + 1) % n]) for i in range(n)]
    inrun = [(a, b) for a, b in folds if runs[a] == runs[b] and runs[a] != 'pale leaf']
    res = {}
    ch = lambda lst: sum(1 for a, b in lst if side[a] != side[b])
    long_folds = [(a, b) for a, b in inrun if runs[a] in LONG]
    res['H1'] = (ch(long_folds), len(long_folds))
    one_folds = [(a, b) for a, b in inrun if runs[a] == ONE]
    res['H2'] = (ch(one_folds), len(one_folds))
    turns = tot = 0
    for rn in LONG + [ONE]:
        pgs = run_pages(rn)
        for i in range(1, len(pgs) - 1):
            d1 = st[pgs[i]]['cx'] - st[pgs[i - 1]]['cx']
            d2 = st[pgs[i + 1]]['cx'] - st[pgs[i]]['cx']
            tot += 1
            turns += (d1 * d2 < 0)
    res['H3'] = (turns, tot)
    res['H4'] = (ch(inrun), len(inrun))
    wh = {pg: ('R' if st[pg]['gr_w'] * st[pg]['gl_px'] > st[pg]['gl_w'] * st[pg]['gr_px'] else 'L') for pg in order}
    res['H5'] = (sum(1 for a, b in inrun if wh[a] != wh[b]), len(inrun))
    falls = sum(1 for a, b in folds if st[b]['g_w'] * st[a]['g_px'] < st[a]['g_w'] * st[b]['g_px'])
    rises = sum(1 for a, b in folds if st[b]['g_w'] * st[a]['g_px'] > st[a]['g_w'] * st[b]['g_px'])
    res['H6'] = (falls, rises)
    X = Y = Z = nu = 0
    for a, b in folds:
        if side[a] == 'R' and side[b] == 'L':
            nu += 1
            Wa, Wb = st[a]['W'].sum(axis=0), st[b]['W'].sum(axis=0)
            Ra, Rb = st[a]['R'].sum(axis=0), st[b]['R'].sum(axis=0)
            Ga, Gb = st[a]['G'].sum(axis=0), st[b]['G'].sum(axis=0)
            Sa, Sb = st[a]['S'].sum(axis=0), st[b]['S'].sum(axis=0)
            Za, Zb = st[a]['Z'].sum(axis=0), st[b]['Z'].sum(axis=0)
            w_out, w_fold = int(Wa[0] + Wb[-1]), int(Wa[-1] + Wb[0])
            z_out, z_fold = int(Za[0] + Zb[-1]), int(Za[-1] + Zb[0])
            r_out, r_fold = int(Ra[0] + Rb[-1]), int(Ra[-1] + Rb[0])
            g_out, g_fold = int(Ga[0] + Gb[-1]), int(Ga[-1] + Gb[0])
            s_out, s_fold = int(Sa[0] + Sb[-1]), int(Sa[-1] + Sb[0])
            Z += (w_fold * z_out > w_out * z_fold)
            X += (r_out * g_fold > r_fold * g_out)
            Y += (s_out * g_fold > s_fold * g_out)
    res['H7'] = (X, Y, Z, nu)
    res['H8'] = (sum(1 for pg in order if st[pg]['white_third'][0] > st[pg]['white_third'][2]), n)
    def ink_ratio(pgs):
        ii = pi = it = pt = 0
        for pg in pgs:
            sel = 2 * st[pg]['W'] > st[pg]['Z']
            ii += int(st[pg]['I'][sel].sum()); pi += int(st[pg]['Z'][sel].sum())
            it += int(st[pg]['I'].sum()); pt += int(st[pg]['Z'].sum())
        return ii, pi, it - ii, pt - pi
    a9 = ink_ratio(order)
    res['H9'] = a9
    res['H10'] = (ink_ratio(run_pages('pdf 54-63')), ink_ratio(run_pages(ONE)))
    T = p['cell']
    rl = lr = 0
    for a, b in folds:
        typ = side[a] + side[b]
        if typ in ('RL', 'LR'):
            sa = st[a]['W'][:, -1] * 1000 // st[a]['Z'][:, -1]
            sb = st[b]['W'][:, 0] * 1000 // st[b]['Z'][:, 0]
            nb = int(np.count_nonzero((sa >= T) & (sb >= T)))
            if typ == 'RL':
                rl += nb
            else:
                lr += nb
    res['H11'] = (rl, lr)
    ok = {}
    ok['H1'] = res['H1'][0] == res['H1'][1]
    ok['H2'] = res['H2'][0] == 0
    ok['H3'] = res['H3'][0] == res['H3'][1]
    ok['H4'] = res['H4'][0] >= 45
    ok['H5'] = res['H5'][0] >= 45
    ok['H6'] = falls > rises
    ok['H7'] = 2 * X > nu and 2 * Y > nu and 2 * Z > nu
    ok['H8'] = 10 * res['H8'][0] >= 7 * n
    ii, pi, ir, pr = a9
    ok['H9'] = pi > 0 and 2 * ii * pr < ir * pi
    (i1, p1, r1, q1), (i2, p2, r2, q2) = res['H10']
    ok['H10'] = (p1 > 0 and 5 * i1 * q1 >= 4 * r1 * p1) and (p2 > 0 and 5 * i2 * q2 < r2 * p2)
    ok['H11'] = rl > 4 * lr
    return res, ok, side

# ---------------------------------------------------------------- A. reproduction of the earlier ledger
base = dict(wm.BASE)
st = {t: stats_at({**base, 'wmn': t}) for t in (190, 200, 210)}
mism = tot = 0
bad_cols = {}
def cmp(col, a, b):
    global mism, tot
    tot += 1
    if a != b:
        mism += 1
        bad_cols[col] = bad_cols.get(col, 0) + 1
vec = lambda s: [int(x) for x in s.split('/')]
for r in rows:
    pg = int(r['pdf_page'])
    s200, s190, s210 = st[200][pg], st[190][pg], st[210][pg]
    for col, val in (('interior_px', s200['interior']), ('ink_px', s200['counts'][0]), ('blue_px', s200['counts'][1]), ('red_px', s200['counts'][2]), ('white_px', s200['counts'][3]),
                     ('grey_px', s200['counts'][4]), ('beige_px', s200['counts'][5]), ('white_cx_per_mille_floor', s200['cx']), ('white_cy_per_mille_floor', s200['cy']),
                     ('white_cx_190', s190['cx']), ('white_cx_210', s210['cx']), ('white_px_190', s190['counts'][3]), ('white_px_210', s210['counts'][3]),
                     ('white_left_half_px', s200['white_left']), ('white_right_half_px', s200['white_right']), ('ground_px', s200['g_px']), ('ground_w_sum', s200['g_w']),
                     ('ground_left_px', s200['gl_px']), ('ground_left_w_sum', s200['gl_w']), ('ground_right_px', s200['gr_px']), ('ground_right_w_sum', s200['gr_w']),
                     ('ground_top_px', s200['g_third_px'][0]), ('ground_mid_px', s200['g_third_px'][1]), ('ground_bottom_px', s200['g_third_px'][2]),
                     ('ground_top_w_sum', s200['g_third_w'][0]), ('ground_mid_w_sum', s200['g_third_w'][1]), ('ground_bottom_w_sum', s200['g_third_w'][2]),
                     ('white_top_px', s200['white_third'][0]), ('white_mid_px', s200['white_third'][1]), ('white_bottom_px', s200['white_third'][2])):
        cmp(col, int(r[col]), val)
    for col, s_, v in (('side_190', 'R' if s190['cx'] > 500 else 'L', r['side_190']), ('side_200', 'R' if s200['cx'] > 500 else 'L', r['side_200']), ('side_210', 'R' if s210['cx'] > 500 else 'L', r['side_210'])):
        cmp(col, s_, v)
    for col, v in (('white_rowband_px', s200['rowband_px']), ('white_column_px', s200['W'].sum(axis=0).tolist()), ('ground_column_w_sum', s200['S'].sum(axis=0).tolist()), ('ground_column_px', s200['G'].sum(axis=0).tolist())):
        for a, b in zip(vec(r[col]), v):
            cmp(col, a, int(b))
print(f'A. the rebuilt measurement against the earlier ledger {os.path.basename(LEDGER)}: {tot - mism} of {tot} compared values equal on 78 pages (class pixel counts, white centre x and y at 190/200/210, side letters, halves, thirds, ground sums, 24 row bands, 12 column counts); differing values: {mism} {bad_cols}', flush=True)
base_res, base_ok, base_side = evaluate(st[200], base)
print('   base point results:', {k: v for k, v in base_res.items()}, '| pass:', base_ok, flush=True)
# ---------------------------------------------------------------- B. the family
AXES = [('wmn', [180, 190, 200, 210, 220]), ('wsp', [20, 25, 30, 35, 40]), ('ink', [60, 70, 80, 90, 100]), ('redw', [35, 40, 45, 50, 55]), ('redrg', [10, 15, 20, 25, 30]),
        ('blue', [5, 10, 15, 20]), ('gsp', [16, 19, 22, 25, 28]), ('x0', [8, 12, 16]), ('y0', [4, 6, 8]), ('grid', [(16, 8), (24, 12), (32, 16), (48, 24)]),
        ('cell', [200, 250, 300, 350, 400]), ('mid', [480, 500, 520])]
table = []
cache = {}
for axis, vals in AXES:
    for v in vals:
        p = dict(base)
        if axis == 'x0':
            p['x0'], p['x1'] = v, 100 - v
        elif axis == 'y0':
            p['y0'], p['y1'] = v, 100 - v
        elif axis == 'grid':
            p['rows'], p['cols'] = v
        else:
            p[axis] = v
        pixel_key = tuple((k, p[k]) for k in ('wmn', 'wsp', 'ink', 'redw', 'redrg', 'blue', 'gsp', 'x0', 'x1', 'y0', 'y1', 'rows', 'cols'))
        if pixel_key not in cache:
            cache[pixel_key] = st[200] if pixel_key == tuple((k, base[k]) for k in ('wmn', 'wsp', 'ink', 'redw', 'redrg', 'blue', 'gsp', 'x0', 'x1', 'y0', 'y1', 'rows', 'cols')) else (st[p['wmn']] if (axis == 'wmn' and p['wmn'] in st) else stats_at(p))
        res, ok, _ = evaluate(cache[pixel_key], p)
        table.append(dict(axis=axis, value=str(v), **{f'{k}_pass': ok[k] for k in ok}, **{f'{k}_counts': '/'.join(str(x) for x in (res[k] if not isinstance(res[k][0], tuple) else sum(res[k], ()))) for k in res}))
        print(f'   {axis}={v}: pass {"".join("1" if ok[f"H{i}"] else "0" for i in range(1, 12))} | H1 {res["H1"]} H2 {res["H2"]} H3 {res["H3"]} H4 {res["H4"]} H5 {res["H5"]} H6 falls/rises {res["H6"]} H7 {res["H7"]} H8 {res["H8"]} H11 R|L, L|R {res["H11"]}', flush=True)
with open(sys.argv[1], 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(table[0].keys()))
    w.writeheader()
    w.writerows(table)
print(f'family: {len(table)} points; time {round(time.time() - t00, 1)} s', flush=True)
# ---------------------------------------------------------------- C. which results are stable
print('C. stability (STABLE = the pass condition holds at every one of the points of the family):')
for i in range(1, 12):
    k = f'H{i}_pass'
    fails = [(r['axis'], r['value']) for r in table if not r[k]]
    if not fails:
        print(f'   H{i}: STABLE at all {len(table)} points')
    else:
        axes_ok = [ax for ax, _ in AXES if all(r[k] for r in table if r['axis'] == ax)]
        print(f'   H{i}: fails at {len(fails)} of {len(table)} points: {fails}; holds on every point of the axes: {axes_ok}')
print('total', round(time.time() - t00, 1), 's')
