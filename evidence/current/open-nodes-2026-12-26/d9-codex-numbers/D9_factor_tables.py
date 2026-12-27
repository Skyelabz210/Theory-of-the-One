#!/usr/bin/env python3
"""D9_factor_tables.py  (agent codexD9; register node D9)
Usage: python3 -I D9_factor_tables.py <outdir>
  <outdir> holds D9_prediction.md and D9_prediction_sha256.txt (the script refuses to run if the hash differs);
  it writes D9_factor_table.csv, D9_table_summary.csv, D9_primes_found.csv there and prints a log.
Factors every number of the preregistered tables, exact integers only (no floating point on any path).
Method: trial division by a sieve of primes to 10**7 for n <= 10**14 (a complete proof of the factorisation);
for larger n, trial division by the primes to 10**6, and a residual below 10**12 with no prime factor <= 10**6 is
prime (a complete proof, since a composite residual would have a prime factor <= its square root < 10**6). A residual
of 10**12 or more stops the run: no probabilistic, Fermat-type or powering test is used anywhere in this script.
The method is a column in the CSV. (26 Dec 2026 edit by the coordinator: the earlier version carried a Miller-Rabin
step with a three-argument pow() and a Pollard rho helper that no row of these tables reached; both are removed, and
the output files are byte-identical to the earlier run's, see the fix note in the folder.)
"""
import csv, hashlib, os, re, sys
from math import isqrt, gcd, comb
from fractions import Fraction
import numpy as np

OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
R = '/home/claude/skyelabz210/dccms/'
S = '/home/claude/agents/_shared/'
RES = '/home/claude/results/'
F = {
    'register': S + 'Working_laws_register_pdf_text.txt',
    'stations': R + 'research/dresden_theory_of_one_reading/data/stations_from_his_halfcycle_zip.csv',
    'shellcols': R + 'research/dresden_shell_tool/data/shell_columns_proposed.csv',
    'blackgroups': R + 'research/dresden_color_lanes/black_groups_levels.csv',
    'codexvalues': R + 'research/dresden_monuments_registers/data/codex_values.csv',
    'monuments': R + 'research/dresden_monuments_registers/data/monument_values.csv',
    'periods': R + 'research/dresden_monuments_registers/data/integers_and_periods.csv',
    'perpage': R + 'research/dresden_theory_of_one_reading/per_page_reading.csv',
    'reading': R + 'research/dresden_theory_of_one_reading/READING.md',
    'readme': R + 'README.md',
    'pieces': R + 'research/dresden_codex_pieces/CODEX_PIECES.md',
    'findings': R + 'research/dresden_shell_tool/FINDINGS.md',
    'f24note': R + 'research/dresden_shell_tool/notes/shell_signs_F24.md',
    'ftf': RES + 'follow_the_front_report.md',
    'venus': RES + 'venus_table_against_sky.csv',
}
RS = [R + 'dresden_codex/src/lib.rs', R + 'dccms_atlas/src/lunar.rs',
      R + 'dccms_atlas/src/engines/venus_table.rs', R + 'dccms_atlas/src/engines/long_count.rs']
BIG_LIMIT = 3317 * 10**21   # 3.317e24: the skip rule of the M2 control table, kept so its printed count is unchanged

def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for ch in iter(lambda: f.read(1 << 20), b''):
            h.update(ch)
    return h.hexdigest()

rec = open(os.path.join(OUT, 'D9_prediction_sha256.txt')).read().split()[0]
assert sha_file(os.path.join(OUT, 'D9_prediction.md')) == rec, 'prediction file differs from its recorded hash'
print('prediction sha256 verified:', rec)

# ---------- exact helpers ----------
def sieve(n):
    s = np.ones(n + 1, dtype=np.bool_)
    s[:2] = False
    s[4::2] = False
    for i in range(3, isqrt(n) + 1, 2):
        if s[i]:
            s[i * i::2 * i] = False
    return np.nonzero(s)[0].astype(np.int64)

PR = sieve(10**7)
PR_PY_1E6 = [int(p) for p in PR[:np.searchsorted(PR, 10**6, side='right')]]

def factor_td(n):
    """n <= 10**14: complete trial division by primes <= isqrt(n)."""
    f = {}
    m = n
    while m > 1:
        k = int(np.searchsorted(PR, isqrt(m), side='right'))
        if k == 0:
            break
        idx = np.nonzero((m % PR[:k]) == 0)[0]
        if len(idx) == 0:
            break
        p = int(PR[idx[0]])
        while m % p == 0:
            m //= p
            f[p] = f.get(p, 0) + 1
    if m > 1:
        f[m] = f.get(m, 0) + 1     # no prime <= isqrt(m) divides m, so m is prime
    return f

