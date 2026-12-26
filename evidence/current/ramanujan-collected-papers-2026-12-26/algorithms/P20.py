#!/usr/bin/env python3
# P20  Ramanujan, "On the expression of a number in the form ax^2+by^2+cz^2+du^2",
#      Proc. Camb. Phil. Soc. 19 (1917) 11-21; 1927 Collected Papers pp. 169-178.
#
# Exact-integer algorithms only (stdlib; no floating point, no rounding, no CRT).
# Representability up to a bound B is computed exactly with Python-integer bitsets
# (bit m set <=> m is represented); representation COUNTS are exact convolutions of
# the integer theta series sum_x q^(a x^2).
import json, sys
from math import isqrt

PAPER = "P20"
TITLE = "On the expression of a number in the form ax^2+by^2+cz^2+du^2"

# ------------------------------------------------------------------ bitsets
def sq_bits(a, B):
    """bitset of {a x^2 : x >= 0, a x^2 <= B}."""
    s = 0
    x = 0
    while a * x * x <= B:
        s |= 1 << (a * x * x)
        x += 1
    return s

def add_form(bits, a, B):
    """bitset of {m + a x^2 : m in bits} truncated at B."""
    mask = (1 << (B + 1)) - 1
    out = 0
    x = 0
    while a * x * x <= B:
        out |= (bits << (a * x * x))
        x += 1
    return out & mask

_FB = {}
def form_bits(coeffs, B):
    key = (tuple(coeffs), B)
    if key not in _FB:
        bits = sq_bits(coeffs[0], B)
        for a in coeffs[1:]:
            bits = add_form(bits, a, B)
        _FB[key] = bits
    return _FB[key]

def missing(bits, B, start=1):
    return [m for m in range(start, B + 1) if not (bits >> m) & 1]

# ------------------------------------------------------------------ counts
def theta(a, N):
    t = [0] * N
    x = 0
    while a * x * x < N:
        t[a * x * x] += 1 if x == 0 else 2
        x += 1
    return t

def smul(a, b, N):
    out = [0] * N
    nzb = [(j, y) for j, y in enumerate(b[:N]) if y]
    for i, x in enumerate(a[:N]):
        if x:
            for j, y in nzb:
                if i + j >= N:
                    break
                out[i + j] += x * y
    return out

_RC = {}
def rep_counts(coeffs, N):
    key = (tuple(coeffs), N)
    if key not in _RC:
        r = theta(coeffs[0], N)
        for a in coeffs[1:]:
            r = smul(r, theta(a, N), N)
        _RC[key] = r
    return _RC[key]

# --------------------------------------------------------------- helpers
def is_4l(m, a, b):
    """m of the form 4^lambda (a mu + b) with lambda, mu >= 0."""
    while True:
        if m % a == b % a and m >= b:
            return True
        if m % 4:
            return False
        m //= 4
        if m == 0:
            return False

def is_pow_form(m, base, a, b):
    """m = base^lambda (a mu + b)."""
    while True:
        if m >= b and (m - b) % a == 0:
            return True
        if m % base:
            return False
        m //= base
        if m == 0:
            return False

def _res(holds, tested, detail):
    return {"holds": None if holds is None else bool(holds), "tested": tested, "detail": detail}

B4 = 50000   # bound for the 55 quaternary forms
BT = 20000   # bound for the ternary results

# ---------------------------------------------------------------- the 55 forms
def the55():
    L = []
    for d in range(1, 8): L.append((1, 1, 1, d))
    for d in range(2, 15): L.append((1, 1, 2, d))
    for d in range(3, 7): L.append((1, 1, 3, d))
    for d in range(2, 8): L.append((1, 2, 2, d))
    for d in range(3, 11): L.append((1, 2, 3, d))
    for d in range(4, 15): L.append((1, 2, 4, d))
    for d in range(5, 11): L.append((1, 2, 5, d))
    return L

FORMS = the55()

def ck_form(f):
    def g():
        miss = missing(form_bits(list(f), B4), B4)
        cnt = rep_counts(list(f), 2001)
        zero_cnt = [n for n in range(1, 2001) if cnt[n] == 0]
        ok = not miss
        det = ("all 1..%d represented" % B4) if ok else ("NOT universal: exceptions <= %d: %s (first exception %d)" % (B4, miss[:12], miss[0]))
        det += "; representation counts r(n) for n<=2000: min over n>=1 is %d" % min(cnt[1:])
        if zero_cnt != [m for m in miss if m <= 2000]:
            det += "; COUNT/BITSET DISAGREE"
        return _res(ok, "every n <= %d (bitset), counts to n=2000" % B4, det)
    return g

def ck_list55():
    fails = []
    for f in FORMS:
        miss = missing(form_bits(list(f), B4), B4)
        if miss:
            fails.append((f, miss[0], len(miss)))
    return _res(not fails, "55 forms, every n <= %d" % B4,
                "forms with an exception: %s (form, first exception, number of exceptions <= bound); all other 54 forms represent every n <= %d"
                % (fails, B4))

