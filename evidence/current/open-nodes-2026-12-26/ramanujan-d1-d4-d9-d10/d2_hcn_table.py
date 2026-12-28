#!/usr/bin/env python3
"""d2_hcn_table.py -- Ramanujan's table of highly composite numbers (Collected Papers of Srinivasa Ramanujan, Cambridge 1927,
printed pages 87-88, section 7 of "Highly composite numbers"), read from the printed page images, then tested in exact integers
and on the CRAM trays under the contract (Anthony Diaz's AGENTS.md).

Usage:  python3 -I d2_hcn_table.py <path to the contract AGENTS.md> <out results csv> [<out log txt>]
Needs: Python 3.9+ and numpy (the divisor-count sieve uses integer arrays; nothing else is float).
Exact integers and Fractions only (rule A1); no Garner / mixed radix / DynCRT, no Fermat inverse (rule A2).

Source (print): archive.org item pli.kerala.rare.28155 (Kerala State Library scan of the 1927 Collected Papers, uploaded by Public
Resource): printed page 87 = leaf 122, printed page 88 = leaf 123 of pli.kerala.rare.28155_jp2.zip; the JP2 originals and their sha256
are in source_pages/ and source_pages.csv.  The transcription below was made by Claude from those two page images, row by row
(dd(N) | d(N) as printed value=factorization | N as printed, with '*' = star, '+' = the dagger of the print, value=factorization),
and re-read against the images in a second pass; the tests below then compare every printed form with every other printed form.
"""
import sys, types, csv, json, collections
from math import gcd, isqrt
from fractions import Fraction as Fr