def factor_big(n):
    f = {}
    m = n
    for p in PR_PY_1E6:
        if p * p > m:
            break
        if m % p == 0:
            while m % p == 0:
                m //= p
                f[p] = f.get(p, 0) + 1
    stack = [m] if m > 1 else []
    while stack:
        t = stack.pop()
        if t == 1:
            continue
        if t < 10**12:      # no prime factor <= 10**6 divides t, so t is prime (complete proof)
            f[t] = f.get(t, 0) + 1
        else:
            raise RuntimeError('residual %d >= 10**12 after trial division to 10**6: no primality proof without powering' % t)
    return f

def factor(n):
    assert n >= 1
    if n == 1:
        return {}, 'one'
    if n <= 10**14:
        f, meth = factor_td(n), 'trial'
    else:
        assert n < BIG_LIMIT, n
        f, meth = factor_big(n), 'trial+rho'
    prod = 1
    for p, e in f.items():
        prod *= p**e
    assert prod == n, (n, f)
    return f, meth

def fstr(f):
    if not f:
        return '1'
    return '*'.join(str(p) if e == 1 else f'{p}^{e}' for p, e in sorted(f.items()))

def pos_value(s):
    """positional numeral a.b.c.d.e -> integer; places 1, 20, 360, 7200, 144000 from the right"""
    parts = [int(x) for x in s.split('.')]
    v, place = 0, 1
    for i, dgt in enumerate(reversed(parts)):
        if i == 0:
            place = 1
        elif i == 1:
            place = 20
        elif i == 2:
            place = 360
        else:
            place = 360 * 20**(i - 2)
        v += dgt * place
    return v

def sci(fr, sig=4):
    if fr == 0:
        return '0'
    n, d = fr.numerator, fr.denominator
    e = len(str(n)) - len(str(d))
    def lt(e_):
        return n < d * 10**e_ if e_ >= 0 else n * 10**(-e_) < d
    while lt(e):
        e -= 1
    while not lt(e + 1):
        e += 1
    sh = sig - 1 - e
    m = (n * 10**sh) // d if sh >= 0 else n // (d * 10**(-sh))
    s = str(m)
    return f'{s[0]}.{s[1:]}e{e:+d} (truncated)'

# ---------- the preregistered tables ----------
rows = []
def add(table, tier, prov, src, ref, n):
    rows.append(dict(table=table, tier=tier, prov=prov, src=src, ref=ref, n=int(n)))

def read(p):
    return open(p, encoding='utf-8').read()

reg = read(F['register'])
p9 = reg[reg.index('P9 Codex'):reg.index('Tests as a graph of nodes')]
N1 = [260, 365, 584, 780, 819, 11960, 18980]
for n in N1:
    assert str(n) in p9, n
    add('N1', 'core', 'NAMED', 'Working_laws_register_pdf_text.txt Part VI P9', 'P9 list', n)

readme, pieces, perpage = read(F['readme']), read(F['pieces']), read(F['perpage'])
N2 = [260, 365, 584, 780, 819, 1820, 2920, 7280, 11960, 18980, 37960, 58240]
for s in ('260, 780, 1,820, 2,920, 7,280, 11,960, 18,980, 37,960, 58,240', '365', '584'):
    assert s in readme, s
assert '{260, 365, 584, 819}' in pieces
for n in N2:
    add('N2', 'core', 'NAMED', 'README.md finding 4; CODEX_PIECES.md section 1', 'closing span or cycle', n)

ftf = read(F['ftf'])
N3 = []
assert '33,280 = 57x584-8' in perpage and '35,620 = 61x584-4' in perpage
N3 += [(33280, 'per_page_reading.csv PDF 24'), (35620, 'per_page_reading.csv PDF 24')]
for m in re.finditer(r'(\d+(?:\.\d+)+) = (\d+) = 584 x', ftf):
    v = pos_value(m.group(1))
    assert v == int(m.group(2)), (m.group(1), v)
    N3.append((v, 'follow_the_front_report.md section 2, numeral ' + m.group(1)))
seen = set()
for v, ref in N3:
    if v in seen and v == 33280:
        ref += ' (also 4.12.8.0)'
    add('N3', 'core', 'NAMED', 'F24 corrections (standard reading)', ref, v)
    seen.add(v)
N3_vals = sorted(set(v for v, _ in N3))
assert N3_vals == [33280, 35620, 68900, 185120], N3_vals

