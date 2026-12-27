"""wf_d2_slub.py -- WF-D2: the second-imaging gate (whiteFront).
Usage: python3 -I wf_d2_slub.py sources.tsv pages.csv
Same measuring transform (wf_measure.py = the rebuild of TONE5_v1), same ROI fractions and thresholds, applied to the 78 SLUB page images
(IIIF 'medium' derivative, 1000 x 2024; canvas index = pdf page index) and compared with the facsimile (WDL 11621 PDF) by side strings.
Pre-registered in PREREG.md (WF-D2): PASS iff the side strings of F29-F45 (pdf 32-48), F61-F74 (pdf 65-78) and F51-F60 (pdf 54-63) are identical to the facsimile's at the base thresholds.
Reported beside the gate (not part of its pass condition): thresholds 180..220, the white threshold that gives the facsimile's pooled white share at 200 (Claude's choice, a calibration),
H1-H11 of WF-D1 at the base point (evaluate() is executed from the text of wf_d1_family.py, so D1 and D2 use the same code), a shift control, the exact count of arrangements, a canvas-index check.
Integers only (no floating point on a result path)."""
import csv, hashlib, io, itertools, json, math, os, sys, time
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wf_measure as wm
HERE = os.path.dirname(os.path.abspath(__file__))
LEDGER = '/home/claude/results/white_gradient_follow_out.csv'
WORK = '/home/claude/agents/whiteFront/work'
SLUBDIR = '/home/claude/agents/whiteFront/slub'
PAGES = json.load(open(f'{WORK}/wdl_pagefiles.json'))
rows = list(csv.DictReader(open(LEDGER)))
order = [int(r['pdf_page']) for r in rows]
runs = {int(r['pdf_page']): r['run'] for r in rows}
ledger_side = {int(r['pdf_page']): r['side_200'] for r in rows}
LONG = ['pdf 32-48', 'pdf 65-78', 'pdf 54-63']
LABEL = {'pdf 32-48': 'F29-F45', 'pdf 54-63': 'F51-F60', 'pdf 65-78': 'F61-F74'}
ONE = 'pdf 49-53'
BASE = dict(wm.BASE)
def run_pages(name):
    return [pg for pg in order if runs[pg] == name]
d1 = open(os.path.join(HERE, 'wf_d1_family.py')).read()
a_, b_ = d1.index('def evaluate(st, p):'), d1.index('# ---------------------------------------------------------------- A.')
ns = dict(np=np, order=order, runs=runs, LONG=['pdf 32-48', 'pdf 54-63', 'pdf 65-78'], ONE=ONE, run_pages=run_pages)
exec(compile(d1[a_:b_], 'wf_d1_family.py:evaluate', 'exec'), ns)
evaluate = ns['evaluate']
wdl_path = lambda pg: PAGES[str(pg)]
slub_path = lambda pg: f'{SLUBDIR}/slub_{pg:03d}.jpg'
t00 = time.time()

def icc_desc(im):
    icc = im.info.get('icc_profile')
    if not icc:
        return 'none'
    try:
        from PIL import ImageCms
        return ImageCms.getProfileDescription(ImageCms.ImageCmsProfile(io.BytesIO(icc))).strip() + f' ({len(icc)} bytes)'
    except Exception as e:
        return f'present ({len(icc)} bytes), description not read: {type(e).__name__}'

def hist_white(sub, p):
    """mn histogram of exactly the pixels that are 'white' at threshold t = (mn >= t) among those with spread <= wsp and not blue (blue wins over white; red cannot occur at spread <= 30; ink cannot occur at mn >= 100)"""
    R, G, B = (sub[..., i].astype(np.int16) for i in range(3))
    mx = np.maximum(np.maximum(R, G), B)
    mn = np.minimum(np.minimum(R, G), B)
    ok = ((mx - mn) <= p['wsp']) & ((B - R) < p['blue'])
    return np.bincount(mn[ok].ravel(), minlength=256)

# ------------------------------------------------------------ 0. provenance of the SLUB files
stored = {}
for ln in open(f'{WORK}/slub_sha256.txt'):
    h, pth = ln.split()
    stored[os.path.basename(pth)] = h
urls = {}
for ln in open(f'{WORK}/slub_urls.tsv'):
    i, lab, u = ln.rstrip('\n').split('\t')
    urls[int(i)] = (lab, u)