P87 = """2|2=2|*2=2
2|3=3|4=2^2
3|4=2^2|*6=2.3
4|6=2.3|*12=2^2.3
4|8=2^3|24=2^3.3
3|9=3^2|36=2^2.3^2
4|10=2.5|48=2^4.3
6|12=2^2.3|*60=2^2.3.5
5|16=2^4|*120=2^3.3.5
6|18=2.3^2|180=2^2.3^2.5
6|20=2^2.5|240=2^4.3.5
8|24=2^3.3|*360=2^3.3^2.5
8|30=2.3.5|720=2^4.3^2.5
6|32=2^5|840=2^3.3.5.7
9|36=2^2.3^2|1260=2^2.3^2.5.7
8|40=2^3.5|1680=2^4.3.5.7
10|48=2^4.3|*2520=2^3.3^2.5.7
12|60=2^2.3.5|*5040=2^4.3^2.5.7
7|64=2^6|7560=2^3.3^3.5.7
12|72=2^3.3^2|10080=2^5.3^2.5.7
10|80=2^4.5|15120=2^4.3^3.5.7
12|84=2^2.3.7|20160=2^6.3^2.5.7
12|90=2.3^2.5|25200=2^4.3^2.5^2.7
12|96=2^5.3|27720=2^3.3^2.5.7.11
9|100=2^2.5^2|45360=2^4.3^4.5.7
12|108=2^2.3^3|50400=2^5.3^2.5^2.7
16|120=2^3.3.5|*55440=2^4.3^2.5.7.11
8|128=2^7|83160=2^3.3^3.5.7.11
15|144=2^4.3^2|110880=2^5.3^2.5.7.11
12|160=2^5.5|166320=2^4.3^3.5.7.11
16|168=2^3.3.7|221760=2^6.3^2.5.7.11
18|180=2^2.3^2.5|277200=2^4.3^2.5^2.7.11
14|192=2^6.3|332640=2^5.3^3.5.7.11
12|200=2^3.5^2|498960=2^4.3^4.5.7.11
16|216=2^3.3^3|554400=2^5.3^2.5^2.7.11
12|224=2^5.7|665280=2^6.3^3.5.7.11
20|240=2^4.3.5|*720720=2^4.3^2.5.7.11.13
9|256=2^8|1081080=2^3.3^3.5.7.11.13
18|288=2^5.3^2|*1441440=2^5.3^2.5.7.11.13
14|320=2^6.5|2162160=2^4.3^3.5.7.11.13
20|336=2^4.3.7|2882880=2^6.3^2.5.7.11.13
24|360=2^3.3^2.5|3603600=2^4.3^2.5^2.7.11.13
16|384=2^7.3|*4324320=2^5.3^3.5.7.11.13
15|400=2^4.5^2|6486480=2^4.3^4.5.7.11.13
20|432=2^4.3^3|7207200=2^5.3^2.5^2.7.11.13
14|448=2^6.7|8648640=2^6.3^3.5.7.11.13
24|480=2^5.3.5|10810800=2^4.3^3.5^2.7.11.13
24|504=2^3.3^2.7|14414400=2^6.3^2.5^2.7.11.13
10|512=2^9|17297280=2^7.3^3.5.7.11.13
21|576=2^6.3^2|*21621600=2^5.3^3.5^2.7.11.13
24|600=2^3.3.5^2|32432400=2^4.3^4.5^2.7.11.13
16|640=2^7.5|36756720=2^4.3^3.5.7.11.13.17
24|672=2^5.3.7|43243200=2^6.3^3.5^2.7.11.13
30|720=2^4.3^2.5|61261200=2^4.3^2.5^2.7.11.13.17
18|768=2^8.3|73513440=2^5.3^3.5.7.11.13.17
18|800=2^5.5^2|110270160=2^4.3^4.5.7.11.13.17
24|864=2^5.3^3|122522400=2^5.3^2.5^2.7.11.13.17
16|896=2^7.7|147026880=2^6.3^3.5.7.11.13.17"""
P88 = """28|960=2^6.3.5|183783600=2^4.3^3.5^2.7.11.13.17
30|1008=2^4.3^2.7|245044800=2^6.3^2.5^2.7.11.13.17
11|1024=2^10|294053760=2^7.3^3.5.7.11.13.17
24|1152=2^7.3^2|*367567200=2^5.3^3.5^2.7.11.13.17
30|1200=2^4.3.5^2|551350800=2^4.3^4.5^2.7.11.13.17
18|1280=2^8.5|698377680=2^4.3^3.5.7.11.13.17.19
28|1344=2^6.3.7|735134400=2^6.3^3.5^2.7.11.13.17
36|1440=2^5.3^2.5|1102701600=2^5.3^4.5^2.7.11.13.17
20|1536=2^9.3|1396755360=2^5.3^3.5.7.11.13.17.19
21|1600=2^6.5^2|2095133040=2^4.3^4.5.7.11.13.17.19
40|1680=2^4.3.5.7|2205403200=2^6.3^4.5^2.7.11.13.17
28|1728=2^6.3^3|2327925600=2^5.3^2.5^2.7.11.13.17.19
18|1792=2^8.7|2793510720=2^6.3^3.5.7.11.13.17.19
32|1920=2^7.3.5|3491888400=2^4.3^3.5^2.7.11.13.17.19
36|2016=2^5.3^2.7|4655851200=2^6.3^2.5^2.7.11.13.17.19
12|2048=2^11|5587021440=2^7.3^3.5.7.11.13.17.19
27|2304=2^8.3^2|*6983776800=2^5.3^3.5^2.7.11.13.17.19
36|2400=2^5.3.5^2|10475665200=2^4.3^4.5^2.7.11.13.17.19
32|2688=2^7.3.7|*13967553600=2^6.3^3.5^2.7.11.13.17.19
42|2880=2^6.3^2.5|20951330400=2^5.3^4.5^2.7.11.13.17.19
22|3072=2^10.3|27935107200=2^7.3^3.5^2.7.11.13.17.19
48|3360=2^5.3.5.7|41902660800=2^6.3^4.5^2.7.11.13.17.19
32|3456=2^7.3^3|48886437600=2^5.3^3.5^2.7^2.11.13.17.19
20|3584=2^9.7|64250746560=2^6.3^3.5.7.11.13.17.19.23
45|3600=2^4.3^2.5^2|73329656400=2^4.3^4.5^2.7^2.11.13.17.19
36|3840=2^8.3.5|80313433200=2^4.3^3.5^2.7.11.13.17.19.23
42|4032=2^6.3^2.7|97772875200=2^6.3^3.5^2.7^2.11.13.17.19
13|4096=2^12|128501493120=2^7.3^3.5.7.11.13.17.19.23
48|4320=2^5.3^3.5|146659312800=2^5.3^4.5^2.7^2.11.13.17.19
30|4608=2^9.3^2|160626866400=2^5.3^3.5^2.7.11.13.17.19.23
42|4800=2^6.3.5^2|240940299600=2^4.3^4.5^2.7.11.13.17.19.23
60|5040=7.5.3^2.2^4|+293318625600=2^6.3^4.5^2.7^2.11.13.17.19
36|5376=2^8.3.7|*321253732800=2^6.3^3.5^2.7.11.13.17.19.23
48|5760=2^7.3^2.5|481880599200=2^5.3^4.5^2.7.11.13.17.19.23
24|6144=2^11.3|642507465600=2^7.3^3.5^2.7.11.13.17.19.23
56|6720=2^6.3.5.7|963761198400=2^6.3^4.5^2.7.11.13.17.19.23
36|6912=2^8.3^3|1124388064800=2^5.3^3.5^2.7^2.11.13.17.19.23
22|7168=2^10.7|1606268664000=2^6.3^3.5^3.7.11.13.17.19.23
54|7200=2^5.3^2.5^2|1686582097200=2^4.3^4.5^2.7^2.11.13.17.19.23
40|7680=2^9.3.5|1927522396800=2^7.3^4.5^2.7.11.13.17.19.23
48|8064=2^7.3^2.7|*2248776129600=2^6.3^3.5^2.7^2.11.13.17.19.23
14|8192=2^13|3212537328000=2^7.3^3.5^3.7.11.13.17.19.23
56|8640=2^6.3^3.5|3373164194400=2^5.3^4.5^2.7^2.11.13.17.19.23
33|9216=2^10.3^2|4497552259200=2^7.3^3.5^2.7^2.11.13.17.19.23
72|10080=2^5.3^2.5.7|6746328388800=2^6.3^4.5^2.7^2.11.13.17.19.23"""

