# d8_report_check.py (latticeD8): checks that every line inside a ```text fenced block of REPORT.md is a verbatim line of some file in the folder,
# and recomputes a few ranges quoted in the text from the node tables (exact fractions).
import os, re, csv, sys
from fractions import Fraction
D = '/home/claude/results/latticeD8'
txt = open(os.path.join(D, 'REPORT.md'), encoding='utf-8').read().split('\n')
blocks = []; cur = None
for ln in txt:
    if ln.startswith('```'):
        if cur is None: cur = [ln[3:].strip(), []]
        else: blocks.append(cur); cur = None
    elif cur is not None: cur[1].append(ln)
assert cur is None, 'unclosed fence'
lines = set()
for fn in sorted(os.listdir(D)):
    if fn in ('REPORT.md', 'MANIFEST.md') or fn.startswith('D8_report_excerpt_check'): continue
    p = os.path.join(D, fn)
    try:
        for l in open(p, encoding='utf-8', errors='replace').read().split('\n'): lines.add(l.rstrip())
    except Exception as e: print('cannot read', fn, e)
nt = 0; nm = 0; bad = []
for bi, (kind, bl) in enumerate(blocks, 1):
    if kind == 'text':
        for l in bl:
            if l.strip() == '': continue
            nt += 1
            if l.rstrip() not in lines: bad.append((bi, l))
    else: nm += 1
print(f'fenced blocks: {len(blocks)} ({sum(1 for k, _ in blocks if k == "text")} text, {nm} other); verbatim lines checked: {nt}; lines NOT found verbatim in any file: {len(bad)}')
for bi, l in bad: print(f'  block {bi}: {l[:230]}')
def frac(s): a, b = s.split('/'); return Fraction(int(a), int(b))
def dec(fr, d=6):
    q = (fr.numerator * 10 ** d) // fr.denominator; return f'{q // 10 ** d}.{q % 10 ** d:0{d}d}'
rows = list(csv.DictReader(open(os.path.join(D, 'D8_N12_tau_matched_306_tests.csv'))))
for lab in ('stars', 'c-60', 'c-84'):
    A = [frac(r['A_p2_exact_fraction']) for r in rows if r['set'] == lab and r['in_R10_A'] == 'True']
    B = [frac(r['B_tail_exact_fraction']) for r in rows if r['set'] == lab and r['in_R10_B'] == 'True']
    print(f'N12 {lab}: R10 type-A p2 over {len(A)} triples: min {dec(min(A))} max {dec(max(A))}; type-B tails over {len(B)} triples: min {dec(min(B))} max {dec(max(B))}')
rows = list(csv.DictReader(open(os.path.join(D, 'D8_N11_relatives_306_tests.csv'))))
for lab in ('stars', 'c-60', 'c-84'):
    A = [r for r in rows if r['set'] == lab and r['in_R10_A'] == 'True']; B = [r for r in rows if r['set'] == lab and r['in_R10_B'] == 'True']
    print(f'N11 {lab}: A below threshold {sum(1 for r in A if r["A_below_threshold"] == "True")} of {len(A)}; B below threshold {sum(1 for r in B if r["B_below_threshold"] == "True")} of {len(B)}; A directions {sorted(set(r["A_direction"] for r in A))}')
rows = list(csv.DictReader(open(os.path.join(D, 'D8_N10_two_statistics_102_tests.csv'))))
Bt = [(r['series'], int(r['prime']), r['X2split_stars'], r['X2split_jitter_mean']) for r in rows if r['N10_decision'] == 'REACHED']
print('N10 type-B triples (series, p, X2split stars, jitter mean):', Bt)
rows = list(csv.DictReader(open(os.path.join(D, 'D8_102_tests.csv'))))
byp = {}
for r in rows: byp.setdefault(r['prime'], [0, 0]); byp[r['prime']][0 if r['decision'] == 'REACHES' else 1] += 1
print('D8 reaches by prime (REACHES, NOT_REACHED):', byp)
def rat(a, b): return Fraction(a) / Fraction(b)   # Fraction reads '3.65484e-33' exactly
def d6(x): n = round(x * 10**6); return f'{n // 10**6}.{n % 10**6:06d}'   # a Fraction shown to 6 decimals, exact rational arithmetic (display only)
print('ratios (exact tail / baseline (IEEE 754) value), computed exactly from the printed decimals: chi3 3.65484e-33/3.6479e-38 =', d6(rat('3.65484e-33', '3.6479e-38')), '; G1 p2 1.75075e-5/2.9023e-17 =', d6(rat('1.75075e-5', '2.9023e-17')), '; psi p2 3.80083e-5/3.6859e-5 =', d6(rat('3.80083e-5', '3.6859e-5')), '; psi p13 [7.172e-2, 7.191e-2]/7.3530e-4 =', d6(rat('7.172e-2', '7.353e-4')), d6(rat('7.191e-2', '7.353e-4')), '; psi p11 [3.439e-2, 3.603e-2]/2.0263e-4 =', d6(rat('3.439e-2', '2.0263e-4')), d6(rat('3.603e-2', '2.0263e-4')), '(display only)')