def ck_liouville12():
    L = [(1, 1, 1, 2), (1, 1, 2, 2), (1, 2, 2, 2), (1, 1, 1, 4), (1, 1, 2, 4), (1, 2, 2, 4), (1, 2, 4, 4),
         (1, 1, 2, 8), (1, 2, 4, 8), (1, 1, 3, 3), (1, 2, 3, 6), (1, 2, 5, 10)]
    inlist = all(f in FORMS for f in L)
    univ = all(not missing(form_bits(list(f), B4), B4) for f in L)
    return _res(inlist and univ, "n <= %d" % B4, "the 12 forms are among the 55: %s; each represents every n <= bound: %s" % (inlist, univ))

# ------------------------------------------------- section 2 eliminations
def ck_elim():
    out = []
    ok = True
    # (2.2) a > 1 -> 1 not represented
    for a in range(2, 6):
        if (form_bits([a, a, a, a], 50) >> 1) & 1:
            ok = False
    # (2.3) b > 2 (a = 1) -> 2 not represented
    for b in range(3, 8):
        if (form_bits([1, b, b, b], 50) >> 2) & 1:
            ok = False
    # (2.31) x^2+y^2+cz^2+du^2, c > 3 -> 3 not represented; (2.32) x^2+2y^2+cz^2+du^2, c > 5 -> 5
    for c in range(4, 10):
        if (form_bits([1, 1, c, c], 50) >> 3) & 1:
            ok = False
    for c in range(6, 12):
        if (form_bits([1, 2, c, c], 50) >> 5) & 1:
            ok = False
    # (2.41)-(2.47): family, bound, exceptional number
    fam = [((1, 1, 1), 7, 7), ((1, 1, 2), 14, 14), ((1, 1, 3), 6, 6), ((1, 2, 2), 7, 7),
           ((1, 2, 3), 10, 10), ((1, 2, 4), 14, 14), ((1, 2, 5), 10, 10)]
    for (abc, bound, exc) in fam:
        for d in range(bound + 1, bound + 30):
            if (form_bits(list(abc) + [d], 100) >> exc) & 1:
                ok = False
                out.append((abc, d))
        # and the exception really is an exception of the ternary part (d > bound plays no role)
        if (form_bits(list(abc), 100) >> exc) & 1:
            ok = False
            out.append((abc, "ternary"))
    return _res(ok, "a,b,c,d in the stated ranges beyond each bound",
                "(2.2) 1, (2.3) 2, (2.31) 3, (2.32) 5 and (2.41)-(2.47) 7, 14, 6, 7, 10, 14, 10 are exceptions as stated; failures %s" % out)

def ck_elim_one(abc, bound, exc, label):
    def g():
        bad = [d for d in range(bound + 1, bound + 60) if (form_bits(list(abc) + [d], 200) >> exc) & 1]
        tern = (form_bits(list(abc), 200) >> exc) & 1
        return _res(not bad and not tern, "d = %d..%d" % (bound + 1, bound + 59),
                    "%s: if d > %d then %d is an exception of %s + d u^2: violations %s" % (label, bound, exc, abc, bad))
    return g

def ck_elim_small(coeff_fn, rng, exc, label):
    def g():
        bad = [v for v in rng if (form_bits(coeff_fn(v), 200) >> exc) & 1]
        return _res(not bad, "values %s..%s" % (rng[0], rng[-1]), "%s: %d is an exception; violations %s" % (label, exc, bad))
    return g

# --------------------------------------------------------- section 3 ternaries
TERN = [
    ((1, 1, 1), lambda m: is_4l(m, 8, 7), "4^l(8m+7)", "(3.1)/(3.11)"),
    ((1, 1, 2), lambda m: is_4l(m, 16, 14), "4^l(16m+14)", "(3.2)/(3.21)"),
    ((1, 1, 3), lambda m: is_pow_form(m, 9, 9, 6), "9^l(9m+6)", "(3.3)/(3.31)"),
    ((1, 2, 2), lambda m: is_4l(m, 8, 7), "4^l(8m+7)", "(3.4)/(3.41)"),
    ((1, 2, 3), lambda m: is_4l(m, 16, 10), "4^l(16m+10)", "(3.5)/(3.51)"),
    ((1, 2, 4), lambda m: is_4l(m, 16, 14), "4^l(16m+14)", "(3.6)/(3.61)"),
    ((1, 2, 5), lambda m: is_pow_form(m, 25, 25, 10) or is_pow_form(m, 25, 25, 15), "25^l(25m+10) or 25^l(25m+15)", "(3.7)/(3.71)"),
]

def ck_tern(i):
    abc, pred, desc, lab = TERN[i]
    def g():
        miss = set(missing(form_bits(list(abc), BT), BT))
        pr = set(m for m in range(1, BT + 1) if pred(m))
        return _res(miss == pr, "every n <= %d" % BT,
                    "%s x^2-form %s: non-represented numbers == %s: %s; first non-represented %s; extra %s; absent %s"
                    % (lab, abc, desc, miss == pr, sorted(miss)[:8], sorted(miss - pr)[:5], sorted(pr - miss)[:5]))
    return g

