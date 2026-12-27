#!/usr/bin/env python3
"""natal_systems.py  --  the house systems on the contract, generic (no birth data here).

Import after natal_lib:   import natal_lib as nl, natal_systems as ns
    res = ns.run(chart, N, systems, notch, **mode)      # judge settles the notch, controls, then the engine; returns a record

Systems: meridian, morinus, regiomontanus, campanus, topocentric, koch, alcabitius, placidus (cusps h10, h11, h12, h1, h2, h3;
the other six houses are the opposite points). Every cusp is a direction vector (X, Y) of products of sines and cosines; its cell
of the ring is decided by sign reads only:
    bisection (the first run's route): quadrant, then about log2(N / 4) reads of Y cos b - X sin b at the middle edge b
    hint (N2):  a candidate cell from the integer arctangent, then the reads at its two edges certify it (2 reads)
The semi-arc systems also bracket a root u in (0, L/6): F_m(u) = sin(theta + m u) sin(eps) sin(phi) + cos(3u) cos(eps) cos(phi) = 0
    placidus m = 1, 2, -2, -1 (the cusp's own declination), koch m = 0 (the Midheaven's), alcabitius m = 3 (the Ascendant's).
    Each exists exactly when tan(eps) tan|phi| < 1 (one sign read of cos(eps + |phi|)); beyond it the system is refused.
"""
import time
from fractions import Fraction as Fr
import natal_lib as nl
from natal_lib import (ct, M, E, JK, HK, EK, Par, Undecided, Straddle, PolarRefusal, WitnessRefused, decide, bracket,
                       iatan2_cell, side, common_den, read_pos, read_neg, RING, SIGNS)

HOUSES = ['h10', 'h11', 'h12', 'h1', 'h2', 'h3']
SYSTEMS = ['meridian', 'morinus', 'regiomontanus', 'campanus', 'topocentric', 'koch', 'alcabitius', 'placidus']
SEMI_ARC = {'placidus': {'h11': 1, 'h12': 2, 'h2': -2, 'h3': -1}, 'koch': {'h11': 0, 'h12': 0, 'h2': 0, 'h3': 0},
            'alcabitius': {'h11': 3, 'h12': 3, 'h2': 3, 'h3': 3}}


class View:
    """One side of the run: a kernel, a trig provider and the factors every cusp shares (obliquity, latitude)."""
    def __init__(self, K, prov, par, ch, t, e, cache, trig_e=None):
        self.K, self.prov, self.par, self.L = K, prov, par, par.L
        self.t, self.e = t, e
        self._c = {} if cache else None
        PHJ = ch.lat * par.L / 360
        assert PHJ.denominator == 1
        self.PHJ = int(PHJ)
        self.sE, self.cE = trig_e if trig_e is not None else self.sc(*e)
        self.sF, self.cF = self.sc(self.PHJ, self.PHJ)
        if self.PHJ >= 0:
            self.sFa, self.cFa = self.sF, self.cF
        else:
            self.sFa, self.cFa = self.sc(-self.PHJ, -self.PHJ)

    def sc(self, lo, hi):
        if self._c is not None:
            k = (lo, hi)
            if k not in self._c:
                self._c[k] = self.prov.trig(lo, hi)
            return self._c[k]
        return self.prov.trig(lo, hi)


# ---------------------------------------------------------------- cusp jobs: (X terms, Y terms, cross-product builder)
def job_H(Hdeg):
    """MC (H = 0), Ascendant (H = 90), Regiomontanus (H = 30, 60, 120, 150): hour-angle H circle through the north and south points."""
    def f(V):
        Hj = Hdeg * V.L // 360
        sT, cT = V.sc(V.t[0] + Hj, V.t[1] + Hj)
        sH, cH = V.sc(Hj, Hj)
        Xt = [(1, [cT, V.cE, V.cF]), (-1, [V.sF, sH, V.sE])]
        Yt = [(1, [sT, V.cF])]
        Cf = lambda sb, cb: [(1, [sT, V.cF, cb]), (-1, [cT, V.cE, V.cF, sb]), (1, [V.sF, sH, V.sE, sb])]
        return Xt, Yt, Cf
    f.key = ('H', Hdeg)
    return f


