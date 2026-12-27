#!/usr/bin/env python3
"""D9_extensions.py  (agent codexD9; register node D9)
Nodes D9a (star numbers), D9b (Safe Basis lanes), D9c (primes above 13, exact chances), D9e (pass rate against generic integers).
Usage: python3 -I D9_extensions.py <outdir>   (outdir holds D9_prediction.md, D9_prediction_sha256.txt, D9_factor_table.csv)
Exact integers and Fractions only; no floating point on any path that produces a result.
"""
import csv, hashlib, itertools, os, sys
from math import isqrt, comb
from fractions import Fraction
import numpy as np

OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')

def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for ch in iter(lambda: f.read(1 << 20), b''):
            h.update(ch)
    return h.hexdigest()

rec = open(os.path.join(OUT, 'D9_prediction_sha256.txt')).read().split()[0]
assert sha_file(os.path.join(OUT, 'D9_prediction.md')) == rec, 'prediction file differs from its recorded hash'
print('prediction sha256 verified:', rec)
print('D9_factor_table.csv sha256:', sha_file(os.path.join(OUT, 'D9_factor_table.csv')))

CORE = ['N1', 'N2', 'N3', 'W1', 'W2', 'W3', 'W4', 'W5', 'W6']
ORDER = CORE + ['X1', 'X2', 'X3', 'X4', 'X5', 'X6', 'X7', 'M1', 'M2', 'S1']
LANES = (2, 3, 5, 7, 11, 13)

def parse_f(s):
    f = {}
    if s == '1':
        return f
    for part in s.split('*'):
        if '^' in part:
            p, e = part.split('^')
            f[int(p)] = int(e)
        else:
            f[int(part)] = 1
    return f

def fstr(f):
    if not f:
        return '1'
    return '*'.join(str(p) if e == 1 else f'{p}^{e}' for p, e in sorted(f.items()))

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
    return f'{s[0]}.{s[1:]}e{e:+d}'

def dec(fr, places=6):
    n, d = fr.numerator, fr.denominator
    ip = n // d
    fp = ((n - ip * d) * 10**places) // d
    return f'{ip}.{fp:0{places}d}'

def show(fr):
    if fr == 0:
        return '0'
    if fr >= Fraction(1, 10**4):
        return dec(fr, 6)
    return sci(fr)

def bright(p):
    return p % 12 in (1, 11)

def small_factor(n):
    f = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            f[d] = f.get(d, 0) + 1
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f

def prod(it):
    r = 1
    for x in it:
        r *= x
    return r

rows = list(csv.DictReader(open(os.path.join(OUT, 'D9_factor_table.csv'), encoding='utf-8')))
tab = {t: {} for t in ORDER}
for r in rows:
    n = int(r['number'])
    if n == 0:
        continue
    f = parse_f(r['factorisation'])
    assert prod(p**e for p, e in f.items()) == n, (n, r['factorisation'])
    tab[r['table']][n] = f
print('factor-table rows read:', len(rows), '| distinct numbers per table:', ' '.join(f'{t}={len(tab[t])}' for t in ORDER))

prime_sets = {t: sorted(set(p for n in tab[t] for p in tab[t][n] if p >= 11)) for t in ORDER}
allp = {}
for t in ORDER:
    for p in prime_sets[t]:
        allp.setdefault(p, []).append(t)
core_primes = sorted(set(p for t in CORE for p in prime_sets[t]))

# ======================= D9b lanes =======================
print('\n=== D9b  Safe Basis lanes 2, 3, 5, 7, 11, 13: how many distinct numbers of each table each lane divides ===')
print('table distinct |  div2  div3  div5  div7 div11 div13 | numbers divisible by 11 (first 12)')
lane_rows = []
for t in ORDER:
    nums = sorted(tab[t])
    cnt = [sum(1 for n in nums if n % L == 0) for L in LANES]
    d11 = [n for n in nums if n % 11 == 0]
    lane_rows.append([t, len(nums)] + cnt + [len(d11), ' '.join(map(str, d11))])
    print(f'{t:3s} {len(nums):8d} | ' + ' '.join(f'{c:5d}' for c in cnt) + f' | {len(d11)}: ' + ' '.join(map(str, d11[:12])))
