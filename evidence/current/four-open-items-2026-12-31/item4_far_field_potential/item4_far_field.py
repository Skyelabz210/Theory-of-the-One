"""Item 4: the pointwise potential far from the boundary (the open T1b node of the cone-lift record, section 26.2, and node H4 of 32.7).

Setting (the record's, section 32.5): a unit source with the uniform background on a torus N1 x N2 x N3, L G = delta_0 - 1/V, sum G = 0,
L = sum over the three directions of (2 - step - step back). G(x) = (1/V) sum_{k != 0} prod cos(2 pi k_i x_i / N_i) / lambda(k),
lambda(k) = sum_i (2 - 2 cos(2 pi k_i / N_i)). Every cosine is enclosed between two integers over 2^PREC (pi by Machin's formula,
cosine by its alternating series, every rounding outward), so each printed number is a proved two-sided bound. No floating point.

Growing the torus is the way to go far from the boundary: on the axis, the point pull F(r) = G(r) - G(r+1) is read at r = 1..16 on cubes of
side 32, 64, 128, 256, and on the record's star torus 36 x 37 x 73 as the oracle check of this code.
Run: python3 -I item4_far_field.py
"""
import hashlib, sys, time
OUT = []
def P(*a):
    s = ' '.join(str(x) for x in a); OUT.append(s); print(s); sys.stdout.flush()

PREREG = """PREREGISTERED (31 Dec 2026). Item 4 of his four: the pull at a point far from the boundary.
Q0 (oracle fidelity): on 36 x 37 x 73 this code's enclosures of the axis pull along 36 at r = 3..8 contain the record's printed values
   (section 32.5: 0.007228418, 0.004151508, 0.002691283, 0.001879980, 0.001378081, 0.001042993, to the printed digits).
Q1 (the T1b claim restated where it can be read): N(r) = r(r+1)(G(r) - G(r+1)) on the axis, r = 1..6, on cubes of side 32, 64, 128, 256.
   T1b predicted that moving the boundary out shrinks the spread of N over r = 2..5. Claude's reading of why it failed: the spread at
   r = 2..5 is the lattice's own, not the boundary's. Prediction: as the side grows, N(r) converges to a limit whose spread over r = 2..5 is NOT 0,
   and the limit matches the lattice expansion G(r,0,0) = 1/(4 pi r) + 1/(16 pi r^3) + O(r^-5) (the axis case of
   1/(4 pi |x|) + (5 (x^4+y^4+z^4)/|x|^4 - 3)/(32 pi |x|^3)) to within 2 per cent of N at r = 4..6.
Q2 (inverse square at a point, far from the boundary): on the cube of side 256, 4 pi (r + 1/2)^2 F(r) lies within 0.98..1.03 for r = 6..16,
   and the lattice-corrected form (using the same expansion) brings it to within 0.995..1.005 at r = 8..16.
Q3 (the boundary's share): at fixed r = 8, the change in F from side 128 to side 256 is smaller than the change from 64 to 128 (the
   boundary's effect falls as the side grows).
A claim that fails is listed; the run continues."""
P(PREREG); P('sha256 of preregistration:', hashlib.sha256(PREREG.encode()).hexdigest()); P()

PREC = 160
ONE = 1 << PREC

