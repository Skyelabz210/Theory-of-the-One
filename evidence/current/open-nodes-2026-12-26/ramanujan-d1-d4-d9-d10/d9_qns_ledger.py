#!/usr/bin/env python3
"""ramA D9 - Ramanujan's "Questions and Solutions" (QNS, Collected Papers 1927, printed pp.322-334): page-image reading, exact checks, PR-21 cross-check.

Usage:  python3 -I d9_qns_ledger.py <source_pages.csv> <pr21_evidence_dir> <out_ledger.csv> <out_log.txt> [--only=ID,ID,...]
  <source_pages.csv>   results/ramA/source_pages.csv  (leaf, sha256 of each page image; QNS = leaves 357-369 = printed pp.322-334)
  <pr21_evidence_dir>  .../evidence/current/ramanujan-collected-papers-2026-12-26   (read only; catalog/QNS.json is cross-checked row by row)
Needs: python3 (3.9+); sympy only for the Galois-group row (Q699).  No floating point anywhere: integers, Fractions, and integer
interval arithmetic at scale 10^120 with outward rounding (a real is an enclosure [lo, hi] of integers / 10^120).
Every row of the ledger is one question part, read by eye from the 1927 page image (Claude's reading; the image sha256 is in the row),
then either checked exactly/by enclosure here or marked BLOCKED with the reason and what unblocks it.
"""
import sys, csv, os, json, time
from fractions import Fraction as Fr
from math import isqrt, comb, gcd, factorial

_pos = [a for a in sys.argv[1:] if not a.startswith('--')]
SRC_CSV, EVDIR, OUT_CSV, OUT_LOG = _pos[:4]
ONLY = None
for _a in sys.argv[1:]:
    if _a.startswith('--only='): ONLY = set(_a.split('=', 1)[1].split(','))