src_rows = []
eq = 0
for pg in range(1, 79):
    pth = slub_path(pg)
    data = open(pth, 'rb').read()
    h = hashlib.sha256(data).hexdigest()
    eq += (h == stored[os.path.basename(pth)])
    with Image.open(pth) as im:
        src_rows.append((pg, urls[pg][0], urls[pg][1], h, len(data), im.size[0], im.size[1], icc_desc(im)))
print(f'0. SLUB files: sha256 recomputed equals the stored list for {eq} of 78; sizes {sorted({(r[5], r[6]) for r in src_rows})}; ICC profiles in the SLUB files: {sorted({r[7] for r in src_rows})}', flush=True)
with open(sys.argv[1], 'w') as f:
    f.write('canvas_index\tlabel\turl\tsha256\tbytes\twidth\theight\ticc_profile\n')
    for r in src_rows:
        f.write('\t'.join(str(x) for x in r) + '\n')
wdl_icc = {}
for pg in order:
    pth = wdl_path(pg)
    if pth.endswith('.jpg'):
        with Image.open(pth) as im:
            wdl_icc[icc_desc(im)] = wdl_icc.get(icc_desc(im), 0) + 1
    else:
        wdl_icc['(raster, not a JPEG file: ' + os.path.splitext(pth)[1] + ')'] = wdl_icc.get('(raster, not a JPEG file: ' + os.path.splitext(pth)[1] + ')', 0) + 1
print('   WDL page files (extracted by pdfimages -j; JPEG streams byte-identical to the PDF): ICC profiles', wdl_icc, flush=True)

# ------------------------------------------------------------ 1. pass 1: histograms, to find the calibrated threshold
H = {'W': {}, 'S': {}}
INT = {'W': {}, 'S': {}}
for img, pf in (('W', wdl_path), ('S', slub_path)):
    for pg in order:
        sub = wm.roi(wm.load_rgb(pf(pg)), BASE)
        H[img][pg] = hist_white(sub, BASE)
        INT[img][pg] = sub.shape[0] * sub.shape[1]
tot = {k: sum(INT[k].values()) for k in INT}
share = {k: np.sum([np.cumsum(H[k][pg][::-1])[::-1] for pg in order], axis=0) for k in H}   # share[k][t] = white pixels at threshold t
target = int(share['W'][200])
best = None
for t in range(100, 256):
    d = abs(int(share['S'][t]) * tot['W'] - target * tot['S'])
    if best is None or d < best[0]:
        best = (d, t)
TSTAR = best[1]
print(f'1. pooled white pixels over the 78 interiors at threshold 200, facsimile: {target} of {tot["W"]} ; SLUB at 200: {int(share["S"][200])} of {tot["S"]}; per million: facsimile {target * 1000000 // tot["W"]}, SLUB at 200 {int(share["S"][200]) * 1000000 // tot["S"]}', flush=True)
print(f'   calibrated SLUB white threshold (same pooled white share as the facsimile at 200, integer cross-multiplied): t* = {TSTAR}; per million at t*: {int(share["S"][TSTAR]) * 1000000 // tot["S"]}; at t*-1: {int(share["S"][TSTAR - 1]) * 1000000 // tot["S"]}; at t*+1: {int(share["S"][TSTAR + 1]) * 1000000 // tot["S"]}', flush=True)

# ------------------------------------------------------------ 2. pass 2: measure at the thresholds
TS = sorted({180, 190, 200, 210, 220, TSTAR})
ST = {'W': {t: {} for t in TS}, 'S': {t: {} for t in TS}}
for img, pf in (('W', wdl_path), ('S', slub_path)):
    for pg in order:
        sub = wm.roi(wm.load_rgb(pf(pg)), BASE)
        for t in TS:
            ST[img][t][pg] = wm.measure(sub, {**BASE, 'wmn': t})
print(f'2. measured both imagings at white thresholds {TS}; {round(time.time() - t00, 1)} s', flush=True)
ok_hist = all(int(np.cumsum(H[img][pg][::-1])[::-1][200]) == ST[img][200][pg]['counts'][3] for img in 'WS' for pg in order)
print(f'   control: the histogram count of white at 200 equals the class count of the transform on all 156 page images: {ok_hist}', flush=True)
side = lambda st, pg, t: 'R' if st[t][pg]['cx'] > BASE['mid'] else 'L'
sstr = lambda img, t, pgs: ''.join(side(ST[img], pg, t) for pg in pgs)
ledger_ok = all(ledger_side[pg] == side(ST['W'], pg, 200) for pg in order)
print(f'   control: the facsimile side letters at 200 rebuilt here equal the earlier ledger side_200 on all 78 pages: {ledger_ok}', flush=True)

