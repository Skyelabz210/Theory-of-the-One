#!/usr/bin/env python3
"""natal_instant.py  --  a stated minute as 60 candidate instants on the CRAM contract, with UT1 and TT as ledger integers.

Library for N6 and T7 (agent natalInstant). Generic: no birth value is written in this file. The instant, the sites and the
ledger rows are read from a JSON file kept outside the public folder (see load_birth for its keys).
Exact integers and fractions only. IEEE 754 does not appear in this file.

What is reused as written: n1_natal_on_contract.py (his contract module loaded from AGENTS.md; the kernels E, JK, EK; the
sign reads; the lattice Par; the trig bounds; decide; bracket). What is new here is only the clock layer, clocks2/chart2:
  sidereal angle  IAU 1982 GMST polynomial, argument UT1 = UTC + (UT1 - UTC)      (ERFA eraGmst82 takes a UT1 date)
  obliquity       IAU 1976 polynomial, argument TT = UTC + (TT - UTC)             (ERFA eraObl80 takes a TT date)
  nutation        IAU 1980, the 20 largest terms of the engine, arguments in TT   (ERFA eraNut80 takes a TT date)
The ledger integers are two: UT1 - UTC and TT - UTC, in ticks of 1/TICK_PER_S second. Delta T = TT - UT1 is their difference.
They enter as constant steps on the trays after the one ingest of the UTC instant (the same Update-Law step as n1's shift
to J2000.0). With both at 0 the model is n1's all-UTC model (scenario S0) and reproduces n1 cell for cell.
"""
import importlib.util, json, time
from fractions import Fraction as Fr
from math import gcd, lcm, floor, ceil

N1_PATH = '/home/claude/ram/work/n1_natal_on_contract.py'
TICK_PER_S = 86400 * 10 ** 7       # one tick = 1/(86400 x 10^7) s: a 1e-7 s ledger value times a fraction n/86400 of a day is an integer
SIX = (34, 57, 115, 203, 341, 481)
CUSPS = ['MC', 'R11', 'R12', 'ASC', 'R2', 'R3', 'P11', 'P12', 'P2', 'P3']


def load_engine(path=N1_PATH):
    """His n1 engine module, loaded as written (the file is not touched). A counter is put on the cell read (two
    transductions each) in the loaded copy only."""
    spec = importlib.util.spec_from_file_location('n1_engine', path)
    m1 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m1)
    orig = m1.E.cell

    def counted(a, q, L):
        m1.E.n_cell += 1
        return orig(a, q, L)
    m1.E.n_cell = 0
    m1.E.cell = counted
    return m1


def load_birth(path):
    """Keys: date [y,m,d], local [h,m,s], utc_offset_s, sites {name: {lat, lon_east}} (decimal strings, degrees),
    ledger {tai_minus_utc_s, tt_minus_tai_s, ut1_minus_utc_rows [{mjd, value_s}, ...]} (decimal strings)."""
    b = json.load(open(path))
    b['sites'] = {k: dict(lat=Fr(v['lat']), lon_east=Fr(v['lon_east'])) for k, v in b['sites'].items()}
    return b


def base_instant(m1, b):
    """UTC seconds since Julian Day 0.0 of the first second of the stated minute (n1's X0)."""
    y, mo, d = b['date']
    h, mi, se = b['local']
    sod = h * 3600 + mi * 60 + se - b['utc_offset_s']
    return m1.jdn(y, mo, d) * 86400 + sod - 43200


def mjd_split(x_s):
    ms = x_s - 2400000 * 86400 - 43200            # seconds since MJD 0.0 (Julian Day 2400000.5)
    return ms // 86400, ms % 86400


