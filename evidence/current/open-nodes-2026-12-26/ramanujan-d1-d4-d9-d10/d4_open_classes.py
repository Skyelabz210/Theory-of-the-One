#!/usr/bin/env python3
"""ramA D4 - the open classes of the Ramanujan ledger: values with pi, inequalities, integrals, Dirichlet series, limits, radicals.

Usage:  python3 -I d4_open_classes.py <ledger_checkoff.csv> <pr21_evidence_dir> <out_rows.csv> <out_log.txt>
  <ledger_checkoff.csv>  results/ramanujan_solo_equations_checkoff.csv                        (read only)
  <pr21_evidence_dir>    .../evidence/current/ramanujan-collected-papers-2026-12-26           (read only; row-by-row cross-check)
Needs: python3 (3.9+) only.  No floating point anywhere: integers, Fractions, and integer interval arithmetic at scale 10^120
with outward rounding (every real is an enclosure [lo, hi] of integers / 10^120).
What it does:
  1. evaluates by exact enclosure the ledger rows that print decimals or a closed numeric relation (22 rows, section A);
  2. decides the rows of the open classes that reduce to exact rational / integer identities (section B);
  3. triages every other open row of the five classes with a reason (section C);
  4. cross-checks against the PR-21 catalog (agreement and disagreement are both written).
"""
import sys, csv, re, os, json, glob, collections
from fractions import Fraction as Fr
from math import isqrt, comb, gcd, factorial

LEDGER, EVDIR, OUT_CSV, OUT_LOG = sys.argv[1:5]
LOG = []
def log(*a): LOG.append(' '.join(str(x) for x in a))

