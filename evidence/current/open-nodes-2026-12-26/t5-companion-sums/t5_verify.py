"""t5_verify.py -- node T5 (sub-agent sumT5): a companion term for each of the fourteen mock theta series.

What it does (all numbers it prints come from this run):
  1. exact (integer) check of the 14 forms  X(+-q) = kappa + c q^sh g(q^a;q^m) + eps q^e Prod   to q^D;
  2. for every series X, every root xi = e(h/K) it classifies the series' g-piece:
        POLE    w = xi^a lies in <eta>, eta = xi^m, w != 1  -> companion  phi |q|^(a^2/m) C(q^a;q^m)/(x(1-x)) (+ product term),
                                                              finite part from the stopping sum U(w;eta)  [exact, in Q(xi)]
        SETTLE  w not in <eta>, |1 - w^K'| > 1               -> the g-series converges at the root: exact block sum
        TURN    |1 - w^K'| = 1,  GROW |1 - w^K'| < 1          -> resists (no sum that stops or settles)
        W1      w = 1                                          -> needs the first-order term (not given by the stopping sum)
  3. a labelled baseline (IEEE 754, mpmath) shows  X(t xi) - companion - L  -> 0  in proportion to s = 1 - t.
Everything numeric is inside functions named baseline_ieee754_*.  Exact parts use mt_fields.Field (rational coefficients)."""
import os, sys, time, csv, json
from fractions import Fraction as Fr
from math import gcd, isqrt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from mt_fields import Field, show
import mpmath as mp
import t5_base as B

LOG = []


def say(s=''):
    print(s, flush=True)
    LOG.append(s)


# ----------------------------------------------------------------------- exact integer power series (from n10)
def apply(T, ops, D, lo):
    for op, j in ops:
        if op == 's':
            if lo + j > D:
                return D + 1
            if j:
                T[:] = [0] * j + T[:D + 1 - j]
            lo += j
        elif op == '/-':
            for t in range(lo + j, D + 1):
                T[t] += T[t - j]
        elif op == '/+':
            for t in range(lo + j, D + 1):
                T[t] -= T[t - j]
        elif op == '*-':
            for t in range(D, lo + j - 1, -1):
                T[t] -= T[t - j]
        elif op == '*+':
            for t in range(D, lo + j - 1, -1):
                T[t] += T[t - j]
        elif op == '/c':
            for t in range(lo + j, D + 1):
                T[t] += T[t - j] - (T[t - 2 * j] if t - 2 * j >= lo else 0)
    return lo


SPEC = {
    'psi':  (1, [('s', 1), ('/-', 1)], lambda n: [('s', 2 * n - 1), ('/-', 2 * n - 1)]),
    'f0':   (0, [], lambda n: [('s', 2 * n - 1), ('/+', n)]),
    'phi0': (0, [], lambda n: [('s', 2 * n - 1), ('*+', 2 * n - 1)]),
    'psi0': (0, [('s', 1)], lambda n: [('s', n + 1), ('*+', n)]),
    'chi0': (0, [], lambda n: [('s', 1), ('*-', n), ('/-', 2 * n - 1), ('/-', 2 * n)]),
    'F0':   (0, [], lambda n: [('s', 4 * n - 2), ('/-', 2 * n - 1)]),
    'f1':   (0, [], lambda n: [('s', 2 * n), ('/+', n)]),
    'phi1': (0, [('s', 1)], lambda n: [('s', 2 * n + 1), ('*+', 2 * n - 1)]),
    'psi1': (0, [], lambda n: [('s', n), ('*+', n)]),
    'chi1': (0, [('/-', 1)], lambda n: [('s', 1), ('*-', n), ('/-', 2 * n), ('/-', 2 * n + 1)]),
    'F1':   (0, [('/-', 1)], lambda n: [('s', 4 * n), ('/-', 2 * n + 1)]),
    'G0':   (0, [], lambda n: [('s', 2 * n - 1), ('*-', n), ('/-', 2 * n - 1), ('/-', 2 * n)]),
    'G1':   (1, [('s', 1), ('/-', 1)], lambda n: [('s', 2 * n - 1), ('*-', n - 1), ('/-', 2 * n - 2), ('/-', 2 * n - 1)]),
    'G2':   (0, [('/-', 1)], lambda n: [('s', 2 * n), ('*-', n), ('/-', 2 * n), ('/-', 2 * n + 1)]),
}