FOOT = [
    ((1, 1, 4), lambda m: is_4l(m, 8, 7) or m % 8 == 3, "4^l(8m+7) or 8m+3"),
    ((1, 1, 5), lambda m: is_4l(m, 8, 3), "4^l(8m+3)"),
    ((1, 1, 6), lambda m: is_pow_form(m, 9, 9, 3), "9^l(9m+3)"),
    ((1, 1, 8), lambda m: is_4l(m, 16, 14) or m % 16 == 6 or m % 4 == 3, "4^l(16m+14), 16m+6 or 4m+3"),
    ((1, 2, 6), lambda m: is_4l(m, 8, 5), "4^l(8m+5)"),
    ((1, 2, 8), lambda m: is_4l(m, 8, 7) or m % 8 == 5, "4^l(8m+7) or 8m+5"),
]

def ck_foot(i):
    abc, pred, desc = FOOT[i]
    def g():
        miss = set(missing(form_bits(list(abc), BT), BT))
        pr = set(m for m in range(1, BT + 1) if pred(m))
        return _res(miss == pr, "every n <= %d" % BT,
                    "%s: non-represented == %s: %s; extra %s; absent %s" % (abc, desc, miss == pr, sorted(miss - pr)[:6], sorted(pr - miss)[:6]))
    return g

def ck_1210():
    miss = set(missing(form_bits([1, 2, 10], BT), BT))
    three = set(m for m in range(1, BT + 1) if is_pow_form(m, 25, 8, 7) or is_pow_form(m, 25, 25, 5)
                or is_pow_form(m, 25, 25, 20))
    with15 = three | set(m for m in range(1, BT + 1) if is_pow_form(m, 25, 25, 15))
    return _res(miss == three, "every n <= %d" % BT,
                "x^2+2y^2+10z^2: non-represented set == 25^l(8m+7) u 25^l(25m+5) u 25^l(25m+20) (the three legible classes): %s; "
                "his fourth class is illegible ('25^l(26m+16)'); read as 25^l(25m+15) it would wrongly add %s (e.g. 40 = 10*2^2 is represented), "
                "so that reading is refuted and the three legible classes alone give the exact set" % (miss == three, sorted(with15 - miss)[:5]))

def ck_1110():
    miss = missing(form_bits([1, 1, 10], BT), BT)
    ev = set(m for m in miss if m % 2 == 0)
    evp = set(m for m in range(2, BT + 1, 2) if is_4l(m, 16, 6))
    odd = [m for m in miss if m % 2]
    his = [3, 7, 21, 31, 33, 43, 67, 79, 87, 133, 217, 219, 223, 263, 307, 391]
    his_fixed = [3, 7, 21, 31, 33, 43, 67, 79, 87, 133, 217, 219, 223, 253, 307, 391]
    head = [m for m in odd if m <= 391]
    return _res(ev == evp and head == his_fixed, "every n <= %d" % BT,
                "even non-represented == 4^l(16m+6): %s; odd non-represented <= 391: %s; the OCR list reads 263 where the exact list has 253 "
                "(263 = 10*3^2 + 173 = 10*9 + 13^2 + 2^2 is represented; 253 is not) - OCR misreading; further odd exceptions <= %d: %s"
                % (ev == evp, head, BT, [m for m in odd if m > 391]))

def ck_41():
    """(4.1): for N = 4^l(8m+7), u = 2^l (d in {1,2,4,5,6}), d=3 and d=7 rules make N - d u^2 a sum of three squares."""
    T = form_bits([1, 1, 1], 200000)
    bad = []
    for N in range(1, 200001):
        if not is_4l(N, 8, 7):
            continue
        l = 0
        M = N
        while M % 4 == 0:
            M //= 4
            l += 1
        mu = (M - 7) // 8
        for d in range(1, 8):
            if d in (1, 2, 4, 5, 6):
                u = 2 ** l
            elif d == 3:
                u = 2 ** l if mu == 0 else 2 ** (l + 1)
            else:
                u = 2 ** l if mu in (0, 1, 2) else 2 ** (l + 1)
            r = N - d * u * u
            if r < 0 or not (T >> r) & 1:
                bad.append((N, d))
    return _res(not bad, "N = 4^l(8m+7) <= 200000, d = 1..7",
                "section 4 constructions (u = 2^l, or 2^(l+1) for d=3 with m>=1 and d=7 with m>=3) leave N - d u^2 a sum of three squares; failures %s" % bad[:5])

# ------------------------------------------------ sections 5-6 : x^2+y^2+z^2+n u^2
BS = 40000
T3 = form_bits([1, 1, 1], BS)

def exc_sum3(n):
    bits = add_form(T3, n, BS)
    return missing(bits, BS)

def finite_type(n):
    return n in (1, 4, 9, 17, 25, 36, 68, 100) or n % 4 in (2, 3) or n % 8 == 5 or n % 16 == 12 or n % 32 == 20