# ------------------------------------------------------------ 3. THE GATE (pre-registered): identical side strings at the base thresholds
print('3. GATE at the base thresholds (wmn 200, wsp 30, ink 80, ...; ROI 12-88 % x, 6-94 % y):')
gate = []
for rn in LONG:
    pgs = run_pages(rn)
    sw, ss = sstr('W', 200, pgs), sstr('S', 200, pgs)
    diff = [pgs[i] for i in range(len(pgs)) if sw[i] != ss[i]]
    gate.append(sw == ss)
    print(f'   {LABEL[rn]} ({rn}, {len(pgs)} pages): facsimile {sw} | SLUB {ss} | identical {sw == ss} | differing pdf pages {diff}', flush=True)
print(f'   WF-D2 verdict as pre-registered: {"PASS" if all(gate) else "FAIL"} (three strings identical: {gate})', flush=True)
# the other run of the earlier report, beside
pgs1 = run_pages(ONE)
print(f'   beside: F46-F50 (pdf 49-53) facsimile {sstr("W", 200, pgs1)} | SLUB {sstr("S", 200, pgs1)}', flush=True)
# every page: how many of the 78 side letters agree
agree = sum(1 for pg in order if side(ST['W'], pg, 200) == side(ST['S'], pg, 200))
print(f'   all 78 pages: side letter equal at the base thresholds on {agree} of 78', flush=True)
shift = []
for rn in LONG:
    pgs = run_pages(rn)
    sw, ss = sstr('W', 200, pgs), sstr('S', 200, pgs)
    shift.append(f'{LABEL[rn]}: {sum(1 for i in range(len(pgs) - 1) if ss[i] == sw[i + 1])} of {len(pgs) - 1}')
print('   shift control (SLUB page i against facsimile page i+1; a gate that cannot fail would not tell the difference):', '; '.join(shift), flush=True)

# ------------------------------------------------------------ 4. the exact count of arrangements for the side strings
def n_runs(a, b, m):
    if a == 0 or b == 0:
        return 1 if m == 1 else 0
    if m < 2:
        return 0
    k = m // 2
    if m % 2 == 0:
        return 2 * math.comb(a - 1, k - 1) * math.comb(b - 1, k - 1)
    return math.comb(a - 1, k) * math.comb(b - 1, k - 1) + math.comb(a - 1, k - 1) * math.comb(b - 1, k)
def n_at_least(a, b, changes):
    return sum(n_runs(a, b, m) for m in range(changes + 1, a + b + 1))
okb = True
for n_, a_n in ((10, 5), (9, 4), (8, 4), (7, 2)):
    cnt = {}
    for comb in itertools.combinations(range(n_), a_n):
        s = [0] * n_
        for i in comb:
            s[i] = 1
        m = 1 + sum(1 for i in range(n_ - 1) if s[i] != s[i + 1])
        cnt[m] = cnt.get(m, 0) + 1
    okb &= all(cnt.get(m, 0) == n_runs(a_n, n_ - a_n, m) for m in range(1, n_ + 1))
print(f'4. control of the counting formula against brute force on 4 small cases: {okb}')
for img, nm in (('W', 'facsimile'), ('S', 'SLUB')):
    for rn in LONG:
        s = sstr(img, 200, run_pages(rn))
        ra, lb = s.count('R'), s.count('L')
        ch = sum(1 for i in range(len(s) - 1) if s[i] != s[i + 1])
        print(f'   {nm} {LABEL[rn]}: {ra} R and {lb} L, {ch} side changes of {len(s) - 1} folds; arrangements of these letters with at least {ch} changes: {n_at_least(ra, lb, ch)} of {math.comb(len(s), ra)}')

