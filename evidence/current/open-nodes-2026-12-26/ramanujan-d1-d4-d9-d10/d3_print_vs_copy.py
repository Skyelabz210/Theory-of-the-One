#!/usr/bin/env python3
"""ramA D3 - rows where the web copy differs from exact data: is the difference in the web copy ("copy") or in the 1927 print ("print")?

Usage:  python3 -I d3_print_vs_copy.py <source_pages.csv> <out_csv> <out_log>
  <source_pages.csv>  ramA/source_pages.csv  (leaf, sha256 of each saved JP2 page image of the 1927 volume; printed page = leaf - 35)
Needs: python3 (3.9+).  No floating point: integers and Fractions only (pi by Machin arctan sums on integers, roots by isqrt).
The reading of each page image (what the web copy shows, what the print shows) is mine, made on the saved image at the leaf and
hash listed; the exact checks below are run by this script and printed to the log.
"""
import sys, csv, math, collections
from fractions import Fraction as Fr
SRC, OUT_CSV, OUT_LOG = sys.argv[1:4]
LOG = []
def log(*a): LOG.append(' '.join(str(x) for x in a))

# ---------------- exact tools
def atan_inv(x, K):                         # arctan(1/x) * 10^K, integer series
    p = 10 ** K // x; s = p; n = 1; x2 = x * x; sign = -1
    while p:
        p //= x2; n += 2; s += sign * (p // n); sign = -sign
    return s
def pi_scaled(K):                           # floor-ish pi * 10^K using 10 guard digits
    G = 10; k = K + G
    v = 4 * (4 * atan_inv(5, k) - atan_inv(239, k))
    return v // 10 ** G
def dec(n, K): s = str(n).rjust(K + 1, '0'); return s[:-K] + '.' + s[-K:]
def iroot(n, k):                            # floor(n^(1/k))
    lo, hi = 0, 1
    while hi ** k <= n: hi *= 2
    while lo < hi - 1:
        mid = (lo + hi) // 2
        if mid ** k <= n: lo = mid
        else: hi = mid
    return lo
def sigma(k, n): return sum(d ** k for d in range(1, n + 1) if n % d == 0)
def pmul(a, b, N):
    r = [0] * (N + 1)
    for i, x in enumerate(a):
        if x == 0: continue
        for j, y in enumerate(b):
            if i + j > N: break
            r[i + j] += x * y
    return r
def ppow(a, k, N):
    r = [0] * (N + 1); r[0] = 1
    for _ in range(k): r = pmul(r, a, N)
    return r