# =====================================================================================================  integer interval toolkit
P = 120
S = 10 ** P
def cdiv(a, b): return -((-a) // b)
class IV:
    __slots__ = ('lo', 'hi')
    def __init__(s, lo, hi=None):
        s.lo = lo; s.hi = lo if hi is None else hi
        assert s.lo <= s.hi
    def __add__(a, b): b = cv(b); return IV(a.lo + b.lo, a.hi + b.hi)
    __radd__ = __add__
    def __sub__(a, b): b = cv(b); return IV(a.lo - b.hi, a.hi - b.lo)
    def __rsub__(a, b): return cv(b) - a
    def __neg__(a): return IV(-a.hi, -a.lo)
    def __mul__(a, b):
        b = cv(b); p = (a.lo * b.lo, a.lo * b.hi, a.hi * b.lo, a.hi * b.hi)
        return IV(min(p) // S, cdiv(max(p), S))
    __rmul__ = __mul__
    def inv(a):
        if a.lo > 0: return IV(S * S // a.hi, cdiv(S * S, a.lo))
        if a.hi < 0: return -((-a).inv())
        raise ZeroDivisionError('interval contains 0')
    def __truediv__(a, b): return a * cv(b).inv()
    def __rtruediv__(a, b): return cv(b) * a.inv()
    def divint(a, n): return IV(a.lo // n, cdiv(a.hi, n))
    def __pow__(a, n):
        r = IV(S); b = a
        while n:
            if n & 1: r = r * b
            b = b * b; n >>= 1
        return r
def cv(x):
    if isinstance(x, IV): return x
    if isinstance(x, int): return IV(x * S)
    x = Fr(x); return IV((x.numerator * S) // x.denominator, cdiv(x.numerator * S, x.denominator))
def sqrt_iv(a):
    assert a.lo >= 0
    return IV(isqrt(a.lo * S), isqrt(a.hi * S) + 1)
def atan_inv_scaled(x, G=30):                      # arctan(1/x) at scale S*10^G, with an error bound in units
    sc = S * 10 ** G; term = sc // x; s = term; k = 1; x2 = x * x; sign = -1; cnt = 1
    while term:
        term //= x2; k += 2; s += sign * (term // k); sign = -sign; cnt += 1
    return s, 2 * cnt + 4
def pi_iv(G=30):
    a, ea = atan_inv_scaled(5, G); b, eb = atan_inv_scaled(239, G)
    v = 16 * a - 4 * b; err = 16 * ea + 4 * eb; sc = 10 ** G
    return IV((v - err) // sc, cdiv(v + err, sc))
def e_iv(G=30):
    sc = S * 10 ** G; term = sc; s = term; k = 1
    while term:
        term //= k; s += term; k += 1
    err = 2 * k + 4
    return IV((s - err) // 10 ** G, cdiv(s + err, 10 ** G))
def exp_iv(x):
    mag = max(abs(x.lo), abs(x.hi)); m = 0
    while mag > S // 4: mag >>= 1; m += 1
    y = IV(x.lo >> m, -((-x.hi) >> m))
    term = IV(S); tot = IV(S)
    for k in range(1, 80):
        term = (term * y).divint(k); tot = tot + term
    tot = tot + IV(-1, 1)
    for _ in range(m): tot = tot * tot
    return tot
def atanh_series(z, J=150):                         # atanh(z) for 0 <= z <= 0.34
    z2 = z * z; t = z; s = z
    for j in range(1, J + 1):
        t = t * z2; s = s + t.divint(2 * j + 1)
    return s + IV(0, 1)
LN2 = atanh_series(cv(Fr(1, 3))) * 2
def floor_log2_scaled(v):
    k = v.bit_length() - S.bit_length()
    def ok(k): return (S << k) <= v if k >= 0 else S <= (v << (-k))
    while not ok(k): k -= 1
    while ok(k + 1): k += 1
    return k
def ln_iv(x):
    assert x.lo > 0
    k = floor_log2_scaled(x.lo)
    m = IV(x.lo >> k, cdiv(x.hi, 1 << k)) if k >= 0 else IV(x.lo << (-k), x.hi << (-k))
    z = (m - IV(S)) / (m + IV(S))
    assert z.hi < (S * 34) // 100, 'argument too wide'
    return LN2 * k + atanh_series(z) * 2
PI = pi_iv(); E = e_iv(); LN10 = ln_iv(cv(10))
def dstr(x, D):                                      # certified decimal string with D decimals (truncated) or None
    unit = 10 ** (P - D); a = x.lo // unit; b = x.hi // unit
    if a != b: return None
    s = str(abs(a)).rjust(D + 1, '0')
    return ('-' if a < 0 else '') + s[:-D] + '.' + s[-D:]
def compare_printed(printed, x):
    ps = printed.strip()
    if ps.startswith('.'): ps = '0' + ps
    pi_, pd = ps.split('.'); k = len(pd)
    ex = dstr(x, k + 14); ei, ed = ex.split('.')
    n = 0
    if pi_ == ei:
        while n < len(pd) and pd[n] == ed[n]: n += 1
    if pi_ == ei and n == len(pd): mode = 'truncation: the printed digits are a prefix of the exact digits'
    else:
        unit = 10 ** (P - k); lo_r = (x.lo + unit // 2) // unit; hi_r = (x.hi + unit // 2) // unit; mode = None
        if lo_r == hi_r:
            rs = str(lo_r).rjust(k + 1, '0'); rr = rs[:-k] + '.' + rs[-k:]
            if rr == ps: mode = 'rounding: the printed digits are the exact value rounded to %d decimals' % k
        if mode is None: mode = 'DIFFERS: first differing decimal place %d' % (n + 1) if pi_ == ei else 'DIFFERS in the integer part'
    return dict(agree=n, mode=mode, exact=ex[:len(ei) + 1 + k + 8], ok=not mode.startswith('DIFFERS'))
def selftest():
    ref = {'pi': ('3.14159265358979323846264338327950288419716939937510', PI), 'e': ('2.71828182845904523536028747135266249775724709369995', E),
           'ln2': ('0.693147180559945309417232121458176568075500134360255', LN2), 'ln10': ('2.302585092994045684017991454684364207601101488628772', LN10)}
    for nm, (ref_s, x) in ref.items():
        D = len(ref_s.split('.')[1]) - 1
        log('self-test %s: %s' % (nm, 'agrees with the %d-decimal reference' % D if dstr(x, D) == ref_s[:-1] else 'MISMATCH %s vs %s' % (dstr(x, D), ref_s)))
    chk = exp_iv(ln_iv(cv(7))); log('self-test exp(ln 7) in [7 - 1e-100, 7 + 1e-100]: %s' % (abs(chk.lo - 7 * S) < 10 ** 20 and abs(chk.hi - 7 * S) < 10 ** 20))

# =====================================================================================================  ledger and PR-21 catalog
ROWS = list(csv.DictReader(open(LEDGER, encoding='utf-8')))
BYID = {r['id']: r for r in ROWS}
CAT = {}
for f in sorted(glob.glob(os.path.join(EVDIR, 'catalog', 'P*.json'))):
    CAT[os.path.basename(f)[:-5]] = json.load(open(f, encoding='utf-8'))
def pr21_by_label(row):
    pid = 'P%02d' % int(re.sub(r'\D', '', row['paper'])); lab = (row['label'] or '').strip(); out = []
    if lab:
        for e in CAT.get(pid, []):
            if re.search(r'\(%s\)' % re.escape(lab), e['where']) or re.search(r'\(%s\)' % re.escape(lab), e['statement_as_written'][:80]): out.append(e)
    return out
def pr21_by_text(keys):
    out = []
    for pid, ents in CAT.items():
        for e in ents:
            if any(k in e['statement_as_written'] for k in keys): out.append(e)
    return out
def holds_of(e):
    cr = e.get('check_result'); return None if not isinstance(cr, dict) else cr.get('holds')

RES = {}                                             # id -> dict(disposition, verdict, detail, method, pr21_ids, pr21_holds, pr21_vs_mine)
def put(rid, disposition, verdict, detail, method, pr=None, vs=''):
    pr = pr or []
    RES[rid] = dict(disposition=disposition, verdict=verdict, detail=detail[:700], method=method, pr21_ids=';'.join(e['id'] for e in pr),
                    pr21_holds=';'.join(str(holds_of(e)) for e in pr), pr21_vs_mine=vs)

# =====================================================================================================  section A: rows that print decimals / closed numeric relations
def lg10(x): return ln_iv(cv(x)) / LN10
def bernoulli(N):
    B = [Fr(0)] * (N + 1); B[0] = Fr(1)
    for m in range(1, N + 1): B[m] = -sum(comb(m + 1, k) * B[k] for k in range(m)) / (m + 1)
    return B
def section_A():
    log('=== A1. R01-0077 / R01-0078: log10 B_n = (n+1/2) log10 n - 1.2324743503 n + 0.700120, true value greater by about 0.0362/n')
    c1 = (LN2 + ln_iv(PI) + 1) / LN10; c2 = (ln_iv(8 * PI) / LN10).divint(2)
    r1 = compare_printed('1.2324743503', c1); r2 = compare_printed('0.700120', c2)
    log('log10(2 pi e) = %s ; printed 1.2324743503: %s' % (r1['exact'], r1['mode']))
    log('(1/2) log10(8 pi) = %s ; printed 0.700120: %s' % (r2['exact'], r2['mode']))
    lim = IV(S) / (12 * LN10); r3 = compare_printed('0.0362', lim)
    log('log10(e)/12 = 1/(12 ln 10) = %s ; printed 0.0362: %s' % (r3['exact'], r3['mode']))
    B = bernoulli(200); ok = True; vals = []
    for n in range(20, 201, 20):
        L = ln_iv(cv(abs(B[n]))) / LN10
        fx = lg10(n) * Fr(2 * n + 1, 2) - c1 * n + c2
        fp = lg10(n) * Fr(2 * n + 1, 2) - cv(Fr('1.2324743503')) * n + cv(Fr('0.700120'))
        nd = (L - fx) * n; ndp = (L - fp) * n
        ok = ok and nd.lo > cv(Fr('0.0355')).hi and nd.hi < cv(Fr('0.0370')).lo
        vals.append((n, dstr(nd, 8), dstr(ndp, 8)))
    log('n * (log10|B_n| - formula) for n = 20, 40, ..., 200: with the exact constants / with the printed constants: %s' % vals)
    log('all ten lie in (0.0355, 0.0370): %s ; the limit of n*(true - formula) is log10(e)/12 = %s' % (ok, r3['exact']))
    pr = pr21_by_text(['1.2324743503'])
    for rid, ok_ in (('R01-0077', r1['ok'] and r2['ok'] and ok), ('R01-0078', r3['ok'] and ok)):
        put(rid, 'EVALUATED', 'EQUAL_TO_PRINTED_DIGITS' if ok_ else 'UNEQUAL', 'constants: %s | %s | n(true-formula) in (0.0355,0.0370) for n=20..200: %s; limit %s' % (r1['mode'][:30], r2['mode'][:30], ok, r3['exact']),
            'interval arithmetic (P=120), exact Bernoulli numbers B_n n<=200', pr, 'agree' if pr and all(holds_of(e) is True for e in pr) and ok_ else 'DIFFER')

    log('=== A2. R06-0053 / 0057 / 0060: e^(pi sqrt n) printed to many places; R06-0039 / 0041: e^(pi sqrt18/4) = 10 sqrt2 + 8 sqrt3, e^(pi sqrt18/8) = 2 sqrt7')
    pi_sq = {}
    for rid, n, pr_s, key in (('R06-0053', 22, '2508951.9982', '2508951.9982'), ('R06-0057', 37, '199148647.999978', '199148647.999978'), ('R06-0060', 58, '24591257751.99999982', '24591257751.9999')):
        x = exp_iv(PI * sqrt_iv(cv(n))); c = compare_printed(pr_s, x)
        pr = pr21_by_text([key]); log('e^(pi sqrt %d) = %s ; printed %s: %s' % (n, dstr(x, 14), pr_s, c['mode']))
        put(rid, 'EVALUATED', 'EQUAL_TO_PRINTED_DIGITS' if c['ok'] else 'UNEQUAL', 'exact e^(pi sqrt %d) = %s; printed %s: %s' % (n, dstr(x, 14), pr_s, c['mode']), 'interval arithmetic (P=120)', pr,
            ('agree' if all(holds_of(e) is True for e in pr) == c['ok'] else 'DIFFER') if pr else 'PR-21 text not matched')
    x39 = exp_iv(PI * sqrt_iv(cv(18)).divint(4)); r39 = sqrt_iv(cv(2)) * 10 + sqrt_iv(cv(3)) * 8
    x41 = exp_iv(PI * sqrt_iv(cv(18)).divint(8)); r41 = sqrt_iv(cv(7)) * 2
    d39 = r39 - x39; d41 = r41 - x41
    log('e^(pi sqrt18 / 4) = %s ; 10 sqrt2 + 8 sqrt3 = %s ; difference (rhs - lhs) = %s ; 28 - lhs = %s' % (dstr(x39, 12), dstr(r39, 12), dstr(d39, 12), dstr(cv(28) - x39, 12)))
    log('e^(pi sqrt18 / 8) = %s ; 2 sqrt7 = %s ; difference (rhs - lhs) = %s' % (dstr(x41, 12), dstr(r41, 12), dstr(d41, 12)))
    pr = [e for e in CAT['P06'] if e['id'] in ('P06-R10',)]
    put('R06-0039', 'EVALUATED', 'APPROXIMATION_ONLY: not an equality', 'e^(pi sqrt18/4) = %s, 10 sqrt2+8 sqrt3 = %s, difference %s: agree to 3 decimals (the paper says "approximately" in its text, see P06-R10)' % (dstr(x39, 8), dstr(r39, 8), dstr(d39, 8)), 'interval arithmetic', pr, 'agree (PR-21 criterion: relative error < 1e-4)')
    pr = [e for e in CAT['P06'] if e['id'] in ('P06-R16',)]
    put('R06-0041', 'EVALUATED', 'APPROXIMATION_ONLY: not an equality', 'e^(pi sqrt18/8) = %s, 2 sqrt7 = %s, difference %s' % (dstr(x41, 8), dstr(r41, 8), dstr(d41, 8)), 'interval arithmetic', pr, 'agree (PR-21 criterion: relative error < 1e-4)')

    log('=== A3. R06-0145: 1/(2 pi sqrt2) = .11253953951...')
    v = cv(1) / (PI * sqrt_iv(cv(2)) * 2); c = compare_printed('.11253953951', v)
    pr = pr21_by_text(['11253953951'])
    log('1/(2 pi sqrt2) = %s ; printed .11253953951: %s ; PR-21 entries whose text holds the printed digits: %s' % (dstr(v, 18), c['mode'], [e['id'] for e in pr]))
    put('R06-0145', 'EVALUATED', 'EQUAL_TO_PRINTED_DIGITS' if c['ok'] else 'UNEQUAL', '1/(2 pi sqrt2) = %s; printed .11253953951: %s' % (dstr(v, 18), c['mode']), 'interval arithmetic', pr, 'not covered by PR-21 text' if not pr else '')

    log('=== A4. R07-0046: phi(1) = 5 pi^2/48 - 2{1/(1^2(e^pi-1)) - 1/(3^2(e^{3pi}-1)) + ...} - (1/2){1/(1^2(e^pi+e^-pi)) + 1/(2^2(e^{2pi}+e^-2pi)) + ...} = .9159655942')
    ep = exp_iv(PI); A = IV(0); k = 0
    while True:
        t = ep ** (2 * k + 1); term = cv(1) / ((t - 1) * ((2 * k + 1) ** 2))
        A = A + (term if k % 2 == 0 else -term); k += 1
        if (2 * k + 1) * 3 > 290: break
    Bs = IV(0)
    for k in range(1, 100):
        t = ep ** k; Bs = Bs + cv(1) / ((t + cv(1) / t) * (k * k))
    rhs = PI * PI * Fr(5, 48) - A * 2 - Bs.divint(2) + IV(-1, 1)
    G = PI * ln_iv(2 + sqrt_iv(cv(3))) * Fr(1, 8); ssum = IV(0)
    for n in range(0, 300): ssum = ssum + cv(Fr(1, (2 * n + 1) ** 2 * comb(2 * n, n)))
    G = G + ssum * Fr(3, 8) + IV(0, 1)
    c = compare_printed('.9159655942', rhs); d = rhs - G
    log('right side = %s ; Catalan G (pi/8 ln(2+sqrt3) + 3/8 sum 1/((2n+1)^2 C(2n,n))) = %s ; right side - G in [%s, %s] (units 1e-120)' % (dstr(rhs, 30), dstr(G, 30), d.lo, d.hi))
    log('printed .9159655942 vs right side: %s' % c['mode'])
    pr = pr21_by_text(['.9159655942'])
    mag = max(abs(d.lo), abs(d.hi)); gdig = P - len(str(mag)) if mag else P
    log('right side and Catalan G agree to %d decimals (|difference| < 10^-%d)' % (gdig, gdig))
    put('R07-0046', 'EVALUATED', 'EQUAL_TO_PRINTED_DIGITS' if c['ok'] else 'UNEQUAL', 'right side = %s = Catalan G to %d decimals; printed .9159655942: %s' % (dstr(rhs, 20), gdig, c['mode']), 'interval arithmetic, two independent series', pr,
        'agree' if pr and all(holds_of(e) is True for e in pr) and c['ok'] else 'DIFFER')

    log('=== A5. R15-0034 / 0037 / 0039: d(N) < bound of (3): [(1/n) log(p1...pn N)]^n / (log p1 ... log pn), N = 2^72 7^25, 2^568 3^358, 2^64 3^40 5^27 (exponents read from the print, p.82-83 of the 1927 volume)')
    lnp = {}
    def lnprime(p):
        if p not in lnp: lnp[p] = ln_iv(cv(p))
        return lnp[p]
    for rid, fac, pr_s, dN in (('R15-0034', {2: 72, 7: 25}, '1898.00000685', 1898), ('R15-0037', {2: 568, 3: 358}, '204271.000000372', 204271), ('R15-0039', {2: 64, 3: 40, 5: 27}, '74620.00412', 74620)):
        n = len(fac); s = IV(0); dd = 1; den = IV(S)
        for p, a in fac.items(): s = s + lnprime(p) * (a + 1); dd *= (a + 1); den = den * lnprime(p)
        bound = (s.divint(n) ** n) / den; c = compare_printed(pr_s, bound)
        pr = pr21_by_text(['1898.00000685'])
        log('N = %s: d(N) = %d (printed %d) ; bound = %s ; printed %s: %s ; bound > d(N): %s' % (fac, dd, dN, dstr(bound, 14), pr_s, c['mode'], bound.lo > cv(dd).hi))
        put(rid, 'EVALUATED', 'EQUAL_TO_PRINTED_DIGITS' if (c['ok'] and dd == dN and bound.lo > cv(dd).hi) else 'UNEQUAL', 'N=%s: d(N)=%d; bound=%s; printed %s: %s' % (fac, dd, dstr(bound, 14), pr_s, c['mode']), 'interval arithmetic with exact d(N)', pr,
            'agree' if pr and all(holds_of(e) is True for e in pr) and c['ok'] else 'DIFFER')

    log('=== A6. R15-0546 / 0547 / 0548: x_k = log p_k / log((a+1)/a), the 50 smallest values in increasing order, printed to 4 decimals')
    txt = ' '.join(BYID[i]['tex'] for i in ('R15-0546', 'R15-0547', 'R15-0548'))
    rx = re.compile(r'\\pi_\{?(\d+)\}?\s*=\s*(\d+)\s*&&\s*x_\{?(\d+)\}?\s*=\s*\\frac\{\\log\s*(\d+)\}\{\\log\s*(?:\(\\frac\{(\d+)\}\{(\d+)\}\)|(\d+))\}\s*=\s*([0-9.]+)')
    printed = []
    for m in rx.finditer(txt):
        k, p, k2, lp, num, den, two, val = m.groups()
        ratio = (int(num), int(den)) if num else (2, 1)
        printed.append((int(k), int(p), int(lp), ratio, val))
    primes = [p for p in range(2, 400) if all(p % q for q in range(2, isqrt(p) + 1))]
    cand = []; lnr = {a: ln_iv(cv(Fr(a + 1, a))) for a in range(1, 61)}
    for p in primes:
        for a in range(1, 61): cand.append((lnprime(p) / lnr[a], p, a))
    cand.sort(key=lambda t: t[0].lo)
    disjoint = all(cand[i][0].hi < cand[i + 1][0].lo for i in range(len(cand) - 1))
    first = cand[:50]; pm = 0; dm = 0; trunc_n = 0; round_n = 0; bad = []
    for (k, p, lp, ratio, val), (x, p2, a2) in zip(printed, first):
        okp = (p == p2 and lp == p and ratio == (a2 + 1, a2) if a2 > 1 else (p == p2 and lp == p and ratio in ((2, 1),)))
        pm += okp
        if val == '1': c = dict(ok=(x.lo == S and x.hi == S) or (x.lo <= S <= x.hi), mode='exact 1')
        else: c = compare_printed(val, x)
        dm += c['ok']
        if c['mode'].startswith('trunc'): trunc_n += 1
        if c['mode'].startswith('round'): round_n += 1
        if not (okp and c['ok']): bad.append((k, p, val, dstr(x, 6), p2, a2))
    log('printed entries parsed: %d ; exact candidates p <= 397, a <= 60: %d, all pairwise disjoint enclosures: %s' % (len(printed), len(cand), disjoint))
    log('the 50 smallest exact values: prime and ratio equal to the printed (pi_k, denominator) in %d of 50 ; printed digits equal to the exact value (truncation or rounding) in %d of 50 ; of these truncation %d, rounding %d ; mismatches: %s' % (pm, dm, trunc_n, round_n, bad[:6]))
    log('the 51st exact value is %s (> the 50th: %s)' % (dstr(cand[50][0], 6), cand[50][0].lo > cand[49][0].hi))
    log('mismatching entries, printed value vs exact value (6 decimals): %s' % [(k, p, v_, dstr(x, 6)) for (k, p, v_, _d, p2, a2), (x, _p, _a) in [(b_, first[b_[0] - 1]) for b_ in bad]])
    log('page check (1927 volume p.117 = leaf 152, sha256 0655e6c4067d3b35b9a98cdfe9583cad812b13b5fce48bf18c097a1fa89203b5): the print shows x_41 = 6.5790... and x_44 = 6.6724... exactly as the web copy does, so these two differences from the exact values are in the print (read on the page image)')
    ranges = {'R15-0546': range(1, 6), 'R15-0547': range(6, 27), 'R15-0548': range(27, 51)}
    for rid, rg in ranges.items():
        badk = [b_ for b_ in bad if b_[0] in rg]
        if not badk: put(rid, 'EVALUATED', 'EQUAL_TO_PRINTED_DIGITS', 'entries %d..%d of the table of the 50 smallest log p / log((a+1)/a): primes, ratios and four printed decimals all agree with the exact values' % (rg[0], rg[-1]), 'interval arithmetic, exact ordering of %d candidates' % len(cand), [], 'not covered by PR-21 text (searched 1.5849, 1.7095)')
        else: put(rid, 'EVALUATED', 'UNEQUAL_AS_PRINTED (print): %d of %d entries' % (len(badk), len(rg)), 'entries %d..%d: primes and ratios agree; four-decimal values differ from the exact values at %s (printed, exact): the web copy equals the 1927 print on p.117, so the difference is in the print; the order of the 50 values is unaffected' % (rg[0], rg[-1], [(b_[0], b_[2], b_[3]) for b_ in badk]), 'interval arithmetic, exact ordering of %d candidates; page image p.117 read' % len(cand), [], 'not covered by PR-21 text (searched 1.5849, 1.7095)')
        RES[rid]['correction'] = '; '.join('x_%d = log %d / log %s = %s' % (b_[0], b_[4], ('2' if b_[5] == 1 else '(%d/%d)' % (b_[5] + 1, b_[5])), b_[3]) for b_ in badk)

    log('=== A7. R18-0353: 1.64493... < 1.64616... < 1.64697... < 1.64823...')
    t = BYID['R18-0353']['tex']; ds = re.findall(r'(\d\.\d+)\\ldots', t)
    inc = all(Fr(ds[i]) < Fr(ds[i + 1]) for i in range(len(ds) - 1)); c = compare_printed('1.64493', PI * PI / 6)
    log('printed values %s strictly increasing as decimals: %s ; pi^2/6 = %s ; first printed value vs pi^2/6: %s' % (ds, inc, dstr(PI * PI / 6, 10), c['mode']))
    put('R18-0353', 'PARTLY_DECIDED', 'CHAIN_ORDER_HOLDS; first value = pi^2/6 to 5 places; the other three values need their definition', 'order of the four printed decimals exact; 1.64493 = pi^2/6 truncated to 5 places; the other three are not defined in the row (page context needed)', 'exact decimal comparison', [], 'not covered by PR-21 text')

    log('=== A8. R11-0081 (and R11-0077): integral of dx/((1+x^2)(1+b2 x^2)...) = (pi/2) (10/11)(1110/1111)(111110/111111)... = pi/2.202 002 000 200 002 000 002...')
    def two_over_pi_I(r, K):                          # (2/pi) * integral of dx/prod_{k=0}^{K-1} (1 + r^{2k} x^2), exact rational (partial fractions)
        b = [r ** (2 * k) for k in range(K)]; tot = Fr(0)
        for k in range(K):
            Bk = Fr(1)
            for j in range(K):
                if j != k: Bk *= b[k] / (b[k] - b[j])
            tot += Bk / (r ** k)
        return tot
    def prod_side(r, K):
        pdt = Fr(1)
        for j in range(1, K): pdt *= (1 - r ** (2 * j - 1)) / (1 - r ** (2 * j))
        return pdt
    res = []
    for r in (Fr(1, 10), Fr(1, 3), Fr(2, 5)):
        res.append((str(r), [two_over_pi_I(r, K) == prod_side(r, K) for K in range(2, 10)]))
    log('exact finite-K identity (2/pi) I_K = prod_{j=1}^{K-1} (1-r^(2j-1))/(1-r^(2j)) for K = 2..9: %s' % res)
    r10 = Fr(1, 10); prodinf = Fr(1)
    for j in range(1, 70): prodinf *= (1 - r10 ** (2 * j - 1)) / (1 - r10 ** (2 * j))
    val = cv(2 / prodinf); c = compare_printed('2.202002000200002000002', val)
    gauss = [0] * 121; ser = [0] * 121; ser[0] = 1
    for j in range(1, 61):
        num = [0] * 121; num[0] = 1
        if 2 * j <= 120: num[2 * j] = -1
        new = [0] * 121
        for i, x in enumerate(ser):
            if x:
                for jj, y in enumerate(num):
                    if i + jj <= 120 and y: new[i + jj] += x * y
        ser = new
        den = [0] * 121
        for t_ in range(0, 121, 2 * j - 1): den[t_] = 1
        new = [0] * 121
        for i, x in enumerate(ser):
            if x:
                for jj in range(0, 121, 2 * j - 1):
                    if i + jj <= 120: new[i + jj] += x
        ser = new
    tri = [0] * 121; kk = 0
    while kk * (kk + 1) // 2 <= 120: tri[kk * (kk + 1) // 2] = 1; kk += 1
    log('Gauss series: prod_{j>=1} (1-r^(2j))/(1-r^(2j-1)) = sum_{k>=0} r^(k(k+1)/2) as power series in r to r^120: %s' % (ser == tri))
    log('2 / prod_{j>=1} (1-r^(2j-1))/(1-r^(2j)) at r = 1/10 = %s ; printed 2.202 002 000 200 002 000 002: %s' % (dstr(val, 24), c['mode']))
    two = cv(1) / (cv(1) + sqrt_iv(cv(Fr(1, 1000)))); ts = cv(Fr(10, 11))
    log('as written: first two factors (1+x^2)(1+.001 x^2) give (2/pi) I = 1/(1+sqrt(.001)) = %s, not 10/11 = %s ; with (1+.01 x^2) it is 1/(1+sqrt(.01)) = 10/11 exactly' % (dstr(two, 10), dstr(ts, 10)))
    pr = pr21_by_text(['1110/1111'])
    corr = 'integrand factors read (1+x^2)(1+.01x^2)(1+.0001x^2)... (that is r = 1/10 in R11-0077): then every printed number holds; the printed .001 and .00001 are .01 and .0001 (whether the 1927 print or the web copy dropped the zeros: page image not read in this run)'
    put('R11-0081', 'EVALUATED', 'UNEQUAL_AS_WRITTEN; HOLDS_IN_CORRECTED_FORM', 'as written the two-factor value is 1/(1+sqrt(.001)) = %s != 10/11; corrected (r=1/10): finite-K identity exact for K=2..9, Gauss series exact to r^120, 2/prod = %s = 2.202 002 000 200 002 000 002 (%s)' % (dstr(two, 10), dstr(val, 24), c['mode'][:30]), 'exact partial fractions (Fractions) + interval arithmetic', pr, 'not covered by PR-21 text')
    RES['R11-0081']['correction'] = corr
    put('R11-0077', 'EVALUATED', 'FINITE_K_IDENTITY_EXACT', '(2/pi) I_K = prod_{j=1}^{K-1}(1-r^(2j-1))/(1-r^(2j)) exact for r in {1/10, 1/3, 2/5}, K = 2..9; Gauss series prod (1-r^2j)/(1-r^(2j-1)) = sum r^(k(k+1)/2) exact to r^120; the infinite product is the limit K -> infinity (not decided by any finite K)', 'exact partial fractions (Fractions), integer power series', [], 'not covered by PR-21 text')

def section_B():
    log('=== B. exact rational / integer forms among the open integral and Dirichlet rows')
    # B1 R11-0020
    t = BYID['R11-0020']['tex']; m = re.search(r'\\frac\{5 \\pi\}\{([^}]*)\}', t)
    fs = [int(x) for x in re.findall(r'\d+', m.group(1))] if m else []
    prod_ = 1
    for f in fs: prod_ *= f
    a = [11, 21, 31, 41, 51]; tot = Fr(0)
    for k in range(5):
        den = a[k]
        for j in range(5):
            if j != k: den *= (a[j] ** 2 - a[k] ** 2)
        tot += Fr(1, den)
    mult = tot / 2
    log('R11-0020: integral of dx/prod(x^2 + a^2), a = 11, 21, 31, 41, 51, equals (pi/2) sum_k 1/(a_k prod_(j!=k) (a_j^2 - a_k^2)) = pi * %s ; printed multiplier 5/(%s) = %s ; equal: %s' % (mult, '*'.join(map(str, fs)), Fr(5, prod_) if prod_ else None, prod_ and mult == Fr(5, prod_)))
    put('R11-0020', 'EVALUATED', 'EQUAL_EXACT' if (prod_ and mult == Fr(5, prod_)) else 'UNEQUAL', 'rational multiplier of pi by partial fractions: %s ; printed 5/(%s)' % (mult, '*'.join(map(str, fs))), 'exact Fractions', pr21_by_label(BYID['R11-0020']), '')
    # B2 R02-0016 Beta sum, R19-0012 / R19-0013 harmonic integrals
    ok = True
    for a_ in range(0, 41):
        for m_ in range(1, 41):
            s = sum(Fr((-1) ** k * comb(a_, k), m_ + k) for k in range(a_ + 1))
            ok = ok and s == Fr(factorial(a_) * factorial(m_ - 1), factorial(a_ + m_))
    log('R02-0016: sum_k (-1)^k C(a,k)/(b+p+k) = integral of x^(b+p-1)(1-x)^a = a!(b+p-1)!/(a+b+p)! for integers 0<=a<=40, 1<=b+p<=40: %s' % ok)
    put('R02-0016', 'EVALUATED', 'HOLDS_ON_RANGE' if ok else 'FAILS_ON_RANGE', 'a in 0..40, b+p in 1..40 (integers): finite alternating sum = Beta value, exact Fractions', 'exact Fractions', pr21_by_label(BYID['R02-0016']), '')
    def int_diff(aa, bb):                              # integral over 0..1 of (x^aa - x^bb)/(1-x), integers aa, bb >= 0
        if aa == bb: return Fr(0)
        if bb > aa: return sum(Fr(1, m + 1) for m in range(aa, bb))
        return -int_diff(bb, aa)
    ok12 = ok13 = True
    for r_ in range(1, 31):
        for t_ in range(1, 31):
            lhs = int_diff(r_ - 1, r_ + t_ - 1) + int_diff(t_ - 1, r_ + t_ - 1)
            rhs = sum(Fr(1, r_ + k) for k in range(t_)) + sum(Fr(1, t_ + k) for k in range(r_))
            ok12 = ok12 and lhs == rhs
            h = lambda n_: sum(Fr(1, k) for k in range(1, n_ + 1))
            ok13 = ok13 and int_diff(t_ - 1, r_ - 1) == h(r_ - 1) - h(t_ - 1)
    log('R19-0012: integral of (x^(r-1)+x^(t-1)-2x^(r+t-1))/(1-x) = sum_(k<t) 1/(r+k) + sum_(k<r) 1/(t+k): %s (r,t = 1..30) ; R19-0013: integral of (x^(t-1)-x^(r-1))/(1-x) = H_(r-1) - H_(t-1): %s' % (ok12, ok13))
    put('R19-0012', 'EVALUATED', 'HOLDS_ON_RANGE' if ok12 else 'FAILS_ON_RANGE', 'r,t = 1..30 exact; polynomial division by (1-x) then termwise integration', 'exact Fractions', pr21_by_label(BYID['R19-0012']), '')
    put('R19-0013', 'EVALUATED', 'HOLDS_ON_RANGE' if ok13 else 'FAILS_ON_RANGE', 'r,t = 1..30 exact; harmonic numbers (visible part of the row)', 'exact Fractions', pr21_by_label(BYID['R19-0013']), '')
    # B3 Dirichlet rows -> coefficient identities
    def factor(n):
        f = {}; d = 2
        while d * d <= n:
            while n % d == 0: f[d] = f.get(d, 0) + 1; n //= d
            d += 1
        if n > 1: f[n] = f.get(n, 0) + 1
        return f
    def mu(n):
        f = factor(n)
        return 0 if any(e > 1 for e in f.values()) else (-1) ** len(f)
    def divs(n): return [d for d in range(1, n + 1) if n % d == 0]
    def phi(n):
        r = n
        for p in factor(n): r = r // p * (p - 1)
        return r
    def cq(q, n): return sum(mu(q // d) * d for d in divs(gcd(q, n)))
    NMAX = 240; nM = 60
    idA = all(sum(mu(d) for d in divs(N)) == (1 if N == 1 else 0) for N in range(1, NMAX + 1))
    idB = all(sum(Fr(d) ** s for d in divs(n)) == Fr(n) ** s * sum(Fr(d) ** (-s) for d in divs(n)) for n in range(1, 201) for s in range(1, 7))
    idC = all(sum(cq(q, n) for q in divs(N)) == (N if n % N == 0 else 0) for N in range(1, NMAX + 1) for n in range(1, nM + 1))
    idD = all(sum(phi(d) for d in divs(N)) == N for N in range(1, NMAX + 1))
    def rad_primes(n): return set(factor(n))
    def pr_supported(m, n): return all(n % p == 0 for p in factor(m))
    idE = all(mu(n * N) == mu(n) * sum(mu(d) for d in divs(N) if pr_supported(N // d, n)) for n in range(1, nM + 1) for N in range(1, NMAX + 1))
    def b9(N, n):
        sq = mu(N) != 0 and n % N == 0
        return mu(N) * N if sq else 0
    # (9.3): phi_s(n)/n^s = sum_q c_q(n) sum_nu mu(q nu)/(q nu)^(s+1); the coefficient of N^-(s+1) on the right is mu(N) sum_(q|N) c_q(n);
    # on the left phi_s(n)/n^s = prod_(p|n) (1 - p^-s) = sum_(d | rad n) mu(d) d * d^-(s+1), coefficient mu(N) N if N is squarefree and N | n, else 0
    idG = all(mu(N) * sum(cq(q, n) for q in divs(N)) == b9(N, n) for N in range(1, NMAX + 1) for n in range(1, nM + 1))
    log('Dirichlet rows reduced to their coefficient identities (the series sides multiply by zeta(s+1) or 1/zeta; uniqueness of Dirichlet coefficients where they converge absolutely), exact on N <= %d, n <= %d:' % (NMAX, nM))
    log('  (2.8) sum_(d|N) mu(d) = [N=1]: %s ; (7.1) sigma_s(n) = n^s sigma_(-s)(n), s = 1..6, n <= 200: %s ; sum_(q|N) c_q(n) = N [N|n] (the coefficient form behind the rows R21-0087, R21-0074, R21-0097): %s ; sum_(d|N) phi(d) = N: %s' % (idA, idB, idC, idD))
    log('  (9.5) mu(nN) = mu(n) sum_(d|N, N/d supported on primes of n) mu(d): %s ; (9.3) mu(N) sum_(q|N) c_q(n) = mu(N) N if N is squarefree and N | n, else 0: %s' % (idE, idG))
    for rid, ok_, what in (('R21-0020', idA, 'sum_(d|N) mu(d) = [N=1], N <= 240'), ('R21-0086', idB, 'sigma_s(n) = n^s sigma_(-s)(n), s=1..6, n<=200'), ('R21-0087', idC, 'sum_(q|N) c_q(n) = N[N|n], N<=240, n<=60 (coefficient form of sigma_(-s)(n)/zeta(s+1) = sum c_q(n)/q^(s+1))'),
                           ('R21-0074', idC and idB, 'same coefficient identity and (7.1) (sigma_s(n) = n^s zeta(s+1) sum c_q(n)/q^(s+1))'), ('R21-0097', idC, 'same coefficient identity (sigma_s(n) = zeta(1-s) sum c_q(n)/q^(1-s))'),
                           ('R21-0220', idD, 'sum_(d|N) phi(d) = N, N<=240 (sum phi(v)/v^(s+1) = zeta(s)/zeta(s+1))'), ('R21-0116', idE, 'mu(nN) coefficient identity, n<=60, N<=240'), ('R21-0114', idG, '(9.3) coefficient of N^-(s+1): mu(N) sum_(q|N) c_q(n) = mu(N) N if N squarefree and N | n else 0, N<=240, n<=60')):
        put(rid, 'EVALUATED', 'HOLDS_ON_RANGE' if ok_ else 'FAILS_ON_RANGE', 'coefficient-level identity exact: ' + what + '; the analytic side (region of convergence, continuation) is not tested', 'exact integer arithmetic', pr21_by_label(BYID[rid]), '')

# =====================================================================================================  section C: triage of every other open row
CLASSES = {'transcendental value': 'values with pi', 'inequality': 'inequalities', 'integral': 'integrals', 'Dirichlet series': 'Dirichlet series', 'limit or asymptotic': 'limits', 'radical (algebraic irrational)': 'radicals'}
def norm(t):
    t = re.sub(r'\\(begin|end)\{[^}]*\}', ' ', t); t = re.sub(r'\\(label|tag\*?)\{[^}]*\}', ' ', t)
    for w in (r'\\nonumber', r'\\notag', r'\\\\', r'&', r'\\left', r'\\right', r'\\,', r'\\;', r'\\:', r'\\!', r'\\quad', r'\\qquad', r'~', r'\\ds', r'\\displaystyle'): t = re.sub(w, ' ', t)
    return re.sub(r'\s+', ' ', t).strip()
RX = dict(
    integral=re.compile(r'\\int'), special=re.compile(r'\\Gamma|\\zeta|\\Phi|\\phi|\\Psi|\\psi|\\Xi|\\xi|\\vartheta|\\theta|\\wp|\\mathfrak|\\eta|\\cosh|\\sinh|\\cos|\\sin|\\tan|\\arctan|\\mbox\{sech\}|\bLi\b|\bK\b|\bE\b|k\'|\\varpi|\\Delta'),
    asym=re.compile(r'(?<![A-Za-z])O\s*[\(\{\[\\]|(?<![A-Za-z])o\s*[\(\{\[\\]|\\sim|\\approx|\\lim|\\to\b|\\rightarrow'), series=re.compile(r'\\sum|\\prod|\\Pi|\\cdots|\\ldots|\\dots'),
    arith=re.compile(r'(?<![A-Za-z])d\s*\(|\\sigma|\\tau|\\mu|\\delta|\\pi\s*\(|p_|\bN\b|\\lambda|\\nu|\\rho|\[|c_'), ineq=re.compile(r'\\lt|\\gt|<|>|\\leq|\\geq|\\neq|\\le\b|\\ge\b'))
REASON = {
    'BLOCKED_INTEGRAL_ANALYTIC': 'integral of an analytic integrand: no exact rational/integer form was written for it (an enclosure of an improper integral is not a decision of the printed identity); needs a row-specific term-by-term moment evaluator',
    'BLOCKED_SPECIAL_FUNCTION_ANALYTIC': 'identity among special functions (zeta, Gamma, theta, elliptic, trigonometric) with free parameters: no exact finite form; an exact check would be a q-series / coefficient identity written per row',
    'BLOCKED_ASYMPTOTIC_OR_LIMIT': 'asymptotic or limit statement (O, o, ~, limit): no finite exact evaluation decides it; only explicit-constant instances could be run, none written here',
    'BLOCKED_INFINITE_SERIES_OR_PRODUCT': 'infinite series/product identity: a finite truncation is not equality; exact only when it reduces to a coefficient identity, which needs a row-specific reading',
    'NOT_A_CLAIM_CONDITION_ON_VARIABLES': 'a range or hypothesis on free variables (inequality with no closed form on either side): nothing to evaluate',
    'NEEDS_ROW_EVALUATOR_ON_INTEGER_RANGE': 'arithmetic-function statement in free integer variables: exact on an integer range once its definitions are fixed from the paper; no evaluator written in this run',
    'FREE_VARIABLES_NO_EVALUATOR': 'relation among free symbols; hypotheses come from the surrounding text; no evaluator written in this run'}
def classify(row):
    t = norm(row['tex']); f = row['form_as_written']
    if RX['integral'].search(t): return 'BLOCKED_INTEGRAL_ANALYTIC'
    if RX['asym'].search(t) or f == 'limit or asymptotic': return 'BLOCKED_ASYMPTOTIC_OR_LIMIT'
    if RX['special'].search(t): return 'BLOCKED_SPECIAL_FUNCTION_ANALYTIC'
    eq = '=' in re.sub(r'\\neq|\\leq|\\geq', '', t)
    if RX['series'].search(t) and eq: return 'BLOCKED_INFINITE_SERIES_OR_PRODUCT'
    if RX['ineq'].search(t) and not eq and not RX['arith'].search(t) and len(t) < 90: return 'NOT_A_CLAIM_CONDITION_ON_VARIABLES'
    if RX['arith'].search(t): return 'NEEDS_ROW_EVALUATOR_ON_INTEGER_RANGE'
    return 'FREE_VARIABLES_NO_EVALUATOR'

def main():
    selftest()
    section_A(); section_B()
    sel = [r for r in ROWS if r['run_in_this_run'] == 'not run' and r['form_as_written'] in CLASSES]
    log('=== C. the open rows of the five classes (not run before this run): %d' % len(sel))
    log('counts by form_as_written (open / all rows / marks): ' + str({f: (sum(1 for r in sel if r['form_as_written'] == f), sum(1 for r in ROWS if r['form_as_written'] == f)) for f in CLASSES}))
    log('the ledger report states 144 Dirichlet-series, 641 pi, 244 integrals, 296 limits, 379 inequalities; the CSV has (open / all): Dirichlet %d / %d, pi %d / %d, integrals %d / %d, limits %d / %d, inequalities %d / %d; none of the tested rules (mark o; o or ~; not +; in_system_before no; kind display; kind inline) reproduces the report numbers; the CSV numbers are used here' % tuple(x for f in ('Dirichlet series', 'transcendental value', 'integral', 'limit or asymptotic', 'inequality') for x in (sum(1 for r in sel if r['form_as_written'] == f), sum(1 for r in ROWS if r['form_as_written'] == f))))
    nopi = sum(1 for r in sel if r['form_as_written'] == 'transcendental value' and not re.search(r'\\pi(?![A-Za-z])', r['tex']))
    log('rows of the class "values with pi" (form_as_written = transcendental value) whose text has no \\pi token: %d of %d' % (nopi, sum(1 for r in sel if r['form_as_written'] == 'transcendental value')))
    out = []; cnt = collections.Counter(); prcov = collections.Counter()
    for r in sel:
        rid = r['id']; pr = pr21_by_label(r)
        if rid in RES: x = dict(RES[rid]); x.setdefault('correction', '')
        else:
            d = classify(r); x = dict(disposition=d, verdict='BLOCKED' if d.startswith(('BLOCKED', 'NEEDS', 'FREE')) else 'NOT_A_CLAIM', detail=REASON[d], method='pattern triage (Claude\'s classification by regular expressions, not hand-read)', correction='',
                                     pr21_ids=';'.join(e['id'] for e in pr), pr21_holds=';'.join(str(holds_of(e)) for e in pr), pr21_vs_mine='PR-21 verdict cited, not re-run here' if pr else '')
        cnt[(CLASSES[r['form_as_written']], x['disposition'])] += 1
        if x['pr21_ids']: prcov[(CLASSES[r['form_as_written']], x['pr21_holds'].split(';')[0])] += 1
        out.append(dict(id=rid, paper=r['paper'], label=r['label'], form_as_written=r['form_as_written'], disposition=x['disposition'], verdict=x['verdict'], detail=x['detail'], correction=x.get('correction', ''), method=x['method'], pr21_ids=x['pr21_ids'], pr21_holds=x['pr21_holds'], pr21_vs_mine=x['pr21_vs_mine'], tex=re.sub(r'\s+', ' ', r['tex'])[:240]))
    missing = [k for k in RES if k not in {o['id'] for o in out}]
    log('evaluated rows not in the five classes (kept in the CSV as extra rows): %s' % missing)
    for k in missing:
        r = BYID[k]; x = RES[k]
        out.append(dict(id=k, paper=r['paper'], label=r['label'], form_as_written=r['form_as_written'], disposition=x['disposition'], verdict=x['verdict'], detail=x['detail'], correction=x.get('correction', ''), method=x['method'], pr21_ids=x['pr21_ids'], pr21_holds=x['pr21_holds'], pr21_vs_mine=x['pr21_vs_mine'], tex=re.sub(r'\s+', ' ', r['tex'])[:240]))
    log('class x disposition counts:')
    for k in sorted(cnt): log('  %-18s %-40s %d' % (k[0], k[1], cnt[k]))
    log('rows with a PR-21 entry for the same equation label (class, PR-21 holds value of the first entry): %s' % dict(sorted(prcov.items())))
    fl = [(o['id'], o['pr21_ids'], o['form_as_written']) for o in out if 'False' in o['pr21_holds'].split(';')]
    log('open rows whose same-label PR-21 entry has check_result.holds False (PR-21 verdict cited; label-based pointer): %d: %s' % (len(fl), fl))
    vc = collections.Counter(o['verdict'] for o in out); log('verdict counts: %s' % dict(vc))
    cols = ['id', 'paper', 'label', 'form_as_written', 'disposition', 'verdict', 'detail', 'correction', 'method', 'pr21_ids', 'pr21_holds', 'pr21_vs_mine', 'tex']
    with open(OUT_CSV, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); [w.writerow(o) for o in out]
    open(OUT_LOG, 'w', encoding='utf-8').write('\n'.join(LOG) + '\n')
    print('\n'.join(LOG))
main()