def parse_fac(s):
    """'2^4.3.5^2' -> [(2,4),(3,1),(5,2)], factors in the order printed"""
    out = []
    for t in s.split('.'):
        if '^' in t:
            p, a = t.split('^'); out.append((int(p), int(a)))
        else:
            out.append((int(t), 1))
    return out

def prod_fac(f):
    r = 1
    for p, a in f: r *= p ** a
    return r

def d_of_fac(f):
    r = 1
    for p, a in f: r *= (a + 1)
    return r

def parse_side(s):
    mark = ''
    if s[0] in '*+': mark, s = s[0], s[1:]
    v, fac = s.split('=')
    return mark, int(v), parse_fac(fac), fac

def table_rows():
    out = []
    for page, blob in ((87, P87), (88, P88)):
        for ln in blob.split('\n'):
            dd, dside, nside = ln.split('|')
            _, dv, dfac, dfs = parse_side(dside)
            mark, nv, nfac, nfs = parse_side(nside)
            out.append(dict(page=page, dd=int(dd), dval=dv, dfac=dfac, dfs=dfs, mark=mark, nval=nv, nfac=nfac, nfs=nfs))
    return out

PR = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53]

def hcn_enumeration(bound):
    """every number <= bound whose exponents on 2,3,5,... do not increase (his (32)), and the records of d among them"""
    cand = []
    def rec(i, cur, dcur, maxe):
        cand.append((cur, dcur))
        if i >= len(PR): return
        p = PR[i]; v = cur
        for e in range(1, maxe + 1):
            v *= p
            if v > bound: break
            rec(i + 1, v, dcur * (e + 1), e)
    rec(0, 1, 1, 64)
    cand.sort()
    best = 0; recs = []
    for n, dn in cand:
        if dn > best:
            best = dn; recs.append((n, dn))
    return recs, len(cand)