def ledger_ticks(b, x_s):
    """UT1 - UTC and TT - UTC at the UTC second x_s, as integers of ticks. UT1 - UTC: linear in the second of the UTC day
    between the two 0h UTC rows of the series; with 7-decimal rows and a tick of 1/(86400 x 10^7) s the value is an integer."""
    L = b['ledger']
    day, sod = mjd_split(x_s)
    rows = {int(r['mjd']): Fr(r['value_s']) for r in L['ut1_minus_utc_rows']}
    v0, v1 = rows[day], rows[day + 1]
    dut1 = v0 * TICK_PER_S + (v1 - v0) * sod * 10 ** 7
    tt = (Fr(L['tai_minus_utc_s']) + Fr(L['tt_minus_tai_s'])) * TICK_PER_S
    assert dut1.denominator == 1 and tt.denominator == 1
    return int(dut1), int(tt)


def candidate(m1, b, s, scenario):
    """The candidate instant at second s of the stated minute. Scenarios: S0 all clocks on UTC (n1); S1 the ledger;
    S2, S3 the ledger's TT - UTC with UT1 - UTC set to +0.9 s, -0.9 s (the bound that UTC keeps)."""
    x_s = base_instant(m1, b) + s
    dut1, tt = ledger_ticks(b, x_s)
    if scenario == 'S0':
        dut1, tt = 0, 0
    elif scenario == 'S2':
        dut1 = 9 * TICK_PER_S // 10
    elif scenario == 'S3':
        dut1 = -9 * TICK_PER_S // 10
    return dict(s=s, scenario=scenario, x_s=x_s, x=x_s * TICK_PER_S, dut1=dut1, ttmutc=tt)


class Model:
    def __init__(self, m1):
        self.U = TICK_PER_S
        self.C = m1.C * self.U                                  # ticks in a Julian century (2^19 3^6 5^12 487)
        self.QQ = 1296000 * 10 ** 7 * self.C ** 3               # one turn, in units of 1e-7 arcsecond / C^3
        self.J2000 = m1.J2000 * self.U


def make_par(m1, site, N, g, n, P):
    m1.BIRTH['lat'] = site['lat']
    par = m1.Par(N, g, n, P)
    par.lat = site['lat']
    par.lon7 = int(site['lon_east'] * 3600 * 10 ** 7)
    return par