def job_RA(lo_fn, hi_fn):
    """The ecliptic point of right ascension alpha in [lo, hi]: X = cos a cos eps, Y = sin a (Meridian, Placidus, Alcabitius)."""
    def f(V):
        sA, cA = V.sc(lo_fn(V), hi_fn(V))
        Xt = [(1, [cA, V.cE])]
        Yt = [(1, [sA])]
        Cf = lambda sb, cb: [(1, [sA, cb]), (-1, [cA, V.cE, sb])]
        return Xt, Yt, Cf
    return f


def job_morinus(lo_fn, hi_fn):
    """The ecliptic-pole projection of the equator point of right ascension alpha: X = cos a, Y = sin a cos eps."""
    def f(V):
        sA, cA = V.sc(lo_fn(V), hi_fn(V))
        Xt = [(1, [cA])]
        Yt = [(1, [sA, V.cE])]
        Cf = lambda sb, cb: [(1, [sA, V.cE, cb]), (-1, [cA, sb])]
        return Xt, Yt, Cf
    return f


def job_asc_scaled(lo_fn, hi_fn, a, j):
    """The Ascendant formula at sidereal angle in [lo, hi] with the tangent of the latitude scaled by j / a:
    X = -(a sin t cos eps cos phi + j sin phi sin eps), Y = a cos t cos phi   (Koch a = j = 1; Topocentric a = 3, j = 1 or 2)."""
    def f(V):
        sA, cA = V.sc(lo_fn(V), hi_fn(V))
        Xt = [(-a, [sA, V.cE, V.cF]), (-j, [V.sF, V.sE])]
        Yt = [(a, [cA, V.cF])]
        Cf = lambda sb, cb: [(a, [cA, V.cF, cb]), (a, [sA, V.cE, V.cF, sb]), (j, [V.sF, V.sE, sb])]
        return Xt, Yt, Cf
    return f