def series(name, D):
    start, t0, step = SPEC[name]
    T = [0] * (D + 1)
    T[0] = 1
    lo = apply(T, t0, D, 0)
    tot = [0] * (D + 1)
    n = start
    while lo <= D:
        for t in range(lo, D + 1):
            tot[t] += T[t]
        n += 1
        lo = apply(T, step(n), D, lo)
    return tot


def gser(a, m, D):
    """g(q^a; q^m) = sum q^(m n (n+1)) / prod_{j=0..n} (1 - q^(mj+a))(1 - q^(mj+m-a)),  0 < a < m."""
    T = [0] * (D + 1)
    T[0] = 1
    lo = apply(T, [('/-', a), ('/-', m - a)], D, 0)
    tot = [0] * (D + 1)
    n = 0
    while lo <= D:
        for t in range(lo, D + 1):
            tot[t] += T[t]
        n += 1
        lo = apply(T, [('s', 2 * m * n), ('/-', m * n + a), ('/-', m * n + m - a)], D, lo)
    return tot


def prod_series(expo, D):
    T = [0] * (D + 1)
    T[0] = 1
    per = len(expo)
    for n in range(1, D + 1):
        e = expo[(n - 1) % per]
        for _ in range(abs(e)):
            if e > 0:
                for t in range(D, n - 1, -1):
                    T[t] -= T[t - n]
            else:
                for t in range(n, D + 1):
                    T[t] += T[t - n]
    return T


# name: (sign of the argument, kappa, c, sh, a, m, eps, e, exponents)
# meaning  X(sign*q) = kappa + c q^sh g(q^a;q^m) + eps q^e prod_{n>=1}(1-q^n)^expo[(n-1) % len]      (record, table 3.2)
FORMS = {
    'psi':  (+1, 0, 1, 1, 1, 4, 0, 0, None),
    'f0':   (+1, 0, -2, 2, 2, 10, 1, 0, [-1, 0, 0, -1, 2, -1, 0, 0, -1, 1]),
    'f1':   (+1, 0, -2, 3, 4, 10, 1, 0, [0, -1, -1, 0, 2, 0, -1, -1, 0, 1]),
    'F0':   (+1, 1, 1, 1, 1, 5, -1, 1, [0, 0, 0, -1, -1, -1, 0, 0, 0, 1]),
    'F1':   (+1, 0, 1, 1, 2, 5, 1, 0, [0, -1, 0, 0, -1, 0, 0, -1, 0, 1]),
    'phi0': (-1, 0, -1, 1, 1, 5, 1, 0, [0, -2, -1, 1, 1, 1, -1, -2, 0, 1]),
    'phi1': (-1, 0, 1, 2, 2, 5, -1, 1, [-1, 1, 0, -2, 1, -2, 0, 1, -1, 1]),
    'psi0': (+1, 0, 1, 2, 2, 10, 1, 1, [1, -1, -1, 0, 0, 0, -1, -1, 1, 1]),
    'psi1': (+1, 0, 1, 3, 4, 10, 1, 0, [-1, 0, 1, -1, 0, -1, 1, 0, -1, 1]),
    'chi0': (+1, 2, 3, 1, 1, 5, -1, 0, [-2, 1, 1, -2, 1]),
    'chi1': (+1, 0, 3, 1, 2, 5, 1, 0, [1, -2, -2, 1, 1]),
    'G0':   (+1, 2, 2, 1, 1, 7, -1, 0, [-1, -1, 1, 1, -1, -1, 1]),
    'G1':   (+1, 0, 2, 2, 2, 7, 1, 1, [1, -1, -1, -1, -1, 1, 1]),
    'G2':   (+1, 0, 2, 2, 3, 7, 1, 0, [-1, 1, -1, -1, 1, -1, 1]),
}
ORDER_OF = {'psi': 3, 'f0': 5, 'f1': 5, 'F0': 5, 'F1': 5, 'phi0': 5, 'phi1': 5, 'psi0': 5, 'psi1': 5, 'chi0': 5, 'chi1': 5, 'G0': 7, 'G1': 7, 'G2': 7}