with open(os.path.join(OUT, 'D9_lanes.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['table', 'distinct_numbers'] + [f'div_by_{L}' for L in LANES] + ['count_div_by_11', 'numbers_div_by_11'])
    w.writerows(lane_rows)
for t in ('N1', 'N2'):
    print(f'\n{t} numbers (number = factorisation):')
    for n in sorted(tab[t]):
        print(f'  {n} = {fstr(tab[t][n])}')
n12 = sorted(set(tab['N1']) | set(tab['N2']))
used = [L for L in LANES if any(n % L == 0 for n in n12)]
bad11 = [n for n in n12 if n % 11 == 0]
print('\nlanes dividing at least one number of N1 or N2:', used, '| lanes dividing none:', [L for L in LANES if L not in used])
print('D9b numbers of N1 or N2 divisible by 11:', bad11, '->', 'PASS' if not bad11 else 'FAIL')

# ======================= D9a star numbers =======================
print('\n=== D9a  star numbers S_n = 6n(n-1)+1, n = 1..10000 ===')
NMAX = 10000
SN = [6 * n * (n - 1) + 1 for n in range(1, NMAX + 1)]
star_n = {s: n for n, s in enumerate(SN, start=1)}
assert SN[1] == 13 and SN[2] == 37 and SN[3] == 73 and SN[4] == 121 and SN[6] == 253 and SN[76] == 35113
assert fstr(small_factor(35113)) == '13*37*73'
print('checked: S_2 = 13, S_3 = 37, S_4 = 73, S_5 = 121, S_7 = 253, S_77 = 35113 =', fstr(small_factor(35113)))

def first_n(p, lim):
    for n in range(1, lim + 1):
        if (6 * n * (n - 1) + 1) % p == 0:
            return n
    return None

star_rows = []
info = {}
for p in sorted(allp):
    lim = min(p, NMAX)
    fn = first_n(p, lim)
    info[p] = dict(star=star_n.get(p), first=fn, rl=(p > NMAX))
    star_rows.append([p, p % 12, 'bright(+-1)' if bright(p) else 'dark(+-5)', ' '.join(allp[p]), star_n.get(p, ''), '' if fn is None else fn, 'yes' if fn is not None else 'no', 'range-limited (p > 10000)' if p > NMAX else 'exact (n covers a full period)'])
with open(os.path.join(OUT, 'D9_star_check.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['prime', 'mod12', 'class', 'tables', 'star_number_index_n_if_p_is_S_n', 'divides_some_S_n_n_le_10000', 'least_n_with_p_dividing_S_n', 'search_scope'])
    w.writerows(star_rows)

print('\nprimes >= 11 of N1 (the register P9 list):')
for p in prime_sets['N1']:
    fn = info[p]['first']
    sn = SN[fn - 1]
    print(f'  p = {p}  mod 12 = {p % 12}  star number: {"S_%d = %d" % (info[p]["star"], p) if info[p]["star"] else "no"}  least n with p | S_n: {fn}  S_{fn} = {sn} = {fstr(small_factor(sn))}')

def d9a_check(plist, label):
    exc, nb, nbd, nd, ndd = [], 0, 0, 0, 0
    for p in plist:
        if p > NMAX:
            continue
        dv = info[p]['first'] is not None
        if bright(p):
            nb += 1
            nbd += dv
        else:
            nd += 1
            ndd += dv
        if dv != bright(p):
            exc.append(p)
    print(f'{label}: primes <= 10000: bright {nb} (dividing some S_n: {nbd}), dark {nd} (dividing some S_n: {ndd}); exceptions to (divides some S_n) iff (+-1 mod 12): {exc}')
    return exc

exc_core = d9a_check(core_primes, 'D9a core union')
exc_all = d9a_check(sorted(allp), 'D9a all tables')
big_core = [p for p in core_primes if p > NMAX]
print('core primes above 10000 (range-limited at n <= 10000):', big_core)
for p in big_core:
    fn = first_n(p, p)
    print(f'  p = {p} mod 12 = {p % 12}: full-period search n = 1..{p} finds least n = {fn}')
star_core = [(p, star_n[p]) for p in core_primes if p in star_n]
print('core primes that are themselves star numbers (p, n with p = S_n):', star_core)
print('  of them bright:', sum(1 for p, n in star_core if bright(p)), 'dark:', sum(1 for p, n in star_core if not bright(p)))
star_all = [(p, star_n[p]) for p in sorted(allp) if p in star_n]
print('all-table primes <= S_10000 that are star numbers:', len(star_all), '(first 20:', star_all[:20], ')')
print('D9a verdict on the core union:', 'PASS' if not exc_core else 'FAIL', '| core primes tested:', len(core_primes), '| of them <= 10000:', sum(1 for p in core_primes if p <= NMAX))
print('core primes with class and least n (p mod12 : least n | star index):')
print('  ' + '; '.join(f'{p}({p % 12}):{info[p]["first"]}' + (f'|S_{info[p]["star"]}' if info[p]["star"] else '') for p in core_primes))

# ======================= D9c primes above 13 =======================
print('\n=== D9c  primes above 7 and above 13 ===')
for t in ORDER:
    ps = prime_sets[t]
    print(f'{t:3s} k = {len(ps):4d}  ' + (' '.join(str(p) for p in ps) if len(ps) <= 40 else '(' + ' '.join(str(p) for p in ps[:25]) + ' ... largest ' + str(ps[-1]) + ')'))
n1p = prime_sets['N1']
print('\nN1 primes >= 11:', n1p, '-> equals [13, 23, 73]:', n1p == [13, 23, 73], '->', 'PASS' if n1p == [13, 23, 73] else 'FAIL')
n12p = sorted(set(prime_sets['N1']) | set(prime_sets['N2']))
print('N1 union N2 primes >= 11:', n12p)
over13 = [p for p in core_primes if p > 13]
print('core union: K =', len(core_primes), 'primes >= 11; primes above 13:', len(over13), '| bright', sum(1 for p in over13 if bright(p)), '| dark', sum(1 for p in over13 if not bright(p)))
print('core primes above 13 that are not 23 or 73:', len([p for p in over13 if p not in (23, 73)]))
print('core primes above 13 with p mod 12 in {5,7} (the fail primes):', [p for p in over13 if not bright(p)])

def primes_upto(m):
    s = bytearray([1]) * (m + 1)
    s[0:2] = b'\x00\x00'
    for i in range(2, isqrt(m) + 1):
        if s[i]:
            s[i * i::i] = bytearray(len(s[i * i::i]))
    return [i for i in range(m + 1) if s[i]]

def smooth13_prefix(M):
    S = [0] * (M + 1)
    for x in range(1, M + 1):
        y = x
        for b in (2, 3, 5, 7, 11, 13):
            while y % b == 0:
                y //= b
        S[x] = S[x - 1] + (1 if y == 1 else 0)
    return S

def make_counter(n_list, allowed):
    M = max(n_list)
    S = smooth13_prefix(M)
    s = [S[n] for n in n_list]
    D = prod(n_list)
    P = [p for p in allowed if p <= M]
    def A(p, n):
        tot, pe = 0, p
        while pe <= n:
            tot += S[n // pe]
            pe *= p
        return tot
    def B(p, q, n):
        tot, pe = 0, p
        while pe * q <= n:
            qf = pe * q
            while qf <= n:
                tot += S[n // qf]
                qf *= q
            pe *= p
        return tot
    return M, S, s, D, P, A, B

def chance_at_most_two(n_list, allowed):
    """exact P(|U| <= 2 and U inside allowed) for independent uniform integers in [1, n_i];
    U = set of primes above 13 that divide at least one of them. Returns numerators over D = prod n_i."""
    M, S, s, D, P, A, B = make_counter(n_list, allowed)
    N0 = prod(s)
    Ap = {p: [A(p, n) for n in n_list] for p in P}
    Np = {p: prod(si + ai for si, ai in zip(s, Ap[p])) for p in P}
    sum1 = sum(Np[p] - N0 for p in P)
    sum2 = 0
    for a in range(len(P)):
        p = P[a]
        ap = Ap[p]
        npp = Np[p]
        for b in range(a + 1, len(P)):
            q = P[b]
            aq = Ap[q]
            if p * q <= M:
                c = [si + x + y + B(p, q, n) for si, x, y, n in zip(s, ap, aq, n_list)]
            else:
                c = [si + x + y for si, x, y in zip(s, ap, aq)]
            sum2 += prod(c) - npp - Np[q] + N0
    return N0, sum1, sum2, D

def f_set(n_list, T):
    """exact P(U inside T) for T of size 2"""
    M, S, s, D, P, A, B = make_counter(n_list, list(T))
    p, q = T
    c = [si + A(p, n) + A(q, n) + B(p, q, n) for si, n in zip(s, n_list)]
    return prod(c), D

def brute(n_list, allowed_set):
    M = max(n_list)
    big = {}
    for m in range(1, M + 1):
        big[m] = frozenset(p for p in small_factor(m) if p > 13)
    cnt = 0
    for tup in itertools.product(*[range(1, n + 1) for n in n_list]):
        U = frozenset().union(*[big[m] for m in tup])
        if len(U) <= 2 and U <= allowed_set:
            cnt += 1
    return cnt

print('\nunit tests of the exact inclusion-exclusion code against exhaustive enumeration:')
for nl in ([30, 36, 50], [60, 45], [48, 49, 50]):
    pm = primes_upto(max(nl))
    allowed = [p for p in pm if p >= 17]
    N0, s1, s2, D = chance_at_most_two(nl, allowed)
    ex = brute(nl, set(allowed))
    ab = [p for p in allowed if bright(p)]
    N0b, s1b, s2b, Db = chance_at_most_two(nl, ab)
    exb = brute(nl, set(ab))
    assert N0 + s1 + s2 == ex and N0b + s1b + s2b == exb, (nl, N0 + s1 + s2, ex, N0b + s1b + s2b, exb)
    print(f'  n_list {nl}: all primes {N0 + s1 + s2} of {D} = enumeration {ex}; bright primes only {N0b + s1b + s2b} = enumeration {exb}   OK')

n1 = [260, 365, 584, 780, 819, 11960, 18980]
pm = primes_upto(max(n1))
above13 = [p for p in pm if p >= 17]
bright13 = [p for p in above13 if bright(p)]
print('\nN1 sizes:', n1, '| primes above 13 up to 18980:', len(above13), '(bright', len(bright13), ')')
N0, s1, s2, D = chance_at_most_two(n1, above13)
tot_b = Fraction(N0 + s1 + s2, D)
N0b, s1b, s2b, Db = chance_at_most_two(n1, bright13)
tot_bb = Fraction(N0b + s1b + s2b, Db)
fa_num, fa_D = f_set(n1, (23, 73))
fa = Fraction(fa_num, fa_D)
f23n, _ = f_set(n1, (23, 17))
M_, S_, s_, D_, P_, A_, B_ = make_counter(n1, [23, 73])
f23 = Fraction(prod(si + A_(23, n) for si, n in zip(s_, n1)), D_)
f73 = Fraction(prod(si + A_(73, n) for si, n in zip(s_, n1)), D_)
f0 = Fraction(N0, D)
pU = fa - f23 - f73 + f0
print('(a0) P(all seven numbers are 13-smooth) =', show(f0))
print('(a)  P(all seven are {2,3,5,7,11,13,23,73}-smooth) = P(U inside {23,73}) =', show(fa))
print('     P(U = {23,73} exactly) =', show(pU))
print('(b)  P(U has 0 primes) =', show(f0), '| P(|U| = 1) =', show(Fraction(s1, D)), '| P(|U| = 2) =', show(Fraction(s2, D)), '| P(|U| <= 2) =', show(tot_b))
print("(b') P(|U| <= 2 and every prime of U is +-1 mod 12) =", show(tot_bb))
cM1 = Fraction(1, 2**3)
N_pr = sum(1 for p in primes_upto(73) if p >= 11)
B_pr = sum(1 for p in primes_upto(73) if p >= 11 and bright(p))
cM2 = Fraction(comb(B_pr, 3), comb(N_pr, 3))
print(f'(c)  2^-3 = {show(cM1)} ; M2 = C({B_pr},3)/C({N_pr},3) = {cM2.numerator}/{cM2.denominator} = {show(cM2)}')
with open(os.path.join(OUT, 'D9_N1_chances.txt'), 'w', encoding='utf-8') as fh:
    fh.write('D9c exact chances for N1 sizes ' + str(n1) + '\n')
    for name, fr in (('a0 P(all 13-smooth)', f0), ('a P(U inside {23,73})', fa), ('a2 P(U = {23,73})', pU), ('b P(|U|=1)', Fraction(s1, D)), ('b P(|U|=2)', Fraction(s2, D)), ('b P(|U|<=2)', tot_b), ('b-prime P(|U|<=2, all bright)', tot_bb), ('c 2^-3', cM1), ('c M2', cM2)):
        fh.write(f'{name} = {fr.numerator}/{fr.denominator}\n')

# ======================= D9e pass rate against generic integers =======================
print('\n=== D9e  pass rate against generic integers (model M3: each number an independent uniform integer in [1, n]) ===')
core_nums = sorted(set(n for t in CORE for n in tab[t]))
LIM = max(core_nums)
print('sieve limit = largest core number =', LIM)
sv = np.ones(LIM + 1, dtype=np.bool_)
sv[:2] = False
sv[4::2] = False
for i in range(3, isqrt(LIM) + 1, 2):
    if sv[i]:
        sv[i * i::2 * i] = False
pr = np.nonzero(sv)[0]
del sv
sel = pr[(pr >= 11) & (((pr % 12) == 5) | ((pr % 12) == 7))]
bad = np.zeros(LIM + 1, dtype=np.bool_)
K = 64
thr = LIM // K
for p in sel[sel <= thr].tolist():
    bad[p::p] = True
large = sel[sel > thr]
for k in range(1, K + 1):
    bad[large[large <= LIM // k] * k] = True
for m in range(1, 5001):
    assert bool(bad[m]) == any(p >= 11 and p % 12 in (5, 7) for p in small_factor(m)), m
nchk = 0
for t in ORDER:
    for n in tab[t]:
        if n <= LIM:
            assert bool(bad[n]) == any(p >= 11 and p % 12 in (5, 7) for p in tab[t][n]), n
            nchk += 1
print('sieve of failing integers checked against trial division for m <= 5000 and against', nchk, 'factorised table numbers: OK')
alln = sorted(set(n for t in ORDER for n in tab[t] if n <= LIM))
cntbad, run, prev = {}, 0, 0
for n in alln:
    run += int(np.count_nonzero(bad[prev + 1:n + 1]))
    prev = n
    cntbad[n] = run

def tail_exact(cs, ns, obs):
    poly = [1]
    for c, n in zip(cs, ns):
        q = n - c
        new = [0] * (len(poly) + 1)
        for j, a in enumerate(poly):
            new[j] += a * q
            new[j + 1] += a * c
        poly = new
    D = prod(ns)
    return Fraction(sum(poly[obs:]), D), Fraction(sum(poly[:obs + 1]), D), D

thrE = Fraction(5, 900)
m3_rows = []
exact_lines = []
print('threshold for D9e PASS: exact upper tail < 0.05/9 = 1/180')
print('table distinct observed_pass expected_pass(M3) P(passes >= observed) P(passes <= observed) | D9e verdict (core only)')
for t in ORDER:
    nums = sorted(tab[t])
    obs = sum(1 for n in nums if not any(p >= 11 and p % 12 in (5, 7) for p in tab[t][n]))
    if any(n > LIM for n in nums):
        print(f'{t:3s} {len(nums):5d} {obs:5d}  not computed: a number above the sieve limit {LIM}')
        m3_rows.append([t, len(nums), obs, 'n/a', 'n/a', 'n/a', 'not computed (number above sieve limit)'])
        continue
    cs = [n - cntbad[n] for n in nums]
    exp = sum((Fraction(c, n) for c, n in zip(cs, nums)), Fraction(0))
    up, lo, D = tail_exact(cs, nums, obs)
    verdict = ''
    if t in CORE:
        verdict = 'PASS' if up < thrE else 'FAIL'
    print(f'{t:3s} {len(nums):5d} {obs:5d} {dec(exp, 3):>9s}  {show(up):>12s}  {show(lo):>12s} | {verdict}')
    m3_rows.append([t, len(nums), obs, dec(exp, 4), show(up), show(lo), verdict])
    exact_lines.append(f'{t} P(passes >= {obs}) = {up.numerator}/{up.denominator}')
with open(os.path.join(OUT, 'D9_M3_by_table.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['table', 'distinct_numbers', 'observed_passes', 'expected_passes_M3', 'P_passes_ge_observed', 'P_passes_le_observed', 'D9e_verdict_core_only'])
    w.writerows(m3_rows)
with open(os.path.join(OUT, 'D9_M3_exact_tails.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(exact_lines) + '\n')
print('\nN1 generic pass probabilities b(n) = (integers <= n that pass)/n:')
for n in sorted(tab['N1']):
    c = n - cntbad[n]
    print(f'  n = {n}: {c}/{n} = {dec(Fraction(c, n), 4)}')
print('N1 all seven pass under M3 with probability', show(prod(Fraction(n - cntbad[n], n) for n in tab['N1'])))
print('N2 all twelve pass under M3 with probability', show(prod(Fraction(n - cntbad[n], n) for n in tab['N2'])))