LOG = []
def L(*a): LOG.append(' '.join(str(x) for x in a))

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
def mulfr(a, f):                                     # IV * Fraction keeping the relative precision of a
    f = Fr(f); p, q = f.numerator, f.denominator
    if p >= 0: return IV((a.lo * p) // q, cdiv(a.hi * p, q))
    return IV((a.hi * p) // q, cdiv(a.lo * p, q))
def sqrt_iv(a):
    assert a.lo >= 0
    return IV(isqrt(a.lo * S), isqrt(a.hi * S) + 1)
def iroot(n, k):                                     # floor of the k-th root of n >= 0 (Newton from above)
    if n < 2: return n
    x = 1 << ((n.bit_length() + k - 1) // k)
    while True:
        y = ((k - 1) * x + n // x ** (k - 1)) // k
        if y >= x: return x
        x = y
def root_iv(a, k):                                   # real k-th root (k odd: sign aware)
    if a.lo >= 0: return IV(iroot(a.lo * S ** (k - 1), k), iroot(a.hi * S ** (k - 1), k) + 1)
    if a.hi <= 0 and k % 2 == 1: return -root_iv(-a, k)
    raise ValueError('root of an interval straddling 0 or negative with even index')
def atan_inv_scaled(x, G=30):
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
def atanh_series(z, J=150):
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
PI = pi_iv(); E = e_iv(); LN10 = ln_iv(cv(10)); TWO_PI = PI * 2
def dstr(x, D):                                      # certified decimal string with D decimals (truncated) or None
    unit = 10 ** (P - D); a = x.lo // unit; b = x.hi // unit
    if a != b: return None
    s = str(abs(a)).rjust(D + 1, '0')
    return ('-' if a < 0 else '') + s[:-D] + '.' + s[-D:]
def D(x, k=30):                                      # decimal display of the midpoint (k decimals)
    mid = (x.lo + x.hi) // 2; unit = 10 ** (P - k)
    q = mid // unit if mid >= 0 else -((-mid) // unit)
    s = str(abs(q)).rjust(k + 1, '0')
    return ('-' if q < 0 else '') + s[:-k] + '.' + s[-k:]
def W(x): return x.hi - x.lo                         # width in units of 1e-120
def agree(a, b):                                     # (enclosures of a-b contain 0 ?, bound on |a-b| in units 1e-120, agreeing decimal digits)
    d = a - b; m = max(abs(d.lo), abs(d.hi))
    return (d.lo <= 0 <= d.hi), m, max(0, P - len(str(max(m, 1))))
def sincos_iv(x):
    mid = (x.lo + x.hi) // 2; tp = TWO_PI.lo
    m = (mid + tp // 2) // tp
    r = x - TWO_PI * m if m else x
    r2 = r * r; c = IV(S); s = r; tc = IV(S); ts = r
    for k in range(1, 80):
        tc = -(tc * r2).divint((2 * k - 1) * (2 * k)); c = c + tc
        ts = -(ts * r2).divint((2 * k) * (2 * k + 1)); s = s + ts
    return s + IV(-1, 1), c + IV(-1, 1)
def sin_iv(x): return sincos_iv(x)[0]
def cos_iv(x): return sincos_iv(x)[1]
def cosh_iv(x): return (exp_iv(x) + exp_iv(-x)).divint(2)
def sinh_iv(x): return (exp_iv(x) - exp_iv(-x)).divint(2)
def _asin_point(v):                                   # bracket of asin(v/S) for 0 <= v <= S by bisection
    lo, hi = 0, PI.hi // 2 + 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if sin_iv(IV(mid)).lo <= v: lo = mid
        else: hi = mid
    return lo, hi
def asin_iv(s):
    a = _asin_point(max(s.lo, 0))[0]; b = _asin_point(min(s.hi, S))[1]
    return IV(a - 2, b + 2)
def atan_small(x):                                    # 0 <= x <= 1
    for _ in range(4): x = x / (IV(S) + sqrt_iv(IV(S) + x * x))
    x2 = x * x; t = x; s = x
    for j in range(1, 90):
        t = -(t * x2); s = s + t.divint(2 * j + 1)
    return (s + IV(-1, 1)) * 16
def atan_iv(x):
    if x.hi <= S: return atan_small(x)
    return PI.divint(2) - atan_small(x.inv())
def catalan_iv():                                     # G = (pi/8) ln(2+sqrt3) + (3/8) sum_{n>=0} 1/((2n+1)^2 C(2n,n))   (literature; self-tested)
    s = IV(0); w = IV(S)
    for n in range(0, 216):
        if n: w = mulfr(w, Fr(n, 2 * (2 * n - 1)))
        s = s + mulfr(w, Fr(1, (2 * n + 1) ** 2))
    s = s + IV(-2 * S // 10 ** 125, 2 * S // 10 ** 125 + 1)
    return PI * ln_iv(IV(2 * S) + sqrt_iv(cv(3))) / 8 + mulfr(s, Fr(3, 8))
def euler_gamma_iv(n=80, K=430):                      # Brent-McMillan: gamma = A_n/B_n - ln n - K0(2n)/I0(2n), K0/I0 < 4 e^{-4n}
    Kf = factorial(K); num_A = Fr(0); num_B = 0; H = Fr(0)
    for k in range(0, K + 1):
        if k: H += Fr(1, k)
        w = (n ** k * (Kf // factorial(k))) ** 2
        num_B += w; num_A += w * H
    return cv(num_A / num_B) - ln_iv(cv(n)) + IV(-3, 3)
def bernoulli(M):                                     # exact B_0..B_M  (B_1 = -1/2)
    B = [Fr(0)] * (M + 1); B[0] = Fr(1)
    for m in range(1, M + 1):
        B[m] = -sum(comb(m + 1, k) * B[k] for k in range(m)) / (m + 1)
    return B
def harmonic_list(n):
    H = [Fr(0)]
    for k in range(1, n + 1): H.append(H[-1] + Fr(1, k))
    return H
def poly_mul(a, b):                                   # coefficient lists over Fraction, low degree first
    r = [Fr(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b): r[i + j] += x * y
    return r

# radical fields  Q(r_1..r_k), r_i^{n_i} = c_i :  spec = [(n_1, c_1), ...]; element = {exponent tuple: Fraction}
class RF:
    def __init__(s, spec, d=None): s.spec = spec; s.d = {k: v for k, v in (d or {}).items() if v != 0}
    def _c(s, x): return x if isinstance(x, RF) else RF(s.spec, {(0,) * len(s.spec): Fr(x)})
    def __add__(a, b):
        b = a._c(b); d = dict(a.d)
        for k, v in b.d.items(): d[k] = d.get(k, 0) + v
        return RF(a.spec, d)
    __radd__ = __add__
    def __neg__(a): return RF(a.spec, {k: -v for k, v in a.d.items()})
    def __sub__(a, b): return a + (-a._c(b))
    def __rsub__(a, b): return a._c(b) - a
    def __mul__(a, b):
        b = a._c(b); d = {}
        for k1, v1 in a.d.items():
            for k2, v2 in b.d.items():
                k = list(map(sum, zip(k1, k2))); c = v1 * v2
                for i, (n, cc) in enumerate(a.spec):
                    while k[i] >= n: k[i] -= n; c *= Fr(cc)
                k = tuple(k); d[k] = d.get(k, 0) + c
        return RF(a.spec, d)
    __rmul__ = __mul__
    def __pow__(a, n):
        r = a._c(1)
        for _ in range(n): r = r * a
        return r
    def __eq__(a, b): b = a._c(b); return a.d == b.d
    def iv(a):                                       # numerical enclosure (positive real roots)
        tot = IV(0)
        for k, v in a.d.items():
            t = IV(S)
            for i, e in enumerate(k):
                if e: t = t * (root_iv(cv(Fr(a.spec[i][1])), a.spec[i][0]) ** e)
            tot = tot + mulfr(t, v)
        return tot
    def gen(s, i): k = [0] * len(s.spec); k[i] = 1; return RF(s.spec, {tuple(k): Fr(1)})

# =====================================================================================================  rows (one per question part), read from the 1927 page images
ROW_LIST = []
def R(rid, q, part, jims, page, kind, stmt, note, pr21, rel, pr21note=''):
    ROW_LIST.append(dict(id=rid, question=q, part=part, jims_ref=jims, page_1927=page, kind=kind, statement=stmt, reading_note=note,
                         pr21_ids=pr21, pr21_relation=rel, pr21_note=pr21note))
# relation codes: SAME | EQUIVALENT_FORM | DIFFERENT_STATEMENT | PR21_STATEMENT_LOST | NOT_IN_PR21 (page missing there)
# ---- p.322 (leaf 357)
R('Q260', 260, '', 'III,43 (comm. P. V. Seshu Aiyar)', 322, 'series', '(3/2) log 2 = 1 + 2/(4^3-4) + 2/(8^3-8) + 2/(12^3-12) + ... ad inf.',
  'zoom-confirmed; PR-21 states a different (also true) series: log 2 = 1/2 + 1/(2^3-2) + 1/(4^3-4) + ... (its OCR "^log2 = l+...")', ['QNS-Q260'], 'DIFFERENT_STATEMENT')
R('Q261a', 261, '(a)', 'III,43', 322, 'infinite product', 'prod_{n>=1} (1 + 1/n^3) = (1/pi) cosh(pi sqrt3 / 2)', '', ['QNS-Q261a'], 'SAME')
R('Q261b', 261, '(b)', 'III,43', 322, 'infinite product', 'prod_{n>=2} (1 - 1/n^3) = (1/(3 pi)) cosh(pi sqrt3 / 2)', '', ['QNS-Q261b'], 'SAME')
R('Q261c', 261, '(c)', 'III,43', 322, 'identity', 'prove from first principles that (b) = (1/3)(a)', '', ['QNS-Q261c'], 'SAME')
R('Q283', 283, '', 'III,89 & IV,106', 322, 'system of equations', 'solve x+y+z=a, px+qy+rz=b, p^2x+q^2y+r^2z=c, p^3x+q^3y+r^3z=d, p^4x+q^4y+r^4z=e, p^5x+q^5y+r^5z=f (six unknowns x,y,z,p,q,r); a=2, b=3, c=4, d=6, e=12, f=32',
  'print d = 6 (zoom); PR-21 and the archive OCR read d = 8 (gives an irrational cubic; PR-21 then guessed f = 28)', ['QNS-Q283'], 'DIFFERENT_STATEMENT', 'PR-21 tested 200 random exact instances + its OCR instance (d=8)')
R('Q284', 284, '', 'III,89; solution IV,183', 322, 'system of equations', '(x^5-6)/(x^2-y) = (y^5-9)/(y^2-x) = 5(xy-1)',
  'PR-21 states x^5-6 = 5(x^2-y)(xy-1), y^5-9 = 5(y^2-x)(xy-1): the same pair of equations', ['QNS-Q284'], 'EQUIVALENT_FORM')
# ---- p.323 (leaf 358)
R('Q289i', 289, '(i)', 'III,90; solution IV,226', 323, 'nested radical', 'find the value of sqrt[1+2 sqrt{1+3 sqrt(1+...)}]  (value 3)', '', ['QNS-Q289i'], 'SAME')
R('Q289ii', 289, '(ii)', 'III,90; solution IV,226', 323, 'nested radical', 'find the value of sqrt[6+2 sqrt{7+3 sqrt(8+...)}]  (value 4)', '', ['QNS-Q289ii'], 'SAME')
R('Q294', 294, '', 'III,128', 323, 'inequality', '1/2 e^x = 1 + x/1! + ... + x^{x-1}/(x-1)! + (x^x/x!) y, x a positive integer, y between 1/2 and 1/3', '', ['QNS-Q294'], 'SAME')
# ---- p.324 (leaf 359)
R('Q294b', 294, 'solution', 'IV,151-152', 324, 'asymptotic expansion', 'y = 1/3 + 4/(135x) - 8/(2835x^2) - 16/(8505x^3) + ...',
  'PR-21 has the first two coefficients only (third supplied by it "from knowledge"); the print has the third', ['QNS-Q294b'], 'SAME')
R('Q295', 295, '', 'III,128', 324, 'integral', 'if alpha beta = pi, shew that sqrt(alpha) int_0^inf e^{-x^2} dx / cosh(alpha x) = sqrt(beta) int_0^inf e^{-x^2} dx / cosh(beta x)',
  'PR-21: "alpha beta = pi^2", formula lost (disagreement with the print: alpha beta = pi)', ['QNS-Q295'], 'DIFFERENT_STATEMENT')
# ---- p.325 (leaf 360)
R('Q308i', 308, '(i)', 'III,168', 325, 'integral', 'int_0^{pi/2} theta cot(theta) log sin(theta) d theta = -pi^3/48 - (pi/4)(log 2)^2', '', ['QNS-Q308i'], 'PR21_STATEMENT_LOST')
R('Q308ii', 308, '(ii)', 'III,168', 325, 'integral', 'int_0^{1/sqrt2} (sin^-1 x)/x dx - (1/2) int_0^1 (tan^-1 x)/x dx = (pi/8) log 2',
  'PR-21 states int_0^1 tan^-1 x/(1+x) dx = (pi/8) log 2: a different true identity', ['QNS-Q308ii'], 'DIFFERENT_STATEMENT')
R('Q327', 327, '', 'III,209', 325, 'series', "Euler's constant gamma = log 2 - 1.(2/(3^3-3)) - 2.(2/(6^3-6)+2/(9^3-9)+2/(12^3-12)) - 3.(2/(15^3-15)+...+2/(39^3-39)) - ...",
  'group n has 3^{n-1} terms 2/((3k)^3-3k), k from (3^{n-1}+1)/2 to (3^n-1)/2, weight n', ['QNS-Q327'], 'SAME')
R('Q352i', 352, '(i)', 'IV,40', 325, 'continued fraction', '1/(1-) e^{-2pi}/(1+) e^{-4pi}/(1+) e^{-6pi}/(1+)... = [sqrt{(1/2)(5+sqrt5)} - (1/2)(sqrt5+1)] e^{2pi/5}',
  'first sign read "1-" (zoom-confirmed on the page image); absent from the archive OCR; PR-21 has it as "Qp325" with the first sign "+"', ['QNS-Qp325'], 'DIFFERENT_STATEMENT')
R('Q352ii', 352, '(ii)', 'IV,40', 325, 'continued fraction', '1/(1-) e^{-pi}/(1+) e^{-2pi}/(1-) e^{-3pi}/(1+)... = [sqrt{(1/2)(5-sqrt5)} - (1/2)(sqrt5-1)] e^{pi/5}',
  'signs read from the zoom crop; PR-21: "unreadable"', ['QNS-Qp325'], 'PR21_STATEMENT_LOST')
# ---- p.326 (leaf 361)
R('Q353a', 353, '(a)', 'IV,40 (last digit blotted; PR-21 says IV,46)', 326, 'integral', 'n any positive odd integer: int_0^inf sin(nx)/(cosh x + cos x) dx/x = pi/4', '', ['QNS-Q353'], 'PR21_STATEMENT_LOST')
R('Q353b', 353, '(b)', 'IV,40', 326, 'series', 'and hence pi/8 = (cosh(pi/2n)+cos(pi/2n))^-1 - (1/3)(cosh(3pi/2n)+cos(3pi/2n))^-1 + (1/5)(cosh(5pi/2n)+cos(5pi/2n))^-1 - ... for all odd n',
  'PR-21 lost; the print has the alternating signs', ['QNS-Q353'], 'PR21_STATEMENT_LOST')
R('Q358', 358, '', 'IV,78', 326, 'series', 'n a multiple of 4 (not 0): 1^{n-1} sech(pi/2) + 3^{n-1} sech(3pi/2) + 5^{n-1} sech(5pi/2) + ... = 0', '', ['QNS-Q358'], 'SAME')
R('Q359', 359, '', 'IV,78', 326, 'trigonometric identity', 'sin(x+y) = 2 sin((x-y)/2), sin(y+z) = 2 sin((y-z)/2) => ((1/2) sin x cos z)^{1/4} + ((1/2) cos x sin z)^{1/4} = (sin 2y)^{1/12};  sin 2x = (sqrt5-2)^3 (4+sqrt15)^2, sin 2y = sqrt5-2, sin 2z = (sqrt5-2)^3 (4-sqrt15)^2',
  'PR-21 writes the same relation with 2^{1/4} outside (equivalent); its note says the arrangement was unreadable', ['QNS-Q359'], 'EQUIVALENT_FORM')
R('Q386', 386, '', 'III,120', 326, 'integral', 'int_0^inf dx / {(1+x^2)(1+n^2 x^2)(1+n^4 x^2)(1+n^6 x^2)...} = pi / {2 (1+n+n^3+n^6+n^10+...)}', '', ['QNS-Q386'], 'SAME')
R('Q387', 387, '', 'IV,120', 326, 'series', '1/(e^{2pi}-1) + 2/(e^{4pi}-1) + 3/(e^{6pi}-1) + ... = 1/24 - 1/(8 pi)', '', ['QNS-Q387'], 'SAME')
R('Q427', 427, '', 'IV,238', 326, 'identity', '(2x^2+3xy+5y^2)(2p^2+3pq+5q^2) = 2u^2+3uv+5v^2 with u = (5/2)(x+y)(p+q) - 2xp, v = 2qy - (x+y)(p+q)', '', ['QNS-Q427'], 'SAME')
R('Q441', 441, '', 'V,39', 326, 'identity', '(6a^2-4ab+4b^2)^3 = (3a^2+5ab-5b^2)^3 + (4a^2-4ab+6b^2)^3 + (5a^2-5ab-3b^2)^3', '', ['QNS-Q441'], 'SAME')
# ---- p.327 (leaf 362)
R('Q463', 463, '', 'V,120', 327, 'integral', 'int_0^inf cos(nx)/(e^{2 pi sqrt x}-1) dx = phi(n); int_0^inf sin(nx)/(e^{2 pi sqrt x}-1) dx = phi(n) - 1/(2n) + phi(pi^2/n) sqrt(2 pi^3/n^3); find phi(n); phi(0)=1/12, phi(pi/2)=1/(4pi), phi(pi)=(2-sqrt2)/8, phi(2pi)=1/16',
  '[See Messenger 44 (1915) 75-85 and pp.59-67 of this volume]; one more value printed (glyph read as phi(x)=0)', ['QNS-Q463'], 'PR21_STATEMENT_LOST')
R('Q464', 464, '', 'V,120; solution Sanjana & Trivedi V,227-228', 327, 'diophantine', '2^n - 7 is a perfect square for n = 3, 4, 5, 7, 15; find other values of n', '', ['QNS-Q464'], 'SAME')
R('Q469', 469, '', 'V,159; comment Bhimasena Rao XV,97', 327, 'diophantine', '1 + n! is a perfect square for n = 4, 5, 7; find other values of n', '', ['QNS-Q469'], 'SAME')
R('Q489', 489, '', 'V,200; Wilkinson VII,104; Quart. J. Math XLV (1914) 350-372', 327, 'infinite product', '(1+e^{-pi sqrt55})(1+e^{-3 pi sqrt55})(1+e^{-5 pi sqrt55})... = [1+sqrt(3+2 sqrt5)]/sqrt2 . e^{-(1/24) pi sqrt55}',
  'PR-21 states a different (G_5-type) product: 2^{1/4} ((1+sqrt5)/2)^{1/4} e^{-pi sqrt5/24}: n = 5 there, n = 55 in the print', ['QNS-Q489'], 'DIFFERENT_STATEMENT')
R('Q507', 507, '', 'V,240; solution VI,74-77 (pp.327-329)', 327, 'system / polynomial', 'solve completely x^2 = y+a, y^2 = z+a, z^2 = x+a; octic (1) x^8 - 4x^6 a + 2x^4(3a^2-a) - 4x^2(a^3-a^2) - x + a^4 - 2a^3 + a^2 - a = 0 = (x^2-x-a) (sextic (3)); u+v=-1, uv=2-a; two cubics with sqrt(4a-7)',
  'archive OCR numbers it "607"', ['QNS-Q507'], 'SAME')
R('Q507a', 507, '(a)', 'V,240', 327, 'nested radical', 'sqrt[8 - sqrt{8 + sqrt(8 - ...)}] = 1 + 2 sqrt3 sin 20 deg (period of signs -,+,-)', '', ['QNS-Q507a'], 'SAME')
R('Q507b', 507, '(b)', 'V,240', 327, 'nested radical', 'sqrt[11 - 2 sqrt{11 + 2 sqrt(11 - ...)}] = 1 + 4 sin 10 deg', '', ['QNS-Q507b'], 'SAME')
R('Q507c', 507, '(c)', 'V,240', 327, 'nested radical', 'sqrt[23 - 2 sqrt{23 + 2 sqrt(23 + 2 sqrt(23 - ...))}] = 1 + 4 sqrt3 sin 20 deg', '', ['QNS-Q507c'], 'SAME')
# ---- p.329 (leaf 364)
R('Q524i', 524, '(i)', 'VI,39', 329, 'trigonometric radicals', 'cbrt(cos 2pi/7) + cbrt(cos 4pi/7) + cbrt(cos 6pi/7) = cbrt{(1/2)(5 - 3 cbrt7)}', 'PR-21 reads 8pi/7 (cos 8pi/7 = cos 6pi/7)', ['QNS-Q524i'], 'SAME')
R('Q524ii', 524, '(ii)', 'VI,39', 329, 'trigonometric radicals', 'cbrt(cos 2pi/9) + cbrt(cos 4pi/9) + cbrt(cos 8pi/9) = cbrt{(1/2)(3 cbrt9 - 6)}', '', ['QNS-Q524ii'], 'SAME')
R('Q525i', 525, '(i)', 'VI,39', 329, 'denesting', 'sqrt(cbrt5 - cbrt4) = (1/3)(cbrt2 + cbrt20 - cbrt25)', '', ['QNS-Q525i'], 'SAME')
R('Q525ii', 525, '(ii)', 'VI,39', 329, 'denesting', 'sqrt(cbrt28 - cbrt27) = (1/3)(cbrt98 - cbrt28 - 1)', '', ['QNS-Q525ii'], 'SAME')
R('Q526', 526, '', 'VI,39', 329, 'inequality', '1/n > 1/(n+1) + 1/(n+2)^2 + 3/(n+3)^3 + 4^2/(n+4)^4 + 5^3/(n+5)^5 + ... (term k^{k-2}/(n+k)^k)', '', ['QNS-Q526'], 'SAME')
R('Q526b', 526, 'second part', 'VI,39', 329, 'asymptotic', '1/1001 + 1/1002^2 + 3/1003^3 + 4^2/1004^4 + ... is less than 1/1000 by approximately 10^-440', '', ['QNS-Q526b'], 'SAME')
R('Q541', 541, '', 'VI,79', 329, 'series + continued fraction', '1 + 1/(1.3) + 1/(1.3.5) + ... + 1/(1+) 1/(1+) 2/(1+) 3/(1+) 4/(1+...) = sqrt(pi e / 2)', '', ['QNS-Q541'], 'SAME')
R('Q546i', 546, '(i)', 'VI,80; Bhimasena Rao VII,107-109; Sanjana VII,136-141', 329, 'series', '(1/3 - 1/4) + (2/3^2)(1/3 - 1/4^2) + (2.4/(3.5^2))(1/3 - 1/4^3) + ... = (1/12) pi log(2+sqrt3)', '', ['QNS-Q546a'], 'PR21_STATEMENT_LOST')
R('Q546ii', 546, '(ii)', 'VI,80', 329, 'series', '1 - 2/3^2 + 2.4/(3.5^2) - 2.4.6/(3.5.7^2) + ... = (1/8) pi^2 - (1/2){log(1+sqrt2)}^2', '', ['QNS-Q546b'], 'PR21_STATEMENT_LOST')
R('Q571', 571, '', 'VI,160; solution Swaminarayan, Pocock, Narasinga Rao, Madhava VII,32; JIMS VII (1915) 93-96', 329, 'infinite product',
  'if (1/2) pi alpha = log tan{(1/4) pi (1+beta)} then ((1^2+alpha^2)/(1^2-beta^2)) ((3^2-beta^2)/(3^2+alpha^2))^3 ((5^2+alpha^2)/(5^2-beta^2))^6 ... = e^{(1/2) pi alpha beta}',
  'third exponent glyph reads "6" at 11x zoom; exponents 1,3,5,... (the odd number itself) give a convergent product, 1,3,6 do not: TEST node T-Q571-EXP', ['QNS-Q571'], 'PR21_STATEMENT_LOST')
# ---- p.330 (leaf 365)
R('Q584i', 584, '(i)', 'VI,199; Proc. Camb. Phil. Soc. XIX (1919) 214-216', 330, 'q-series', 'examine the correctness: 1 + x/(1-x) + x^4/((1-x)(1-x^2)) + x^9/((1-x)(1-x^2)(1-x^3)) + ... = 1/((1-x)(1-x^6)(1-x^11)...) . 1/((1-x^4)(1-x^9)(1-x^14)...)',
  'PR-21 states a different (true) relation between u = x/(1+x^5/(1+..)) and v (v^5 = u(1-2u+4u^2-3u^3+u^4)/(1+3u+4u^2+2u^3+u^4)), not the print', ['QNS-Q584'], 'DIFFERENT_STATEMENT')
R('Q584ii', 584, '(ii)', 'VI,199', 330, 'q-series', '1 + x^2/(1-x) + x^6/((1-x)(1-x^2)) + x^12/((1-x)(1-x^2)(1-x^3)) + ... = 1/((1-x^2)(1-x^7)(1-x^12)...) . 1/((1-x^3)(1-x^8)(1-x^13)...)', '', ['QNS-Q584'], 'DIFFERENT_STATEMENT')
R('Q605', 605, '', 'VI,239', 330, 'limit', 'lim_{x->inf} (x+a-b)! (8x+2b)! (9x+a+b)! / {(3x+a-c)! (3x+a-b+c)! (12x+3b)!} = sqrt(2/3)', '', ['QNS-Q605'], 'PR21_STATEMENT_LOST')
R('Q606', 606, '', 'VI,239', 330, 'series', 'sum_{n>=0} (sqrt5-2)^{2n+1}/(2n+1)^2 = pi^2/24 - (1/12){log(2+sqrt5)}^2', '', ['QNS-Q606'], 'PR21_STATEMENT_LOST')
R('Q629', 629, 'identity', 'VII,40; Madhava, Durai Rajan, Bhimasena Rao VIII,25-30', 330, 'theta series', '1/2 + sum_{n>=1} e^{-pi n^2 x} cos{pi n^2 sqrt(1-x^2)} = [(sqrt2 + sqrt(1+x))/sqrt(1-x)] sum_{n>=1} e^{-pi n^2 x} sin{pi n^2 sqrt(1-x^2)}', '', ['QNS-Q629'], 'PR21_STATEMENT_LOST')
R('Q629i', 629, 'deduce (i)', 'VII,40', 330, 'theta series', '1/2 + sum e^{-pi n^2} = sqrt(5 sqrt5 - 10) [1/2 + sum e^{-5 pi n^2}]', '', ['QNS-Q629'], 'PR21_STATEMENT_LOST')
R('Q629ii', 629, 'deduce (ii)', 'VII,40', 330, 'theta series', 'sum_{n>=1} e^{-pi n^2} (pi n^2 - 1/4) = 1/8', '', ['QNS-Q629'], 'PR21_STATEMENT_LOST')
R('Q642i', 642, '(i)', 'VII,80; solution with correction Bhimasena Rao VII,232-233', 330, 'series', 'sum_{n>=0} (1 + 1/3 + 1/5 + ... + 1/(2n+1)) 5^{-n}/(2n+1) = pi^2/(4 sqrt5)', '', ['QNS-Q642'], 'PR21_STATEMENT_LOST')
R('Q642ii', 642, '(ii)', 'VII,80', 330, 'series', 'the same series with 9^{-n}: = (1/8) pi^2 - (3/8)(log 2)^2', '', ['QNS-Q642'], 'PR21_STATEMENT_LOST')
# ---- p.331 (leaf 366)
R('Q661', 661, '', 'VII,119; N. B. Mitra XIII,15-17; XIV,73-77', 331, 'diophantine', 'solve in integers x^3+y^3+z^3 = u^6: 6^3-5^3-3^3=2^6, 8^3+6^3+1^3=3^6, 12^3-10^3+1^3=3^6, 46^3-37^3-3^3=6^6, 174^3+133^3-45^3=14^6, 1188^3-509^3-3^3=34^6', '', ['QNS-Q661'], 'SAME')
R('Q662', 662, '', 'VII,119-120', 331, 'geometry', 'AB diameter, BC chord, eight points on a circle orthogonal to a given circle (construction)', 'geometric statement; not machine-checkable', ['QNS-Q662'], 'SAME')
R('Q666', 666, '', 'VII,120', 331, 'diophantine', 'solve x^y = y^x in positive rationals, e.g. x = 4, y = 2; x = 3 3/8, y = 2 1/4', '', ['QNS-Q666'], 'SAME')
R('Q681', 681, '', 'VII,160', 331, 'diophantine', 'solve x^3+y^3+z^3 = 1: 6^3+8^3=9^3-1, 9^3+10^3=12^3+1, 135^3+138^3=172^3-1, 791^3+812^3=1010^3-1, 11161^3+11468^3=14258^3+1, 65601^3+67402^3=83802^3+1', '', ['QNS-Q681'], 'SAME')
R('Q682', 682, '', 'VII,160', 331, 'denesting', 'cbrt(cbrt2 - 1) = cbrt(1/9) - cbrt(2/9) + cbrt(4/9)', '', ['QNS-Q682'], 'SAME')
R('Q699i', 699, '(i)', 'VII,199', 331, 'solvability', 'the roots of x^6 - x^3 + x^2 + 2x - 1 = 0 can be expressed by radicals', '', ['QNS-Q699'], 'PR21_STATEMENT_LOST')
R('Q699ii', 699, '(ii)', 'VII,199', 331, 'solvability', 'the roots of x^6 + x^5 - x^3 - x^2 - x + 1 = 0 can be expressed by radicals', '', ['QNS-Q699'], 'PR21_STATEMENT_LOST')
R('Q700', 700, '', 'VII,199; K. R. Rama Aiyar, K. Appukuttan Erady VIII,152', 331, 'summation', 'sum to n terms: (a+b+1)(a/b)^2 + (a+b+3){a(a+1)/(b(b+1))}^2 + (a+b+5){a(a+1)(a+2)/(b(b+1)(b+2))}^2 + ...', '', ['QNS-Q700'], 'PR21_STATEMENT_LOST')
# ---- p.332 (leaf 367)  (the page PR-21 lacks)
R('Q722a', 722, 'solve', 'VII,240', 332, 'system / nested radical', 'solve x^2 = a+y, y^2 = a+z, z^2 = a+u, u^2 = a+x', 'statement only (general solution not asked of the machine)', ['QNS-LOST-p332'], 'NOT_IN_PR21')
R('Q722b', 722, 'first example', 'VII,240', 332, 'nested radical', 'if x = sqrt[5 + sqrt{5 + sqrt(5 - sqrt(5+x))}] then x = (1/2){2 + sqrt5 + sqrt(15 - 6 sqrt5)}', '', ['QNS-LOST-p332'], 'NOT_IN_PR21')
R('Q722c', 722, 'second example', 'VII,240', 332, 'nested radical', 'if x = sqrt[5 + sqrt{5 - sqrt(5 - sqrt(5+x))}] then x = (1/4)[sqrt5 - 2 + sqrt(13 - 4 sqrt5) + sqrt{50 + 12 sqrt5 - 2 sqrt(65 - 20 sqrt5)}]', '', ['QNS-LOST-p332'], 'NOT_IN_PR21')
R('Q723i', 723, '(i)', 'VII,240; H. Br. X,357-358', 332, 'integer parts', '[n/3] + [(n+2)/6] + [(n+4)/6] = [n/2] + [(n+3)/6]   ([x] the greatest integer in x)', '', ['QNS-LOST-p332'], 'NOT_IN_PR21')
R('Q723ii', 723, '(ii)', 'VII,240', 332, 'integer parts', '[1/2 + sqrt(n+1/2)] = [1/2 + sqrt(n+1/4)]', '', ['QNS-LOST-p332'], 'NOT_IN_PR21')
R('Q723iii', 723, '(iii)', 'VII,240', 332, 'integer parts', '[sqrt n + sqrt(n+1)] = [sqrt(4n+2)]', '', ['QNS-LOST-p332'], 'NOT_IN_PR21')
R('Q724i', 724, '(i)', 'VII,240; solution with correction K. B. Madhava VIII,191-192; Mehr Chand Suri XVI,121', 332, 'arctangent sums', 'tan^-1 1/(2n+1) + tan^-1 1/(2n+3) + tan^-1 1/(2n+5) + ... to n terms = tan^-1 1/(1+2.1^2) + tan^-1 1/(3(1+2.3^2)) + tan^-1 1/(5(1+2.5^2)) + ... to n terms', '', ['QNS-LOST-p332'], 'NOT_IN_PR21')
R('Q724ii', 724, '(ii)', 'VII,240', 332, 'arctangent sums', 'tan^-1 1/((2n+1) sqrt3) + tan^-1 1/((2n+3) sqrt3) + ... to n terms = tan^-1 1/(sqrt3)^3 + tan^-1 1/(3 sqrt3)^3 + tan^-1 1/(5 sqrt3)^3 + ... to n terms',
  'k-th right-hand term read as 1/((j sqrt3)^3), j = 2k-1 (the cube sits outside the product j sqrt3)', ['QNS-LOST-p332'], 'NOT_IN_PR21')
R('Q738', 738, '', 'VIII,40', 332, 'limit', 'phi(x) = e^{-x} + (x/1!) e^{-2x} + (3x^2/2!) e^{-3x} + (4^2 x^3/3!) e^{-4x} + (5^3 x^4/4!) e^{-5x} + ...; phi(x)=1 for 0<x<1, phi(x) != 1 for x>1; find lim_{eps->0+} {phi(1+eps) - phi(1)}/eps', '', ['QNS-LOST-p332'], 'NOT_IN_PR21')
R('Q739', 739, '', 'VIII,40; Wilkinson VIII,218-219', 332, 'integral', 'int_0^inf e^{-nx} (cot x + coth x) sin nx dx = (1/2) pi {(1+e^{-n pi})/(1-e^{-n pi})}^{(-1)^n} for all positive integers n', '', ['QNS-LOST-p332'], 'NOT_IN_PR21')
R('Q740', 740, '', 'VIII,40; Wilkinson VIII,220-221', 332, 'asymptotics', 'phi(x) = {e^x [x]! / x^{[x]}}^2 - 2 pi x is continuous for positive x and oscillates from (1/3) pi to -(1/6) pi as x -> inf; differentiate phi', '', ['QNS-LOST-p332'], 'NOT_IN_PR21')
# ---- p.333 (leaf 368)
R('Q753', 753, '', 'VIII,80; Durairajan, Madhava X,395-397', 333, 'asymptotics', 'phi(x) = (1/2) log 2 pi x - x + int_1^x [t]/t dt; limsup x phi(x) = 1/24, liminf x phi(x) = -1/12', 'PR-21: "[formula lost]"', ['QNS-Q753'], 'PR21_STATEMENT_LOST')
R('Q754', 754, '', 'VIII,80; Madhava XII,101; Neville & Krishnamachari XIII,151', 333, 'inequality', 'e^x x^{-x} pi^{-1/2} Gamma(1+x) = (8x^3 + 4x^2 + x + E)^{1/6} with E between 1/100 and 1/30 for all positive x',
  'PR-21: Gamma(1+x) = sqrt(pi)(x/e)^x (8x^3+4x^2+x+theta_x/30)^{1/6}, theta in (3/10, 1): the same statement', ['QNS-Q754'], 'EQUIVALENT_FORM')
R('Q755', 755, '', 'VIII,80', 333, 'geometric construction', 'ellipse construction: phi = 30 deg when e = 0 and as e -> 1; phi = 30 deg at e = .99948 nearly; minimum about 29 deg 58 3/4 min at e about .999886; maximum about 30 deg 44 1/4 min at e about .9589', '', ['QNS-Q755'], 'PR21_STATEMENT_LOST')
R('Q768i', 768, '(i)', 'VIII,119; solution with correction Sanjana & Durairajan VIII,227', 333, 'series', 'psi(x) = (x+2)/(x^2+x+1): (1/3) psi(x^{1/3}) + (1/9) psi(x^{1/9}) + (1/27) psi(x^{1/27}) + ... = 1/log x + 1/(1-x) for all positive x', 'PR-21 reads psi as "(x^2+2)/(x^3+x+1)[?]" (a garble)', ['QNS-Q768'], 'DIFFERENT_STATEMENT')
R('Q768ii', 768, '(ii)', 'VIII,119', 333, 'series', 'the same series = 1/(1-x) for negative x', '', ['QNS-Q768'], 'DIFFERENT_STATEMENT')
R('Q769', 769, '', 'VIII,120; with correction Madhava, Kewalramani, Durairajan, Venkatachala Aiyar IX,120-121', 333, 'series', 'log 2 {1/(2 log 2 log 4) + 1/(3 log 3 log 6) + 1/(4 log 4 log 8) + ...} + 1/(2 log 2) - 1/(3 log 3) + 1/(4 log 4) - 1/(5 log 5) + ... = 1/log 2', '', ['QNS-Q769'], 'PR21_STATEMENT_LOST')
R('Q770i', 770, '(i)', 'VIII,120', 333, 'Dirichlet series', 'd_n the number of divisors: d_1 - (1/3) d_3 + (1/5) d_5 - (1/7) d_7 + (1/9) d_9 - ... is a convergent series',
  'the print states "convergent" only; PR-21 states the value pi^2/16 (not in the print)', ['QNS-Q770i'], 'DIFFERENT_STATEMENT')
R('Q770ii', 770, '(ii)', 'VIII,120', 333, 'Dirichlet series', 'd_1 - (1/2) d_2 + (1/3) d_3 - (1/4) d_4 + (1/5) d_5 - ... is a divergent series in the strict sense (i.e. not oscillating)',
  'PR-21 states "= log 2" (not in the print; the series diverges)', ['QNS-Q770ii'], 'DIFFERENT_STATEMENT')
# ---- p.334 (leaf 369)
R('Q783', 783, '', 'VIII,159; Durai Rajan and "Zero" X,397-399', 334, 'integral', 'if x = y^n - y^{n-1} [second exponent could be n-1], J_n = int_0^1 (log y / x) dx, shew (i) J_0 = pi^2/6, J_{1/2} = pi^2/10, J_1 = pi^2/12, J_2 = pi^2/15; (ii) J_n + J_{1/n} = pi^2/6',
  'the definition of x is not recoverable from the print (literal reading inconsistent); TEST node T-Q783-DEF', [], 'NOT_IN_PR21')
R('Q784i', 784, '(i)', 'VIII,159', 334, 'limits', 'F(x) the fractional part: lim N F(N sqrt2) = 1/(2 sqrt2), N F(N sqrt3) = 1/sqrt3, N F(N sqrt5) = 1/(2 sqrt5), N F(N sqrt6) = 1/sqrt6, N F(N sqrt7) = 3/(2 sqrt7) (underlined lim = lower limit)', '', [], 'NOT_IN_PR21')
R('Q784ii', 784, '(ii)', 'VIII,159', 334, 'limits', 'lim N (log N)^{1-p} F(N e^{2/n}) = 0, n any integer, p any positive number; and p cannot be zero', '', [], 'NOT_IN_PR21')
R('Q785a', 785, '(a)', 'VIII,159-160; Ranganatha Aiyar, Karve, Kamtekar, Datta, Subramanyam VIII,232', 334, 'identity', '[3{(a^3+b^3)^{1/3} - a}{(a^3+b^3)^{1/3} - b}]^{1/3} = (a+b)^{2/3} - (a^2-ab+b^2)^{1/3}', '', ['QNS-Q785'], 'SAME')
R('Q785b', 785, '(b)', 'VIII,160', 334, 'identity', 'analogue: [2{(a^2+b^2)^{1/2} - a}{(a^2+b^2)^{1/2} - b}]^{1/2} = a + b - (a^2+b^2)^{1/2}', '', ['QNS-Q785b'], 'SAME')
R('Q1049i', 1049, '(i)', 'XI,120', 334, 'continued-fraction integral', 'int_0^inf sin(nx) dx / (x + 1/(x + 2/(x + 3/(x + ...)))) = sqrt(pi/2) / (n + 1/(n + 2/(n + 3/(n + ...))))', '', ['QNS-Q1049'], 'PR21_STATEMENT_LOST')
R('Q1049ii', 1049, '(ii)', 'XI,120', 334, 'continued-fraction integral', 'int_0^inf sin((1/2) pi n x) dx / (x + 1^2/(x + 2^2/(x + 3^2/(x + ...)))) = 1/(n + 1^2/(n + 2^2/(n + 3^2/(n + ...))))', '', ['QNS-Q1049'], 'PR21_STATEMENT_LOST')
R('Q1070i', 1070, '(i)', 'XI,160; Chowla, Mitra, Venkataraya Sastri XVI,122-123', 334, 'denesting', '(5th-root(1/5) + 5th-root(4/5))^{1/2} = (1 + 5th-root 2 + 5th-root 8)^{1/5} = 5th-root(16/125) + 5th-root(8/125) + 5th-root(2/125) - 5th-root(1/125)', 'PR-21 has this question as "statement lost"', ['QNS-Q1070'], 'PR21_STATEMENT_LOST')
R('Q1070ii', 1070, '(ii)', 'XI,160', 334, 'denesting', '(5th-root(32/5) - 5th-root(27/5))^{1/3} = 5th-root(1/25) + 5th-root(3/25) - 5th-root(9/25)', '', ['QNS-Q1070'], 'PR21_STATEMENT_LOST')
R('Q1070iii', 1070, '(iii)', 'XI,160', 334, 'denesting', '((3 + 2 4th-root 5)/(3 - 2 4th-root 5))^{1/4} = (4th-root 5 + 1)/(4th-root 5 - 1)', 'PR-21 labels this "QNS-Q1076ii" (mislabel: it is the third part of Q1070)', ['QNS-Q1076ii'], 'DIFFERENT_STATEMENT')
R('Q1076i', 1076, '(i)', 'XI,199', 334, 'denesting', '(7 cbrt20 - 19)^{1/6} = cbrt(5/3) - cbrt(2/3)', 'exponent 1/6 (my first reading 1/3 was disproved by numerics); PR-21 reads 1/6', ['QNS-Q1076i'], 'SAME')
R('Q1076ii', 1076, '(ii)', 'XI,199', 334, 'denesting', '(4 cbrt(2/3) - 5 cbrt(1/3))^{1/e} = cbrt(p/q) - cbrt(r/s) + cbrt(1/9)  [exponent e and two radicands unresolved at 11x zoom]',
  'TEST node T-Q1076ii-READING: exact search over the readings; not in PR-21', [], 'NOT_IN_PR21')
ROW_IDS = [r['id'] for r in ROW_LIST]
BLOCKED = {}
def blocked(rid, reason, unblocker): BLOCKED[rid] = (reason, unblocker)

# =====================================================================================================  check groups
GROUPS = {}
def group(name, *ids):
    def deco(f): GROUPS[name] = (f, list(ids)); return f
    return deco

# ==== GROUPS_BEGIN ====
def e10(w): return ('~1e%d' % (len(str(w)) - 1 - P)) if w > 0 else '0'
def vs(a, b):                                          # text: enclosure agreement of a and b
    ov, m, dg = agree(a, b)
    return 'enclosures of a-b contain 0: %s; |a-b| <= %s (%d agreeing decimals)' % (ov, e10(m), dg)
def contained(inner, outer): return outer.lo <= inner.lo and inner.hi <= outer.hi

@group('Q260', 'Q260')
def g_q260():
    Hn = harmonic_list(260)
    ok1 = all(sum(Fr(2, (4 * k) ** 3 - 4 * k) for k in range(1, K + 1)) == Hn[4 * K + 1] - Hn[2 * K] / 2 - Hn[K] / 2 - 1 for K in range(1, 61))
    ok2 = all(Fr(1, 2) + sum(Fr(1, (2 * n) ** 3 - 2 * n) for n in range(1, N + 1)) == Hn[2 * N] - Hn[N] + Fr(1, 2 * (2 * N + 1)) for N in range(1, 61))
    L('print series: exact finite identity  sum_{k<=K} 2/((4k)^3-4k) = H_{4K+1} - H_{2K}/2 - H_K/2 - 1  for K = 1..60: %s' % ok1)
    L("PR-21 series: exact finite identity  1/2 + sum_{n<=N} 1/((2n)^3-2n) = H_{2N} - H_N + 1/(2(2N+1))  for N = 1..60: %s" % ok2)
    K = 3000; lo = hi = 0
    for k in range(1, K + 1):
        den = (4 * k) ** 3 - 4 * k; lo += (2 * S) // den; hi += cdiv(2 * S, den)
    br = IV(lo + S, hi + S + cdiv(S, 60 * K * K)); tg = (LN2 * 3).divint(2)
    L('print series, K=%d terms + tail bound 1/(60K^2): enclosure of the sum [%s, %s]; (3/2) ln 2 = %s; target inside the enclosure: %s; enclosure width %s' % (K, D(IV(br.lo), 16), D(IV(br.hi), 16), D(tg, 16), contained(tg, br), e10(W(br))))
    K2 = 3000; lo = hi = 0
    for n in range(1, K2 + 1):
        den = (2 * n) ** 3 - 2 * n; lo += S // den; hi += cdiv(S, den)
    br2 = IV(lo + S // 2, hi + cdiv(S, 2) + cdiv(S, 12 * K2 * K2))
    L('PR-21 series, N=%d terms + tail 1/(12N^2): enclosure [%s, %s]; ln 2 = %s; inside: %s' % (K2, D(IV(br2.lo), 16), D(IV(br2.hi), 16), D(LN2, 16), contained(LN2, br2)))
    ok = ok1 and ok2 and contained(tg, br) and contained(LN2, br2)
    return {'Q260': ('HOLDS_EXACT_FINITE_IDENTITY_AND_ENCLOSURE' if ok else 'FAILS_SEE_LOG', 'ARITHMETIC',
                     'printed series (3/2)ln2: finite identity exact K<=60 and the sum (K=3000, tail 1/(60K^2)) encloses (3/2)ln2 to %s; PR-21 series also holds (exact finite identity N<=60)' % e10(W(br)))}

@group('Q261', 'Q261a', 'Q261b', 'Q261c')
def g_q261():
    N = 1000000; lo = hi = S
    for n in range(1, N + 1):
        f = n ** 3; lo = lo * (f + 1) // f; hi = cdiv(hi * (f + 1), f)
    abr = IV(lo, cdiv(hi * (N * N + 1), N * N))
    ta = cosh_iv((PI * sqrt_iv(cv(3))).divint(2)) * PI.inv()
    lo = hi = S
    for n in range(2, N + 1):
        f = n ** 3; lo = lo * (f - 1) // f; hi = cdiv(hi * (f - 1), f)
    bbr = IV(lo * (N * N - 1) // (N * N), hi); tb = ta.divint(3)
    L('(a) partial product to N=%d with tail factor in [1, 1+1/N^2]: [%s, %s]; (1/pi) cosh(pi sqrt3/2) = %s; inside: %s; width %s' % (N, D(IV(abr.lo), 14), D(IV(abr.hi), 14), D(ta, 14), contained(ta, abr), e10(W(abr))))
    L('(b) partial product from n=2 to N=%d with tail factor in [1-1/N^2, 1]: [%s, %s]; (1/(3 pi)) cosh(pi sqrt3/2) = %s; inside: %s; width %s' % (N, D(IV(bbr.lo), 14), D(IV(bbr.hi), 14), D(tb, 14), contained(tb, bbr), e10(W(bbr))))
    exact = []
    for N_ in range(2, 301):
        a_ = Fr(1); b_ = Fr(1)
        for n in range(1, N_ + 1): a_ *= Fr(n ** 3 + 1, n ** 3)
        for n in range(2, N_ + 1): b_ *= Fr(n ** 3 - 1, n ** 3)
        exact.append(b_ / a_ == Fr(N_ * N_ + N_ + 1, 3 * N_ * (N_ + 1)))
    L('(c) exact finite identity  prod_{n=2}^N (1-1/n^3) / prod_{n=1}^N (1+1/n^3) = (N^2+N+1)/(3N(N+1))  for N = 2..300: %s ; the right side tends to 1/3' % all(exact))
    okA = contained(ta, abr); okB = contained(tb, bbr)
    return {'Q261a': ('HOLDS_ENCLOSURE' if okA else 'FAILS_SEE_LOG', 'MEASURED', 'value lies in the certified bracket of width %s (N=%d partial product x tail factor)' % (e10(W(abr)), N)),
            'Q261b': ('HOLDS_ENCLOSURE' if okB else 'FAILS_SEE_LOG', 'MEASURED', 'value lies in the certified bracket of width %s' % e10(W(bbr))),
            'Q261c': ('HOLDS_EXACT_FINITE_IDENTITY' if all(exact) else 'FAILS_SEE_LOG', 'ARITHMETIC', '(b)_N/(a)_N = (N^2+N+1)/(3N(N+1)) exactly for N=2..300 -> 1/3')}

class Q2:                                              # a + b sqrt2
    __slots__ = ('a', 'b')
    def __init__(s, a, b=0): s.a = Fr(a); s.b = Fr(b)
    def _c(s, y): return y if isinstance(y, Q2) else Q2(y)
    def __add__(x, y): y = x._c(y); return Q2(x.a + y.a, x.b + y.b)
    __radd__ = __add__
    def __sub__(x, y): y = x._c(y); return Q2(x.a - y.a, x.b - y.b)
    def __mul__(x, y): y = x._c(y); return Q2(x.a * y.a + 2 * x.b * y.b, x.a * y.b + x.b * y.a)
    __rmul__ = __mul__
    def inv(x): n = x.a * x.a - 2 * x.b * x.b; return Q2(x.a / n, -x.b / n)
    def __truediv__(x, y): return x * x._c(y).inv()
    def __eq__(x, y): y = x._c(y); return x.a == y.a and x.b == y.b
    def __repr__(s): return '(%s + %s sqrt2)' % (s.a, s.b)

@group('Q283', 'Q283')
def g_q283():
    def det3(m): return (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0]) + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))
    def solve_e(s):
        M = [[s[2], -s[1], s[0]], [s[3], -s[2], s[1]], [s[4], -s[3], s[2]]]; rhs = [s[3], s[4], s[5]]; D0 = det3(M); sol = []
        for c in range(3):
            Mc = [row[:] for row in M]
            for r in range(3): Mc[r][c] = rhs[r]
            sol.append(Fr(det3(Mc), D0))
        return sol
    out = {}
    for d in (8, 6):
        s = [2, 3, 4, d, 12, 32]; e1, e2, e3 = solve_e(s)
        L('d = %d: p,q,r are the roots of t^3 - (%s) t^2 + (%s) t - (%s)   [s_{k+3} = e1 s_{k+2} - e2 s_{k+1} + e3 s_k, k=0,1,2]' % (d, e1, e2, e3))
        if d == 8:
            den = 1
            for c in (e1, e2, e3): den = den * c.denominator // gcd(den, c.denominator)
            co = [den, int(-e1 * den), int(e2 * den), int(-e3 * den)]
            g = 0
            for c in co: g = gcd(g, abs(c))
            co = [c // g for c in co]
            rr = [Fr(sg * a, b) for a in range(1, abs(co[3]) + 1) if co[3] % a == 0 for b in range(1, abs(co[0]) + 1) if co[0] % b == 0 for sg in (1, -1)]
            rr = [x for x in rr if co[0] * x ** 3 + co[1] * x ** 2 + co[2] * x + co[3] == 0]
            L('  d = 8 (the archive OCR / PR-21 reading): integer cubic %s; rational roots: %s  -> irrational cubic, p,q,r not in closed rational form' % (co, rr))
        else:
            fac = (e1 - 1) ** 0 and all(Fr(1) ** 3 - e1 + e2 - e3 == 0 for _ in [0])
            L('  d = 6 (the print): t = 1 is a root: %s ; quotient t^2 - %s t + %s' % (fac, e1 - 1, e2 - (e1 - 1)))
            ps = [Q2(1), Q2(2, 1), Q2(2, -1)]; ws = []
            for i in range(3):
                j, k = [t for t in range(3) if t != i]
                ws.append((ps[j] * ps[k] * s[0] - (ps[j] + ps[k]) * s[1] + Q2(s[2])) / ((ps[i] - ps[j]) * (ps[i] - ps[k])))
            mom = []
            for m in range(6):
                tot = Q2(0)
                for i in range(3):
                    pw = Q2(1)
                    for _ in range(m): pw = pw * ps[i]
                    tot = tot + ws[i] * pw
                mom.append(tot)
            okm = all(mom[m] == s[m] for m in range(6))
            L('  p = 1, q = 2+sqrt2, r = 2-sqrt2 ; weights x, y, z = %s, %s, %s' % (ws[0], ws[1], ws[2]))
            L('  moments sum_i w_i p_i^m for m=0..5 equal (2,3,4,6,12,32) exactly in Q(sqrt2): %s' % okm)
            out['Q283'] = ('HOLDS_EXACT', 'ARITHMETIC', 'print (d=6): p=1, q,r=2±sqrt2, (x,y,z)=%s,%s,%s reproduce all six sums exactly; the OCR reading d=8 gives an irrational cubic (PR-21 solved that instance, so PR-21 and print differ in d)' % (ws[0], ws[1], ws[2]) if okm else 'FAILS_SEE_LOG')
    if 'Q283' in out and out['Q283'][0].startswith('FAILS'): out['Q283'] = (out['Q283'][0], 'ARITHMETIC', '')
    return out

@group('Q284', 'Q284')
def g_q284():
    th = [(PI * j).divint(9) for j in (2, 4, 8)]
    t = [IV(2 * S) + cos_iv(a) * 2 for a in th]
    resid = [x ** 3 - x * x * 6 + x * 9 - 1 for x in t]
    L('roots t_j = 2+2cos(2 pi j/9) of t^3-6t^2+9t-1: residuals contain 0: %s ; t = %s' % (all(r.lo <= 0 <= r.hi for r in resid), [D(x, 12) for x in t]))
    al = [root_iv(x, 5) for x in t]
    x = al[0] + al[1] + al[2]; y = al[0] * al[1] + al[1] * al[2] + al[2] * al[0]; e3 = al[0] * al[1] * al[2]
    R1 = x ** 5 - 6 - (x * x - y) * (x * y - 1) * 5; R2 = y ** 5 - 9 - (y * y - x) * (x * y - 1) * 5
    L('alpha_j = t_j^(1/5): x = e1 = %s, y = e2 = %s, e3 = %s' % (D(x, 25), D(y, 25), D(e3, 25)))
    L('residual of x^5-6 = 5(x^2-y)(xy-1): %s (|.| <= %s); of y^5-9 = 5(y^2-x)(xy-1): %s (|.| <= %s)' % (R1.lo <= 0 <= R1.hi, e10(max(abs(R1.lo), abs(R1.hi))), R2.lo <= 0 <= R2.hi, e10(max(abs(R2.lo), abs(R2.hi)))))
    ok = True
    for e1_, e2_ in [(Fr(1), Fr(2)), (Fr(3, 2), Fr(-1, 3)), (Fr(-2), Fr(5, 7)), (Fr(7), Fr(11)), (Fr(0), Fr(1)), (Fr(2, 3), Fr(3, 2))]:
        p1 = e1_; p2 = e1_ * p1 - 2 * e2_; p3 = e1_ * p2 - e2_ * p1 + 3; p4 = e1_ * p3 - e2_ * p2 + p1; p5 = e1_ * p4 - e2_ * p3 + p2
        ok &= (p5 == e1_ ** 5 - 5 * e1_ ** 3 * e2_ + 5 * e1_ * e2_ ** 2 + 5 * e1_ ** 2 - 5 * e2_)
        ok &= (e1_ ** 5 - p5 == 5 * (e1_ ** 2 - e2_) * (e1_ * e2_ - 1))
    L('exact (Newton identities, e3=1): p5 = e1^5 - 5 e1^3 e2 + 5 e1 e2^2 + 5 e1^2 - 5 e2, hence e1^5 - p5 = 5(e1^2-e2)(e1 e2-1): %s' % ok)
    good = ok and R1.lo <= 0 <= R1.hi and R2.lo <= 0 <= R2.hi
    return {'Q284': ('HOLDS_EXACT_REDUCTION_AND_ENCLOSURE' if good else 'FAILS_SEE_LOG', 'ARITHMETIC', 'solution pair (x,y)=(e1,e2) of alpha,beta,gamma with alpha^5,beta^5,gamma^5 the roots of t^3-6t^2+9t-1 (=4cos^2 20,40,80 deg): both equations hold to %s; completeness of the solution set not claimed' % e10(max(abs(R1.lo), abs(R1.hi), abs(R2.lo), abs(R2.hi))))}

@group('Q289', 'Q289i', 'Q289ii')
def g_q289():
    okA = okB = True; lastA = lastB = None
    for N in range(1, 81):
        X = IV(0)
        for k in range(N, 0, -1): X = sqrt_iv(IV(S) + X * (k + 1))
        dA = IV(3 * S) - X; okA &= (dA.lo >= 0 and dA.hi <= cv(Fr(6, N + 2)).hi); lastA = (N, dA)
        X = IV(0)
        for k in range(N, 0, -1): X = sqrt_iv(IV((k + 5) * S) + X * (k + 1))
        dB = IV(4 * S) - X; okB &= (dB.lo >= 0 and dB.hi <= cv(Fr(120, (N + 2) * (N + 3) * (N + 5))).hi); lastB = (N, dB)
    L('(i) truncations X_1^(N) (innermost tail replaced by 0): 0 <= 3 - X_1^(N) <= 6/(N+2) for N = 1..80: %s ; N=%d: 3 - X = %s' % (okA, lastA[0], D(lastA[1], 6)))
    L('(ii) 0 <= 4 - X_1^(N) <= 120/((N+2)(N+3)(N+5)) for N = 1..80: %s ; N=%d: 4 - X = %s' % (okB, lastB[0], D(lastB[1], 8)))
    L('proof of the bounds (Claude): X_k <= k+2 by downward induction since 1+(k+1)(k+3) = (k+2)^2; v_k = (k+2)-X_k satisfies v_k = (k+1) v_{k+1}/((k+2)+X_k) <= (k+1) v_{k+1}/(k+3), product telescopes to 6/((N+2)(N+3)) times v_{N+1} = N+3')
    return {'Q289i': ('HOLDS_EXACT_WITH_PROVED_BOUND' if okA else 'FAILS_SEE_LOG', 'ARITHMETIC', 'value 3: truncations satisfy 0 <= 3 - X <= 6/(N+2) (induction proof + enclosure check N<=80)'),
            'Q289ii': ('HOLDS_EXACT_WITH_PROVED_BOUND' if okB else 'FAILS_SEE_LOG', 'ARITHMETIC', 'value 4: truncations satisfy 0 <= 4 - X <= 120/((N+2)(N+3)(N+5)) (induction proof + enclosure check N<=80)')}

def q294_y(n):
    E_ = exp_iv(IV(n * S)); u = n ** (n - 1); tot = u
    for k in range(n - 1, 0, -1):
        assert (u * k) % n == 0
        u = u * k // n; tot += u
    return mulfr(E_.divint(2), Fr(factorial(n), n ** n)) - cv(Fr(n * tot, n ** n))

@group('Q294', 'Q294', 'Q294b')
def g_q294():
    third = cv(Fr(1, 3)); half = cv(Fr(1, 2)); bad = []; ys = {}
    for n in range(1, 151):
        y = q294_y(n); ys[n] = y
        if not (y.lo > third.hi and y.hi < half.lo): bad.append(n)
    L('y_n = n!/n^n (e^n/2 - sum_{k<n} n^k/k!) for n = 1..150: 1/3 < y_n < 1/2 certified for every n: %s (failures %s)' % (not bad, bad))
    L('y_1 = %s ; y_2 = %s ; y_10 = %s ; y_150 = %s' % (D(ys[1], 20), D(ys[2], 20), D(ys[10], 20), D(ys[150], 20)))
    c3 = Fr(-16, 8505); rows = []
    for n in (150, 400, 800, 1600):
        y = q294_y(n) if n not in ys else ys[n]
        r3 = (y - third - cv(Fr(4, 135 * n)) + cv(Fr(8, 2835 * n * n))) * (n ** 3)
        rows.append((n, r3)); L('n = %d: n^3 (y_n - 1/3 - 4/(135n) + 8/(2835n^2)) = %s   (printed third coefficient -16/8505 = %s)' % (n, D(r3, 10), D(cv(c3), 10)))
    err = [(r3 - cv(c3)) for n, r3 in rows]
    L('difference to -16/8505 times n: %s   (tends to a constant: the next coefficient)' % [D(e * n, 6) for (n, _), e in zip(rows, err)])
    near = all(abs((e * n).lo) < 10 ** (P - 2) for (n, _), e in zip(rows, err))
    return {'Q294': ('HOLDS_ON_RANGE_CERTIFIED' if not bad else 'FAILS_SEE_LOG', 'ARITHMETIC', '1/3 < y_n < 1/2 certified for every integer n = 1..150 (exact partial sums, enclosure of e^n)'),
            'Q294b': ('HOLDS_ASYMPTOTIC_NUMERIC' if near else 'FAILS_SEE_LOG', 'MEASURED', 'residual after the three printed terms, times n^3, equals -16/8505 up to O(1/n) at n=150,400,800,1600 (differences x n bounded: %s)' % [D(e * n, 4) for (n, _), e in zip(rows, err)])}

@group('Q308ii', 'Q308ii')
def g_q308ii():
    N = 420; tot = Fr(0)
    for n in range(N): tot += Fr(comb(2 * n, n), 4 ** n * 2 ** n * (2 * n + 1) ** 2)
    I1 = (cv(tot) + IV(0, cdiv(S, 2 ** (N - 1)) + 1)) / sqrt_iv(cv(2)); G_ = catalan_iv()
    lhs = I1 - G_.divint(2); rhs = PI * LN2 / 8
    L('int_0^{1/sqrt2} arcsin(x)/x dx = sum C(2n,n)/4^n (1/sqrt2)^(2n+1)/(2n+1)^2 = %s' % D(I1, 30))
    L('int_0^1 arctan(x)/x dx = Catalan G = %s' % D(G_, 30))
    L('LHS = %s ; (pi/8) ln 2 = %s ; %s' % (D(lhs, 30), D(rhs, 30), vs(lhs, rhs)))
    ok, m, dg = agree(lhs, rhs)
    return {'Q308ii': ('HOLDS_ENCLOSURE' if ok else 'FAILS_SEE_LOG', 'MEASURED', 'LHS = (pi/8)ln2 to %d decimals (arcsin series + Catalan G); the first integral equals (pi/8)ln2 + G/2' % dg)}

@group('Q327', 'Q327')
def g_q327():
    NG = 13; P_ = LN2; parts = []
    for n in range(1, NG + 1):
        k0 = (3 ** (n - 1) + 1) // 2; k1 = (3 ** n - 1) // 2; lo = hi = 0
        for k in range(k0, k1 + 1):
            den = (3 * k) ** 3 - 3 * k; lo += (2 * S) // den; hi += cdiv(2 * S, den)
        g = IV(lo, hi); parts.append((n, k1 - k0 + 1, 3 * k0, 3 * k1)); P_ = P_ - g * n
    M = NG + 40
    def bnd(n): return Fr(8 * n, 13 * 9 ** (n - 1))
    tail = sum(bnd(n) for n in range(NG + 1, M + 1)) + bnd(M) * Fr(2, 7)
    br = IV(P_.lo - cdiv(tail.numerator * S, tail.denominator), P_.hi); gam = euler_gamma_iv()
    L('groups n=1..%d: (n, number of terms, first 3k, last 3k) = %s' % (NG, parts[:4] + ['...'] + parts[-1:]))
    L('partial value ln2 - sum_{n<=%d} n g_n = %s ; certified tail bound for the remaining groups (n>%d): <= %s' % (NG, D(P_, 16), NG, D(cv(tail), 16)))
    L('the series lies in [%s, %s]; Euler gamma (Brent-McMillan, 120 digits) = %s ; gamma inside: %s ; bracket width %s' % (D(IV(br.lo), 16), D(IV(br.hi), 16), D(gam, 16), contained(gam, br), e10(W(br))))
    return {'Q327': ('HOLDS_ENCLOSURE' if contained(gam, br) else 'FAILS_SEE_LOG', 'MEASURED', 'gamma (120-digit enclosure) lies in the certified bracket of the printed series (13 groups, tail bound) of width %s' % e10(W(br)))}

def cf_val(sig, a, depth=30):                          # value = 1/t_0,  t_k = 1 + sig_k a_{k+1}/t_{k+1}   (Ramanujan's  1/(1+-) a_1/(1+-) a_2/(1+-) ...)
    t = IV(S * 9 // 10, S * 11 // 10)
    for k in range(depth - 1, -1, -1):
        u = a(k + 1) / t; t = IV(S) + (u if sig(k) > 0 else -u)
    return t.inv()

@group('Q352', 'Q352i', 'Q352ii')
def g_q352():
    s5 = sqrt_iv(cv(5)); A2 = [None] + [exp_iv(-(PI * (2 * k))) for k in range(1, 31)]; A1 = [None] + [exp_iv(-(PI * k)) for k in range(1, 31)]
    rhs1 = (sqrt_iv((IV(5 * S) + s5).divint(2)) - (s5 + 1).divint(2)) * exp_iv((PI * 2).divint(5))
    rhs2 = (sqrt_iv((IV(5 * S) - s5).divint(2)) - (s5 - 1).divint(2)) * exp_iv(PI.divint(5))
    i_print = cf_val(lambda k: -1 if k == 0 else 1, lambda k: A2[k]); i_plus = cf_val(lambda k: 1, lambda k: A2[k])
    ii_print = cf_val(lambda k: -1 if k % 2 == 0 else 1, lambda k: A1[k]); ii_plus = cf_val(lambda k: 1, lambda k: A1[k])
    L('(i) RHS [sqrt{(5+sqrt5)/2} - (sqrt5+1)/2] e^{2pi/5} = %s' % D(rhs1, 40))
    L('(i) CF with the first sign as printed (1-) then +,+,... : %s ; %s' % (D(i_print, 40), vs(i_print, rhs1)))
    L('(i) CF with all signs + (1+ e^{-2pi}/(1+) e^{-4pi}/(1+)...) : %s ; %s' % (D(i_plus, 40), vs(i_plus, rhs1)))
    L('(ii) RHS [sqrt{(5-sqrt5)/2} - (sqrt5-1)/2] e^{pi/5} = %s' % D(rhs2, 40))
    L('(ii) CF with signs as printed (1-, 1+, 1-, 1+, ...) : %s ; %s' % (D(ii_print, 40), vs(ii_print, rhs2)))
    L('(ii) CF with all signs + : %s ; %s' % (D(ii_plus, 40), vs(ii_plus, rhs2)))
    o_print = agree(i_print, rhs1)[0]; o_plus = agree(i_plus, rhs1)[0]; o2 = agree(ii_print, rhs2)[0]
    return {'Q352i': (('FAILS_AS_PRINTED_FIRST_SIGN' if (not o_print and o_plus) else ('HOLDS_ENCLOSURE' if o_print else 'FAILS_SEE_LOG')), 'MEASURED',
                      'as printed (first denominator 1-): LHS = %s, RHS = %s (differ at the 3rd decimal); with the first sign + (all signs +): equal to %d decimals. Smallest correction: first sign - -> +' % (D(i_print, 6), D(rhs1, 6), agree(i_plus, rhs1)[2])),
            'Q352ii': ('HOLDS_ENCLOSURE' if o2 else 'FAILS_SEE_LOG', 'MEASURED', 'signs as printed (1-,1+,1-,1+,...): LHS = RHS to %d decimals (all-plus signs give %s instead)' % (agree(ii_print, rhs2)[2], D(ii_plus, 6)))}

@group('Q353', 'Q353b')
def g_q353():
    out = []; allok = True; dg_min = 999
    for n in (1, 3, 5, 7, 9, 11):
        tot = IV(0); k = 0; prev = None; mono = True
        while True:
            x = (PI * (2 * k + 1)).divint(2 * n)
            t = (cosh_iv(x) + cos_iv(x)).inv().divint(2 * k + 1)
            if prev is not None and not (t.hi <= prev.lo): mono = False
            prev = t; tot = tot + t if k % 2 == 0 else tot - t; k += 1
            if t.hi < 10 ** 5 and k > 3: break
        br = IV(tot.lo - t.hi, tot.hi + t.hi); tg = PI.divint(8); ov, m, dg = agree(br, tg); dg_min = min(dg_min, dg); allok &= ov
        L('n = %d: terms used %d (terms strictly decreasing: %s); alternating sum = %s ; pi/8 = %s ; %s' % (n, k, mono, D(br, 30), D(tg, 30), vs(br, tg)))
    return {'Q353b': ('HOLDS_ENCLOSURE' if allok else 'FAILS_SEE_LOG', 'MEASURED', 'n = 1,3,5,7,9,11: the alternating series equals pi/8 to >= %d decimals (alternating bound with decreasing terms)' % dg_min)}

@group('Q358', 'Q358')
def g_q358():
    res = {}
    for n in (2, 4, 6, 8, 10, 12, 16, 20, 24):
        tot = IV(0); j = 0
        while True:
            x = 2 * j + 1; t = cv(x ** (n - 1)) / cosh_iv((PI * x).divint(2)); tot = tot + t; j += 1
            if x > 2 * n and t.hi < 10 ** 5: break
        res[n] = IV(tot.lo - 2 * t.hi - 1, tot.hi + 2 * t.hi + 1)
        L('n = %2d (%s): sum_{j} (2j+1)^{n-1} sech((2j+1) pi/2) = %s  [terms %d, enclosure width %s]  contains 0: %s' % (n, 'multiple of 4' if n % 4 == 0 else 'control: not a multiple of 4', D(res[n], 12), j, e10(W(res[n])), res[n].lo <= 0 <= res[n].hi))
    good = all(res[n].lo <= 0 <= res[n].hi for n in (4, 8, 12, 16, 20, 24)); ctrl = all(not (res[n].lo <= 0 <= res[n].hi) for n in (2, 6, 10))
    return {'Q358': ('HOLDS_ENCLOSURE' if good and ctrl else 'FAILS_SEE_LOG', 'MEASURED', 'n = 4,8,12,16,20,24: enclosure contains 0 (width <= %s); controls n = 2,6,10 are nonzero: %s' % (e10(max(W(res[n]) for n in (4, 8, 12, 16, 20, 24))), ctrl))}

@group('Q359', 'Q359')
def g_q359():
    s5 = sqrt_iv(cv(5)); s15 = sqrt_iv(cv(15)); sy2 = s5 - 2; a3 = sy2 ** 3
    sx2 = a3 * (IV(4 * S) + s15) ** 2; sz2 = a3 * (IV(4 * S) - s15) ** 2
    L('sin 2y = %s ; sin 2x = %s ; sin 2z = %s' % (D(sy2, 20), D(sx2, 20), D(sz2, 20)))
    y = asin_iv(sy2).divint(2); tx = asin_iv(sx2); tz = asin_iv(sz2)
    xs = {'x=asin(sin2x)/2': tx.divint(2), 'x=pi/2-asin(sin2x)/2': PI.divint(2) - tx.divint(2)}; zs = {'z=asin(sin2z)/2': tz.divint(2), 'z=pi/2-asin(sin2z)/2': PI.divint(2) - tz.divint(2)}
    gx = gz = None
    for nm, x in xs.items():
        f1 = sin_iv(x + y) - sin_iv((x - y).divint(2)) * 2; ok = f1.lo <= 0 <= f1.hi
        L('relation sin(x+y) = 2 sin((x-y)/2) with %s: x = %s, residual %s |.|<=%s -> %s' % (nm, D(x, 12), D(f1, 3), e10(max(abs(f1.lo), abs(f1.hi))), ok))
        if ok: gx = x
    for nm, z in zs.items():
        f2 = sin_iv(y + z) - sin_iv((y - z).divint(2)) * 2; ok = f2.lo <= 0 <= f2.hi
        L('relation sin(y+z) = 2 sin((y-z)/2) with %s: z = %s, residual %s |.|<=%s -> %s' % (nm, D(z, 12), D(f2, 3), e10(max(abs(f2.lo), abs(f2.hi))), ok))
        if ok: gz = z
    if gx is None or gz is None: return {'Q359': ('FAILS_SEE_LOG', 'MEASURED', 'no branch of x,z satisfied the two relations')}
    lhs = root_iv((sin_iv(gx) * cos_iv(gz)).divint(2), 4) + root_iv((cos_iv(gx) * sin_iv(gz)).divint(2), 4); rhs = root_iv(sy2, 12)
    L('LHS = ((1/2) sin x cos z)^(1/4) + ((1/2) cos x sin z)^(1/4) = %s ; RHS = (sin 2y)^(1/12) = %s ; %s' % (D(lhs, 30), D(rhs, 30), vs(lhs, rhs)))
    ok, m, dg = agree(lhs, rhs)
    return {'Q359': ('HOLDS_ENCLOSURE' if ok else 'FAILS_SEE_LOG', 'MEASURED', 'at Ramanujan\'s verification values both relations hold (to %s) and LHS = RHS to %d decimals' % ('1e-100', dg))}

@group('Q386', 'Q386')
def g_q386():
    oks = []
    for r in (Fr(1, 2), Fr(2, 3), Fr(3, 5), Fr(1, 7)):
        for K in range(2, 13):
            a = [r ** (2 * j) for j in range(K)]; tot = Fr(0)
            for j in range(K):
                A = Fr(1)
                for i in range(K):
                    if i != j: A *= 1 / (1 - a[i] / a[j])
                tot += A / r ** j
            pr = Fr(1)
            for j in range(1, K): pr *= (1 - r ** (2 * j - 1)) / (1 - r ** (2 * j))
            oks.append(tot == pr)
    L('exact finite-K identity (partial fractions): (2/pi) int_0^inf dx / prod_{j=0}^{K-1}(1+r^{2j}x^2) = prod_{j=1}^{K-1} (1-r^{2j-1})/(1-r^{2j}) for r in {1/2,2/3,3/5,1/7}, K = 2..12 (%d cases): %s' % (len(oks), all(oks)))
    M = 300; c = [0] * (M + 1); c[0] = 1
    for j in range(1, M + 1):
        m = 2 * j
        if m <= M:
            for i in range(M, m - 1, -1): c[i] -= c[i - m]
        m = 2 * j - 1
        if m <= M:
            for i in range(m, M + 1): c[i] += c[i - m]
    tri = [0] * (M + 1); k = 0
    while k * (k + 1) // 2 <= M: tri[k * (k + 1) // 2] += 1; k += 1
    L("Gauss: prod_{j>=1} (1-x^{2j})/(1-x^{2j-1}) = sum_{k>=0} x^{k(k+1)/2} as power series in x to x^%d: %s (so 1/(1+n+n^3+n^6+...) is the limit of the finite-K products)" % (M, c == tri))
    ok = all(oks) and c == tri
    return {'Q386': ('HOLDS_EXACT' if ok else 'FAILS_SEE_LOG', 'ARITHMETIC', 'exact finite-K partial-fraction identity (4 values of r, K=2..12) + Gauss series = product to x^300; cites D4 A8 (same identity for R11-0081)')}

@group('Q387', 'Q387')
def g_q387():
    tot = IV(0); n = 1
    while True:
        t = cv(n) / (exp_iv(PI * (2 * n)) - 1); tot = tot + t; n += 1
        if t.hi < 10 ** 5 and n > 5: break
    tot = IV(tot.lo - 2 * t.hi - 1, tot.hi + 2 * t.hi + 1); rhs = cv(Fr(1, 24)) - (PI * 8).inv()
    L('sum_{n<=%d} n/(e^{2 pi n}-1) + tail = %s ; 1/24 - 1/(8 pi) = %s ; %s' % (n - 1, D(tot, 40), D(rhs, 40), vs(tot, rhs)))
    ok, m, dg = agree(tot, rhs)
    return {'Q387': ('HOLDS_ENCLOSURE' if ok else 'FAILS_SEE_LOG', 'MEASURED', 'sum = 1/24 - 1/(8pi) to %d decimals' % dg)}

@group('Q427', 'Q427')
def g_q427():
    ok = True; pts = [-2, -1, 0, 1, 2]
    for x in pts:
        for y in pts:
            for p in pts:
                for q in pts:
                    u = Fr(5, 2) * (x + y) * (p + q) - 2 * x * p; v = 2 * q * y - (x + y) * (p + q)
                    ok &= ((2 * x * x + 3 * x * y + 5 * y * y) * (2 * p * p + 3 * p * q + 5 * q * q) == 2 * u * u + 3 * u * v + 5 * v * v)
    L('both sides agree exactly at all 5^4 = 625 grid points {-2..2}^4 (each side has degree <= 2 in every variable, so agreement on a 3-point grid per variable proves the polynomial identity): %s' % ok)
    return {'Q427': ('HOLDS_EXACT' if ok else 'FAILS_SEE_LOG', 'ARITHMETIC', 'polynomial identity proved by exact agreement on the 5^4 grid (degree <= 2 per variable)')}

@group('Q441', 'Q441')
def g_q441():
    ok = True
    for a, b in [(1, t) for t in range(-4, 6)] + [(0, 1)]:
        ok &= ((6 * a * a - 4 * a * b + 4 * b * b) ** 3 == (3 * a * a + 5 * a * b - 5 * b * b) ** 3 + (4 * a * a - 4 * a * b + 6 * b * b) ** 3 + (5 * a * a - 5 * a * b - 3 * b * b) ** 3)
    L('exact at (a,b) = (1,t), t = -4..5, and (0,1): %s (a homogeneous form of degree 6 is determined by 7 values of t, 10 checked)' % ok)
    return {'Q441': ('HOLDS_EXACT' if ok else 'FAILS_SEE_LOG', 'ARITHMETIC', 'homogeneous degree-6 identity proved by exact agreement at 11 points')}

@group('Q463', 'Q463')
def g_q463():
    phi0 = 2 * Fr(1, 4) * Fr(1, 6)
    L('phi(0) = int_0^inf dx/(e^{2 pi sqrt x}-1) = 2 int_0^inf t/(e^{2 pi t}-1) dt = 2 sum_m 1/(2 pi m)^2 = (2/(4 pi^2)) zeta(2) = (2/4)(1/6) = %s (zeta(2) = pi^2/6, from the literature)' % phi0)
    return {'Q463': ('BLOCKED_PARTIAL', 'ARITHMETIC', 'only phi(0) = 1/12 derived exactly (agrees with the print); the function phi(n) and the values at pi/2, pi, 2pi need Ramanujan\'s Messenger paper (1915) / a rigorous oscillatory-integral enclosure')}
blocked('Q463', 'the other printed values phi(pi/2)=1/(4pi), phi(pi)=(2-sqrt2)/8, phi(2pi)=1/16 are Mordell-type integrals of an oscillatory integrand; no certified quadrature of it was built', 'attach Ramanujan, Messenger of Math. 44 (1915) 75-85 (pp.59-67 of the volume) or build an enclosure for int t cos(n t^2)/(e^{2 pi t}-1) dt')

@group('Q464', 'Q464')
def g_q464():
    sol = [n for n in range(3, 3001) if isqrt(2 ** n - 7) ** 2 == 2 ** n - 7]
    L('2^n - 7 is a perfect square for n in 3..3000 exactly at n = %s' % sol)
    return {'Q464': ('HOLDS_ON_RANGE' if sol == [3, 4, 5, 7, 15] else 'FAILS_SEE_LOG', 'ARITHMETIC', 'exactly n = %s for 3 <= n <= 3000' % sol)}

@group('Q469', 'Q469')
def g_q469():
    sol = []; f = 1
    for n in range(0, 1501):
        if n: f *= n
        if isqrt(f + 1) ** 2 == f + 1: sol.append(n)
    L('1 + n! is a perfect square for n in 0..1500 exactly at n = %s' % sol)
    return {'Q469': ('HOLDS_ON_RANGE' if sol == [4, 5, 7] else 'FAILS_SEE_LOG', 'ARITHMETIC', 'exactly n = %s for 0 <= n <= 1500' % sol)}

@group('Q489', 'Q489')
def g_q489():
    def prod_val(n, kmax):
        q = exp_iv(-(PI * sqrt_iv(cv(n)))); qq = q * q; t = q; pr = IV(S)
        for k in range(kmax): pr = pr * (IV(S) + t); t = t * qq
        return pr
    s5 = sqrt_iv(cv(5)); s2 = sqrt_iv(cv(2))
    lhs55 = prod_val(55, 14); rhs55 = ((IV(S) + sqrt_iv(IV(3 * S) + s5 * 2)) / s2) * exp_iv(-((PI * sqrt_iv(cv(55))).divint(24)))
    L('print (n=55): product = %s ; [1+sqrt(3+2 sqrt5)]/sqrt2 . e^{-pi sqrt55/24} = %s ; %s' % (D(lhs55, 40), D(rhs55, 40), vs(lhs55, rhs55)))
    lhs5 = prod_val(5, 30); rhs5 = root_iv(cv(2), 4) * root_iv((IV(S) + s5).divint(2), 4) * exp_iv(-((PI * s5).divint(24)))
    L("PR-21 form (n=5): product = %s ; 2^(1/4) ((1+sqrt5)/2)^(1/4) e^{-pi sqrt5/24} = %s ; %s" % (D(lhs5, 40), D(rhs5, 40), vs(lhs5, rhs5)))
    ok55 = agree(lhs55, rhs55)[0]; ok5 = agree(lhs5, rhs5)[0]
    return {'Q489': (('HOLDS_ENCLOSURE' if ok55 else 'FAILS_SEE_LOG'), 'MEASURED', 'print (n=55): %s (%d decimals); the PR-21 statement (n=5) also holds: %s' % ('equal' if ok55 else 'NOT equal: LHS %s vs RHS %s' % (D(lhs55, 14), D(rhs55, 14)), agree(lhs55, rhs55)[2], ok5))}

# ==== BATCH3_MARKER ====

# ==== GROUPS_END ====

# =====================================================================================================  driver
def main():
    pr21 = {e['id']: e for e in json.load(open(os.path.join(EVDIR, 'catalog', 'QNS.json'), encoding='utf-8'))}
    pages = {int(r['leaf']): r for r in csv.DictReader(open(SRC_CSV, encoding='utf-8'))}
    L('D9 ledger run; toolkit scale 10^%d; PR-21 QNS catalog entries: %d; ledger rows: %d' % (P, len(pr21), len(ROW_LIST)))
    for nm, (ref_s, x) in {'pi': ('3.14159265358979323846264338327950288419716939937510', PI), 'ln2': ('0.693147180559945309417232121458176568075500134360255', LN2)}.items():
        Dn = len(ref_s.split('.')[1]) - 1
        L('self-test %s: %s' % (nm, 'agrees with the %d-decimal reference' % Dn if dstr(x, Dn) == ref_s[:-1] else 'MISMATCH'))
    G_ = catalan_iv(); L('self-test Catalan: %s' % ('agrees with 0.915965594177219015054603514932' if dstr(G_, 30) == '0.915965594177219015054603514932' else 'MISMATCH ' + str(dstr(G_, 30))))
    gam = euler_gamma_iv(); L('self-test Euler gamma: %s' % ('agrees with 0.577215664901532860606512090082' if dstr(gam, 30) == '0.577215664901532860606512090082' else 'MISMATCH ' + str(dstr(gam, 30))))
    results = {}
    for nm, (fn, ids) in GROUPS.items():
        if ONLY and not (set(ids) & ONLY): continue
        t0 = time.time(); L(''); L('=== group %s (rows %s)' % (nm, ', '.join(ids)))
        try: out = fn()
        except Exception as ex:
            import traceback; L('CHECK_ERROR ' + repr(ex)); L(traceback.format_exc())
            out = {i: ('CHECK_ERROR', 'none', repr(ex)) for i in ids}
        results.update(out); L('[group %s finished in %.1f s]' % (nm, time.time() - t0))
    rows_out = []
    for r in ROW_LIST:
        rid = r['id']
        if ONLY and rid not in ONLY: continue
        leaf = r['page_1927'] + 35; pg = pages.get(leaf, {})
        pids = r['pr21_ids']; hold = [pr21[p].get('check_result', {}).get('holds') for p in pids if p in pr21]
        tested = '; '.join(sorted({str(pr21[p].get('check_result', {}).get('tested', ''))[:80] for p in pids if p in pr21}))
        if rid in results:
            verdict, grade, detail = results[rid]; reason, unblock = BLOCKED.get(rid, ('', '')) if verdict.startswith('BLOCKED') else ('', '')
        elif rid in BLOCKED: verdict, grade, detail = 'BLOCKED', 'none', ''; reason, unblock = BLOCKED[rid]
        else: verdict, grade, detail, reason, unblock = 'NOT_RUN', 'none', '', 'no check registered', ''
        h = 'True' if hold and all(x is True for x in hold) else ('None' if (not hold or any(x is None for x in hold)) else 'False')
        rel = r['pr21_relation']
        if rel == 'NOT_IN_PR21': ag = 'NOT_IN_PR21'
        elif h == 'None': ag = 'PR21_NOT_RUN_OR_LOST'
        elif verdict.startswith('HOLDS') and h == 'True': ag = 'AGREE' if rel in ('SAME', 'EQUIVALENT_FORM') else 'BOTH_HOLD_STATEMENTS_DIFFER'
        elif verdict.startswith('FAILS') and h == 'True': ag = 'DISAGREE_SEE_DETAIL'
        else: ag = 'OTHER'
        rows_out.append(dict(id=rid, question=r['question'], part=r['part'], jims_ref=r['jims_ref'], page_1927=r['page_1927'], leaf=leaf,
                             page_image_sha256=pg.get('sha256_of_jp2', ''), kind=r['kind'], statement_as_read_from_print=r['statement'], reading_note=r['reading_note'],
                             pr21_ids='|'.join(pids), pr21_relation=rel, pr21_holds=h, pr21_tested=tested, pr21_note=r['pr21_note'],
                             my_verdict=verdict, evidence_grade=grade, agreement_with_pr21=ag, check_detail=detail, blocked_reason=reason, what_unblocks=unblock))
    with open(OUT_CSV, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows_out[0].keys())); w.writeheader(); w.writerows(rows_out)
    cnt = {}
    for r in rows_out: cnt[r['my_verdict']] = cnt.get(r['my_verdict'], 0) + 1
    ag = {}
    for r in rows_out: ag[r['agreement_with_pr21']] = ag.get(r['agreement_with_pr21'], 0) + 1
    L(''); L('SUMMARY rows %d; verdicts %s' % (len(rows_out), sorted(cnt.items(), key=lambda kv: -kv[1]))); L('SUMMARY agreement with PR-21: %s' % sorted(ag.items(), key=lambda kv: -kv[1]))
    open(OUT_LOG, 'w', encoding='utf-8').write('\n'.join(LOG) + '\n')
    print('\n'.join(LOG))
main()