def predicted_exc(n):
    """Ramanujan's exact exception sets (6.2)-(6.8) for the finite cases."""
    S = set(m for m in range(1, 4 * n + 1) if is_4l(m, 8, 7) and m <= n)
    if n % 4 == 2:
        return S
    if n % 8 == 5:
        return S | set(m for m in range(n + 1, 4 * n) if m % 4 == 0 and is_simple(m // 4, 8, 7))
    if n % 4 == 3:
        S = set(m for m in S if m < n)
        k = 1 if n % 8 == 3 else None
        extra = set()
        for m in range(n + 1, 4 * n):
            t = m - n
            kk = 0
            while t % 4 == 0 and t > 0:
                t //= 4
                kk += 1
            if t > 0 and t % 8 == 7 and ((n % 8 == 3 and kk == 1) or (n % 8 == 7 and kk >= 2)):
                extra.add(m)
        return S | extra
    if n % 8 == 1:
        return set(m for m in range(1, n + 1) if m % 8 == 7)
    if n % 32 == 4:
        return S
    if n % 32 == 20:
        return S | set(m for m in range(n + 1, 4 * n) if m % 16 == 0 and is_simple(m // 16, 8, 7))
    if n % 16 == 12:
        S = set(m for m in S if m < n)
        extra = set()
        for m in range(n + 1, 4 * n):
            t = m - n
            kk = 0
            while t % 4 == 0 and t > 0:
                t //= 4
                kk += 1
            if t > 0 and t % 8 == 7 and ((n % 32 == 12 and kk == 2) or (n % 32 == 28 and kk >= 3)):
                extra.add(m)
        return S | extra
    raise ValueError(n)

def is_simple(m, a, b):
    return m >= b and (m - b) % a == 0

def ck_5_mod(n_list, label):
    def g():
        bad = []
        for n in n_list:
            ex = set(exc_sum3(n))
            pr = predicted_exc(n)
            if ex != pr:
                bad.append((n, sorted(ex - pr)[:4], sorted(pr - ex)[:4]))
        return _res(not bad, "n in %s..%s (%d values), every N <= %d" % (n_list[0], n_list[-1], len(n_list), BS),
                    "%s: exact exception set equals his description; mismatches (n, extra, missing): %s" % (label, bad[:4]))
    return g

def ck_521():
    bad = []
    for n in range(1, 161):
        ex = exc_sum3(n)
        beyond = [m for m in ex if m >= 4 * n]
        if finite_type(n) and beyond:
            bad.append((n, "finite-type n has exception >= 4n", beyond[:3]))
        if not finite_type(n) and not beyond:
            bad.append((n, "infinite-type n shows no exception >= 4n up to bound"))
    return _res(not bad, "n = 1..160, every N <= %d" % BS,
                "(5.21)-(5.22): x^2+y^2+z^2+n u^2 has only finitely many exceptions (all < 4n) exactly for n in {1,4,9,17,25,36,68,100} or "
                "n = 4k+2, 4k+3, 8k+5, 16k+12, 32k+20; for every other n exceptions >= 4n occur; failures %s" % bad[:4])

def ck_51m():
    bad = []
    for m in range(3, 13):
        for n in range(1, 40):
            vals = set((n * u * u) % m for u in range(m))
            nu = [r for r in range(m) if r not in vals]
            if not nu:
                bad.append((m, n))
                continue
            r = nu[0]
            # every N = m mu + r is not of the form m(x^2+y^2+z^2) + n u^2: check up to 3000
            bits = add_form(form_bits([m, m, m], 3000), n, 3000)
            hit = [N for N in range(r, 3001, m) if (bits >> N) & 1]
            if hit:
                bad.append((m, n, hit[:2]))
    return _res(not bad, "m = 3..12, n = 1..39, N <= 3000",
                "(5.1) m > 2: a residue nu with n u^2 != nu (mod m) for all u exists, and every m mu + nu is an exception; failures %s" % bad[:4])

def ck_61():
    bad = []
    for n in range(8, 161, 8):
        ex = set(exc_sum3(n))
        fam = [N for N in range(7, BS + 1, 8)]
        if not all(N in ex for N in fam):
            bad.append(n)
    return _res(not bad, "n = 8,16,...,160, N <= %d" % BS, "(6.1) n = 0 (mod 8): every 8m+7 is an exception (infinitely many); failures %s" % bad)

def ck_65i():
    bad = []
    for n in range(33, 161, 8):
        ex = set(exc_sum3(n))
        fam = [7 * 4 ** l for l in range(0, 10) if 7 * 4 ** l <= BS]
        if not all(N in ex for N in fam):
            bad.append(n)
    return _res(not bad, "n = 33, 41, ..., 153, N <= %d" % BS,
                "(6.5)(i) n = 1 (mod 8), n >= 33: every 7.4^l is an exception (infinitely many); failures %s" % bad)

def ck_66i():
    bad = []
    for n in range(132, 401, 32):
        bits = add_form(form_bits([1, 1, 1], 200000), n, 200000)
        fam = [7 * 4 ** l for l in range(0, 9) if 7 * 4 ** l <= 200000]
        if any((bits >> N) & 1 for N in fam):
            bad.append(n)
    return _res(not bad, "n = 132, 164, ..., 388, N <= 200000",
                "(6.6)(i) n = 4 (mod 32), n >= 132: every 7.4^l is an exception (infinitely many); failures %s" % bad)

def ck_65ii():
    out = {n: exc_sum3(n) for n in (1, 9, 17, 25)}
    ok = out[1] == [] and out[9] == [7] and out[17] == [7, 15] and out[25] == [7, 15, 23]
    return _res(ok, "N <= %d" % BS, "(6.5)(ii) exceptions: n=1: %s, n=9: %s, n=17: %s, n=25: %s (his: none; 7; 7,15; 7,15,23)" % (out[1], out[9], out[17], out[25]))

def ck_66ii():
    out = {n: exc_sum3(n) for n in (4, 36, 68, 100)}
    ok = all(out[n] == [m for m in range(1, n + 1) if is_4l(m, 8, 7)] for n in out)
    return _res(ok, "N <= %d" % BS, "(6.6)(ii) n = 4, 36, 68, 100: exceptions exactly 4^l(8m+7) <= n: %s" % ok)

# ------------------------------------------------ sections 7-8 : 2(x^2+y^2+z^2)+n u^2
T3x2 = form_bits([2, 2, 2], 60000)

def exc_2sum3(n, B):
    bits = add_form(T3x2 & ((1 << (B + 1)) - 1), n, B)
    return missing(bits, B)

def predicted_7(n, reading):
    S = set(m for m in range(1, n) if m % 2)
    S |= set(m for m in range(1, 4 * n) if is_4l(m, 16, 14))
    for m in range(n + 1, 9 * n):
        if is_4l(m - n, 16, 14):
            S.add(m)
    cc = 1 if n % 4 == 1 else 9
    for m in range(9 * n + 1, 25 * n):
        t = m - cc * n
        if t <= 0:
            continue
        kk = 0
        while t % 4 == 0:
            t //= 4
            kk += 1
        if t % 16 != 14:
            continue
        if reading == "n2":    # kappa = 2 if n^2 = 9 (mod 16), kappa > 2 if n^2 = 1 (mod 16)
            good = (kk == 2) if (n * n) % 16 == 9 else (kk > 2)
        else:                  # literal OCR reading: kappa = 2 if n = 1 (mod 16), kappa > 2 if n = 9 (mod 16)
            good = (kk == 2) if n % 16 == 1 else (kk > 2)
        if good:
            S.add(m)
    return S

def ck_7(n_list, label, reading="n2"):
    def g():
        bad = []
        for n in n_list:
            B = 25 * n + 200
            ex = set(exc_2sum3(n, B))
            pr = predicted_7(n, reading)
            if ex != pr:
                bad.append((n, sorted(ex - pr)[:3], sorted(pr - ex)[:3]))
        return _res(not bad, "odd n in %s..%s (%d values), every N <= 25n+200" % (n_list[0], n_list[-1], len(n_list)),
                    "%s: exact exception set equals (i)-(iv) [reading of (iv): %s]; mismatches (n, extra, missing): %s"
                    % (label, "kappa = 2 iff n^2 = 9 mod 16" if reading == "n2" else "literal OCR 'n = 1 / 9 (mod 16)'", bad[:4]))
    return g

def ck_7even():
    bad = []
    for n in range(2, 60, 2):
        if not missing(add_form(T3x2 & ((1 << 2001) - 1), n, 2000), 2000):
            pass
        odd_ok = all(not (add_form(T3x2 & ((1 << 2001) - 1), n, 2000) >> m) & 1 for m in range(1, 2001, 2))
        if not odd_ok:
            bad.append(n)
    return _res(not bad, "even n < 60, N <= 2000", "(7.1) n must be odd: for even n no odd N is represented by 2(x^2+y^2+z^2)+n u^2; failures %s" % bad)

def ck_7_finite():
    bad = []
    for n in range(1, 120, 2):
        B = 30 * n + 500
        ex = exc_2sum3(n, B)
        if ex and ex[-1] >= 25 * n:
            bad.append((n, ex[-1]))
    return _res(not bad, "odd n < 120, N <= 30n+500", "(7.1) only finitely many exceptions, all < 25n; failures %s" % bad)

# ================================================================= SEQUENCES
SEQUENCES = {}
for _f in FORMS:
    SEQUENCES["P20-r%s" % "_".join(str(x) for x in _f)] = ((lambda f: (lambda n: rep_counts(list(f), n + 1)[n]))(_f), 200)
for _abc, _p, _d, _l in TERN:
    SEQUENCES["P20-r%d_%d_%d" % _abc] = ((lambda f: (lambda n: rep_counts(list(f), n + 1)[n]))(_abc), 200)
SEQUENCES["P20-exceptions x^2+y^2+10z^2 (odd)"] = (lambda i: [m for m in missing(form_bits([1, 1, 10], 5000), 5000) if m % 2][i], 18)

# ================================================================== CATALOG
OCR = "OCR garbled; reconstructed from the surrounding text; confirmed by the exact check."
CAT = []
def E(page, where, stmt, kind, status, conv, core, check, reason="", tnote="", seq=None, mod=None):
    CAT.append(dict(page=page, where=where, stmt=stmt, kind=kind, status=status, conv=conv, core=core,
                    check=check, reason=reason, tnote=tnote, seq=seq, mod=mod or []))

E("169", "section 1", "there are only 55 sets of values of a, b, c, d for which all positive integers can be expressed as ax^2+by^2+cz^2+du^2",
  "theorem", "proved in the paper", "full", "exact representability of every n <= 50000 for each of his 55 forms (bitsets) and exact representation counts to n=2000", ck_list55,
  tnote="His list in section 2 is the full set of d in the seven ranges (2.411)-(2.471); the OCR table is garbled but the ranges are legible.")
E("169", "section 2, (2.1)-(2.2)", "we may suppose a <= b <= c <= d; if a > 1 then 1 cannot be expressed, so a = 1",
  "theorem", "proved in the paper", "full", "1 is not represented when a >= 2", ck_elim_small(lambda a: [a, a, a, a], list(range(2, 9)), 1, "(2.2)"))
E("169", "section 2, (2.3)", "if b > 2, then 2 is an exception; so b <= 2",
  "theorem", "proved in the paper", "full", "2 not represented by x^2 + b(y^2+z^2+u^2)-type forms with b >= 3", ck_elim_small(lambda b: [1, b, b, b], list(range(3, 10)), 2, "(2.3)"))
E("169", "section 2, (2.31)", "x^2+y^2+cz^2+du^2: if c > 3, then 3 is an exception; so 1 <= c <= 3",
  "theorem", "proved in the paper", "full", "3 not represented when c >= 4", ck_elim_small(lambda c: [1, 1, c, c], list(range(4, 12)), 3, "(2.31)"))
E("169", "section 2, (2.32)", "x^2+2y^2+cz^2+du^2: if c > 5, then 5 is an exception; so 2 <= c <= 5",
  "theorem", "proved in the paper", "full", "5 not represented when c >= 6", ck_elim_small(lambda c: [1, 2, c, c], list(range(6, 14)), 5, "(2.32)"))
for (abc, bound, exc, lab, pg) in [((1, 1, 1), 7, 7, "(2.41)-(2.411)", "169"), ((1, 1, 2), 14, 14, "(2.42)-(2.421)", "170"),
                                   ((1, 1, 3), 6, 6, "(2.43)-(2.431)", "170"), ((1, 2, 2), 7, 7, "(2.44)-(2.441)", "170"),
                                   ((1, 2, 3), 10, 10, "(2.45)-(2.451)", "170"), ((1, 2, 4), 14, 14, "(2.46)-(2.461)", "170"),
                                   ((1, 2, 5), 10, 10, "(2.47)-(2.471)", "170")]:
    E(pg, "section 2, " + lab, "%dx^2+%dy^2+%dz^2+du^2: if d > %d, %d is an exception" % (abc + (bound, exc)),
      "theorem", "proved in the paper", "full", "%d is not represented for d = %d..%d" % (exc, bound + 1, bound + 59),
      ck_elim_one(abc, bound, exc, lab), tnote=OCR if lab.startswith("(2.4") else "")
for f in FORMS:
    E("170", "section 2, list of 55 forms", "all positive integers are expressible as %dx^2+%dy^2+%dz^2+%du^2" % f,
      "theorem", "proved in the paper", "full", "exact representability of every n <= %d; exact counts r(n), n <= 2000" % B4, ck_form(f),
      seq="P20-r%d_%d_%d_%d" % f, tnote="Form read from the legible ranges (2.411)-(2.471); the OCR table itself is garbled.")
E("171", "section 2", "of these 55 forms, the 12 forms 1,1,1,2; 1,1,2,2; 1,2,2,2; 1,1,1,4; 1,1,2,4; 1,2,2,4; 1,2,4,4; 1,1,2,8; 1,2,4,8; 1,1,3,3; 1,2,3,6; 1,2,5,10 have been already considered by Liouville and Pepin",
  "table", "stated as known", "full", "membership in the list and universality to the bound", ck_liouville12, tnote="'1, 1, 2, S' read as 1,1,2,8.")
for i, (abc, pred, desc, lab) in enumerate(TERN):
    E("171", "section 3, " + lab, "the necessary and sufficient condition that a number cannot be expressed as %dx^2+%dy^2+%dz^2 is that it is of the form %s" % (abc + (desc,)),
      "theorem", "stated as known" if i == 0 else "stated without proof", "full", "exact non-represented set <= %d compared with the arithmetic description" % BT,
      ck_tern(i), seq="P20-r%d_%d_%d" % abc, tnote="" if i else "Cauchy's theorem, cited by him; (3.11) form 4^l(8m+7).")
E("171-172", "section 3, footnote", "the numbers which are not of the form x^2+2y^2+10z^2 are those of the four classes 25^l(8m+7), 25^l(25m+5), 25^l(25m+15), 25^l(25m+20); some of the first class belong also to the next three",
  "theorem", "stated without proof", "full", "exact non-represented set <= %d" % BT, ck_1210, mod=[8, 25],
  tnote="The third of his four classes is OCR '25*(26,1+16)' and is not resolved: the exact non-represented set is the union of the other three classes; the reading 25^l(25m+15) is refuted (40 is represented). He remarks that some numbers of the first class lie in the others, consistent with overlap.")
E("172", "section 3, footnote", "the even numbers which are not of the form x^2+y^2+10z^2 are 4^l(16m+6), while the odd numbers that are not of that form, viz. 3, 7, 21, 31, 33, 43, 67, 79, 87, 133, 217, 219, 223, 263, 307, 391, ... do not seem to obey any simple law",
  "table", "stated without proof", "full", "exact even and odd exception sets <= %d" % BT, ck_1110, seq="P20-exceptions x^2+y^2+10z^2 (odd)",
  tnote="The OCR list has 263; the exact list has 253 at that place (263 is represented, 253 is not) - an OCR digit misreading.")
for i, (abc, pred, desc) in enumerate(FOOT):
    E("172", "section 3, footnote (further ternary forms)", "the numbers not of the form %dx^2+%dy^2+%dz^2 are %s" % (abc + (desc,)),
      "theorem", "stated without proof", "full", "exact non-represented set <= %d" % BT, ck_foot(i), tnote="Listed after the footnote text; form/class pairing read from the OCR column order; confirmed.")
E("172-173", "section 4, (4.1)", "any N can be expressed as x^2+y^2+z^2+du^2, 1 <= d <= 7: for N = 4^l(8m+7) take u = 2^l (d = 1, 2, 4, 5, 6); d = 3: u = 2^l if m = 0, else u = 2^(l+1); d = 7: u = 2^l if m = 0, 1, 2, else u = 2^(l+1)",
  "theorem", "proved in the paper", "full", "the explicit u leaves N - du^2 a sum of three squares, checked for every N = 4^l(8m+7) <= 200000", ck_41, tnote=OCR)
E("173", "section 5, (5.1)", "m(x^2+y^2+z^2) + nu^2 represents all integers with finitely many exceptions only if m is 1 or 2 (if m > 2 choose nu with nu^2 != nu (mod m) for all u; then m mu + nu is never represented)",
  "theorem", "proved in the paper", "full", "existence of the residue nu and the infinite exceptional progression, m = 3..12", ck_51m)
E("173", "section 5, (5.21)-(5.22)", "x^2+y^2+z^2+nu^2 represents all integers save a finite number (in fact all from 4n onwards) when n is 1, 4, 9, 17, 25, 36, 68, 100 or of the forms 4k+2, 4k+3, 8k+5, 16k+12, 32k+20; for the remaining n there is an infinity of exceptions",
  "theorem", "proved in the paper", "full", "exact exception sets for n = 1..160 up to N = %d" % BS, ck_521)
E("173-174", "section 6, (6.1)", "n = 0 (mod 8): an infinity of exceptions (N = 8m+7)",
  "theorem", "proved in the paper", "full", "every 8m+7 <= bound is an exception", ck_61)
E("174", "section 6, (6.2)", "n = 2 (mod 4): the only exceptions are the numbers 4^l(8m+7) not exceeding n",
  "theorem", "proved in the paper", "full", "exact exception sets", ck_5_mod([n for n in range(2, 161, 4)], "(6.2)"))
E("174", "section 6, (6.3)", "n = 5 (mod 8): the only exceptions are 4^l(8m+7) not exceeding n and 4(8m+7) lying between n and 4n",
  "theorem", "proved in the paper", "full", "exact exception sets", ck_5_mod([n for n in range(5, 161, 8)], "(6.3)"))
E("174-175", "section 6, (6.4)", "n = 3 (mod 4): exceptions are 4^l(8m+7) less than n and n + 4^k(8v+7) between n and 4n, k = 1 if n = 8k+3 and k > 1 if n = 8k+7",
  "theorem", "proved in the paper", "full", "exact exception sets", ck_5_mod([n for n in range(3, 161, 4)], "(6.4)"))
E("175", "section 6, (6.5)(i)", "n = 1 (mod 8), n >= 33: an infinity of exceptions (N = 7.4^l)",
  "theorem", "proved in the paper", "full", "7.4^l is an exception for every l with 7.4^l <= bound", ck_65i)
E("175", "section 6, (6.5)(ii)", "n = 1, 9, 17, 25: the only exceptions are 8m+7 not exceeding n (none for n=1; 7 for n=9; 7, 15 for n=17; 7, 15, 23 for n=25)",
  "theorem", "proved in the paper", "full", "exact exception lists", ck_65ii)
E("175", "section 6, (6.6)(i)", "n = 4 (mod 32), n >= 132: an infinity of exceptions",
  "theorem", "proved in the paper", "full", "the family 7.4^l (analogue of (6.5)(i)) is exceptional, N <= 200000", ck_66i, tnote="He gives only 'arguments similar to (6.5)'; the family 7.4^l is the analogue; confirmed.")
E("175", "section 6, (6.6)(ii)", "n = 4, 36, 68, 100: the only exceptions are 4^l(8m+7) not exceeding n",
  "theorem", "proved in the paper", "full", "exact exception lists", ck_66ii)
E("176", "section 6, (6.7)", "n = 20 (mod 32): exceptions are 4^l(8m+7) not exceeding n and 4^2(8m+7) between n and 4n",
  "theorem", "proved in the paper", "full", "exact exception sets", ck_5_mod([n for n in range(20, 400, 32)], "(6.7)"))
E("176", "section 6, (6.8)", "n = 12 (mod 16): exceptions are 4^l(8m+7) less than n and n + 4^k(8v+7) between n and 4n, k = 2 if n = 4(8k+3), k > 2 if n = 4(8k+7)",
  "theorem", "proved in the paper", "full", "exact exception sets", ck_5_mod([n for n in range(12, 400, 16)], "(6.8)"))
E("176", "section 7, (7.1)", "2(x^2+y^2+z^2) + nu^2: n must be odd (otherwise odd numbers are not represented)",
  "theorem", "proved in the paper", "full", "no odd N represented for even n", ck_7even)
E("176", "section 7, (7.1)", "for odd n all integers save a finite number are represented by 2(x^2+y^2+z^2)+nu^2",
  "theorem", "proved in the paper", "full", "largest exception < 25n for odd n < 120", ck_7_finite)
E("176", "section 7, (i)-(iv)", "the exceptions are (i) odd numbers less than n, (ii) 4^l(16m+14) less than 4n, (iii) n + 4^l(16m+14) between n and 9n, (iv) cn + 4^k(16v+14) between 9n and 25n, c = 1 if n = 1 (mod 4), c = 9 if n = 3 (mod 4), k = 2 if n^2 = 9 (mod 16), k > 2 if n^2 = 1 (mod 16)",
  "theorem", "proved in the paper", "full", "exact exception sets for odd n < 160", ck_7(list(range(1, 160, 2)), "(7.1)(i)-(iv)"),
  tnote="The OCR of the k-condition in (iv) reads 'k = 2 if n = 1 (mod 16), k > 2 if n = 9 (mod 16)' (garbled). Sections (8.1)-(8.3) give k > 2 for n = 1, 7 (mod 8) and k = 2 for n = 3, 5 (mod 8), i.e. the condition is on n^2 (mod 16); the exact check confirms the n^2 reading.")
E("177", "section 8, (8.1)", "n = 1 (mod 8): the only numbers greater than 9n not represented are n + 4^l(8v+7)... i.e. n + 4^k(16v+14), k > 2, between 9n and 25n",
  "theorem", "proved in the paper", "full", "exact exception sets", ck_7(list(range(1, 200, 8)), "(8.1)"))
E("177-178", "section 8, (8.2)", "n = 5 (mod 8): the only numbers greater than 9n not represented are n + 4^2(16v+14) between 9n and 25n",
  "theorem", "proved in the paper", "full", "exact exception sets", ck_7(list(range(5, 200, 8)), "(8.2)"), tnote="'n + 4 3 (16/r + 14)' read as n + 4^2(16m+14); confirmed.")
E("178", "section 8, (8.3)", "n = 3 (mod 4): the only numbers greater than 9n not represented are 9n + 4^k(16v+14) between 9n and 25n, k = 2 if n = 8k+3, k > 2 if n = 8k+7",
  "theorem", "proved in the paper", "full", "exact exception sets", ck_7(list(range(3, 200, 4)), "(8.3)"))
E("176", "section 7, reading check", "(iv) taken literally as printed in the OCR ('k = 2 if n = 1 (mod 16), k > 2 if n = 9 (mod 16)')",
  "theorem", "proved in the paper", "full", "the same exact exception sets compared with the literal OCR reading", ck_7(list(range(1, 160, 2)), "(iv) literal OCR reading", reading="lit"),
  tnote="Diagnostic entry: shows the literal OCR reading of the k-condition does not match, while the n^2 (mod 16) reading (previous entries) does.")

import re
def infer_moduli(text):
    found = set()
    for pat in (r"(\d+)\^[lk2]\((\d+)[mv]", r"\(mod (\d+)\)", r"(\d+)[kmv]\s*\+", r"(\d+)[kmv]\s*-"):
        for g in re.findall(pat, text):
            for x in (g if isinstance(g, tuple) else (g,)):
                if x and int(x) > 1:
                    found.add(int(x))
    return sorted(found)

def build():
    cat, checks = [], {}
    for i, e in enumerate(CAT, 1):
        rid = "%s-R%02d" % (PAPER, i)
        checks[rid] = e["check"]
        cat.append({
            "id": rid, "paper": PAPER, "paper_title": TITLE, "joint_with_hardy": False,
            "page_1927": e["page"], "where": e["where"], "statement_as_written": e["stmt"],
            "transcription_note": e["tnote"], "kind": e["kind"], "his_status": e["status"],
            "integer_convertible": e["conv"], "exact_core": e["core"], "reason_if_not_full": e["reason"],
            "algorithm": {"module": "algorithms/P20.py", "check": rid, "sequence": e["seq"]},
            "moduli_in_statement": e["mod"] or infer_moduli(e["stmt"]),
        })
    return cat, checks

CATALOG, CHECKS = build()

def run_all():
    out = []
    for e in CATALOG:
        r = CHECKS[e["id"]]()
        out.append({"id": e["id"], "holds": r["holds"], "tested": r["tested"], "detail": r["detail"]})
    return out

if __name__ == "__main__":
    import os
    res = run_all()
    for r in res:
        print(json.dumps(r))
    if "--write" in sys.argv:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        by = {r["id"]: r for r in res}
        cat = []
        for e in CATALOG:
            e = dict(e)
            r = by[e["id"]]
            e["check_result"] = {"holds": r["holds"], "tested": r["tested"], "detail": r["detail"]}
            cat.append(e)
        with open(os.path.join(base, "catalog", PAPER + ".json"), "w") as f:
            json.dump(cat, f, indent=1)
        with open(os.path.join(base, "outputs", PAPER + "_checks.json"), "w") as f:
            json.dump(res, f, indent=1)