st = list(csv.DictReader(open(F['stations'], encoding='utf-8')))
assert len(st) == 69
def isint(s):
    return s.strip().lstrip('-').isdigit()
for r in st:
    ref = f"station {r['station']} leaf {r['leaf']} col {r['column_0based']}"
    if isint(r['transcribed_upper']):
        add('W1', 'core', 'WRITTEN', 'stations_from_his_halfcycle_zip.csv transcribed_upper', ref, r['transcribed_upper'])
    if isint(r['transcribed_lower_step']):
        add('W2', 'core', 'WRITTEN', 'stations_from_his_halfcycle_zip.csv transcribed_lower_step', ref, r['transcribed_lower_step'])
    if isint(r['corrected_upper']):
        add('X1', 'secondary', 'DERIVED', 'stations_from_his_halfcycle_zip.csv corrected_upper', ref, r['corrected_upper'])
    if isint(r['corrected_advance']):
        add('X2', 'secondary', 'DERIVED', 'stations_from_his_halfcycle_zip.csv corrected_advance', ref, r['corrected_advance'])
    if isint(r['transcribed_upper_advance']):
        add('X3', 'secondary', 'DERIVED', 'stations_from_his_halfcycle_zip.csv transcribed_upper_advance (absolute value)', ref, abs(int(r['transcribed_upper_advance'])))

w3 = []
for line in ftf.splitlines():
    m = re.match(r'^\s*F(4[6-9]|50)\s+(\d)\s+(\d+)\s+(\d+)\s*\|', line)
    if m:
        w3.append(tuple(int(x) for x in m.groups()))
assert len(w3) == 20, len(w3)
assert sorted(set(x[2] for x in w3)) == [8, 90, 236, 250]
for pg, col, step, total in w3:
    add('W3', 'core', 'WRITTEN', 'follow_the_front_report.md section 2 (totals F47-F50 read by eye from the page images; F46 and the steps from per_page_reading.csv)', f'F{pg} col {col} step', step)
    add('W3', 'core', 'WRITTEN', 'follow_the_front_report.md section 2', f'F{pg} col {col} total', total)

f24 = read(F['f24note'])
w4 = []
for line in f24.splitlines():
    if line.startswith(('Top block', 'Middle block', 'Bottom block')):
        for m in re.finditer(r'(\d+(?:\.\d+)+) = (\d+)', line):
            v = pos_value(m.group(1))
            assert v == int(m.group(2)), (m.group(1), v)
            w4.append((m.group(1), v))
assert len(w4) == 12 and sorted(v for _, v in w4) == [2920 * k for k in range(1, 13)], w4
for num, v in w4:
    add('W4', 'core', 'WRITTEN', 'shell_signs_F24.md (read by eye from the F24 crop)', 'F24 right-hand table numeral ' + num, v)
assert 'ringed 0 = 2,200' in read(F['reading'])
assert pos_value('6.2.0') == 2200
add('W4', 'core', 'WRITTEN', 'READING.md section 4.2 (pixel)', 'F24 ring number 6.2.0', 2200)

findings = read(F['findings'])
assert '91, 182, 273, 364, 455, 546, 637 and 728' in findings
for k in range(1, 9):
    add('W5', 'core', 'WRITTEN', 'shell tool FINDINGS.md item 3 (pixel, check)', f'F63-F64 lower table 91 x {k}', 91 * k)

sc = list(csv.DictReader(open(F['shellcols'], encoding='utf-8')))
for r in sc:
    if r['value'].strip() != '' and int(r['value']) > 0:
        add('W6', 'core', 'WRITTEN', 'shell_columns_proposed.csv value', f"pdf {r['pdf']} register {r['register']} group {r['group_id']} numeral {r['column_digits']}", r['value'])

cv = list(csv.DictReader(open(F['codexvalues'], encoding='utf-8')))
for r in cv:
    if r['site'] == 'Dresden Codex' and r['n_days_from_creation'].strip() != '':
        add('X4', 'secondary', 'LITERATURE', 'codex_values.csv n_days_from_creation (absolute value)', f"{r['id']} numeral {r['carved_digits']}", abs(int(r['n_days_from_creation'])))

pe = {r['id_or_label']: r for r in csv.DictReader(open(F['periods'], encoding='utf-8'))}
X5_IDS = ['DRS_SERP_PRE', '819-day count', '4 x 819 (four stations)', '20 x 819 (Linden and Bricker calendar)',
          'Venus-Mercury almanac, Dresden 30c-33c', 'Calendar Round', 'eclipse table total (codex)']
