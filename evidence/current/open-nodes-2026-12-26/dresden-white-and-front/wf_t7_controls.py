"""wf_t7_controls.py -- WF-T7 (carry the control): chance controls for the headline counts of WF-D1 that carried none in the earlier report's side-string counts. Integers only; no floating point.
Written before the run (docstring is the record): for each claim a count against chance is printed; a claim 'carries' its control when the count is printed next to it; a claim whose chance model is not defined here is listed as without.
 H3 turns: the centre of the white (cx per mille) of the pages of each of the four runs, all orderings of the run's pages: exactly the orderings in which every interior page is a turning point (up-down alternation) = 2 x E_n (E_n the Euler zigzag number), checked by brute force for n <= 8; the four runs are independent.
 H6 falls vs rises and H8 top over bottom third: exact sign tests (each page or fold equally likely either way), the tail count over 2^n.
 H11 bands: 10,000 relabelings (seed 20261226) of which folds are the R|L folds among the folds of the two types, same number; the count of bands (white on both sides of the fold in the same row band) summed over the relabeled R|L folds against the observed sum.
 H4, H5, H7, H9, H10: no chance model written here (listed as without a control in this run)."""
import csv, itertools, json, math, os, random, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wf_measure as wm
HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open('/home/claude/results/white_gradient_follow_out.csv')))
order = [int(r['pdf_page']) for r in rows]
runs = {int(r['pdf_page']): r['run'] for r in rows}
PAGES = json.load(open('/home/claude/agents/whiteFront/work/wdl_pagefiles.json'))
BASE = dict(wm.BASE)
run_pages = lambda name: [pg for pg in order if runs[pg] == name]
d1 = open(os.path.join(HERE, 'wf_d1_family.py')).read()
a_, b_ = d1.index('def evaluate(st, p):'), d1.index('# ---------------------------------------------------------------- A.')
ns = dict(np=np, order=order, runs=runs, LONG=['pdf 32-48', 'pdf 54-63', 'pdf 65-78'], ONE='pdf 49-53', run_pages=run_pages)
exec(compile(d1[a_:b_], 'wf_d1_family.py:evaluate', 'exec'), ns)
st = {pg: wm.measure(wm.roi(wm.load_rgb(PAGES[str(pg)]), BASE), BASE) for pg in order}
res, ok, side = ns['evaluate'](st, BASE)
print('base point (the same function and data as WF-D1): H3', res['H3'], 'H6 falls/rises', res['H6'], 'H8', res['H8'], 'H11', res['H11'], flush=True)

def zig(n):
    row = [1]
    for _ in range(n):
        new = [0]
        for x in reversed(row):
            new.append(new[-1] + x)
        row = new
    return row[-1]
okz = True
for n in range(2, 9):
    c = sum(1 for p in itertools.permutations(range(n)) if all((p[i] - p[i - 1]) * (p[i + 1] - p[i]) < 0 for i in range(1, n - 1)))
    okz &= (c == 2 * zig(n))
print('control of the counting formula (alternating orderings = 2 x Euler zigzag number) against brute force, n = 2..8:', okz)
num = den = 1
for rn in ['pdf 32-48', 'pdf 54-63', 'pdf 65-78', 'pdf 49-53']:
    pgs = run_pages(rn)
    cx = [st[pg]['cx'] for pg in pgs]
    n = len(pgs)
    tie = len(set(cx)) != n
    a = 2 * zig(n)
    f = math.factorial(n)
    num *= a; den *= f
    print(f'   H3 {rn}: {n} pages, centres distinct {not tie}; orderings of the {n} pages with every interior page a turning point: {a} of {f}')
g = math.gcd(num, den)
print(f'   H3 all four runs together (independent orderings): {num // g} of {den // g} = 1 in {den // num}  (observed: every interior page of the four runs is a turning point, {res["H3"][0]} of {res["H3"][1]})')
def tail(n, k):
    return sum(math.comb(n, j) for j in range(k, n + 1))
f_, r_ = res['H6']
k = max(f_, r_)
print(f'   H6 falls {f_} rises {r_} over {f_ + r_} folds: sign test, outcomes with at least {k} on one side (two-sided, both tails): {2 * tail(f_ + r_, k)} of 2^{f_ + r_} = 1 in {2 ** (f_ + r_) // (2 * tail(f_ + r_, k))}')
t8, n8 = res['H8']
print(f'   H8 top third whiter than bottom third at {t8} of {n8} pages: sign test, outcomes with at least {t8} on one side (two-sided): {2 * tail(n8, t8)} of 2^{n8} = 1 in {2 ** n8 // (2 * tail(n8, t8))}')
n_ = len(order)
folds = [(order[i], order[(i + 1) % n_]) for i in range(n_)]
T = BASE['cell']
nb = []
typ = []
for a, b in folds:
    t = side[a] + side[b]
    if t in ('RL', 'LR'):
        sa = st[a]['W'][:, -1] * 1000 // st[a]['Z'][:, -1]
        sb = st[b]['W'][:, 0] * 1000 // st[b]['Z'][:, 0]
        nb.append(int(np.count_nonzero((sa >= T) & (sb >= T))))
        typ.append(t)
nRL = typ.count('RL')
obs = sum(x for x, t in zip(nb, typ) if t == 'RL')
rng = random.Random(20261226)
ge = 0
for _ in range(10000):
    idx = rng.sample(range(len(nb)), nRL)
    ge += (sum(nb[i] for i in idx) >= obs)
print(f'   H11 bands: {len(nb)} folds of the two types ({nRL} R|L); bands at R|L folds {obs}, at L|R folds {sum(nb) - obs}; in 10000 relabelings of which folds are R|L, the sum of bands at the relabeled R|L folds reaches the observed sum in {ge}')
print('   claims without a chance model in this run: H4 (per-run side-string counts are in the D2 log), H5, H7, H9, H10')