def form_series(F, D):
    sg, kappa, c, sh, a, m, eps, e, expo = F
    out = [0] * (D + 1)
    out[0] += kappa
    g = gser(a, m, D)
    for t in range(D + 1 - sh):
        out[t + sh] += c * g[t]
    if eps:
        P = prod_series(expo, D)
        for t in range(D + 1 - e):
            out[t + e] += eps * P[t]
    return out


def check_forms(D):
    ok = 0
    for name, F in FORMS.items():
        direct = series(name, D)
        if F[0] == -1:
            direct = [(-1) ** t * v for t, v in enumerate(direct)]
        mine = form_series(F, D)
        good = direct == mine
        ok += good
        first_bad = next((t for t in range(D + 1) if direct[t] != mine[t]), None)
        say(f"   {name:<5} {'X(-q)' if F[0] == -1 else 'X(q) '}: coefficients 0..{D} agree: {good}" + ('' if good else f"  (first difference at q^{first_bad})"))
    say(f"   forms confirmed: {ok} of {len(FORMS)} (exact integers, q^0 .. q^{D})")
    return ok


# ----------------------------------------------------------------------- exact side, in the field of the root
_FIELDS = {}


def field(Ky):
    if Ky not in _FIELDS:
        _FIELDS[Ky] = Field(Ky)
    return _FIELDS[Ky]


def U_exact(Fl, u, v):
    """U(w;eta) with w = x^u, eta = x^v (x = e(1/Ky)): value and number of terms, or (None, n) if no factor ever vanishes."""
    tot, prod, n = Fl.zero, Fl.one, 0
    while True:
        if n:
            prod = Fl.mul(prod, Fl.mul(Fl.sub(Fl.one, Fl.z(u + v * n)), Fl.sub(Fl.one, Fl.z(-u + v * n))))
            if prod == Fl.zero:
                return tot, n
        tot = Fl.add(tot, Fl.mul(prod, Fl.z(v * (n + 1))))
        n += 1
        if n > 4 * Fl.m:
            return None, n


def scale(Fl, c, el):
    return tuple(Fr(c) * x for x in el)


def classify(Ky, hy, a, m):
    u, v = (hy * a) % Ky, (hy * m) % Ky
    if u == 0:
        return dict(case='W1', u=u, v=v)
    g2 = gcd(u, Ky)
    b, aw = Ky // g2, u // g2
    if v == 0:
        Kp, he = 1, 0
    else:
        g1 = gcd(v, Ky)
        Kp, he = Ky // g1, v // g1
    if Kp % b == 0:
        hp = (-pow(he, -1, Kp)) % Kp
        ex = -Fr(aw * aw * hp * Kp, b * b)
        ex -= ex.numerator // ex.denominator
        return dict(case='POLE', u=u, v=v, Kp=Kp, b=b, aw=aw, he=he, phase=ex)
    f = Fr((u * Kp) % Ky, Ky)                   # w^K' = e(f);   |1 - w^K'|^2 > 1  iff  f in (1/6, 5/6)
    if Fr(1, 6) < f < Fr(5, 6):
        case = 'SETTLE'
    elif f in (Fr(1, 6), Fr(5, 6)):
        case = 'TURN'
    else:
        case = 'GROW'
    return dict(case=case, u=u, v=v, Kp=Kp, f=f)