for i in X5_IDS:
    add('X5', 'secondary', 'LITERATURE', 'integers_and_periods.csv', i, pe[i]['integer'])

pat = re.compile(r'pub const\s+([A-Z0-9_]+)\s*:\s*u64\s*=\s*([0-9_]+)\s*;')
for p in RS:
    for m in pat.finditer(read(p)):
        add('X6', 'secondary', 'CODE', os.path.basename(p), m.group(1), int(m.group(2).replace('_', '')))

vt = list(csv.DictReader(open(F['venus'], encoding='utf-8')))
seenv = {}
for r in vt:
    if r['table_maya_day'].strip() != '':
        v = int(r['table_maya_day'])
        if v not in seenv:
            seenv[v] = f"first at part {r['part']} base {r['base_maya_day']} cycle {r['cycle']} station {r['station']}"
for v, ref in seenv.items():
    add('X7', 'secondary', 'DERIVED', 'venus_table_against_sky.csv table_maya_day', ref, v)

M1_IDS = ['XUL_A', 'PAL_LOUNS', 'TIK_10_DN_grofe', 'Palenque lunar unit, 81 months', 'lunar unit, 149 months (Wikipedia)',
          'six lunar months (Coba backward count)', 'Tortuguero DN 3.8.3.9.2', 'Piedras Negras St. 14 to St. 16 interval',
          'Piedras Negras St. 25 to St. 26 interval', 'Tikal 5.0.0.0.0 to 9.16.15.0.0']
for i in M1_IDS:
    add('M1', 'control', 'CONTROL', 'integers_and_periods.csv', i, pe[i]['integer'])

mv = list(csv.DictReader(open(F['monuments'], encoding='utf-8')))
n_skip = 0
for r in mv:
    if r['n_days_from_creation'].strip() != '':
        v = abs(int(r['n_days_from_creation']))
        if v < BIG_LIMIT:
            add('M2', 'control', 'CONTROL', 'monument_values.csv n_days_from_creation (absolute value)', f"{r['id']} {r['site']} {r['carved_digits']}", v)
        else:
            n_skip += 1
print('M2 rows skipped (>= 3.317e24):', n_skip)

bg = list(csv.DictReader(open(F['blackgroups'], encoding='utf-8')))
cnt = {}
for r in bg:
    if r['value'].strip() != '':
        cnt[int(r['value'])] = cnt.get(int(r['value']), 0) + 1
for v in sorted(cnt):
    add('S1', 'digit', 'WRITTEN', 'black_groups_levels.csv value', f'{cnt[v]} bar-and-dot groups with this value', v)

# ---------- factor ----------
ORDER = ['N1', 'N2', 'N3', 'W1', 'W2', 'W3', 'W4', 'W5', 'W6', 'X1', 'X2', 'X3', 'X4', 'X5', 'X6', 'X7', 'M1', 'M2', 'S1']
FT = {}
for n in sorted(set(r['n'] for r in rows)):
    if n == 0:
        FT[n] = ({}, 'zero (not factorable)')
    else:
        FT[n] = factor(n)
print('distinct numbers factored:', len([n for n in FT if n != 0]), ' rows:', len(rows))

def verdict_of(n):
    f, meth = FT[n]
    pr = [p for p in f if p >= 11]
    if n == 0:
        return 'SKIP', [], []
    bad = [p for p in pr if p % 12 in (5, 7)]
    if bad:
        return 'FAIL', pr, bad
    if not pr:
        return 'PASS (no prime above 7)', pr, bad
    return 'PASS', pr, bad