def sieve_hcn(n):
    """independent of the shape argument: d(m) for every m <= n by pairing divisors (i, m/i), then the records"""
    import numpy as np
    d = np.zeros(n + 1, dtype=np.uint16)
    for i in range(1, isqrt(n) + 1):
        d[i * i] += 1
        if i * (i + 1) <= n:
            d[i * (i + 1)::i] += 2
    cm = np.maximum.accumulate(d)
    idx = np.nonzero(d[1:] > cm[:-1])[0] + 1
    return [(int(m), int(d[m])) for m in idx]

# ---- exact enclosures of logarithms, integers scaled by 2^B, outward rounded (no floats)
B = 256
_LN2 = None
_lncache = {}
def _atanh_enc(z):
    """z a Fraction in [0, 1/3]: (lo, hi) Fractions around atanh(z); series of 130 terms plus a rigorous tail bound"""
    s = Fr(0); zz = z * z; t = z
    for j in range(130):
        s += t / (2 * j + 1)
        t *= zz
    return s, s + t / 261 / (1 - zz)

def ln_enc(x):
    global _LN2
    x = Fr(x)
    if x in _lncache: return _lncache[x]
    if _LN2 is None:
        a, b = _atanh_enc(Fr(1, 3)); _LN2 = (2 * a, 2 * b)
    k = 0; y = x
    while y >= Fr(3, 2): y /= 2; k += 1
    while y < Fr(3, 4): y *= 2; k -= 1
    z = (y - 1) / (y + 1)
    if z >= 0:
        a, b = _atanh_enc(z); lo, hi = 2 * a, 2 * b
    else:
        a, b = _atanh_enc(-z); lo, hi = -2 * b, -2 * a
    if k >= 0: lo, hi = lo + k * _LN2[0], hi + k * _LN2[1]
    else:      lo, hi = lo + k * _LN2[1], hi + k * _LN2[0]
    res = ((lo.numerator << B) // lo.denominator, -((-(hi.numerator << B)) // hi.denominator))
    _lncache[x] = res
    return res

def superior(fac):
    """Ramanujan's superior highly composite number: there is an eps > 0 with d(N)/N^eps >= d(N')/N'^eps for all N'.
    Prime p, exponent a: raising a to a+1 pays iff eps <= ln(1+1/(a+1))/ln p, so N is superior iff
        max_p ln(1+1/(a_p+1))/ln p  <=  min_{a_p >= 1} ln(1+1/a_p)/ln p ,
    compared by cross-multiplying logarithm enclosures.  True / False / None (enclosures overlap)."""
    ex = {p: 0 for p in PR}
    for p, a in fac: ex[p] = a
    lows, ups = [], []
    for p in PR:
        a = ex[p]; lp = ln_enc(Fr(p))
        lows.append((p, ln_enc(Fr(a + 2, a + 1)), lp))
        if a >= 1: ups.append((p, ln_enc(Fr(a + 1, a)), lp))
    verdict = True
    for (p, (llo, lhi), (plo, phi)) in lows:
        for (q, (ulo, uhi), (qlo, qhi)) in ups:
            if p == q: continue
            if lhi * qhi <= ulo * plo: continue          # L_p ln q <= U_q ln p, certain
            if llo * qlo > uhi * phi: return False        # certainly the other way
            verdict = None
    return verdict

def factor_small(n):
    out = []
    for p in PR:
        while n % p == 0:
            out.append(p); n //= p
    assert n == 1
    return sorted(collections.Counter(out).items())

def load_contract(path):
    ct = types.ModuleType('cram_instance_contract')
    exec(compile(open(path, encoding='utf-8').read(), path, 'exec'), ct.__dict__)
    return ct

def state_from_factorization(ct, cfg, fac, src, ev, star_mods):
    """the state whose every reading is made on its own tray from the printed prime-power factors: prod p^a mod m, by modular power"""
    def red(m):
        r = 1 % m
        for p, a in fac: r = (r * pow(p, a, m)) % m
        return r
    R = ct.Reading
    lanes = {p: R(p, red(p), src, ev) for p in ct.S6 + cfg.extension}
    g = R(ct.M, red(ct.M), src, ev)
    sis = {a: R(a, red(a), src, ev) for a in cfg.sisters}
    adj, low = R(ct.A_ADJ, red(ct.A_ADJ), src, ev), R(ct.A_LOW, red(ct.A_LOW), src, ev)
    star = tuple(R(m, red(m), src, ev) for m in star_mods)
    return ct.State(cfg, lanes, g, sis, adj, low, src, ev, star)

def tray_product(vals, m):
    r = 1 % m
    for v in vals: r = (r * (v % m)) % m
    return r

def main():
    agents, out_csv = sys.argv[1], sys.argv[2]
    out_log = sys.argv[3] if len(sys.argv) > 3 else None
    LOG = []
    def say(s=''):
        print(s, flush=True); LOG.append(s)
    import hashlib
    say('contract file %s sha256 %s' % (agents, hashlib.sha256(open(agents, 'rb').read()).hexdigest()))
    ct = load_contract(agents)
    S6, M = ct.S6, ct.M
    EXT = (17, 19); SIS = (34, 57, 115, 203, 341, 481)
    cfg = ct.Config(SIS, EXT)
    P1 = M * (M + 1); RUNG1 = (P1, P1 + 1, P1 - 1)
    TRAYS = S6 + EXT + (M,) + SIS + (ct.A_ADJ, ct.A_LOW) + RUNG1
    say('SETUP  primary Safe Basis S6 = %s, M = %d (unbroken); extension lanes %s; shell tray %d; star pair (%d, %d), other orientation %d' % (S6, M, EXT, M, M, ct.A_ADJ, ct.A_LOW))
    for a in SIS:
        d = gcd(M, a)
        say('        sister %4d = %d x %-3d d = gcd(M, %d) = %-2d  guards lane %d, carries cofactor %d' % (a, d, a // d, a, d, d, a // d))
    say('        coverage gate: sisters guard %s; lanes 2 and 11 hooked; R = %d' % (cfg.guarded, cfg.R))
    say('        rung 0 star (%d, %d) reads |X| < M^2/2 = %d ; rung 1 star (%d, %d) reads |X| < P1^2/2 = %d, lifting itself before X can pass it' % (M, M + 1, M * M // 2, P1, P1 + 1, P1 * P1 // 2))
    say('        starting offset and origin: none (each printed number is a written state, its own source, ingested once at the boundary); declared dependent register: none')
    say('        K read: K_signed = (g - s) mod (P + 1) by one subtraction at the read, never stored; transductions to targets 17, 19, 23, 29, 31, 37 (one sister each: 34, 57, 115, 203, 341, 481)')
    ctl = ct.run_controls(cfg)
    say('FOUR NEGATIVE CONTROLS before any data: ' + json.dumps(ctl))
    R = table_rows()
    say('rows transcribed: %d (page 87: %d, page 88: %d)' % (len(R), sum(1 for r in R if r['page'] == 87), sum(1 for r in R if r['page'] == 88)))
    BOUND = 6746328388800
    hc, ncand = hcn_enumeration(BOUND)
    hset = {n for n, d in hc if n > 1}
    say('exact enumeration of the %d numbers <= %d with non-increasing exponents: %d records of d (including N = 1), %d above 1' % (ncand, BOUND, len(hc), len(hset)))
    SV = 50000000
    sv = sieve_hcn(SV)
    en = [(n, d) for n, d in hc if n <= SV]
    say('independent divisor-count sieve of every m <= %d: %d records; enumeration gives %d below the same limit; identical lists (numbers and d): %s' % (SV, len(sv), len(en), sv == en))
    printed = [r['nval'] for r in R]
    say('printed N strictly increasing: %s' % all(printed[i] < printed[i + 1] for i in range(len(printed) - 1)))
    say('printed set == exact highly composite set above 1: %s ; exact, not printed: %s ; printed, not exact: %s' % (set(printed) == hset, sorted(hset - set(printed)), sorted(set(printed) - hset)))
    dmap = dict(hc)
    sup_exact = [n for n, d in hc if n > 1 and superior(factor_small(n)) is True]
    sup_undec = [n for n, d in hc if n > 1 and superior(factor_small(n)) is None]
    star_print = [r['nval'] for r in R if r['mark'] == '*']
    say('superior highly composite numbers <= %d by the exact enclosure test (%d): %s' % (BOUND, len(sup_exact), sup_exact))
    say('undecided by the enclosures: %s' % sup_undec)
    say('starred in the print (%d): %s' % (len(star_print), star_print))
    say('starred and not superior: %s ; superior and not starred: %s' % ([n for n in star_print if n not in sup_exact], [n for n in sup_exact if n not in star_print]))
    cols = ['page', 'row', 'dd_printed', 'd_printed_value', 'd_printed_factorization', 'N_printed', 'N_printed_factorization', 'mark',
            'N_equals_product_of_factors', 'd_equals_prod_exponents_plus_1', 'd_factorization_equals_d_value', 'dd_equals_d_of_d',
            'N_in_exact_HCN_list', 'd_equals_exact_d_of_N', 'superior_exact', 'star_agrees', 'trays_N_factors_vs_value_of_%d' % len(TRAYS),
            'trays_d_vs_exponents_of_%d' % len(TRAYS), 'trays_dd_vs_d_factors_of_%d' % len(TRAYS), 'rung', 'K_signed', 'boundary_read_equals_N',
            'lanewise_state_admitted', 'transductions_17_19_23_29_31_37_equal_N_mod_b', 'divides_by_17_19_23_29_31_37_match_factor_list', 'd_and_dd_boundary_reads', 'verdict']
    out = []; tot = collections.Counter(); bad = []
    for i, r in enumerate(R, 1):
        src = 'Collected Papers 1927 p.%d row %d' % (r['page'], i)
        N = r['nval']
        e = {}
        e['N_eq_prod'] = prod_fac(r['nfac']) == N
        e['d_eq_prod'] = d_of_fac(r['nfac']) == r['dval']
        e['dfac_eq_dval'] = prod_fac(r['dfac']) == r['dval']
        e['dd_eq'] = d_of_fac(r['dfac']) == r['dd']
        e['in_hcn'] = N in hset
        e['d_exact'] = dmap.get(N) == r['dval']
        sup = superior(sorted(r['nfac']))
        star = (r['mark'] == '*')
        star_ok = None if sup is None else (sup == star)
        # trays: every reading of the printed number made on its own tray from its printed factors vs the reading of the printed value
        t1 = sum(1 for m in TRAYS if tray_product([pow(p, a, m) for p, a in r['nfac']], m) == N % m)
        t2 = sum(1 for m in TRAYS if tray_product([a + 1 for p, a in r['nfac']], m) == r['dval'] % m)
        t3 = sum(1 for m in TRAYS if tray_product([b + 1 for q, b in r['dfac']], m) == r['dd'] % m)
        try:
            stN = ct.State.ingest(cfg, N, src, i)                      # the contract's ingest of the written number: admits or raises
            star_mods = tuple(x.mod for x in stN.star)
            rung = 0
            if star_mods:
                q = M
                while q != star_mods[0]: q *= (q + 1); rung += 1
            stF = state_from_factorization(ct, cfg, r['nfac'], src + ' from its factors', i, star_mods)
            stF.admit()
            same = (stF.g.val == stN.g.val and all(stF.lanes[p].val == stN.lanes[p].val for p in stN.lanes) and
                    all(stF.sis[a].val == stN.sis[a].val for a in stN.sis) and stF.adj.val == stN.adj.val and stF.low.val == stN.low.val and
                    [x.val for x in stF.star] == [x.val for x in stN.star])
            admitted = same
            Xread = stF.boundary_X(); K = stF.K_signed()
            bread = (Xread == N)
            tdx = {b: stF.transduce(b) for b in (17, 19, 23, 29, 31, 37)}
            tdx_ok = all(tdx[b] == N % b for b in tdx)
            fp = {p for p, a in r['nfac']}
            div_ok = all((tdx[b] == 0) == (b in fp) for b in tdx)
            dN = ct.State.ingest(cfg, r['dval'], src + ' d(N)', i).boundary_X() == r['dval']
            ddN = ct.State.ingest(cfg, r['dd'], src + ' dd(N)', i).boundary_X() == r['dd']
            dread = dN and ddN
        except ct.ContractViolation as v:
            admitted = bread = tdx_ok = div_ok = dread = False; K = None; rung = None
            say('row %d: contract refused: %s' % (i, v))
        ok = all(e.values()) and t1 == len(TRAYS) and t2 == len(TRAYS) and t3 == len(TRAYS) and admitted and bread and tdx_ok and div_ok and dread and star_ok is not False
        verdict = 'matches' if ok else 'DIFFERS'
        if not ok: bad.append(i)
        tot['matches'] += ok; tot['rung%s' % rung] += 1; tot['star_agrees'] += (star_ok is True); tot['star_undecided'] += (star_ok is None)
        for k, v in e.items(): tot[k] += v
        tot['t1_all'] += (t1 == len(TRAYS)); tot['t2_all'] += (t2 == len(TRAYS)); tot['t3_all'] += (t3 == len(TRAYS))
        tot['admitted'] += admitted; tot['bread'] += bread; tot['tdx_ok'] += tdx_ok; tot['div_ok'] += div_ok; tot['dread'] += dread
        yn = lambda b: {True: 'yes', False: 'no', None: 'undecided'}[b]
        out.append([r['page'], i, r['dd'], r['dval'], r['dfs'], N, r['nfs'], {'*': '*', '+': 'dagger', '': ''}[r['mark']],
                    yn(e['N_eq_prod']), yn(e['d_eq_prod']), yn(e['dfac_eq_dval']), yn(e['dd_eq']), yn(e['in_hcn']), yn(e['d_exact']),
                    yn(sup), yn(star_ok), t1, t2, t3, rung, K, yn(bread), yn(admitted), yn(tdx_ok), yn(div_ok), yn(dread), verdict])
    with open(out_csv, 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(cols); w.writerows(out)
    n = len(R)
    say('ROWS matching on every test: %d of %d; rows that differ: %s' % (tot['matches'], n, bad))
    say('exact: N = product of its printed factors %d/%d; d(N) = prod(1+a) %d/%d; printed d factors multiply to printed d %d/%d; dd(N) = d(printed d) %d/%d; N in exact HCN list %d/%d; printed d = exact d(N) %d/%d' % (
        tot['N_eq_prod'], n, tot['d_eq_prod'], n, tot['dfac_eq_dval'], n, tot['dd_eq'], n, tot['in_hcn'], n, tot['d_exact'], n))
    say('trays (%d trays per row): factor readings = value reading on all trays %d/%d; d readings %d/%d; dd readings %d/%d' % (len(TRAYS), tot['t1_all'], n, tot['t2_all'], n, tot['t3_all'], n))
    say('contract: ingest admitted and lanewise state equal to it %d/%d; boundary read X == N %d/%d; transductions equal N mod b %d/%d; divisibility by 17,19,23,29,31,37 matches factor list %d/%d; d and dd boundary reads %d/%d' % (
        tot['admitted'], n, tot['bread'], n, tot['tdx_ok'], n, tot['div_ok'], n, tot['dread'], n))
    say('rung of the star that holds N: rung 0 (shell, M^2/2 = %d) %d rows; rung 1 %d rows' % (M * M // 2, tot['rung0'], tot['rung1']))
    say('stars: printed star agrees with the exact superior test %d/%d (undecided %d)' % (tot['star_agrees'], n, tot['star_undecided']))
    if out_log: open(out_log, 'w').write('\n'.join(LOG) + '\n')

if __name__ == '__main__':
    main()