def exact_part(Ky, hy, form, cl):
    """Exact finite part L_X in Q(xi) (power basis of x = e(1/Ky)), plus detail text."""
    sg, kappa, c, sh, a, m, eps, e, expo = form
    Fl = field(Ky)
    u, v = cl['u'], cl['v']
    xs = Fl.z(hy * sh)                                   # xi^sh
    if cl['case'] == 'POLE':
        U, nt = U_exact(Fl, u, v)
        w = Fl.z(u)
        Gam = Fl.sub(Fl.mul(Fl.mul(Fl.sub(Fl.one, w), U), Fl.z(-2 * u)), Fl.z(-u))      # (1-w) U / w^2 - 1/w
        LX = Fl.add(scale(Fl, kappa, Fl.one), scale(Fl, c, Fl.mul(xs, Gam)))
        rule = ''
        Kp = cl['Kp']
        if cl['b'] == Kp and all(Kp % p for p in range(2, isqrt(Kp) + 1)):
            cc = cl['aw'] * pow(cl['he'], -1, Kp) % Kp
            rule = f"; terms = min(c,p-c) = {min(cc, Kp - cc)}: {nt == min(cc, Kp - cc)}"
        return LX, f"U has {nt} terms{rule}", nt
    if cl['case'] == 'SETTLE':
        Kp = cl['Kp']
        S, A, Bq = Fl.zero, Fl.one, Fl.one
        for n in range(Kp):
            A = Fl.mul(A, Fl.sub(Fl.one, Fl.z(u + v * n)))
            Bq = Fl.mul(Bq, Fl.sub(Fl.one, Fl.z(v * (n + 1) - u)))
            S = Fl.add(S, Fl.mul(Fl.z(v * n * (n + 1)), Fl.inv(Fl.mul(A, Bq))))
        N = Fl.mul(Fl.sub(Fl.one, Fl.z(u * Kp)), Fl.sub(Fl.one, Fl.z(-u * Kp)))
        Sg = Fl.mul(Fl.mul(S, N), Fl.inv(Fl.sub(N, Fl.one)))
        LX = Fl.add(scale(Fl, kappa, Fl.one), scale(Fl, c, Fl.mul(xs, Sg)))
        return LX, f"g({'w'};eta) = block of {Kp} term(s) times N/(N-1)", Kp
    return None, 'no sum', 0


# ----------------------------------------------------------------------- baseline (IEEE 754): labelled cross-check
def baseline_ieee754_field_value(Ky, el):
    tot = mp.mpc(0)
    for i, cf in enumerate(el):
        if cf:
            tot += mp.mpf(cf.numerator) / cf.denominator * B.baseline_ieee754_unit(i, Ky)
    return tot


def baseline_ieee754_series_at(form, Ky, hy, cl, s, need_C):
    sg, kappa, c, sh, a, m, eps, e, expo = form
    sv = mp.mpf(2) ** (-s)
    t = 1 - sv
    q = t * B.baseline_ieee754_unit(hy, Ky)
    x, Q = q ** a, q ** m
    g, n = B.baseline_ieee754_g(x, Q)
    P = B.baseline_ieee754_prod(expo, q) if eps else mp.mpc(0)
    qsh, qe = q ** sh, (q ** e if e else mp.mpf(1))
    X = kappa + c * qsh * g + eps * qe * P
    prodterm = eps * qe * P
    M = prodterm
    Cabs = None
    if need_C:
        C = B.baseline_ieee754_C(x, Q)
        Cabs = abs(C)
        ph = cl.get('phase')
        phi = B.baseline_ieee754_unit(ph.numerator, ph.denominator) if ph is not None else mp.mpc(1)
        M = c * qsh * phi * t ** (mp.mpf(a * a) / m) * C / (x * (1 - x)) + prodterm
    return X, M, g, P, Cabs, sv


def baseline_ieee754_row(series_name, form, Ky, hy, cl, LX, s_list):
    out = dict(errs=[], Pabs=[], gabs=[], Cabs=[], Dvals=[])
    LXn = baseline_ieee754_field_value(Ky, LX) if LX is not None else None
    for s in s_list:
        X, M, g, P, Cabs, sv = baseline_ieee754_series_at(form, Ky, hy, cl, s, cl['case'] == 'POLE')
        D = X - M
        out['Pabs'].append(abs(P))
        out['gabs'].append(abs(g))
        out['Cabs'].append(Cabs)
        out['Dvals'].append(D)
        out['errs'].append(abs(D - LXn) if LXn is not None else None)
    out['LXn'] = LXn
    return out


def baseline_ieee754_setup():
    mp.mp.dps = 36


def baseline_ieee754_fmt(x, d=4):
    return mp.nstr(x, d) if x is not None else '-'


def baseline_ieee754_row_w1(F, Ky, hy, s_list):
    """w = 1 rows: baseline values of X - M and of the product term at each s."""
    res = dict(errs=[], Pabs=[], gabs=[], Cabs=[], Dvals=[])
    for s in s_list:
        X, M, g, P, Cabs, sv = baseline_ieee754_series_at(F, Ky, hy, dict(case='POLE', phase=Fr(0)), s, True)
        res['Dvals'].append(X - M)
        res['Pabs'].append(abs(P))
    res['LXn'] = None
    return res