def arctan_inv(x, prec):
    """enclosure of arctan(1/x) * 2^prec for integer x > 1, by the alternating series with outward rounding."""
    lo = hi = 0
    x2 = x * x
    n = 0
    # term_n = 1/((2n+1) x^(2n+1)), scaled
    pw = x
    terms = []
    while True:
        t_hi = -((-(1 << prec)) // ((2 * n + 1) * pw))   # ceil
        t_lo = (1 << prec) // ((2 * n + 1) * pw)          # floor
        if t_lo == 0: break
        terms.append((t_lo, t_hi, n))
        pw *= x2; n += 1
    for t_lo, t_hi, k in terms:
        if k % 2 == 0: lo += t_lo; hi += t_hi
        else: lo -= t_hi; hi -= t_lo
    # remaining tail of an alternating decreasing series is bounded by the next term (< 1 unit): widen by 1
    return lo - 1, hi + 1

def pi_enclosure(prec):
    a5 = arctan_inv(5, prec + 8); a239 = arctan_inv(239, prec + 8)
    lo = 16 * a5[0] - 4 * a239[1]; hi = 16 * a5[1] - 4 * a239[0]
    return lo >> 8, -((-hi) >> 8)

PI = pi_enclosure(PREC + 20)   # scaled by 2^(PREC+20)
SH = PREC + 20

def cos_enclosure(m, Nn):
    """enclosure of cos(2 pi m / N) * 2^PREC, for 0 <= m < N."""
    m %= Nn
    neg = False
    if 2 * m > Nn: m = Nn - m          # cos symmetric
    # theta = 2 pi m / N in [0, pi]; compute cos on [0, pi/2] directly, use cos(pi - t) = -cos t above
    if 4 * m > Nn:
        m2 = Nn - 2 * m                 # theta = pi - 2 pi m / N ... use cos(theta) = -cos(pi - theta); pi - theta = pi (N - 2m)/N
        neg = True
        num, den = m2, Nn               # angle = pi * m2 / N
    else:
        num, den = 2 * m, Nn            # angle = pi * 2m / N
    # angle enclosure scaled by 2^SH
    alo = (PI[0] * num) // den; ahi = -((-(PI[1] * num)) // den)
    def cos_at(a, upper):
        # cos(a) with a scaled by 2^SH, a in [0, pi/2 + tiny]; Taylor with outward rounding; tail bounded by next term
        S = 1 << SH; term = 1 << SH; n = 0; res = S
        a2 = (a * a) >> SH
        while True:
            n += 1
            term = (term * a2) >> SH
            term = term // ((2 * n - 1) * (2 * n))
            if term == 0: break
            res += -term if n % 2 else term
        # rounding errors: each step floor-rounded; total error below 4n units; widen
        return res + (4 * n + 4 if upper else -(4 * n + 4))
    # cos decreasing on [0, pi/2]: lower bound at ahi, upper bound at alo
    c_lo = cos_at(ahi, False); c_hi = cos_at(alo, True)
    if neg: c_lo, c_hi = -c_hi, -c_lo
    sh = SH - PREC
    return c_lo >> sh, -((-c_hi) >> sh)

def axis_potential(Ns, rmax, axis=0):
    """enclosures of G(r e_axis) for r = 0..rmax+1 on the torus with sides Ns (background form), scaled by 2^PREC."""
    N1 = Ns[axis]; others = [Ns[i] for i in range(3) if i != axis]
    V = Ns[0] * Ns[1] * Ns[2]
    cos1 = [cos_enclosure(m, N1) for m in range(N1)]
    c_other = []
    for Nn in others:
        cs = [cos_enclosure(m, Nn) for m in range(Nn)]
        c_other.append([(2 * ONE - 2 * hi, 2 * ONE - 2 * lo) for lo, hi in cs])   # 2 - 2cos, interval
    lam1 = [(2 * ONE - 2 * hi, 2 * ONE - 2 * lo) for lo, hi in cos1]
    # pair sums of the other two directions, with multiplicity (both tables are symmetric m <-> N - m)
    pairs = {}
    for i2 in range(others[0] // 2 + 1):
        m2 = 1 if (i2 == 0 or 2 * i2 == others[0]) else 2
        for i3 in range(others[1] // 2 + 1):
            m3 = 1 if (i3 == 0 or 2 * i3 == others[1]) else 2
            lo = c_other[0][i2][0] + c_other[1][i3][0]; hi = c_other[0][i2][1] + c_other[1][i3][1]
            pairs[(i2, i3)] = (lo, hi, m2 * m3)
    plist0 = [v for k, v in pairs.items() if k != (0, 0)]   # at k1 = 0 the mode k = 0 is left out (the background form)
    plist = list(pairs.values())
    W = []
    for k1 in range(N1 // 2 + 1):
        l1lo, l1hi = lam1[k1]
        wlo = whi = 0
        for lo, hi, mult in (plist0 if k1 == 0 else plist):
            slo = l1lo + lo; shi = l1hi + hi
            if slo <= 0:
                raise RuntimeError('an eigenvalue enclosure touches 0')
            wlo += mult * ((ONE * ONE) // shi); whi += mult * (-((-(ONE * ONE)) // slo))
        W.append((wlo, whi))
    G = []
    for r in range(rmax + 2):
        glo = ghi = 0
        for k1 in range(N1):
            kk = k1 if 2 * k1 <= N1 else N1 - k1
            clo, chi = cos1[(k1 * r) % N1]
            wlo, whi = W[kk]
            prods = [clo * wlo, clo * whi, chi * wlo, chi * whi]
            glo += min(prods); ghi += max(prods)
        G.append((glo // (V * ONE), -((-ghi) // (V * ONE))))
    return G

def fmt(iv, digits=9):
    lo, hi = iv
    s = 10 ** digits
    return '[%s, %s]' % (fixed(lo, s), fixed(hi, s))
def fixed(x, s):
    neg = x < 0; x = abs(x)
    v = (x * s) >> PREC
    t = '%d.%0*d' % (v // s, len(str(s)) - 1, v % s)
    return ('-' if neg else '') + t

# ---- Q0 oracle ----
t0 = time.time()
Gs = axis_potential((36, 37, 73), 9, axis=0)
rec = ['0.007228418', '0.004151508', '0.002691283', '0.001879980', '0.001378081', '0.001042993']
P('== Q0 the record\'s star torus 36 x 37 x 73, pull along the 36 axis (%d s) ==' % (time.time() - t0))
ok = True
for i, r in enumerate(range(3, 9)):
    F = (Gs[r][0] - Gs[r + 1][1], Gs[r][1] - Gs[r + 1][0])
    # the record prints 9 digits truncated or rounded; check the interval meets [val, val + 1e-9]
    v = int(rec[i].replace('0.', '').lstrip('0') or '0')
    lo9 = (F[0] * 10 ** 9) >> PREC; hi9 = (F[1] * 10 ** 9) >> PREC
    inside = lo9 - 1 <= v <= hi9 + 1
    ok &= inside
    P('  r = %d: enclosure %s ; record %s ; consistent %s' % (r, fmt(F, 12), rec[i], inside))
P('Q0 passed:', ok)

# ---- growing cubes ----
import math
results = {}
for Nside in (32, 64, 128, 256, 512, 1024):
    t0 = time.time()
    rmax = {32: 12, 64: 16, 128: 16, 256: 16, 512: 32, 1024: 64}[Nside]
    Gc = axis_potential((Nside, Nside, Nside), rmax, axis=0)
    results[Nside] = Gc
    P(); P('== cube of side %d (%d s) ==' % (Nside, time.time() - t0))
    for r in range(1, rmax + 1):
        if r > 16 and r % 8: continue
        F = (Gc[r][0] - Gc[r + 1][1], Gc[r][1] - Gc[r + 1][0])
        P('  r = %2d: G(r) %s ; F(r) %s' % (r, fmt(Gc[r], 10), fmt(F, 12)))

# ---------------- analysis of Q1..Q3 (exact rationals; pi as its proved enclosure) ----------------
from fractions import Fraction as Fr
pl, ph = Fr(PI[0], 1 << SH), Fr(PI[1], 1 << SH)
def Fenc(G, r): return (Fr(G[r][0] - G[r + 1][1], ONE), Fr(G[r][1] - G[r + 1][0], ONE))
def mul_iv(a, b):
    c = [a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1]]; return (min(c), max(c))
def g_lat(r, pi):   # the lattice expansion on the axis, to order r^-3
    return 1 / (4 * pi * r) + 1 / (16 * pi * r ** 3)
def Fpred(r, V, pi):  # Z^3 expansion plus the background's pull -(2r+1)/(6V)
    return g_lat(Fr(r), pi) - g_lat(Fr(r + 1), pi) - Fr(2 * r + 1, 6 * V)
def dec(x, n=6):
    s = 10 ** n; v = x * s; q = v.numerator // v.denominator
    return ('-' if q < 0 else '') + '%d.%0*d' % (abs(q) // s, n, abs(q) % s)
P(); P('== analysis ==')
spreads = {}
for Nside, Gc in results.items():
    V = Nside ** 3
    Ns = []
    for r in range(1, 7):
        F = Fenc(Gc, r); Ns.append((r * (r + 1) * F[0], r * (r + 1) * F[1]))
    sp = (max(n[0] for n in Ns[1:5]) - min(n[1] for n in Ns[1:5]), max(n[1] for n in Ns[1:5]) - min(n[0] for n in Ns[1:5]))
    spreads[Nside] = sp
    P('side %4d: N(r) = r(r+1)F(r), r = 1..6 (lower ends, 6 decimals): %s ; spread over r = 2..5 in [%s, %s]' % (Nside, [dec(n[0]) for n in Ns], dec(sp[0]), dec(sp[1])))
# Z^3 expansion values of N(r)
Nz = [r * (r + 1) * (g_lat(Fr(r), pl) - g_lat(Fr(r + 1), pl)) for r in range(1, 7)]
spz = max(Nz[1:5]) - min(Nz[1:5])
P('lattice expansion (Z^3, to order r^-3; pi at its lower end): N(r) = %s ; spread over r = 2..5 = %s ; 1/(4 pi) = %s' % ([dec(x) for x in Nz], dec(spz), dec(1 / (4 * pl))))
big = max(results)
rel = [(r, (r * (r + 1) * Fenc(results[big], r)[0]) / Nz[r - 1]) for r in range(1, 7)]
P('Q1: side %d against the expansion, N(r)/N_pred(r): %s' % (big, [(r, dec(x, 5)) for r, x in rel]))
q1 = spreads[big][0] > 0 and all(abs(x - 1) < Fr(2, 100) for r, x in rel if r >= 4)
P('Q1 (limit spread not 0; within 2 per cent at r = 4..6):', q1, '; spreads by side (lower ends):', [(k, dec(v[0])) for k, v in sorted(spreads.items())])
# Q2 inverse square at a point on the largest cubes
for Nside in (256, 1024):
    if Nside not in results: continue
    Gc = results[Nside]; V = Nside ** 3
    rows = []; ok2 = True; ok2c = True
    rmax = 16 if Nside == 256 else 64
    for r in list(range(4, 17)) + ([24, 32, 40, 48, 56, 64] if Nside == 1024 else []):
        F = Fenc(Gc, r)
        isq = mul_iv((4 * pl * (Fr(2 * r + 1, 2)) ** 2, 4 * ph * (Fr(2 * r + 1, 2)) ** 2), F)
        fp = Fpred(r, V, pl)
        ratio = (F[0] / Fpred(r, V, ph) if False else F[0] / fp)
        rows.append((r, dec(isq[0], 5), dec(ratio, 6)))
        if 6 <= r <= 16 and not (Fr(98, 100) <= isq[0] and isq[1] <= Fr(103, 100)): ok2 = False
        if 8 <= r <= 16 and not (Fr(995, 1000) <= ratio <= Fr(1005, 1000)): ok2c = False
    P('side %d: (r, 4 pi (r+1/2)^2 F(r) lower end, F / F_pred with the expansion and the background): %s' % (Nside, rows))
    if Nside == 256: P('Q2 band 0.98..1.03 at r = 6..16:', ok2, '; corrected within 0.995..1.005 at r = 8..16:', ok2c)
d1 = Fenc(results[128], 8)[0] - Fenc(results[64], 8)[0]; d2 = Fenc(results[256], 8)[0] - Fenc(results[128], 8)[0]
P('Q3 change of F(8): side 64 -> 128: %s ; 128 -> 256: %s ; background prediction -(17/6)(1/V): %s and %s ; smaller: %s'
  % (dec(d1, 12), dec(d2, 12), dec(Fr(17, 6) * (Fr(1, 64 ** 3) - Fr(1, 128 ** 3)), 12), dec(Fr(17, 6) * (Fr(1, 128 ** 3) - Fr(1, 256 ** 3)), 12), abs(d2) < abs(d1)))
P(); P('sha256 of this output (all lines above):', hashlib.sha256('\n'.join(OUT).encode()).hexdigest())

# the analysis of Q1..Q3 with the lattice expansion is done in item4_analysis (exact rational comparisons on the printed enclosures);
# here the enclosures are saved as integers for it
import json
with open('item4_enclosures.json', 'w') as f:
    json.dump({'PREC': PREC, 'star_36_37_73_axis36': Gs, 'cubes': {str(k): v for k, v in results.items()}}, f)