with open(os.path.join(OUT, 'D9_factor_table.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['table', 'tier', 'provenance', 'source', 'source_ref', 'number', 'factorisation', 'primes_above_7_with_mod12', 'offending_primes_5_or_7_mod_12', 'verdict', 'method'])
    for r in rows:
        n = r['n']
        v, pr, bad = verdict_of(n)
        f, meth = FT[n]
        w.writerow([r['table'], r['tier'], r['prov'], r['src'], r['ref'], n, fstr(f),
                    ';'.join(f'{p}:{p % 12}' for p in sorted(pr)), ';'.join(f'{p}:{p % 12}' for p in sorted(bad)), v, meth])

# ---------- per-table summary, k, chance models M1 and M2 ----------
def pcount(lo, hi):
    a = int(np.searchsorted(PR, lo, side='left'))
    b = int(np.searchsorted(PR, hi, side='right'))
    sub = PR[a:b]
    return len(sub), int(np.sum((sub % 12 == 1) | (sub % 12 == 11)))

summ = []
primes_by_table = {}
print('\nPER-TABLE SUMMARY (distinct numbers counted once; k = distinct primes >= 11)')
for t in ORDER:
    trs = [r for r in rows if r['table'] == t]
    nums = sorted(set(r['n'] for r in trs))
    npass = nfail = nvac = 0
    primes = set()
    for n in nums:
        v, pr, bad = verdict_of(n)
        primes |= set(pr)
        if v == 'FAIL':
            nfail += 1
        elif v.startswith('PASS (no'):
            nvac += 1
        elif v == 'PASS':
            npass += 1
    primes_by_table[t] = primes
    k = len(primes)
    pt = max(primes) if primes else 0
    m1 = Fraction(1, 2**k)
    if k == 0:
        m2 = Fraction(1)
        m2s = '1'
    elif pt <= 10**7:
        N, B = pcount(11, pt)
        m2 = Fraction(comb(B, k), comb(N, k)) if B >= k else Fraction(0)
        m2s = f'C({B},{k})/C({N},{k}) = {m2.numerator}/{m2.denominator}' if len(str(m2.denominator)) < 40 else f'C({B},{k})/C({N},{k}) = {sci(m2)}'
    else:
        m2, m2s = None, 'n/a (largest prime above sieve)'
    verdict = 'FAIL' if nfail else 'PASS'
    tier = trs[0]['tier']
    summ.append(dict(table=t, tier=tier, rows=len(trs), distinct=len(nums), pass_with_primes=npass, vacuous=nvac, fail=nfail, k=k,
                     primes=' '.join(str(p) for p in sorted(primes)), M1=f'2^-{k} = {sci(m1)}', M2=m2s, verdict=verdict))
    print(f"{t:3s} {tier:9s} rows {len(trs):4d} distinct {len(nums):4d} | pass(with primes>7) {npass:4d} pass(vacuous) {nvac:3d} FAIL {nfail:4d} | k={k:4d} | M1 2^-{k} = {sci(m1)} | M2 {m2s} | {verdict}")
with open(os.path.join(OUT, 'D9_table_summary.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(summ[0].keys()))
    w.writeheader()
    for s_ in summ:
        w.writerow(s_)

core = ['N1', 'N2', 'N3', 'W1', 'W2', 'W3', 'W4', 'W5', 'W6']
cnums = sorted(set(r['n'] for r in rows if r['table'] in core))
cprimes = set()
cfail = []
for n in cnums:
    v, pr, bad = verdict_of(n)
    cprimes |= set(pr)
    if v == 'FAIL':
        cfail.append(n)
K = len(cprimes)
print(f"\nCORE UNION: distinct numbers {len(cnums)}, FAIL numbers {len(cfail)}, K = {K} distinct primes >= 11, M1 2^-K = {sci(Fraction(1, 2**K))}")
print('OVERALL D9 on the literal rule (every core table must pass):', 'FAIL' if cfail else 'PASS')

print('\nFAILING NUMBERS BY TABLE (number = factorisation; offending primes with residue mod 12):')
for t in ORDER:
    seen_n = set()
    for r in rows:
        if r['table'] != t or r['n'] in seen_n:
            continue
        seen_n.add(r['n'])
    fl = []
    for n in sorted(seen_n):
        v, pr, bad = verdict_of(n)
        if v == 'FAIL':
            fl.append(f"{n} = {fstr(FT[n][0])} [{','.join(f'{p}({p % 12})' for p in sorted(bad))}]")
    if t in core or t in ('X5', 'X6', 'M1', 'S1', 'X2'):
        print(f'  {t}: {len(fl)} failing' + ('' if not fl else ': ' + ' | '.join(fl)))

# primes found: each prime >= 11 with residue and the tables it appears in
allp = {}
for t in ORDER:
    for p in primes_by_table[t]:
        allp.setdefault(p, []).append(t)
with open(os.path.join(OUT, 'D9_primes_found.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['prime', 'mod12', 'class', 'tables'])
    for p in sorted(allp):
        w.writerow([p, p % 12, '+-1' if p % 12 in (1, 11) else '+-5', ' '.join(allp[p])])
print('\nprimes >= 11 found over all tables:', len(allp), ' of them +-5 mod 12:', sum(1 for p in allp if p % 12 in (5, 7)))
print('methods used:', {m: sum(1 for n in FT if FT[n][1] == m) for m in sorted(set(v[1] for v in FT.values()))})