# ------------------------------------------------------------ 5. beside the gate: other thresholds and the calibrated one
print('5. beside the gate (not part of the pre-registered pass condition): same threshold t on both imagings, identical strings of the three runs:')
for t in TS:
    flags = []
    for rn in LONG:
        pgs = run_pages(rn)
        flags.append(sstr('W', t, pgs) == sstr('S', t, pgs))
    print(f'   t={t}: {flags}  | pages with equal side letter {sum(1 for pg in order if side(ST["W"], pg, t) == side(ST["S"], pg, t))} of 78')
print(f'   calibration reading: SLUB at t*={TSTAR} against the facsimile at 200:')
for rn in LONG:
    pgs = run_pages(rn)
    sw, ss = sstr('W', 200, pgs), sstr('S', TSTAR, pgs)
    print(f'   {LABEL[rn]}: facsimile {sw} | SLUB {ss} | identical {sw == ss} | differing pdf pages {[pgs[i] for i in range(len(pgs)) if sw[i] != ss[i]]}')
print(f'   pages with equal side letter, SLUB t*={TSTAR} against facsimile 200: {sum(1 for pg in order if side(ST["W"], pg, 200) == side(ST["S"], pg, TSTAR))} of 78')

# ------------------------------------------------------------ 6. H1-H11 of WF-D1 on both imagings at the base point
fmt = lambda res, k: '/'.join(str(x) for x in (res[k] if not isinstance(res[k][0], tuple) else sum(res[k], ())))
resW, okW, _ = evaluate(ST['W'][200], BASE)
resS, okS, _ = evaluate(ST['S'][200], BASE)
d1row = [r for r in csv.DictReader(open(os.path.join(HERE, 'wf_d1_family.csv'))) if r['axis'] == 'wmn' and r['value'] == '200'][0]
same = all(fmt(resW, k) == d1row[f'{k}_counts'] for k in resW)
print(f'6. H1-H11 at the base point. control: the facsimile result run here equals the base row of the D1 table on all 11 results: {same}')
for k in sorted(resW, key=lambda s: int(s[1:])):
    print(f'   {k}: facsimile {fmt(resW, k)} pass {okW[k]} | SLUB {fmt(resS, k)} pass {okS[k]}')
print('   pass vectors: facsimile', ''.join('1' if okW[f'H{i}'] else '0' for i in range(1, 12)), '| SLUB', ''.join('1' if okS[f'H{i}'] else '0' for i in range(1, 12)))

# ------------------------------------------------------------ 7. canvas-index check: does each SLUB page look most like the facsimile page of the same index?
def gridvec(st):
    return (st['W'] * 1000 // st['Z']).ravel().astype(np.int64)
GW = np.array([gridvec(ST['W'][200][pg]) for pg in order])
GS = np.array([gridvec(ST['S'][200][pg]) for pg in order])
D = np.abs(GS[:, None, :] - GW[None, :, :]).sum(axis=2)
arg = D.argmin(axis=1)
own = int(sum(1 for i in range(78) if arg[i] == i))
off = [(order[i], order[int(arg[i])]) for i in range(78) if arg[i] != i]
print(f'7. canvas-index check: SLUB page whose 24 x 12 white per-mille grid is closest (sum of absolute differences) to the facsimile page of the same pdf index: {own} of 78; others (slub canvas, closest facsimile page): {off}')
pale = [29, 30, 31, 64]
print('   the four pale leaves (pdf 29, 30, 31, 64): white pixels per million of the interior, facsimile / SLUB at 200:', [(pg, ST['W'][200][pg]['counts'][3] * 1000000 // INT['W'][pg], ST['S'][200][pg]['counts'][3] * 1000000 // INT['S'][pg]) for pg in pale])
with open(sys.argv[2], 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['pdf_page', 'run', 'side_facsimile_200', 'side_slub_200', 'cx_facsimile_200', 'cx_slub_200', 'white_px_facsimile_200', 'white_px_slub_200', 'interior_facsimile', 'interior_slub', 'slub_side_at_tstar', 'closest_facsimile_page'])
    for i, pg in enumerate(order):
        w.writerow([pg, runs[pg], side(ST['W'], pg, 200), side(ST['S'], pg, 200), ST['W'][200][pg]['cx'], ST['S'][200][pg]['cx'], ST['W'][200][pg]['counts'][3], ST['S'][200][pg]['counts'][3], INT['W'][pg], INT['S'][pg], side(ST['S'], pg, TSTAR), order[int(arg[i])]])
print(f'total {round(time.time() - t00, 1)} s')