def clocks2(m1, K, par, inst, md, mark=None):
    """n1's clocks() with two time arguments: UT1 for the sidereal angle, TT for the obliquity and the nutation arguments."""
    L, Dn = par.L, par.D
    X = K.X
    P, NUT = m1.POLY, m1.NUT
    Cu, QQ = md.C, md.QQ
    x = K.c(inst['x'])                                          # the one ingest of the UTC instant
    tvu = x + (inst['dut1'] - md.J2000)                         # UT1 seconds from J2000.0, shifted on every tray
    tvt = x + (inst['ttmutc'] - md.J2000)                       # TT seconds from J2000.0
    if mark:
        mark('the instant, shifted to J2000.0', [tvu, tvt])

    def powers(tv):
        t2 = tv * tv
        return tv, t2, t2 * tv
    TU, TT = powers(tvu), powers(tvt)

    def poly(a, T):
        tv, t2, t3 = T
        return tv * (a[1] * Cu * Cu) + t2 * (a[2] * Cu) + t3 * a[3] + a[0] * Cu ** 3
    TH = poly(P['gmst'], TU) + par.lon7 * Cu ** 3
    EP = poly(P['eps'], TT)
    arg = {k: poly(P[k], TT) for k in ('D', 'lp', 'l', 'F', 'Om')}
    th_mean_cell = K.cell(TH, QQ, L)
    if mark:
        mark('clock polynomials (sidereal angle, obliquity, five arguments)', [TH, EP] + list(arg.values()))
    plo = phi = elo = ehi = 0
    for row in NUT:
        a = None
        for key, mult in zip(('D', 'lp', 'l', 'F', 'Om'), row[:5]):
            if mult:
                a = arg[key] * mult if a is None else a + arg[key] * mult
        j = K.cell(a, QQ, L)
        (ss, sl, sh), (cs, cl, ch) = m1.trig(K, par, j, j + 1)
        cp, ce = row[5], row[6]
        if cp:
            if cp * ss > 0:
                plo, phi = plo + sl * abs(cp), phi + sh * abs(cp)
            else:
                plo, phi = plo - sh * abs(cp), phi - sl * abs(cp)
        if ce:
            if ce * cs > 0:
                elo, ehi = elo + cl * abs(ce), ehi + ch * abs(ce)
            else:
                elo, ehi = elo - ch * abs(ce), ehi - cl * abs(ce)
    if mark:
        mark('nutation sums (20 terms)', [plo, phi, elo, ehi])
    unit = Fr(1, Dn * 10 ** 4 * 1296000)
    dpsi = (X(plo) * unit, X(phi) * unit)
    deps = (X(elo) * unit, X(ehi) * unit)
    epm, thm = Fr(X(EP), QQ), Fr(X(TH), QQ)
    e_lo, e_hi = floor((epm + deps[0]) * L), ceil((epm + deps[1]) * L)
    sE, cE = m1.trig(K, par, e_lo, e_hi)
    cosE = (Fr(X(cE[1]), Dn), Fr(X(cE[2]), Dn))
    prods = [a * b for a in dpsi for b in cosE]
    ee = (min(prods), max(prods))
    t_lo, t_hi = floor((thm + ee[0]) * L), ceil((thm + ee[1]) * L)
    shift = (t_lo // L) * L
    t_lo, t_hi = t_lo - shift, t_hi - shift
    out = dict(th_mean_cell=th_mean_cell, t=(t_lo, t_hi), e=(e_lo, e_hi), dpsi=dpsi, deps=deps, ee=ee,
               thm=thm % 1, epm=epm, cells={}, width={})
    return out, sE, cE


def chart2(m1, K, par, inst, md, counts=None, mark=None):
    """n1's chart() with clocks2 and the site's latitude taken from par."""
    N, L = par.N, par.L
    out, sE, cE = clocks2(m1, K, par, inst, md, mark)
    (t_lo, t_hi), (e_lo, e_hi) = out['t'], out['e']
    PHJ = par.lat * L / 360
    assert PHJ.denominator == 1
    PHJ = int(PHJ)
    sF, cF = m1.trig(K, par, PHJ, PHJ)
    uc = L // N
    trig, decide, bracket = m1.trig, m1.decide, m1.bracket
    Undecided, Straddle = m1.Undecided, m1.Straddle

    def note(name, n0):
        if counts is not None:
            counts[name] = len(K.signs) - n0

    def lam_cell(Xt, kx, Yt, ky, Cfn, kc):
        sx, sy = decide(K, par, Xt, kx), decide(K, par, Yt, ky)
        if sx == 0 or sy == 0:
            raise Undecided('quadrant')
        q = {(1, 1): 0, (-1, 1): 1, (-1, -1): 2, (1, -1): 3}[(sx, sy)]
        lo, hi = q * N // 4, (q + 1) * N // 4
        while hi - lo > 1:
            mid = (lo + hi) // 2
            sb, cb = trig(K, par, mid * uc, mid * uc)
            s = decide(K, par, Cfn(sb, cb), kc)
            if s > 0:
                lo = mid
            elif s < 0:
                hi = mid
            else:
                raise Undecided('cell edge')
        return lo

    for name, Hdeg in m1.H_CUSPS:
        n0 = len(K.signs)
        Hj = Hdeg * L // 360
        sT, cT = trig(K, par, t_lo + Hj, t_hi + Hj)
        sH, cH = trig(K, par, Hj, Hj)
        out['cells'][name] = lam_cell(
            [(1, [cT, cE, cF]), (-1, [sF, sH, sE])], 3, [(1, [sT, cF])], 2,
            lambda sb, cb: [(1, [sT, cF, cb]), (-1, [cT, cE, cF, sb]), (1, [sF, sH, sE, sb])], 4)
        note(name, n0)
    for name, m in m1.P_CUSPS:
        n0 = len(K.signs)

        def f(j):
            try:
                sA, _ = trig(K, par, t_lo + m * j, t_hi + m * j)
                _, c3 = trig(K, par, 3 * j, 3 * j)
            except Straddle:
                return 0
            return decide(K, par, [(1, [sA, sE, sF]), (1, [c3, cE, cF])], 3)
        lo, hi = bracket(f, 0, L // 6)
        if m > 0:
            a_lo, a_hi = t_lo + m * lo, t_hi + m * hi
        else:
            a_lo, a_hi = t_lo + L // 2 + m * hi, t_hi + L // 2 + m * lo
        sA, cA = trig(K, par, a_lo, a_hi)
        out['cells'][name] = lam_cell([(1, [cA, cE])], 2, [(1, [sA])], 1,
                                      lambda sb, cb: [(1, [sA, cb]), (-1, [cA, cE, sb])], 3)
        out['width'][name] = hi - lo
        note(name, n0)
    return out


def controls_ok(ctl):
    ok = True
    for v in ctl.values():
        if isinstance(v, bool):
            ok = ok and v
        elif isinstance(v, str) and '/' in v:
            a, c = v.split('/')
            ok = ok and a == c
        elif isinstance(v, str):
            ok = ok and v == 'agree'
    return ok


class Cfgs:
    """One contract configuration per clock sister Q x L; the four controls run on each before it is used."""
    def __init__(self, m1, md):
        self.m1, self.md, self.cache = m1, md, {}
        self.A_CAL = 86400 * 7 * lcm(37960, 2880000)

    def base(self):
        return self.m1.ct.Config(sisters=SIX + (self.A_CAL,), extension=(17, 19))

    def get(self, par):
        if par.L not in self.cache:
            cfg = self.m1.ct.Config(sisters=SIX + (self.A_CAL, self.md.QQ * par.L), extension=(17, 19))
            t0 = time.perf_counter_ns()
            ctl = self.m1.ct.run_controls(cfg)
            self.cache[par.L] = (cfg, ctl, (time.perf_counter_ns() - t0) // 10 ** 6)
        return self.cache[par.L]


def run_instant(m1, md, cf, site, N, notch, inst, engine=True):
    """Judge first (plain exact integers), escalating the notch on Undecided / Straddle; then the engine at that notch."""
    g, n, Pd = notch
    tries, raised = 0, []
    while True:
        par = make_par(m1, site, N, g, n, Pd)
        m1.JK.signs.clear()
        m1.JK.bits.clear()
        try:
            rj = chart2(m1, m1.JK, par, inst, md)
            break
        except (m1.Undecided, m1.Straddle) as e:
            raised.append(type(e).__name__)
            tries += 1
            g, n, Pd = g + 2, n + 2, Pd + 3
            if tries > 8:
                raise
    rec = dict(par=par, rj=rj, jsigns=len(m1.JK.signs), tries=tries, raised=raised, engine=False)
    if engine:
        cfg, ctl, _ = cf.get(par)
        m1.E.reset(cfg, ('candidate instant', inst['x']))
        m1.E.n_cell = 0
        jsig = list(m1.JK.signs)
        m1.EK.signs.clear()
        re_ = chart2(m1, m1.EK, par, inst, md)
        keys = ('cells', 't', 'e', 'dpsi', 'deps', 'ee', 'thm', 'epm', 'th_mean_cell', 'width')
        same = all(re_[k] == rj[k] for k in keys)
        diff = sum(1 for a, c in zip(m1.EK.signs, jsig) if a != c) + abs(len(m1.EK.signs) - len(jsig))
        rec.update(engine=True, same=same, sign_diff=diff, sign_reads=len(m1.EK.signs),
                   counts=dict(sign_reads=m1.E.n_read, cell_calls=m1.E.n_cell, ingests=m1.E.n_ingest,
                               admits=m1.E.n_admit, tray_steps=m1.E.n_ops, lifts=m1.E.n_lift),
                   rung=m1.rung_of(m1.E.maxP), pair_bits=m1.E.maxP.bit_length())
    return rec