def baseline_ieee754_row_grow(F, Ky, hy, cl, s_list):
    """GROW and TURN rows: baseline values of |g|, the product term and X - M at each s."""
    res = dict(errs=[], Pabs=[], gabs=[], Cabs=[], Dvals=[])
    for s in s_list:
        X, M, g, P, Cabs, sv = baseline_ieee754_series_at(F, Ky, hy, cl, s, False)
        res['Pabs'].append(abs(P))
        res['gabs'].append(abs(g))
        res['Dvals'].append(X - M)
    res['LXn'] = None
    return res


def baseline_ieee754_verdict(errs, s_list):
    """POLE and SETTLE rows: do the errors against the exact L shrink as s halves?  Returns (verdict, note)."""
    ratios = [errs[i + 1] / errs[i] if errs[i] != 0 else mp.mpf(0) for i in range(len(errs) - 1)]
    shrinking = all(errs[i + 1] < errs[i] for i in range(len(errs) - 1))
    last = ratios[-1]
    pass_ = shrinking and last < mp.mpf('0.75')
    note = f"err/s at last s = {baseline_ieee754_fmt(errs[-1] / (mp.mpf(2) ** (-s_list[-1])), 4)}; last halving ratio {baseline_ieee754_fmt(last, 3)}"
    return ('PASS' if pass_ else 'FAIL'), note


def baseline_ieee754_grow_note(cl, m, gs, s_list):
    """GROW rows: growth of the g-piece against the Gaussian-saddle rate  ln|g| ~ c/s  with  c = (ln N)^2 / (4 Kp^2 m),  N = |1-w^Kp|^2."""
    Kp = cl['Kp']
    Nn = 2 - 2 * mp.cos(2 * mp.pi * mp.mpf(cl['f'].numerator) / cl['f'].denominator)
    s1, s2 = s_list[-2], s_list[-1]
    inv1, inv2 = mp.mpf(2) ** s1, mp.mpf(2) ** s2
    cmeas = (mp.log(gs[-1]) - mp.log(gs[-2])) / (inv2 - inv1)
    cpred = (mp.log(Nn) ** 2) / (4 * Kp * Kp * m) if cl['case'] == 'GROW' else mp.mpf(0)
    return f"|1-w^K'|^2 = {baseline_ieee754_fmt(Nn, 6)}; measured growth c in exp(c/s) = {baseline_ieee754_fmt(cmeas, 5)}; Gaussian-saddle value (ln N)^2/(4 K'^2 m) = {baseline_ieee754_fmt(cpred, 5)}"


def baseline_ieee754_ptrend(Pa):
    """Trend of the product term between the last two s: grows, decays or bounded."""
    r = Pa[-1] / Pa[-2] if Pa[-2] != 0 else mp.mpf(0)
    return 'grows' if r > 1.2 else ('decays' if r < 0.8 else 'bounded')