def job_campanus(vdeg):
    """The great circle through the north and south points and the point of the prime vertical at v degrees from the east point."""
    def f(V):
        vj = (vdeg * V.L // 360) % V.L
        sT, cT = V.sc(V.t[0], V.t[1])
        sV, cV = V.sc(vj, vj)
        Xt = [(1, [V.cE, cT, sV]), (-1, [V.cE, sT, V.cF, cV]), (-1, [V.sE, V.sF, cV])]
        Yt = [(1, [V.cF, cT, cV]), (1, [sT, sV])]
        Cf = lambda sb, cb: [(1, [V.cF, cT, cV, cb]), (1, [sT, sV, cb]), (-1, [V.cE, cT, sV, sb]),
                             (1, [V.cE, sT, V.cF, cV, sb]), (1, [V.sE, V.sF, cV, sb])]
        return Xt, Yt, Cf
    return f


# ---------------------------------------------------------------- the cell of a cusp
def numeric_vec(Xt, Yt):
    """A common-scale pair of plain integers proportional to (X, Y): the midpoints of the lower and upper bounds."""
    Gx, Gy = common_den(Xt), common_den(Yt)
    xm = side(Xt, True, Gx) + side(Xt, False, Gx)
    ym = side(Yt, True, Gy) + side(Yt, False, Gy)
    return xm * Gy, ym * Gx


QUAD = {(1, 1): 0, (-1, 1): 1, (-1, -1): 2, (1, -1): 3}


def bisect_cell(ctx, V, Xt, Yt, Cf):
    """The first run's route: quadrant by two sign decisions, then bisection on the ring by reads at the middle edge."""
    N, uc, K = ctx.N, ctx.uc, V.K
    sx, sy = decide(K, Xt), decide(K, Yt)
    if sx == 0 or sy == 0:
        raise Undecided('quadrant')
    q = QUAD[(sx, sy)]
    lo, hi = q * N // 4, (q + 1) * N // 4
    while hi - lo > 1:
        mid = (lo + hi) // 2
        sb, cb = V.prov.trig(mid * uc, mid * uc)
        s = decide(K, Cf(sb, cb))
        if s > 0:
            lo = mid
        elif s < 0:
            hi = mid
        else:
            raise Undecided('cell edge')
    return lo


def certify_cell(ctx, V, Cf, k0):
    """N2: a candidate cell k0 is certified by two sign reads: sin(lambda - b_k) > 0 at the lower edge (its lower bound is positive)
    and sin(lambda - b_(k+1)) < 0 at the upper edge (its upper bound is negative). The two open half circles meet in exactly
    (b_k, b_(k+1)). When a read fails the candidate is moved by the sign that the full decision gives, at most 4 times; then None."""
    N, uc, K = ctx.N, ctx.uc, V.K
    memo = {}

    def terms_at(k):
        k %= N
        if k not in memo:
            sb, cb = V.prov.trig(k * uc, k * uc)
            memo[k] = Cf(sb, cb)
        return memo[k]
    k = k0
    for step in range(5):
        if read_pos(K, terms_at(k)):
            if read_neg(K, terms_at(k + 1)):
                ctx.moves.append(k - k0)
                ctx.first_try += (step == 0)
                return k % N
            s1 = decide(K, terms_at(k + 1))              # the upper edge read did not give negative: which way is the cell?
            if s1 == 0:
                raise Undecided('cell edge')
            k += 1
            continue
        s0 = decide(K, terms_at(k))
        if s0 == 0:
            raise Undecided('cell edge')
        k -= 1
    return None


def lam_cell(ctx, job):
    V, H = ctx.V, ctx.H
    if ctx.hint:
        Xt, Yt, _ = job(H)
        Xn, Yn = numeric_vec(Xt, Yt)
        k0 = (iatan2_cell(Yn, Xn, ctx.N) + ctx.shift) % ctx.N
        _, _, Cf = job(V)
        k = certify_cell(ctx, V, Cf, k0)
        if k is not None:
            return k
        ctx.fallbacks += 1
    Xt, Yt, Cf = job(V)
    return bisect_cell(ctx, V, Xt, Yt, Cf)


# ---------------------------------------------------------------- the semi-arc root
def root_u(ctx, m):
    """Bracket (lo, hi) in lattice cells of the root u in (0, L/6) of F_m. Placidus m in {1, 2, -2, -1}, Koch 0, Alcabitius 3.
    Hint (N2): the plain-integer bisection proposes (lo, hi); two sign reads on the engine certify F_m(lo) > 0 > F_m(hi)."""
    L = ctx.L
    key = m
    if key in ctx.roots:
        return ctx.roots[key]
    K = ctx.V.K
    n0 = len(K.signs) if hasattr(K, 'signs') else 0

    def terms(Vw, j):
        try:
            sA = Vw.sc(Vw.t[0] + m * j, Vw.t[1] + m * j)[0] if m else Vw.sc(*Vw.t)[0]
            c3 = Vw.sc(3 * j, 3 * j)[1]
        except Straddle:
            return None
        return [(1, [sA, Vw.sE, Vw.sF]), (1, [c3, Vw.cE, Vw.cF])]

    def mkf(Vw):
        def f(j):
            tm = terms(Vw, j)
            return 0 if tm is None else decide(Vw.K, tm)
        return f
    fE = mkf(ctx.V)
    done = None
    if ctx.hint:
        lo, hi = bracket(mkf(ctx.H), 0, L // 6)
        lo, hi = lo + ctx.shift_root, hi + ctx.shift_root
        tl, th = terms(ctx.V, lo), terms(ctx.V, hi)
        if tl is not None and th is not None and read_pos(K, tl) and read_neg(K, th):
            done = (lo, hi)
        else:
            ctx.fallbacks += 1
    if done is None:
        if ctx.verify_ends:
            if not (fE(0) > 0 and fE(L // 6) < 0):
                raise PolarRefusal('the bracket (0, 60 degrees) holds no sign change')
        done = bracket(fE, 0, L // 6)
    ctx.roots[key] = done
    ctx.root_reads[m] = (len(K.signs) - n0) if hasattr(K, 'signs') else 0
    return done


def build_jobs(ctx, system):
    """The six cusp jobs of a system: house key -> job. Semi-arc systems bracket their roots first."""
    L = ctx.L
    t = lambda V: V.t
    jobs = {}
    if system in ('meridian', 'morinus'):
        mk = job_RA if system == 'meridian' else job_morinus
        for s, h in enumerate(HOUSES):
            jobs[h] = mk((lambda V, s=s: V.t[0] + s * V.L // 12), (lambda V, s=s: V.t[1] + s * V.L // 12))
    elif system == 'regiomontanus':
        for s, h in enumerate(HOUSES):
            jobs[h] = job_H(30 * s)
    elif system == 'campanus':
        for h, v in zip(HOUSES, (90, 60, 30, 0, 330, 300)):
            jobs[h] = job_campanus(v)
    elif system == 'topocentric':
        jobs['h10'], jobs['h1'] = job_H(0), job_H(90)
        for h, (sh, j) in {'h11': (-2, 1), 'h12': (-1, 2), 'h2': (1, 2), 'h3': (2, 1)}.items():
            jobs[h] = job_asc_scaled((lambda V, sh=sh: V.t[0] + sh * V.L // 12), (lambda V, sh=sh: V.t[1] + sh * V.L // 12), 3, j)
    elif system == 'koch':
        jobs['h10'], jobs['h1'] = job_H(0), job_H(90)
        lo, hi = ctx.root(0)
        for h, s in {'h11': -2, 'h12': -1, 'h2': 1, 'h3': 2}.items():
            if s > 0:
                f_lo, f_hi = (lambda V, s=s: V.t[0] + s * lo), (lambda V, s=s: V.t[1] + s * hi)
            else:
                f_lo, f_hi = (lambda V, s=s: V.t[0] + s * hi), (lambda V, s=s: V.t[1] + s * lo)
            jobs[h] = job_asc_scaled(f_lo, f_hi, 1, 1)
        ctx.width['koch'] = hi - lo
    elif system == 'alcabitius':
        jobs['h10'], jobs['h1'] = job_H(0), job_H(90)
        lo, hi = ctx.root(3)
        spec = {'h11': (0, 1), 'h12': (0, 2), 'h2': (L // 6, 2), 'h3': (L // 3, 1)}
        for h, (off, s) in spec.items():
            jobs[h] = job_RA((lambda V, off=off, s=s: V.t[0] + off + s * lo), (lambda V, off=off, s=s: V.t[1] + off + s * hi))
        ctx.width['alcabitius'] = hi - lo
    elif system == 'placidus':
        jobs['h10'], jobs['h1'] = job_H(0), job_H(90)
        for h, m in SEMI_ARC['placidus'].items():
            lo, hi = ctx.root(m)
            if m > 0:
                f_lo, f_hi = (lambda V, m=m, lo=lo: V.t[0] + m * lo), (lambda V, m=m, hi=hi: V.t[1] + m * hi)
            else:
                f_lo, f_hi = (lambda V, m=m, hi=hi: V.t[0] + V.L // 2 + m * hi), (lambda V, m=m, lo=lo: V.t[1] + V.L // 2 + m * lo)
            jobs[h] = job_RA(f_lo, f_hi)
            ctx.width[('placidus', h)] = hi - lo
    else:
        raise ValueError(system)
    return jobs


def polar_check(ctx):
    """The semi-arc systems exist exactly when tan(eps) tan|phi| < 1: one sign read of cos(eps + |phi|) = cE cFa - sE sFa.
    Positive: the bracket (0, 60 degrees) holds exactly one root. Negative: refused. Zero (undecided at this lattice): the notch is raised."""
    if ctx.polar is None:
        V = ctx.V
        ctx.polar = decide(V.K, [(1, [V.cE, V.cFa]), (-1, [V.sE, V.sFa])])
    if ctx.polar == 0:
        raise Undecided('polar read')
    if ctx.polar < 0:
        raise PolarRefusal('tan(eps) tan|phi| is above 1: the semi-arc bracket (0, 60 degrees) has no unique root')


def chart(K, par, ch, N, systems, prov='series', hint=False, native=False, given=None, mark=None, counts=None,
          cache=None, margin_bits=0, verify_ends=False, check_polar=True, extra_out=None, shift=0, shift_root=0, rb_poison=None, only=None, lap_S=None):
    """The clocks, then the cusp cells of the listed systems. K is JK (plain integers) or EK (the engine).
    prov: 'series' (alternating partial sums, the first run) or 'rb' (rational points of the circle, N3)."""
    L = par.L
    if given is None:
        out = nl.clocks(K, par, ch, mark, native, lap_S=lap_S)
    else:
        out = dict(th_mean_cell=None, t=tuple(given[:2]), e=tuple(given[2:]), cells={}, width={}, native=False)
    ctx = nl.Ctx()
    ctx.K, ctx.par, ctx.L, ctx.N, ctx.uc = K, par, L, N, L // N
    ctx.hint, ctx.verify_ends = hint, verify_ends
    ctx.moves, ctx.fallbacks, ctx.roots, ctx.width, ctx.polar, ctx.memo = [], 0, {}, {}, None, {}
    ctx.first_try, ctx.shift, ctx.root_reads = 0, shift, {}
    if cache is None:
        cache = (prov == 'rb')
    pv = nl.RB(K, par, margin_bits, poison=rb_poison) if prov == 'rb' else nl.Series(K, par)
    ctx.provK = pv
    ctx.V = View(K, pv, par, ch, out['t'], out['e'], cache, trig_e=(out.get('sE'), out.get('cE')) if out.get('sE') is not None and prov == 'series' else None)
    # the hint reads the same kind of bounds as the engine, on plain integers (nothing it computes is trusted: the engine's reads decide)
    ctx.H = View(HK, nl.RB(HK, par, margin_bits) if prov == 'rb' else nl.Series(HK, par), par, ch, out['t'], out['e'], cache) if hint else None
    ctx.root = lambda m: root_u(ctx, m)
    ctx.shift_root = shift_root
    out['ctx'] = ctx
    if mark:
        mark('trig factors of the obliquity and the latitude', [])
    for system in systems:
        if system in SEMI_ARC and check_polar:
            polar_check(ctx)
        jobs = build_jobs(ctx, system)
        cells = {}
        for h in (only or HOUSES):
            n0 = len(K.signs) if hasattr(K, 'signs') else 0
            key = getattr(jobs[h], 'key', None)
            if key is not None and key in ctx.memo:
                cells[h] = ctx.memo[key]                    # the same cusp already read for another system
                continue
            cells[h] = lam_cell(ctx, jobs[h])
            if key is not None:
                ctx.memo[key] = cells[h]
            if counts is not None:
                counts[(system, h)] = (len(K.signs) - n0) if hasattr(K, 'signs') else 0
        out['cells'][system] = cells
        if mark:
            mark(f'cusps: {system}', [])
    if prov == 'rb':
        out['rb'] = dict(n_cert=pv.n_cert, witness=len(pv.witness), poison_effective=pv.poison_effective)
    out['hint'] = dict(moves=list(ctx.moves), fallbacks=ctx.fallbacks, first_try=ctx.first_try, root_reads=dict(ctx.root_reads))
    out['width'] = dict(ctx.width)
    return out


def twelve(cells):
    """The twelve cusps of one system from its six: houses 1..12, opposites by half a turn of the ring."""
    N = RING
    opp = lambda k: (k + N // 2) % N
    c = cells
    return [c['h1'], c['h2'], c['h3'], opp(c['h10']), opp(c['h11']), opp(c['h12']), opp(c['h1']), opp(c['h2']),
            opp(c['h3']), c['h10'], c['h11'], c['h12']]


def show_cell(k, N):
    """The lower edge of cell k of N on the ring, as sign, degrees, minutes, seconds (and the sub-second digits)."""
    if N <= RING:
        a, fr = k * (RING // N), ''
    else:
        q = N // RING
        a, r = divmod(k, q)
        fr = '.' + str(r).zfill(len(str(q)) - 1)
    sg, r = divmod(a, 108000)
    d, r = divmod(r, 3600)
    mi, s = divmod(r, 60)
    return f"{SIGNS[sg]:<11} {d:>2}d {mi:02d}' {s:02d}{fr}\""


# ---------------------------------------------------------------- one full record: judge settles the notch, controls, engine
def run(ch, N, systems, notch, engine=True, controls=True, native=False, bound_mode='n1', sticky=True, shadow=False, tape=None,
        given_fn=None, max_raise=8, cfg_extra=(), **mode):
    """The judge (plain integers) settles the notch by raising it until every sign read decides; the four controls run on the
    configuration; then the engine runs the same expressions. Returns a record with the cells, the counts and the timings."""
    g, n, Pd = notch
    raised = []
    refused = None
    while True:
        par = Par(N, g, n, Pd, ch.lat)
        given = given_fn(par) if given_fn else None
        JK.reset()
        stages = []
        jm = lambda stage, vals: stages.append((stage, max((abs(v).bit_length() for v in vals), default=0), len(JK.bits)))
        try:
            t0 = time.perf_counter_ns()
            cj = {}
            rj = chart(JK, par, ch, N, systems, native=native, given=given, mark=jm, counts=cj, **mode)
            tj = time.perf_counter_ns() - t0
            break
        except PolarRefusal as e:
            refused = ('judge', str(e))
            break
        except (Undecided, Straddle) as e:
            raised.append(type(e).__name__ + (': ' + str(e) if str(e) else ''))
            g, n, Pd = g + 2, n + 2, Pd + 3
            if len(raised) > max_raise:
                if str(e) == 'polar read':
                    refused = ('judge', 'the sign of cos(eps + |phi|) is undecided on every lattice tried')
                    break
                raise
    if refused:
        rec = dict(par=par, notch=(par.g, par.n, par.P), raised=raised, refused=refused, cells={}, raised_n=len(raised), sign_reads=len(JK.signs),
                   sign_bits_max=max(JK.bits) if JK.bits else 0, t=given[:2] if given else None, e=given[2:] if given else None)
        if engine:
            cfg = nl.make_cfg(par, native, cfg_extra)
            E.reset(cfg, ('chart', ch.X), bound_mode=bound_mode, sticky=sticky, shadow=shadow, tape=tape)
            EK.reset()
            try:
                chart(EK, par, ch, N, systems, native=native, given=given, **mode)
                rec['engine_refused'] = False
            except (PolarRefusal, Undecided):
                rec['engine_refused'] = True
            rec['engine_reads'] = len(EK.signs)
        return rec
    jsigns, jbits, jph = list(JK.signs), list(JK.bits), list(JK.ph)
    rec = dict(par=par, notch=(par.g, par.n, par.P), raised=raised, cells=rj['cells'], t=rj['t'], e=rj['e'], width=rj['width'],
               th_mean_cell=rj['th_mean_cell'], W=rj.get('W'), judge_ms=tj // 1000000, sign_reads=len(jsigns), signs=jsigns,
               sign_bits_max=max(jbits) if jbits else 0, sign_bits_min=min(jbits) if jbits else 0, counts_judge=cj,
               hint=rj['hint'], rb=rj.get('rb'), phases={p: (sum(1 for q in jph if q == p), max([b for b, q in zip(jbits, jph) if q == p], default=0)) for p in set(jph)},
               L=par.L, D_bits=par.D.bit_length(), raised_n=len(raised), stages_judge=stages, rj=rj)
    if not engine:
        return rec
    cfg = nl.make_cfg(par, native, cfg_extra)
    rec['cfg'] = cfg
    if controls:
        t0 = time.perf_counter_ns()
        rec['controls'] = ct.run_controls(cfg)
        rec['controls_ms'] = (time.perf_counter_ns() - t0) // 1000000
    E.reset(cfg, ('chart', ch.X), bound_mode=bound_mode, sticky=sticky, shadow=shadow, tape=tape)
    EK.reset()
    est = []
    em = lambda stage, vals: est.append((stage, nl.rung_of(E.maxP), E.maxP.bit_length(), E.n_ops, E.n_read, E.n_lift, E.n_ingest, E.n_admit, E.n_X))
    ce = {}
    t0 = time.perf_counter_ns()
    re_ = chart(EK, par, ch, N, systems, native=native, given=given, mark=em, counts=ce, **mode)
    te = time.perf_counter_ns() - t0
    rec.update(engine_ms=te // 1000000, W_engine=re_.get('W'), same_cells=(re_['cells'] == rj['cells'] and re_['t'] == rj['t'] and re_['e'] == rj['e'] and re_.get('W') == rj.get('W')),
               sign_diffs=sum(1 for a, b in zip(EK.signs, jsigns) if a != b) + abs(len(EK.signs) - len(jsigns)),
               ops=E.n_ops, lifts=E.n_lift, ingests=E.n_ingest, admits=E.n_admit, n_X=E.n_X, rung=nl.rung_of(E.maxP),
               pair_bits=E.maxP.bit_length(), stages_engine=est, counts_engine=ce, re=re_, tape=tape)
    return rec
