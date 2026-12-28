"""wf_d2b_why.py -- WF-D2b: why the SLUB gate failed at one page, and why H10 fails on SLUB (whiteFront). Integers only.
Reads wf_d2_slub_pages.csv (written by wf_d2_slub.py). Part 1: the white-centre difference between the two imagings, page by page (per mille of the ROI width), and which pages sit within that difference of the side line (500).
Part 2: the pooled ink share (mx < 80) of the SLUB interiors against the facsimile's, the SLUB ink threshold that gives the facsimile's pooled ink share (a calibration, Claude's choice, reported beside), and H10 at it.
evaluate() is executed from the text of wf_d1_family.py."""
import csv, json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wf_measure as wm
HERE = os.path.dirname(os.path.abspath(__file__))
LEDGER = '/home/claude/results/white_gradient_follow_out.csv'
PAGES = json.load(open('/home/claude/agents/whiteFront/work/wdl_pagefiles.json'))
rows = list(csv.DictReader(open(LEDGER)))
order = [int(r['pdf_page']) for r in rows]
runs = {int(r['pdf_page']): r['run'] for r in rows}
ONE = 'pdf 49-53'
def run_pages(name):
    return [pg for pg in order if runs[pg] == name]
d1 = open(os.path.join(HERE, 'wf_d1_family.py')).read()
a_, b_ = d1.index('def evaluate(st, p):'), d1.index('# ---------------------------------------------------------------- A.')
ns = dict(np=np, order=order, runs=runs, LONG=['pdf 32-48', 'pdf 54-63', 'pdf 65-78'], ONE=ONE, run_pages=run_pages)
exec(compile(d1[a_:b_], 'wf_d1_family.py:evaluate', 'exec'), ns)
evaluate = ns['evaluate']
BASE = dict(wm.BASE)
t00 = time.time()
# ---------------------------------------------------------- part 1
pc = {int(r['pdf_page']): r for r in csv.DictReader(open(HERE + '/wf_d2_slub_pages.csv'))}
dcx = {pg: int(pc[pg]['cx_slub_200']) - int(pc[pg]['cx_facsimile_200']) for pg in order}
ad = sorted(abs(v) for v in dcx.values())
print(f'1. white-centre x, SLUB minus facsimile at 200, per mille of the ROI width, 78 pages: smallest {min(dcx.values())}, largest {max(dcx.values())}; median of the absolute differences {ad[len(ad) // 2 - 1]}/{ad[len(ad) // 2]} (39th/40th of 78 sorted); pages with absolute difference of 20 or more: {sum(1 for v in ad if v >= 20)}; 30 or more: {sum(1 for v in ad if v >= 30)}')
mx_d = max(ad)
near = [(pg, int(pc[pg]['cx_facsimile_200']) - 500, int(pc[pg]['cx_slub_200']) - 500) for pg in order if min(abs(int(pc[pg]['cx_facsimile_200']) - 500), abs(int(pc[pg]['cx_slub_200']) - 500)) <= mx_d]
print(f'   pages whose white centre lies within the largest difference ({mx_d}) of the side line 500 in either imaging (pdf page, facsimile cx-500, SLUB cx-500): {near}')
flip = [pg for pg in order if pc[pg]['side_facsimile_200'] != pc[pg]['side_slub_200']]
print(f'   pages where the side letter differs: {flip}; of the {len(near)} pages within {mx_d} of the line, {len([p for p in near if p[0] in flip])} differ')
long_pgs = set(run_pages('pdf 32-48') + run_pages('pdf 54-63') + run_pages('pdf 65-78'))
print(f'   among the {len(long_pgs)} pages of the three long runs, pages within {mx_d} of the line: {[p[0] for p in near if p[0] in long_pgs]}')
# ---------------------------------------------------------- part 2
wpath = lambda pg: PAGES[str(pg)]
spath = lambda pg: f'/home/claude/agents/whiteFront/slub/slub_{pg:03d}.jpg'
HM = {'W': np.zeros(256, dtype=np.int64), 'S': np.zeros(256, dtype=np.int64)}
TOT = {'W': 0, 'S': 0}
for img, pf in (('W', wpath), ('S', spath)):
    for pg in order:
        sub = wm.roi(wm.load_rgb(pf(pg)), BASE)
        mxv = sub.max(axis=2)
        HM[img] += np.bincount(mxv.ravel(), minlength=256)
        TOT[img] += mxv.size
cum = {k: np.concatenate([[0], np.cumsum(HM[k])]) for k in HM}   # cum[k][t] = pixels with mx < t
target = int(cum['W'][80])
best = min(((abs(int(cum['S'][t]) * TOT['W'] - target * TOT['S']), t) for t in range(20, 200)))
TI = best[1]
print(f'2. pooled ink pixels (mx < 80) over the 78 interiors: facsimile {target} of {TOT["W"]} = {target * 1000000 // TOT["W"]} per million; SLUB at 80: {int(cum["S"][80])} of {TOT["S"]} = {int(cum["S"][80]) * 1000000 // TOT["S"]} per million')
print(f'   calibrated SLUB ink threshold (same pooled ink share as the facsimile at 80): {TI}; per million {int(cum["S"][TI]) * 1000000 // TOT["S"]} (at {TI - 1}: {int(cum["S"][TI - 1]) * 1000000 // TOT["S"]}, at {TI + 1}: {int(cum["S"][TI + 1]) * 1000000 // TOT["S"]})')
fmt = lambda res, k: '/'.join(str(x) for x in (res[k] if not isinstance(res[k][0], tuple) else sum(res[k], ())))
for lab, ink in (('SLUB at ink 80 (base)', 80), (f'SLUB at ink {TI} (calibrated)', TI)):
    p = {**BASE, 'ink': ink}
    st = {pg: wm.measure(wm.roi(wm.load_rgb(spath(pg)), p), p) for pg in order}
    res, ok, _ = evaluate(st, p)
    print(f'   {lab}: pass vector', ''.join('1' if ok[f'H{i}'] else '0' for i in range(1, 12)), '| H1', res['H1'], 'H9', fmt(res, 'H9'), 'H10', fmt(res, 'H10'))
    (i1, p1, r1, q1), (i2, p2, r2, q2) = res['H10']
    print(f'      H10 ink per million px in white-dominant cells / in the other cells: F51-F60 {i1 * 1000000 // p1} / {r1 * 1000000 // q1} (needs white at least 4/5 of the rest); F46-F50 {i2 * 1000000 // p2} / {r2 * 1000000 // q2} (needs white under 1/5 of the rest)')
base_row = [r for r in csv.DictReader(open(HERE + '/wf_d1_family.csv')) if r['axis'] == 'wmn' and r['value'] == '200'][0]
v = [int(x) for x in base_row['H10_counts'].split('/')]
print(f'   facsimile at ink 80: ink per million px in white-dominant cells / in the other cells: F51-F60 {v[0] * 1000000 // v[1]} / {v[2] * 1000000 // v[3]}; F46-F50 {v[4] * 1000000 // v[5]} / {v[6] * 1000000 // v[7]}')
print(f'total {round(time.time() - t00, 1)} s')