def main(out_dir='sumT5', deadline_min=14, D=120, roots=None, names=None, tag=''):
    t_start = time.time()
    try:
        os.nice(10)
    except Exception:
        pass
    baseline_ieee754_setup()
    os.makedirs(out_dir, exist_ok=True)
    say('sumT5 / node T5: a companion term for each of the fourteen (Claude Code sub-agent run)')
    say('1. exact check of the fourteen forms (table 3.2 of the record), integer coefficients')
    nform = check_forms(D)
    say('')
    say('2. classification and verification per series, root order K (series argument: root xi = e(h/K) of the FORM variable;')
    say('   for phi0 and phi1 the form is for X(-q), so the root of X itself is -xi; K_X below is the order of the root of X)')
    rows = []
    roots = roots or [(5, 1), (7, 1), (5, 2), (7, 2), (7, 3), (3, 1), (4, 1), (6, 1), (8, 1), (9, 1), (10, 1), (11, 1), (13, 1)]
    names = names or list(FORMS.keys())
    done_all = True
    for (KX, hX) in roots:
        for name in names:
            F = FORMS[name]
            sg, kappa, c, sh, a, m, eps, e, expo = F
            if sg == -1:
                num, den = 2 * hX + KX, 2 * KX
                g0 = gcd(num, den)
                Ky, hy = den // g0, (num // g0) % (den // g0)
            else:
                Ky, hy = KX, hX
            if time.time() - t_start > deadline_min * 60:
                done_all = False
                rows.append(dict(series=name, order=ORDER_OF[name], K_X=KX, h_X=hX, K_form=Ky, h_form=hy, a=a, m=m, case='NOT RUN', verdict='BLOCKED: time slice used up'))
                continue
            cl = classify(Ky, hy, a, m)
            LX, detail, nterms = (None, '', 0)
            if cl['case'] in ('POLE', 'SETTLE'):
                LX, detail, nterms = exact_part(Ky, hy, F, cl)
            s_list = (8, 9, 10) if (KX, hX) in ((5, 1), (7, 1)) else (8, 9)
            if cl['case'] == 'W1':
                # the stopping sum gives the constant term of R - companion (it is 0 when w = 1); the finite part of g needs the next order:
                # baseline shows g - phi |q|^(a^2/m) C/(x(1-x)) only
                res = baseline_ieee754_row_w1(F, Ky, hy, s_list)
            elif cl['case'] in ('GROW', 'TURN'):
                res = baseline_ieee754_row_grow(F, Ky, hy, cl, s_list)
            else:
                res = baseline_ieee754_row(name, F, Ky, hy, cl, LX, s_list)
            # verdict
            verdict, note = '', ''
            if cl['case'] in ('POLE', 'SETTLE'):
                verdict, note = baseline_ieee754_verdict(res['errs'], s_list)
            elif cl['case'] == 'W1':
                verdict = 'BLOCKED'
                note = 'w = 1: the stopping sum gives only the constant term of R - companion (= 0 here); the finite part of g needs the first-order term'
            else:
                # next test at once: growth of the g-piece against the Gaussian-saddle rate (baseline function, baseline numbers)
                verdict = 'RESISTS'
                note = baseline_ieee754_grow_note(cl, m, res['gabs'], s_list)
            Pa = res['Pabs']
            ptrend = ''
            if eps and len(Pa) >= 2:
                ptrend = baseline_ieee754_ptrend(Pa)
            row = dict(series=name, order=ORDER_OF[name], K_X=KX, h_X=hX, K_form=Ky, h_form=hy, a=a, m=m, case=cl['case'],
                       phase=str(cl.get('phase', '')), U_or_block=nterms, detail=detail,
                       L_exact=show(LX) if LX is not None else '', L_value=baseline_ieee754_fmt(res['LXn'], 10) if res.get('LXn') is not None else '',
                       errs=' ; '.join(f"s=2^-{s}: {baseline_ieee754_fmt(x, 4)}" for s, x in zip(s_list, res['errs'])) if res['errs'] else '',
                       P_trend=ptrend, P_abs=' ; '.join(baseline_ieee754_fmt(x, 4) for x in Pa) if eps else '', verdict=verdict, note=note)
            rows.append(row)
            say(f"   {name:<5} K_X={KX:<2} h={hX} (form root order {Ky}, h={hy}) a,m=({a},{m}) {cl['case']:<6} {detail}  | {row['errs']}  | {verdict}  {note}  {'P ' + ptrend if ptrend else ''}")
    say('')
    # tallies
    from collections import Counter
    cnt = Counter((r['case'], r['verdict']) for r in rows)
    say('3. tally (case, verdict): ' + '; '.join(f"{k[0]}/{k[1]}: {v}" for k, v in sorted(cnt.items())))
    say(f"   completed all rows: {done_all}; run time {time.time() - t_start:.0f} s")
    keys = ['series', 'order', 'K_X', 'h_X', 'K_form', 'h_form', 'a', 'm', 'case', 'phase', 'U_or_block', 'detail', 'L_exact', 'L_value', 'errs', 'P_trend', 'P_abs', 'verdict', 'note']
    with open(os.path.join(out_dir, f't5_verification_table{tag}.csv'), 'w', newline='') as fh:
        wr = csv.DictWriter(fh, fieldnames=keys, extrasaction='ignore')
        wr.writeheader()
        for r in rows:
            wr.writerow(r)
    with open(os.path.join(out_dir, f't5_verify_log{tag}.txt'), 'w') as fh:
        fh.write('\n'.join(LOG) + '\n')
    return rows


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'sumT5')