def lambert(s, N):
    c = [0] * (N + 1)
    for m in range(1, N + 1):
        for j in range(1, N // m + 1): c[m * j] += m ** s
    return c
def prod_series(factors, N):                # list of (exponent_of_x, power) : prod (1 - x^e)^power
    r = [0] * (N + 1); r[0] = 1
    for e, k in factors:
        if e > N: continue
        f = [0] * (N + 1); f[0] = 1; f[e] = -1
        if k >= 0:
            for _ in range(k): r = pmul(r, f, N)
        else:
            g = [0] * (N + 1)
            for j in range(0, N + 1, e): g[j] = 1
            for _ in range(-k): r = pmul(r, g, N)
    return r
def f_series(N, sign=1, pw=1, scale=1):     # f(sign*x^scale)^pw  with f(x) = prod_{n>=1} (1 - x^n), as a series in x
    r = [0] * (N + 1); r[0] = 1
    for n in range(1, N // scale + 1):
        # factor (1 - (sign x^scale)^n) = 1 - sign^n x^(n scale)
        g = [0] * (N + 1); g[0] = 1; g[n * scale] = -(sign ** n)
        for _ in range(pw): r = pmul(r, g, N)
    return r

# ---------------- exact check 1 and 2: the two approximations to pi in paper 6 (pp. 34-35)
K = 40
PI = pi_scaled(K)
log('pi to %d decimals (Machin, integers): %s' % (K, dec(PI, K)))
y1 = (19 ** 2 * 7 * 10 ** (2 * K)) // 256                       # floor of (19/16)^2 * 7 * 10^(2K)
v1 = math.isqrt(y1)
log('(19/16)*sqrt(7) = %s   (exact digits, floor)' % dec(v1, K))
y2 = (2143 * 10 ** (4 * K)) // 22                                  # (81 + 361/22) = 2143/22
v2 = math.isqrt(math.isqrt(y2))
log('(9^2 + 19^2/22)^(1/4) = %s   (exact digits, floor)' % dec(v2, K))
def agree(a, b, K):
    sa, sb = dec(a, K), dec(b, K); n = 0
    for x, y in zip(sa, sb):
        if x != y: break
        n += 1
    return sa[:n]
log('digits shared with pi: (19/16)sqrt7 -> "%s"; fourth root -> "%s"' % (agree(v1, PI, K), agree(v2, PI, K)))
printed1 = 314180; printed2 = 314159265262                       # as the print and the web copy show them: 3.14180 and 3.14159265262
def sdec(d, K): return ('-' if d < 0 else '+') + dec(abs(d), K)
d1 = v1 - printed1 * 10 ** (K - 5); d2 = v2 - printed2 * 10 ** (K - 11)       # exact value (floor, K decimals) minus printed value
log('exact value minus printed value (K=%d decimals, exact floor): first (19/16)sqrt7 minus 3.14180 = %s ; second fourth-root minus 3.14159265262 = %s' % (K, sdec(d1, K), sdec(d2, K)))
dpi1 = v1 - PI; dpi2 = v2 - PI
log('exact value minus pi: first = %s ; second = %s' % (sdec(dpi1, K), sdec(dpi2, K)))
dp1 = printed1 * 10 ** (K - 5) - PI; dp2 = printed2 * 10 ** (K - 11) - PI
log('printed value minus pi: first (3.14180) = %s ; second (3.14159265262) = %s' % (sdec(dp1, K), sdec(dp2, K)))
def first_diff(printed_n, pdec, v):                  # first decimal place where the printed digits and the exact digits differ
    ps = dec(printed_n, pdec).split('.')[1]; vs = dec(v, K).split('.')[1]
    for i, (a, b) in enumerate(zip(ps, vs), 1):
        if a != b: return i, a, b, ps, vs[:pdec + 3]
    return None
log('first decimal place where print and exact value differ: (19/16)sqrt7: %s ; fourth root: %s   [place, print digit, exact digit, printed decimals, exact decimals shown]' % (first_diff(printed1, 5, v1), first_diff(printed2, 11, v2)))

# ---------------- exact check 3: (34) of paper 18: x d/dx (Q^m R^n) with n/2 and with n/3
N = 30
S1, S3, S5 = lambert(1, N), lambert(3, N), lambert(5, N)
Pser = [1] + [-24 * S1[i] for i in range(1, N + 1)]
Qser = [1] + [240 * S3[i] for i in range(1, N + 1)]
Rser = [1] + [-504 * S5[i] for i in range(1, N + 1)]
def dx(a): return [i * x for i, x in enumerate(a)]
def addm(a, b, ca=1, cb=1): return [ca * x + cb * y for x, y in zip(a, b)]
def scal(a, c): return [Fr(c) * x for x in a]
res34 = {}
for (m, n) in ((1, 1), (2, 1), (1, 2), (3, 2), (2, 3), (4, 1)):
    QmRn = pmul(ppow(Qser, m, N), ppow(Rser, n, N), N)
    lhs = dx(QmRn)
    t1 = scal(pmul(Pser, QmRn, N), Fr(m, 3) + Fr(n, 2))
    a = pmul(ppow(Qser, m - 1, N), ppow(Rser, n + 1, N), N); b = pmul(ppow(Qser, m + 2, N), ppow(Rser, n - 1, N), N)
    rhs_half = [t1[i] - Fr(m, 3) * a[i] - Fr(n, 2) * b[i] for i in range(N + 1)]
    rhs_third = [t1[i] - Fr(m, 3) * a[i] - Fr(n, 3) * b[i] for i in range(N + 1)]
    okh = all(Fr(lhs[i]) == rhs_half[i] for i in range(N + 1)); okt = [i for i in range(N + 1) if Fr(lhs[i]) != rhs_third[i]]
    res34[(m, n)] = (okh, okt[:1], str(rhs_third[0]), str(Fr(n, 6)))
log('(34): x d/dx(Q^m R^n) = (m/3+n/2) P Q^m R^n - (m/3 Q^(m-1) R^(n+1) + n/2 Q^(m+2) R^(n-1)) holds to x^%d for (m,n) in %s: %s' % (N, list(res34), [v[0] for v in res34.values()]))
log('(34) with n/3 as in the print: index of the first coefficient of x that differs, per (m,n): %s  (index 0 = constant term)' % ({k: v[1] for k, v in res34.items()}))
log('(34) with n/3: constant term of the right-hand side, per (m,n): %s ; n/6 for comparison: %s ; the left-hand side x d/dx(...) has constant term 0' % ({k: v[2] for k, v in res34.items()}, {k: v[3] for k, v in res34.items()}))

# ---------------- exact check 4: factor at 2 of (162) and Table VI row 3 / Glaisher (sums of 16 squares)
NN = 64
th = [0] * (NN + 1); th[0] = 1
j = 1
while j * j <= NN: th[j * j] = 2; j += 1
r16 = ppow(th, 16, NN)
def sstar(n): return sum((-1) ** (n + d) * d ** 7 for d in range(1, n + 1) if n % d == 0)
e16 = [None] + [Fr(r16[n]) - Fr(32, 17) * sstar(n) for n in range(1, NN + 1)]
G = [0] * (NN + 1); G[0] = 1
g1 = f_series(NN, 1, 8, 1); g2 = f_series(NN, 1, 8, 2); Gp = pmul(g1, g2, NN)       # prod (1-q^n)^8 (1-q^2n)^8 = f^8(q) f^8(q^2)
a = [0] + Gp[:NN]                                                               # coefficient of q^n in q * f^8(q) f^8(q^2)
ratio = {n: e16[n] / a[n] for n in range(1, NN + 1) if a[n] != 0}
signed = {n: e16[n] / ((-1) ** (n - 1) * a[n]) for n in range(1, NN + 1) if a[n] != 0}
log('e_16(n) = r_16(n) - (32/17) sum_(d|n) (-1)^(n+d) d^7, n <= %d. e_16(1) = %s' % (NN, e16[1]))
log('e_16(n) / [q^n] q f^8(q) f^8(q^2): distinct values %s' % (sorted(set(str(v) for v in ratio.values()))[:6],))
log('e_16(n) / ((-1)^(n-1) [q^n] q f^8(q) f^8(q^2)): distinct values %s  (so with e_16 as defined here, 17 * sum e_16(n) q^n = 512 q f^8(-q) f^8(q^2); Table VI row 3 on p.159 prints 17 f_16(q) = 256 f^8(-q) f^8(q^2): the constant is half of 512, the same factor 1/2 as in the other Table VI rows tested in D1)' % (sorted(set(str(v) for v in signed.values())),))
mult_bad = [(m_, n_) for m_ in range(1, 9) for n_ in range(1, 9) if math.gcd(m_, n_) == 1 and m_ * n_ <= NN and e16[m_ * n_] * e16[1] != e16[m_] * e16[n_]]
log('multiplicative (e(mn) e(1) = e(m) e(n), (m,n)=1, mn <= %d): failures %s' % (NN, mult_bad))
ks = [e16[2 ** k] / e16[1] for k in range(1, 7)]
log('e_16(2^k)/e_16(1), k = 1..6: %s ; -(-8)^k: %s' % ([str(x) for x in ks], [str(-(-8) ** k) for k in range(1, 7)]))
log('factor at 2 of the Dirichlet series: 1 + sum_(k>=1) e(2^k)/e(1) 2^(-ks) = (1 + 2^(4-s))/(1 + 2^(3-s)) [coefficients of y=2^-s: 1, 8, -64, 512, ... = (1+16y)/(1+8y)]; the print shows 1/(1+2^(3-s)) [coefficients 1, -8, 64, -512]')
ok_series = all(ks[k - 1] == -(-8) ** k for k in range(1, 7))
log('check of the closed form against the six exact ratios: %s' % ok_series)

# ---------------- exact check 5: Rogers' G(x), paper 29 (first term)
NR = 40
def inv_poch(n, N):                                         # 1/((1-x)(1-x^2)...(1-x^n))
    r = [0] * (N + 1); r[0] = 1
    for i in range(1, n + 1):
        g = [0] * (N + 1)
        for j in range(0, N + 1, i): g[j] = 1
        r = pmul(r, g, N)
    return r
def shift(a, k, N): return ([0] * k + a)[:N + 1]
GRR = [0] * (NR + 1); Gprint = [0] * (NR + 1)
n = 0
while n * n <= NR:
    term = shift(inv_poch(n, NR), n * n, NR)
    GRR = [x + y for x, y in zip(GRR, term)]
    if n == 1:                                              # as printed: 1/(1-x) in place of x/(1-x)
        term = inv_poch(1, NR)
    Gprint = [x + y for x, y in zip(Gprint, term)]
    n += 1
prodrr = [0] * (NR + 1); prodrr[0] = 1
for m in range(0, NR // 5 + 2):
    for e in (5 * m + 1, 5 * m + 4):
        if e <= NR:
            g = [0] * (NR + 1)
            for j in range(0, NR + 1, e): g[j] = 1
            prodrr = pmul(prodrr, g, NR)
log('Rogers-Ramanujan: sum x^(n^2)/((1-x)...(1-x^n)) equals prod 1/((1-x^(5m+1))(1-x^(5m+4))) to x^%d: %s' % (NR, GRR == prodrr))
log('with the second term printed 1/(1-x) instead of x/(1-x): first coefficients %s vs %s; first index where they differ: %s' % (Gprint[:6], GRR[:6], next(i for i in range(NR + 1) if Gprint[i] != GRR[i])))

# ---------------- exact check 6: weight count for the 30-0044 line (P^3 vs P^2)
log('weights (P: 2, Q: 4, R: 6, J: ?): P^3 - 2PQ + R has the single weight 6; P^2 - 2PQ + R mixes weights 4 and 6. The web copy "P^2" is not homogeneous; the print has P^3.')

# ---------------- exact check 7: two entries of the table of x_k = log p / log((a+1)/a) in paper 15 (p. 117 of the 1927 volume)
def atanh_frac(a, b, KK):                   # atanh(a/b) * 10^KK for integers 0 < a < b (a/b small), truncated integer series
    term = 10 ** KK * a // b; s = term; k = 1
    while term:
        term = term * a * a // (b * b); k += 2; s += term // k
    return s
KK = 50
LN2s = 2 * atanh_frac(1, 3, KK)                               # ln 2 = 2 atanh(1/3)
LN109 = 2 * atanh_frac(1, 19, KK)                             # ln(10/9) = 2 atanh(1/19)
LN103 = 2 * atanh_frac(39, 167, KK) + 6 * LN2s                # ln(103/64) = 2 atanh(39/167); ln 103 = ln(103/64) + 6 ln 2
X41 = LN2s * 10 ** 12 // LN109; X44 = LN103 * 10 ** 12 // LN2s       # 12 decimals, floor
log('x_41 = log 2 / log(10/9) = %s ; x_44 = log 103 / log 2 = %s  (12 decimals, integer series, floor)' % (dec(X41, 12), dec(X44, 12)))
p41, p44 = 65790, 66724                                       # printed 6.5790 and 6.6724 (four decimals)
log('printed minus exact: x_41: 6.5790 - exact = %s ; x_44: 6.6724 - exact = %s' % (sdec(p41 * 10 ** 8 - X41, 12), sdec(p44 * 10 ** 8 - X44, 12)))
def first_diff2(printed_n, pdec, v, vdec):
    ps = dec(printed_n, pdec).split('.')[1]; vs = dec(v, vdec).split('.')[1]
    for i, (a, b) in enumerate(zip(ps, vs), 1):
        if a != b: return i, a, b, ps, vs[:pdec + 3]
    return None
log('first decimal place where the print and the exact value differ (place, print digit, exact digit, printed decimals, exact decimals): x_41: %s ; x_44: %s' % (first_diff2(p41, 4, X41, 12), first_diff2(p44, 4, X44, 12)))
def lnint(n, KK):                                             # ln n * 10^KK for an integer n >= 2: ln n = k ln 2 + 2 atanh((n - 2^k)/(n + 2^k))
    k = n.bit_length() - 1
    return k * LN2s if n == (1 << k) else 2 * atanh_frac(n - (1 << k), n + (1 << k), KK) + k * LN2s
X102 = lnint(102, KK) * 10 ** 12 // LN2s
log('log 102 / log 2 = %s ; its first four decimals %s the printed 6.6724 (102 is not prime; 103 is)' % (dec(X102, 12), 'equal' if dec(X102, 12)[:6] == '6.6724' else 'do not equal'))
cand_ = [(p_, a_, lnint(p_, KK) * 10 ** 12 // (2 * atanh_frac(1, 2 * a_ + 1, KK))) for p_ in range(2, 398) if all(p_ % q_ for q_ in range(2, math.isqrt(p_) + 1)) for a_ in range(1, 61)]
near41 = [(p_, a_, dec(v_, 12)) for p_, a_, v_ in cand_ if 65785 * 10 ** 8 <= v_ < 65795 * 10 ** 8]
near44 = [(p_, a_, dec(v_, 12)) for p_, a_, v_ in cand_ if 66719 * 10 ** 8 <= v_ < 66729 * 10 ** 8]
log('candidates (p <= 397, a <= 60: %d) with exact x = log p / log((a+1)/a) in [6.5785, 6.5795): %s ; in [6.6719, 6.6729): %s' % (len(cand_), near41, near44))

# ---------------- the table of rows (readings are mine, from the saved page images)
pages = {int(r['leaf']): r for r in csv.DictReader(open(SRC, encoding='utf-8'))}
def hashof(leaf): return pages[leaf]['sha256_of_jp2']
ROWS = [
 ('R06-0107', 'paper 6 section 11, first approximation to pi', 34, 69, '(19/16) sqrt(7) = 3.14180...', '3.14180... (the digit 0 is in the print)', 'exact value 3.1418292...; shares "3.141" with pi', 'print', 'the web copy reproduces the print: the digit slip is in the 1927 volume\'s text (the 1914 journal original was not consulted)'),
 ('R06-0111', 'paper 6 section 12, last approximation (p. 35 is missing from the PR-21 OCR)', 35, 70, '(9^2 + 19^2/22)^(1/4) = 3.14159265262...', '3.14159265262... (as the web copy)', 'exact value 3.1415926525826...; pi = 3.1415926535897...', 'print', 'print and web copy agree; the printed last digits (262) are not the digits of the value (258)'),
 ('R18-0074', 'paper 18 eq (34), the derivative of Q^m R^n', 143, 178, 'last coefficient n/3', 'n/3 (printed: m/3 Q^(m-1) R^(n+1) + n/3 Q^(m+2) R^(n-1))', 'holds with n/2 for all six (m,n) tested to x^30; fails with n/3', 'print', 'PR-21 reconstructs n/2 (its note on P18-R066); the print itself has n/3'),
 ('R18-0277', 'paper 18 eq (133), first terms of the odd Lambert series', 158, 193, 'no minus sign between the first two odd terms', '+2(1^(s-1) q/(1-q) - 3^(s-1) q^3/(1-q^3) + 5^(s-1) q^5/(1-q^5) - ...): the minus is in the print', 'alternating signs follow his (130)-(132) pattern', 'copy', 'the web copy dropped a minus sign'),
 ('R18-0299 line 6', 'paper 18 Table VI, line for f_22', 159, 194, '50521 f_22 = 1103272 f^20(-q) f^2(q^2) - 821888 f^26(q^2)/f^4(-q)', 'the same digits 1103272 and 821888', 'PR-21 P18-R172 reports False as printed; the first coefficient with 2^11 in place of 2^13 would be 22*50521 - (2^11-2) = 1109416 (the exact first coefficient under the halving of line 4: 256 for 512)', 'print', 'print and web copy agree; the difference from exact data is in the 1927 volume'),
 ('R18-0343', 'paper 18 eq (162), Dirichlet series of e_16(n)', 162, 197, 'e_16(1)/(1+2^(3-s)) prod_p 1/(1+2 c_p p^-s + p^(7-2s))', 'identical, "p being an odd prime and c_p^2 <= p^7"', 'exact factor at 2 is (1+2^(4-s))/(1+2^(3-s)) (computed above from e_16(2^k)/e_16(1) = -(-8)^k, k = 1..6)', 'print', 'the web copy reproduces the print; the missing numerator 1+2^(4-s) is in the 1927 volume'),
 ('R29-0001', 'paper 29, Rogers\' G(x)', 231, 266, 'G(x) = 1 + 1/(1-x) + x^4/((1-x)(1-x^2)) + ...', '1 + 1/(1-x) + ... (numerator 1 printed)', 'Rogers-Ramanujan sum holds with x/(1-x); with 1/(1-x) the constant term is 2 (checked above to x^40)', 'print', 'PR-21 reads x/(1-x) "garbled, standard reading": the print itself shows 1'),
 ('R30-0044', 'paper 30 section 2, the P-Q-R line', 235, 270, '... = P^2 - 2PQ + R + 7J', '= P^3 - 2PQ + R + 7J', 'weights: P^3 - 2PQ + R is homogeneous of weight 6, P^2 - 2PQ + R is not', 'copy', 'PR-21 P30-R24 reads P^3 too: the web copy dropped the exponent'),
 ('R30-0058', 'paper 30 eq (4.4)', 236, 271, '... n^2 sigma_3, n^3 sigma_5 ...', '5 n sigma_7 - 3 n^2 sigma_5 - 3 n^3 sigma_3 + n^4 sigma_1 (and (4.6) is consistent with this order)', 'the pairing n^2 sigma_5, n^3 sigma_3 is the one the print shows and the one weights/ (4.6) require', 'copy', 'PR-21 P30-R30 reads n^2 sigma_5, n^3 sigma_3 as well: the web copy swapped the two subscripts'),
 ('R15-0548 (x_41)', 'paper 15 table of x_k (printed pp.115-117), entry 41: pi_41 = 2', 117, 152, 'x_41 = log 2 / log(10/9) = 6.5790...', '6.5790... (page image of printed p.117, leaf 152)', 'exact value %s (integer series, section above); first differing decimal place %s' % (dec(X41, 6), first_diff2(p41, 4, X41, 12)[0]), 'print', 'web copy = print; the other 48 of 50 entries equal their exact values to the printed digits (D4 log, A6); the 1915 journal original (Proc. LMS 14) was not read on its page image (its archive OCR text has no hit for 6.5790 or 6.6724)'),
 ('R15-0548 (x_44)', 'paper 15 table of x_k (printed pp.115-117), entry 44: pi_44 = 103', 117, 152, 'x_44 = log 103 / log 2 = 6.6724...', '6.6724... (page image of printed p.117, leaf 152)', 'exact value %s (integer series, section above); first differing decimal place %s; the printed four decimals are the first four decimals of log 102 / log 2 = %s' % (dec(X44, 6), first_diff2(p44, 4, X44, 12)[0], dec(X102, 6)), 'print', 'web copy = print; the printed prime 103 and ratio are the right ones (D4 A6: 50 of 50), the four decimals are those of 102 in place of 103 (Claude\'s reading of the coincidence: arithmetic fact, cause not known)'),
]
cols = ['id', 'where', 'page_1927', 'leaf', 'jp2_sha256_of_the_page_image', 'web_copy_shows', 'print_shows', 'exact_check_(see_log)', 'verdict', 'note']
with open(OUT_CSV, 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(cols)
    for rid, where, page, leaf, copy, prn, ex, verdict, note in ROWS:
        w.writerow([rid, where, page, leaf, hashof(leaf), copy, prn, ex, verdict, note])
log('verdicts: %s' % dict(collections.Counter(r[7] for r in ROWS)))
open(OUT_LOG, 'w', encoding='utf-8').write('\n'.join(LOG) + '\n')
print('\n'.join(LOG))
