#!/usr/bin/env python3
"""natal_nodes.py -- the drivers of the eight test nodes (N1 N2 N3 N4 N5 N8 N10 N12). Generic: a chart is passed in.
Every function returns (text, data); the caller prints text and saves it. No floating point on the exact path: the baseline
(IEEE 754) comparators are only reached through natal_baseline_ieee754.baseline_ieee754_*, and they are labelled where shown.

Run (from a cell that starts in /home/claude/results):
    import sys; sys.path.insert(0, '/home/claude/results/natalEngine')
    import natal_lib as nl, natal_systems as ns, natal_nodes as nn
    ch = nn.chart_of('S1')            # S1, S2, S3: public synthetic charts (synthetic_charts.json); any other name reads the chart spec
                                      # from natalEngine/hold/birth_input.json (not pushed)
    text, data = nn.n2_hint(ch); print(text)
Node drivers: n1_systems (N1), n2_hint / n2_negative (N2), n3_rb / n3_poison (N3), n4_bound (N4), n5_native + setup_report (N5),
n8_polar / n8_cost / baseline_ieee754_n8_roots_above (N8), n10_compiled (N10), n12_trace (N12), combined_table (all together).
"""
import time, json
from fractions import Fraction as Fr
import natal_lib as nl
import natal_systems as ns
import natal_baseline_ieee754 as bl
from natal_lib import ct, E, EK, JK, Par, RING, QQ

SYNTH = {
    'S1': dict(utc=[2012, 6, 15, 3, 47, 29], lat='193/4', lon_east='23/2'),
    'S2': dict(utc=[1995, 11, 2, 20, 13, 51], lat='213/10', lon_east='-789/5'),
    'S3': dict(utc=[2023, 1, 9, 7, 5, 12], lat='-339/10', lon_east='756/5'),
}
RES = [('1 degree', 360, (0, 5, 6)), ('1 arcminute', 21600, (2, 7, 8)), ('1 arcsecond', 1296000, (5, 9, 10)),
       ('0.001 arcsecond', 1296000 * 10 ** 3, (7, 11, 14)), ('0.000001 arcsecond', 1296000 * 10 ** 6, (7, 13, 17))]
SYSTEMS = ns.SYSTEMS


def chart_of(name, hold_path='natalEngine/hold/birth_input.json'):
    if name in SYNTH:
        s = SYNTH[name]
        return nl.Chart(s['utc'], s['lat'], s['lon_east'], name)
    return nl.Chart.from_spec(hold_path)


def tab(rows, head):
    w = [max(len(str(r[i])) for r in [head] + rows) for i in range(len(head))]
    f = lambda r: '  ' + '  '.join(str(c).rjust(w[i]) if i else str(c).ljust(w[i]) for i, c in enumerate(r))
    return '\n'.join([f(head)] + [f(r) for r in rows])


def stage_rows(rec):
    out = []
    for (sj, vb, nread), (se, rung, pb, ops, rd, lf, ing, adm, nx) in zip(rec['stages_judge'], rec['stages_engine']):
        out.append((sj, vb, rung, pb, f'{ops:,}', f'{rd:,}', f'{lf:,}', nx))
    return out


# ---------------------------------------------------------------- N4
N4_VARIANTS = [('first run: operand keeps its lifted state, bound (|k|+1)P', True, 'n1'),
               ('balanced bound, operand keeps its lifted state', True, 'balanced'),
               ('first-run bound, operand not changed by a lift', False, 'n1'),
               ('balanced bound, operand not changed by a lift', False, 'balanced')]


def n4_bound(ch, N=1296000, notch=(5, 9, 10), systems=('regiomontanus', 'placidus'), tables=True):
    """The lifting bound. A small negative value has winding k = -1 on every rung, so the first run's bound (|k| + 1) P prices it as 2 P
    once its operand has been lifted (the first run lets an operand keep the lifted state). The balanced bound counts the winding from
    the signed shell reading, so a small value of either sign has winding 0 and its bound is its shell reading."""
    lines = [f'N4 lifting bound, chart {ch.label}, N = {N:,}, systems {", ".join(systems)}']
    recs = []
    for i, (lab, sticky, mode) in enumerate(N4_VARIANTS):
        rec = ns.run(ch, N, list(systems), notch, engine=True, controls=(i == 0), bound_mode=mode, sticky=sticky)
        recs.append(rec)
        if tables and i in (0, 1):
            lines.append(f'  [{lab}]  notch {rec["notch"]}; cells equal the judge: {rec["same_cells"]}; sign differences {rec["sign_diffs"]}')
            lines.append(tab(stage_rows(rec), ('layer', 'value bits', 'rung', 'pair bits', 'tray steps', 'reads', 'lifts', 'boundary reads')))
    # shadow check on the clock layer: the boundary read equals the plain value after every step
    r0 = recs[0]
    sh = {}
    for lab, sticky, mode in N4_VARIANTS:
        par = r0['par']
        E.reset(nl.make_cfg(par, False), ('chart', ch.X), bound_mode=mode, sticky=sticky, shadow=True)
        EK.reset()
        marks = []
        try:
            out = nl.clocks(EK, par, ch, lambda st, v: marks.append((st, nl.rung_of(E.maxP), E.maxP.bit_length(), E.n_ops)))
            sh[lab] = dict(ok=True, clocks_equal=(out['t'], out['e']) == (r0['t'], r0['e']), marks=marks)
        except AssertionError as e:
            sh[lab] = dict(ok=False, err=str(e), marks=marks)
    clk = lambda rec: next(r for r in rec['stages_engine'] if r[0].startswith('clock polynomials'))[1]
    nut = lambda rec: next(r for r in rec['stages_engine'] if r[0].startswith('nutation sums'))[1]
    rows = []
    for (lab, sticky, mode), rec in zip(N4_VARIANTS, recs):
        rows.append((lab, clk(rec), nut(rec), rec['rung'], f"{rec['ops']:,}", f"{rec['lifts']:,}", rec['cells'] == r0['cells'], rec['sign_diffs'],
                     'passes' if sh[lab]['ok'] else 'FAILS'))
    lines.append(tab(rows, ('variant', 'clock rung', 'nutation rung', 'cusp rung', 'tray steps', 'lifts', 'cells = first run', 'sign diffs', 'shadow check (clock layer)')))
    return '\n'.join(lines), dict(rows=rows, recs=recs, shadow=sh)


# ---------------------------------------------------------------- N1
def ring_deg(k, N):
    return Fr(360 * k, N)


def baseline_ieee754_compare(rec, ch, N, systems, app=True, tol_closed=1e-9, tol_app_placidus=3e-7):
    """baseline (IEEE 754): engine cells against the own float port and the app's code on the same clocks. Counts equal / off by one / wrong."""
    L = rec['par'].L
    th = float(Fr(sum(rec['t']), 2 * L) * 360)            # baseline (IEEE 754) only: the clocks as float degrees
    ep = float(Fr(sum(rec['e']), 2 * L) * 360)
    lat = float(ch.lat)
    cases = [dict(id='c', ramc_deg=th, eps_deg=ep, lat_deg=lat)]
    appres = bl.baseline_ieee754_app(cases)['c'] if app else None
    out = {}
    for s in systems:
        cells = rec['cells'][s]
        try:
            own = bl.baseline_ieee754_cusps(s, th, ep, lat)
        except ValueError as e:
            own = None
        ap = None
        if app and not isinstance(appres[s], dict):
            ap = bl.baseline_ieee754_app_six(appres[s])
        row = {}
        for tag, ref, tol in (('own', own, tol_closed if s != 'placidus' else tol_app_placidus), ('app', ap, tol_closed if s != 'placidus' else tol_app_placidus)):
            if ref is None:
                row[tag] = None
                continue
            eq = off = wrong = 0
            for h in ns.HOUSES:
                lam = ref[h]
                b = bl.baseline_ieee754_cell(lam, N)
                d = (cells[h] - b + N // 2) % N - N // 2
                if d == 0:
                    eq += 1
                    continue
                lo, hi = 360.0 * cells[h] / N, 360.0 * (cells[h] + 1) / N
                dist = min(abs((lam - lo + 180) % 360 - 180), abs((lam - hi + 180) % 360 - 180))
                if abs(d) == 1 and dist <= tol:
                    off += 1
                else:
                    wrong += 1
            row[tag] = (eq, off, wrong)
        out[s] = row
    return out


def n1_systems(ch, resolutions=(('1 degree', 360, (0, 5, 6)), ('1 arcsecond', 1296000, (5, 9, 10))), systems=SYSTEMS, per_system=True, app=True, bound_mode='balanced', sticky=True):
    lines = [f'N1 other quadrant systems, chart {ch.label}']
    data = {}
    for label, N, notch in resolutions:
        lines.append(f'  resolution {label} (N = {N:,})')
        rows = []
        for s in (systems if per_system else ['ALL']):
            sysl = [s] if per_system else list(systems)
            t0 = time.perf_counter()
            rec = ns.run(ch, N, sysl, notch, engine=True, controls=True, bound_mode=bound_mode, sticky=sticky)
            cmp_ = baseline_ieee754_compare(rec, ch, N, sysl, app=app) if N <= 1296000 * 1000 else {}
            eq_ej = rec['same_cells'] and rec['sign_diffs'] == 0
            ctl_ok = rec['controls'].get('distinct primary tuples') == 30030 and rec['controls'].get('T05 incompatible pair refused') is True \
                and rec['controls'].get('T08b single-tray step refused') is True and rec['controls'].get('O8 foreign splice refused') is True \
                and rec['controls'].get('T03f off-by-one caught') == '8486/8486'
            tot = lambda tag: tuple(sum(c[tag][i] for c in cmp_.values() if c.get(tag)) for i in range(3)) if cmp_ else None
            for s2 in sysl:
                if s2 in cmp_:
                    pass
            rows.append((s, f"{rec['notch']}", f"{rec['sign_reads']:,}", f"{rec['sign_bits_max']:,}", rec['rung'], f"{rec['ops']:,}",
                         f"{rec['engine_ms']:,}", 'yes' if eq_ej else 'NO', 'yes' if ctl_ok else 'NO',
                         '/'.join(map(str, tot('own'))) if cmp_ else '-', '/'.join(map(str, tot('app'))) if cmp_ and any(c.get('app') for c in cmp_.values()) else '-'))
            data[(label, s)] = dict(rec=rec, cmp=cmp_)
        lines.append(tab(rows, ('system', 'notch', 'sign reads', 'max bits', 'rung', 'tray steps', 'engine ms', 'engine = judge', 'controls', 'baseline (IEEE 754) float port eq/off1/wrong', 'baseline (IEEE 754) app code eq/off1/wrong')))
    return '\n'.join(lines), data


# ---------------------------------------------------------------- N8
EPS_DEG, N8_THETAS = Fr('23.44'), (Fr('37.2'), Fr('211.6'))


def baseline_ieee754_n8_case(cid, t, e, L, latf):
    """baseline (IEEE 754): one app case from the engine's clock intervals."""
    return dict(id=cid, ramc_deg=float(Fr(sum(t), 2 * L) * 360), eps_deg=float(Fr(sum(e), 2 * L) * 360), lat_deg=float(latf))


def baseline_ieee754_n8_refused(th, latf):
    """baseline (IEEE 754): what the own float port and the app's code return on the same clocks where the engine refuses."""
    cs = [dict(id='r', ramc_deg=float(th), eps_deg=float(EPS_DEG), lat_deg=float(latf))]
    ap = bl.baseline_ieee754_app(cs)['r']['placidus']
    ap_txt = 'refuses' if isinstance(ap, dict) else 'returns cusps'
    try:
        bl.baseline_ieee754_cusps('placidus', float(th), float(EPS_DEG), float(latf))
        own_txt = 'returns cusps'
    except ValueError:
        own_txt = 'no bracket'
    return own_txt, ap_txt


def baseline_ieee754_n8_compare(rec, latf, app_entry, N, tol=3e-7):
    """baseline (IEEE 754): Placidus cells of one run against the own float port and the app's code; (equal, off by one, wrong) each."""
    cmp_ = {}
    a_in = baseline_ieee754_app_in(rec, latf)
    for tag, ref in (('own', bl.baseline_ieee754_cusps('placidus', a_in[0], a_in[1], float(latf))),
                     ('app', bl.baseline_ieee754_app_six(app_entry) if not isinstance(app_entry, dict) else None)):
        if ref is None:
            cmp_[tag] = None
            continue
        eq = off = wrong = 0
        for h in ns.HOUSES:
            b = bl.baseline_ieee754_cell(ref[h], N)
            d = (rec['cells']['placidus'][h] - b + N // 2) % N - N // 2
            if d == 0:
                eq += 1
            else:
                lo, hi = 360.0 * rec['cells']['placidus'][h] / N, 360.0 * (rec['cells']['placidus'][h] + 1) / N
                dist = min(abs((ref[h] - lo + 180) % 360 - 180), abs((ref[h] - hi + 180) % 360 - 180))
                if abs(d) == 1 and dist <= tol:
                    off += 1
                else:
                    wrong += 1
        cmp_[tag] = (eq, off, wrong)
    return cmp_


def given_cells(theta_deg, eps_deg=EPS_DEG):
    def f(par):
        t = (theta_deg * par.L / 360).__floor__()
        e = (eps_deg * par.L / 360).__floor__()
        return (t, t + 1, e, e + 1)
    return f


def n8_polar(N=1296000, notch=(5, 9, 10), lats=('0.5', '30', '60', '65', '66', '66.5', '66.55', '66.559', '66.5599', '66.56', '66.5601', '66.561', '66.57', '67', '70', '80', '89'),
             thetas=N8_THETAS, bound_mode='balanced'):
    """The semi-arc bracket (0, 60 degrees) for the Placidus family against latitude. The clocks are supplied as lattice cells (obliquity 23.44 degrees,
    whose polar circle is 66.56 degrees), so the scan is of the bracket only."""
    rows, cases, store = [], [], []
    ctl_done = False
    for hemi in ('N', 'S'):
        for lat in lats:
            latf = Fr(lat) * (1 if hemi == 'N' else -1)
            ch = nl.Chart([2000, 1, 1, 12, 0, 0], latf, 0, 'scan')
            for th in thetas:
                gf = given_cells(th)
                rec = ns.run(ch, N, ['placidus'], notch, engine=True, controls=not ctl_done, given_fn=gf)
                ctl_done = True
                un = ns.run(ch, N, ['placidus'], notch, engine=False, given_fn=gf, check_polar=False, verify_ends=True) if rec.get('refused') else None
                cid = f'{hemi}{lat}_{th}'
                par = rec['par']
                if not rec.get('refused'):
                    t, e = rec['t'], rec['e']
                    cases.append(baseline_ieee754_n8_case(cid, t, e, par.L, latf))
                store.append((hemi, lat, th, rec, un, cid, latf))
    app = bl.baseline_ieee754_app(cases) if cases else {}
    ctl_ok = None
    for hemi, lat, th, rec, un, cid, latf in store:
        if rec.get('refused'):
            # the app and the float port on the same clocks, for what they return where the engine refuses
            own_txt, ap_txt = baseline_ieee754_n8_refused(th, latf)
            # unchecked first-run route (the judge): does it return a cell?
            un_txt = 'refused by the end reads' if un.get('refused') else 'returns cells'
            rows.append((hemi, lat, str(th), 'REFUSED', f"{rec['refused'][1][:38]}", 'yes' if rec.get('engine_refused') else 'NO', own_txt, ap_txt, un_txt))
            continue
        cmp_ = baseline_ieee754_n8_compare(rec, latf, app[cid]['placidus'], N)
        okj = rec['same_cells'] and rec['sign_diffs'] == 0
        rows.append((hemi, lat, str(th), 'cells', f"notch {rec['notch']} reads {rec['sign_reads']}", 'yes' if okj else 'NO',
                     '/'.join(map(str, cmp_['own'])), '/'.join(map(str, cmp_['app'])) if cmp_['app'] else 'refuses', '-'))
        if ctl_ok is None:
            ctl_ok = rec.get('controls')
    head = ('side', 'latitude', 'sidereal angle', 'result', 'detail', 'engine=judge / engine refused', 'baseline (IEEE 754) float port', 'baseline (IEEE 754) app code', 'unchecked first-run route')
    lines = ['N8 Placidus family against latitude (clocks supplied: obliquity 23.44 degrees, polar circle at 66.56 degrees), N = %s' % f'{N:,}', tab(rows, head)]
    return '\n'.join(lines), dict(rows=rows, controls=ctl_ok)


def baseline_ieee754_app_in(rec, latf):
    """baseline (IEEE 754): the engine's clock intervals as float degrees (the comparator's input)."""
    L = rec['par'].L
    return float(Fr(sum(rec['t']), 2 * L) * 360), float(Fr(sum(rec['e']), 2 * L) * 360)


def n8_cost(N=1296000, notch=(5, 9, 10), deltas=('1', '0.1', '0.01', '0.001', '0.0001', '0.00001'), bound_mode='balanced'):
    """What the bracket costs on the approach to the polar circle: latitude 66.56 - delta."""
    rows = []
    for d in deltas:
        latf = Fr('66.56') - Fr(d)
        ch = nl.Chart([2000, 1, 1, 12, 0, 0], latf, 0, 'scan')
        t0 = time.perf_counter()
        rec = ns.run(ch, N, ['placidus'], notch, engine=True, controls=False, given_fn=given_cells(Fr('37.2')), max_raise=12)
        if rec.get('refused'):
            rows.append((d, 'REFUSED', rec['refused'][1][:30], '', '', '', ''))
            continue
        rows.append((d, f"{rec['notch']}", rec['raised_n'], f"{rec['sign_reads']:,}", f"{rec['sign_bits_max']:,}", rec['rung'], f"{rec['engine_ms']:,}"))
    return tab(rows, ('66.56 minus (degrees)', 'notch', 'raises', 'sign reads', 'max bits', 'rung', 'engine ms')), rows


# ---------------------------------------------------------------- N2
def reads_per_cusp(rec, systems):
    """Engine reads per cusp, each semi-arc cusp counted with the full reads of its own root bracket."""
    ce, rr = rec['counts_engine'], rec['hint']['root_reads']
    out = {}
    for s in systems:
        for h in ns.HOUSES:
            own = ce.get((s, h))
            if own is None:
                continue                                    # shared with an earlier system (same cusp)
            m = ns.SEMI_ARC.get(s, {}).get(h)
            out[(s, h)] = own + (rr.get(m, 0) if m is not None else 0)
    return out


def n2_hint(ch, resolutions=RES, systems=('regiomontanus', 'placidus'), bound_mode='balanced', native=False, prov='series'):
    rows, data = [], {}
    for label, N, notch in resolutions:
        t0 = time.perf_counter()
        rb = ns.run(ch, N, list(systems), notch, engine=True, controls=False, bound_mode=bound_mode, native=native, prov=prov)
        rh = ns.run(ch, N, list(systems), rb['notch'], engine=True, controls=True, bound_mode=bound_mode, native=native, prov=prov, hint=True)
        rpc = reads_per_cusp(rh, systems)
        eq = rb['cells'] == rh['cells'] and rh['same_cells'] and rh['sign_diffs'] == 0
        mx = max(rpc.values())
        rows.append((label, f"{rh['notch']}", f"{rb['sign_reads']:,}", f"{rh['sign_reads']:,}", len(rpc), mx, min(rpc.values()),
                     rh['hint']['fallbacks'], f"{rh['hint']['first_try']}/{len(rpc) - sum(1 for k in rpc if k[1] in ('h10', 'h1') and False)}",
                     f"{rb['sign_bits_max']:,}", f"{rh['sign_bits_max']:,}", f"{rb['ops']:,}", f"{rh['ops']:,}", f"{rb['engine_ms']:,}", f"{rh['engine_ms']:,}", 'yes' if eq else 'NO'))
        data[label] = dict(rb=rb, rh=rh, rpc=rpc)
    head = ('resolution', 'notch', 'reads bisection', 'reads hint', 'cusps', 'max reads/cusp', 'min', 'fallbacks', 'first-try cells', 'max bits bis', 'max bits hint',
            'steps bis', 'steps hint', 'ms bis', 'ms hint', 'cells equal')
    return f'N2 hint + two edge reads, chart {ch.label}, systems {", ".join(systems)}\n' + tab(rows, head), data


def n2_negative(ch, N=1296000, notch=(5, 9, 10), systems=('regiomontanus', 'placidus'), bound_mode='balanced'):
    """Perturbed candidates: the reads refuse or correct them; the cell returned is the judge's, never a wrong cell."""
    base = ns.run(ch, N, list(systems), notch, engine=True, controls=False, bound_mode=bound_mode)
    rows = []
    for lab, sh, shr in (('candidate +1 cell', 1, 0), ('candidate -1 cell', -1, 0), ('candidate +2 cells', 2, 0), ('candidate -2 cells', -2, 0),
                         ('candidate +3 cells', 3, 0), ('candidate in another quadrant (+N/4)', N // 4, 0), ('candidate on the opposite point (+N/2)', N // 2, 0),
                         ('root bracket moved +1 cell', 0, 1), ('root bracket moved -5 cells', 0, -5), ('both: +2 cells and root +1', 2, 1)):
        rh = ns.run(ch, N, list(systems), base['notch'], engine=True, controls=False, bound_mode=bound_mode, hint=True, shift=sh, shift_root=shr)
        rows.append((lab, 'yes' if rh['cells'] == base['cells'] else 'NO (WRONG)', 'yes' if rh['same_cells'] and rh['sign_diffs'] == 0 else 'NO',
                     rh['hint']['fallbacks'], rh['hint']['first_try'], f"{rh['sign_reads']:,}"))
    return f'N2 perturbed candidates, chart {ch.label}, N = {N:,}\n' + tab(rows, ('perturbation', 'cells = judge/bisection', 'engine = judge', 'fallbacks to bisection', 'cells certified on the first candidate', 'sign reads')), rows


# ---------------------------------------------------------------- N3
def n3_rb(ch, resolutions=RES[:3], systems=('regiomontanus', 'placidus'), hint=False, bound_mode='balanced', native=False, margin_bits=0):
    rows, data = [], {}
    for label, N, notch in resolutions:
        rs = ns.run(ch, N, list(systems), notch, engine=True, controls=False, bound_mode=bound_mode, native=native, hint=hint, prov='series')
        rr = ns.run(ch, N, list(systems), rs['notch'], engine=True, controls=True, bound_mode=bound_mode, native=native, hint=hint, prov='rb', margin_bits=margin_bits)
        ph = rr['phases']
        eq = rs['cells'] == rr['cells'] and rr['same_cells'] and rr['sign_diffs'] == 0
        cusp = ph.get('cusp', (0, 0))
        cert = ph.get('cert', (0, 0))
        rows.append((label, f"{rr['notch']}", f"{rs['sign_reads']:,}", f"{rs['sign_bits_max']:,}", f"{cusp[0]:,}", f"{cusp[1]:,}", f"{cert[0]:,}", f"{cert[1]:,}",
                     rr['rb']['witness'], f"{rs['ops']:,}", f"{rr['ops']:,}", f"{rs['engine_ms']:,}", f"{rr['engine_ms']:,}", rr['rung'], 'yes' if eq else 'NO'))
        data[label] = dict(rs=rs, rr=rr)
    head = ('resolution', 'notch', 'series reads', 'series max bits', 'RB cusp reads', 'RB cusp max bits', 'RB certificate reads', 'certificate max bits',
            'fixed angles', 'steps series', 'steps RB', 'ms series', 'ms RB', 'RB rung', 'cells equal')
    return f'N3 rational half-angle brackets ({"hint route" if hint else "bisection route"}), chart {ch.label}, systems {", ".join(systems)}\n' + tab(rows, head), data


def n3_poison(ch, N=1296000, notch=(5, 9, 10), systems=('regiomontanus', 'placidus'), count=12, engine_count=4):
    """A witness moved outside its bound is refused by the certificate read (judge for the first `count` angles, engine for the first few).
    A poison that leaves the witness unchanged (an angle whose bound is exactly 0) is not a violation and is listed apart."""
    rows = []
    base = ns.run(ch, N, list(systems), notch, engine=False, prov='rb')
    for kind in ('t1', 't2'):
        res = {'judge': [0, 0, 0], 'engine': [0, 0, 0]}
        for who, cnt in (('judge', count), ('engine', engine_count)):
            for n in range(cnt):
                try:
                    r = ns.run(ch, N, list(systems), base['notch'], engine=(who == 'engine'), controls=False, prov='rb', rb_poison=(n, kind))
                    if r['rb']['poison_effective']:
                        res[who][1] += 1                    # moved witness accepted: a failure
                    else:
                        res[who][2] += 1
                except nl.WitnessRefused:
                    res[who][0] += 1
        rows.append((kind, f"judge: {res['judge'][0]} refused, {res['judge'][1]} ACCEPTED, {res['judge'][2]} unchanged", f"engine: {res['engine'][0]} refused, {res['engine'][1]} ACCEPTED, {res['engine'][2]} unchanged", count, engine_count))
    return tab(rows, ('poisoned witness', 'judge reads', 'engine reads', 'angles tried (judge)', 'angles tried (engine)')), rows


# ---------------------------------------------------------------- N5
def setup_report(par, native, tag):
    """The setup report the instance contract asks for (primary, each sister with d = gcd(M, A) and the lanes it guards, controls)."""
    cfg = nl.make_cfg(par, native)
    M = nl.M
    from math import gcd
    lines = ['  primary Safe Basis (2, 3, 5, 7, 11, 13), M = 30,030, intact; extension lanes (17, 19)']
    for a in cfg.sisters:
        d = gcd(M, a)
        lines.append(f"  sister {a if a.bit_length() < 70 else str(a.bit_length()) + '-bit modulus'}: d = gcd(M, A) = {d:,}, lanes guarded {sorted(ct._primes_of(d))}")
    lines.append(f'  starting offset: the instant X (UT seconds since Julian Day 0.0), source tag {tag!r}; declared dependent registers: 73 (calendar), 487 (clocks)')
    lines.append('  K reads and transductions that run: K_signed at every sign read; transduce through q x L (cell) and through q; lap through S (N12)')
    return cfg, '\n'.join(lines)


def n5_native(ch, N=1296000, notch=(5, 9, 10), systems=('regiomontanus', 'placidus'), bound_mode='balanced', hint=True, prov='series'):
    r0 = ns.run(ch, N, list(systems), notch, engine=True, controls=True, native=False, bound_mode=bound_mode, hint=hint, prov=prov)
    r1 = ns.run(ch, N, list(systems), r0['notch'], engine=True, controls=True, native=True, bound_mode=bound_mode, hint=hint, prov=prov)
    ok = lambda r: r['controls'].get('distinct primary tuples') == 30030 and r['controls'].get('T05 incompatible pair refused') is True \
        and r['controls'].get('T08b single-tray step refused') is True and r['controls'].get('O8 foreign splice refused') is True \
        and r['controls'].get('T03f off-by-one caught') == '8486/8486'
    rows = []
    for lab, r in (('boundary reads between the layers (first run)', r0), ('declared sisters D x L, read through them (N5)', r1)):
        rows.append((lab, f"{r['notch']}", r['n_X'], f"{r['sign_reads']:,}", r['rung'], f"{r['ops']:,}", f"{r['engine_ms']:,}", 'yes' if r['same_cells'] and r['sign_diffs'] == 0 else 'NO',
                     'yes' if ok(r) else 'NO', 'yes' if r['cells'] == r0['cells'] else 'NO'))
    return f'N5 native clocks, chart {ch.label}, N = {N:,}\n' + tab(rows, ('route', 'notch', 'boundary reads (X)', 'sign reads', 'rung', 'tray steps', 'engine ms', 'engine = judge', 'four controls', 'cells = first route')), (r0, r1)


# ---------------------------------------------------------------- N12
LW = 2 ** 20                                   # laps are read modulo LW (a declared sister QQ x LW): +-524,288 turns of the sidereal angle, about +-1,400 years


def th_plain(ch, X):
    """The mean local sidereal angle of the instant X, in units 1/QQ turn: the same polynomial as the clock layer, on plain integers (a hint)."""
    tv = X - nl.J2000
    a = nl.POLY['gmst']
    return tv * (a[1] * nl.C * nl.C) + tv * tv * (a[2] * nl.C) + tv ** 3 * a[3] + a[0] * nl.C ** 3 + ch.LON7 * nl.C ** 3


def first_X_with_th_at_least(ch, v, lo=-4 * 10 ** 10, hi=4 * 10 ** 10):
    """The first integer instant whose mean sidereal angle reaches v (units 1/QQ turn); the angle is increasing in X."""
    ch0 = ch
    base = nl.J2000
    lo, hi = base + lo, base + hi
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if th_plain(ch0, mid) >= v:
            hi = mid
        else:
            lo = mid
    return hi


def cusp_cell_at(ch, X, N, notch, system, house, lap_S, extra=(), engine=False):
    rec = ns.run(ch.at(X - ch.X), N, [system], notch, engine=engine, controls=False, only=(house,), hint=True, lap_S=lap_S, cfg_extra=extra)
    return rec['cells'][system][house], rec['W'], rec


def n12_trace(ch, N=1296000, notch=(5, 9, 10), system='regiomontanus', house='h1', bound_mode='balanced', days_each_side=150, count_resolutions=(21600, 1296000)):
    lines = [f'N12 winding class carried beside the lane; trace of one cusp back to the instant, chart {ch.label}, {system} {house}, N = {N:,}']
    S = nl.QQ * LW
    extra = (S,)
    # forward on the engine: the cusp cell and the lap, from the instant
    fwd = ns.run(ch, N, [system], notch, engine=True, controls=True, only=(house,), hint=True, lap_S=S, cfg_extra=extra, bound_mode=bound_mode)
    k_obs, W_obs = fwd['cells'][system][house], fwd['W']
    notch = fwd['notch']
    lines.append(f"  forward on the engine: sister QQ x 2^20 declared (d = gcd(M, A) = 30 as for QQ x L); lap read: engine {fwd['W_engine']} = judge {fwd['W']} ({fwd['W_engine'] == fwd['W']}); controls hold: "
                 f"{fwd['controls'].get('T05 incompatible pair refused') is True and fwd['controls'].get('T08b single-tray step refused') is True and fwd['controls'].get('O8 foreign splice refused') is True and fwd['controls'].get('T03f off-by-one caught') == '8486/8486'}; "
                 f"sign reads {fwd['sign_reads']}; the lap costs 2 transductions and one integer division, no inverse")
    ok_plain = (th_plain(ch, ch.X) // nl.QQ) % LW == W_obs
    lines.append(f"  lap equals floor(TH / QQ) mod 2^20 on plain integers: {ok_plain}")
    # the inverse
    W_true = W_obs if W_obs < LW // 2 else W_obs - LW
    X0 = first_X_with_th_at_least(ch, W_true * nl.QQ)
    X1 = first_X_with_th_at_least(ch, (W_true + 1) * nl.QQ)
    lines.append(f"  window of the lap: {X1 - X0:,} integer seconds (one sidereal day)")
    cache = {}

    def cell(X):
        if X not in cache:
            cache[X] = cusp_cell_at(ch, X, N, notch, system, house, S, extra)[0]
        return cache[X]
    c0 = cell(X0)
    u_obs = (k_obs - c0) % N
    lo, hi = X0, X1 - 1
    evals0 = len(cache)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if (cell(mid) - c0) % N >= u_obs:
            hi = mid
        else:
            lo = mid
    cands = [x for x in (lo, hi, hi + 1, hi + 2, lo - 1) if X0 <= x < X1 and cell(x) == k_obs]
    cands = sorted(set(cands))
    lines.append(f"  bisection inside the window: {len(cache) - evals0} forward evaluations; candidate instants with the observed cell: {len(cands)}")
    # verify each candidate on the engine: the cell and the lap
    ver = []
    for x in cands:
        c, w, r = cusp_cell_at(ch, x, N, notch, system, house, S, extra, engine=True)
        ver.append((x, c == k_obs and r['W_engine'] == W_obs and r['same_cells'] and r['sign_diffs'] == 0))
    good = [x for x, okk in ver if okk]
    lines.append(f"  engine check of the candidates (cell and lap): {len(good)} pass; recovered instant equals the instant: {good == [ch.X]}")
    cfgA = ct.Config(sisters=nl.SIX + (nl.A_CAL,), extension=(17, 19))

    def addr(x):
        st = ct.State.ingest(cfgA, x, 'chart', x)
        return (st.g.val % 2730, st.lanes[11].val, st.sheet11())
    if good:
        lines.append(f"  address of the recovered instant (shell reading mod 2,730, lane 11, 11-sheet): {addr(good[0])}; address of the instant: {addr(ch.X)}; equal: {addr(good[0]) == addr(ch.X)}")
    # without the lap: how many instants share the cell (counted exactly on days around the instant, scaled by arithmetic)
    cnt_rows = []
    for Nc in count_resolutions:
        kc = cusp_cell_at(ch, ch.X, Nc, notch, system, house, S, extra)[0]
        hits = 0
        evals = 0
        cc = {}

        def cellc(X):
            if X not in cc:
                cc[X] = cusp_cell_at(ch, X, Nc, notch, system, house, S, extra)[0]
            return cc[X]
        for j in range(-days_each_side, days_each_side + 1):
            a0 = first_X_with_th_at_least(ch, (W_true + j) * nl.QQ)
            a1 = first_X_with_th_at_least(ch, (W_true + j + 1) * nl.QQ)
            base = cellc(a0)
            uo = (kc - base) % Nc
            l, h = a0, a1 - 1
            while h - l > 1:
                m = (l + h) // 2
                if (cellc(m) - base) % Nc >= uo:
                    h = m
                else:
                    l = m
            for x in sorted(set((l, h, h + 1, h + 2, h + 3, h + 4))):
                if a0 <= x < a1 and cellc(x) == kc:
                    hits += 1
        days = 2 * days_each_side + 1
        per_day = f'{hits * 10**4 // days // 10**4}.{hits * 10**4 // days % 10**4:04d}'          # exact integer division, truncated at 4 decimals
        cnt_rows.append((f'{Nc:,}', days, hits, f'{hits}/{days} = {per_day}', f'{hits * 73050 // days:,}'))
        evals += len(cc)
    lines.append('  instants that share the cusp cell and the place, counted exactly on the %d days around the instant (every lap, no lap read):' % (2 * days_each_side + 1))
    lines.append(tab(cnt_rows, ('cells on the ring', 'days scanned', 'instants with this cell', 'per day (exact fraction, decimals truncated)', 'scaled to 200 years (73,050 days), floor: ARITHMETIC')))
    lines.append('  with the lap read: 1 candidate day, and the cell then leaves %d integer instant(s) in it' % len(cands))
    return '\n'.join(lines), dict(k=k_obs, W=W_obs, cands=cands, good=good, counts=cnt_rows)


# ---------------------------------------------------------------- N10
def write_tape(tape, cfg, tag, path):
    """The recorded steps of an engine run, one line each, for the compiled replay (see c/natal_replay.c for the format)."""
    n = 0
    with open(path, 'w') as f:
        f.write('T %d %d %s\n' % (1, len(cfg.sisters), ' '.join(str(a) for a in cfg.sisters)))
        for e in tape:
            if e[0] == 'I':
                f.write('I %d %d\n' % (e[1], e[2]))
            elif e[0] == 'O':
                f.write('O %d %d %d %d %d %d %d\n' % e[1:])
                n += 1
            elif e[0] == 'G':
                f.write('G %d %d\n' % (e[1], e[2]))
            elif e[0] == 'C':
                f.write('C %d %d %d %d\n' % (e[1], e[2], e[3], e[4]))
    return n


def py_replay(cfg, path):
    """The same tape on the contract in Python (ct.State): the interpreted side of the N10 comparison. Returns (steps, seconds, bad reads)."""
    lines = open(path).read().split('\n')
    R = ct.Reading
    tag = ('chart', 1)
    st = {}
    n_ops = bad = n_reads = 0
    t0 = time.perf_counter()
    for ln in lines[1:]:
        if not ln:
            continue
        w = ln.split(' ')
        if w[0] == 'I':
            st[int(w[1])] = ct.State.ingest(cfg, int(w[2]), *tag)
        elif w[0] == 'O':
            op, out, a, b, c, la, lb = int(w[1]), int(w[2]), int(w[3]), int(w[4]), int(w[5]), int(w[6]), int(w[7])
            sa = st[a]
            for _ in range(la):
                sa = sa._lifted()
            sb = None
            if b >= 0:
                sb = st[b]
                for _ in range(lb):
                    sb = sb._lifted()
            if sb is None:
                f = {3: lambda x: x + c, 4: lambda x: x * c, 5: lambda x: -x}[op]
                mk = lambda r: R(r.mod, f(r.val), *tag)
                s = sa.but(lanes={p: mk(r) for p, r in sa.lanes.items()}, g=mk(sa.g), adj=mk(sa.adj), low=mk(sa.low),
                           sis={m: mk(r) for m, r in sa.sis.items()}, star=tuple(mk(r) for r in sa.star))
            else:
                f = {0: lambda x, y: x + y, 1: lambda x, y: x - y, 2: lambda x, y: x * y}[op]
                mk = lambda r, q: R(r.mod, f(r.val, q.val), *tag)
                s = sa.but(lanes={p: mk(r, sb.lanes[p]) for p, r in sa.lanes.items()}, g=mk(sa.g, sb.g), adj=mk(sa.adj, sb.adj),
                           low=mk(sa.low, sb.low), sis={m: mk(r, sb.sis[m]) for m, r in sa.sis.items()},
                           star=tuple(mk(r, q) for r, q in zip(sa.star, sb.star)))
            if la:
                st[a] = sa
            if b >= 0 and lb and b != a:
                st[b] = sb
            st[out] = s
            n_ops += 1
        elif w[0] == 'G':
            s = st[int(w[1])]
            s.admit()
            k = s.K_signed()
            r = (1 if k > 0 else -1) if k else (1 if s.pair()[0].val else 0)
            n_reads += 1
            bad += (r != int(w[2]))
        elif w[0] == 'C':
            s = st[int(w[1])]
            q, L, c = int(w[2]), int(w[3]), int(w[4])
            s.admit()
            n_reads += 1
            bad += ((s.transduce(q * L) - s.transduce(q)) // q != c)
    return n_ops, time.perf_counter() - t0, bad, n_reads


def n10_compiled(ch, N=1296000, notch=(5, 9, 10), systems=('regiomontanus', 'placidus'), hint=True, workdir=None, tag='tape', tape_dir=None, keep_tape=False):
    """workdir: folder holding natal_replay.c (default: the c/ folder next to this file); the binary is built in a temporary folder.
    tape_dir: where the tape file (it carries the chart's integers) is written; it is removed after the run unless keep_tape."""
    import subprocess, re, os, tempfile, shutil
    workdir = workdir or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'c')
    tape = []
    rec = ns.run(ch, N, list(systems), notch, engine=True, controls=True, bound_mode='balanced', sticky=True, hint=hint, tape=tape)
    cfg = rec['cfg']
    path = os.path.join(tape_dir or workdir, f'{tag}.txt')
    nops = write_tape(tape, cfg, tag, path)
    size = os.path.getsize(path)
    bindir = tempfile.mkdtemp()
    exe = os.path.join(bindir, 'natal_replay')
    cc = subprocess.run(['nice', '-n', '10', 'gcc', '-O2', '-o', exe, os.path.join(workdir, 'natal_replay.c'), '-l:libgmp.so.10'], capture_output=True, text=True)
    out = {'compile_rc': cc.returncode, 'compile_err': cc.stderr[:600]}
    if cc.returncode:
        return out, rec
    t0 = time.perf_counter()
    run = subprocess.run(['nice', '-n', '10', exe, path], capture_output=True, text=True)
    out.update(rc=run.returncode, stdout=run.stdout, stderr=run.stderr[:400], wall=time.perf_counter() - t0, tape_lines=len(tape), tape_ops=nops, tape_bytes=size)
    pn, pt, pbad, preads = py_replay(cfg, path)
    out.update(py_ops=pn, py_seconds=pt, py_bad=pbad, py_reads=preads, engine_ms=rec['engine_ms'], engine_ops=rec['ops'], engine_reads=rec['sign_reads'])
    shutil.rmtree(bindir)
    if not keep_tape:
        os.remove(path)
    return out, rec


# ---------------------------------------------------------------- all nodes together
def combined_table(ch, resolutions=RES, systems=('regiomontanus', 'placidus')):
    """The first run's route against the route with N2 (hint + two edge reads), N3 (rational brackets), N4 (balanced bound) and N5 (native clocks)."""
    rows, data = [], {}
    for label, N, notch in resolutions:
        r0 = ns.run(ch, N, list(systems), notch, engine=True, controls=True, bound_mode='n1', sticky=True)
        r1 = ns.run(ch, N, list(systems), r0['notch'], engine=True, controls=True, bound_mode='balanced', sticky=True, hint=True, prov='rb', native=True)
        ph = r1['phases']
        cusp, cert = ph.get('cusp', (0, 0)), ph.get('cert', (0, 0))
        ok = lambda r: r['controls'].get('T05 incompatible pair refused') is True and r['controls'].get('T08b single-tray step refused') is True \
            and r['controls'].get('O8 foreign splice refused') is True and r['controls'].get('T03f off-by-one caught') == '8486/8486'
        clk = next(x for x in r1['stages_engine'] if x[0].startswith('clock polynomials'))[1]
        clk0 = next(x for x in r0['stages_engine'] if x[0].startswith('clock polynomials'))[1]
        rows.append((label, f"{r0['notch']}", f"{r0['sign_reads']:,}", f"{r0['sign_bits_max']:,}", r0['rung'], clk0, f"{r0['ops']:,}", f"{r0['engine_ms']:,}", r0['n_X'],
                     f"{cusp[0]:,}+{cert[0]:,}", f"{cusp[1]:,}/{cert[1]:,}", r1['rung'], clk, f"{r1['ops']:,}", f"{r1['engine_ms']:,}", r1['n_X'],
                     'yes' if r0['cells'] == r1['cells'] and r1['same_cells'] and r1['sign_diffs'] == 0 else 'NO', 'yes' if ok(r0) and ok(r1) else 'NO'))
        data[label] = (r0, r1)
    head = ('resolution', 'notch', 'reads (first run)', 'max bits', 'cusp rung', 'clock rung', 'tray steps', 'engine ms', 'X reads',
            'reads cusp+cert (all nodes)', 'max bits cusp/cert', 'cusp rung', 'clock rung', 'tray steps', 'engine ms', 'X reads', 'cells equal', 'controls')
    return f'ALL NODES TOGETHER, chart {ch.label}, systems {", ".join(systems)}: first run (series, bisection, boundary clocks, bound (|k|+1)P) against N4 + N2 + N3 + N5\n' + tab(rows, head), data


def baseline_ieee754_n8_roots_above(lats=('66.5601', '66.561', '66.57', '67', '70', '80', '89'), thetas=N8_THETAS):
    """Baseline (IEEE 754) count of roots of the four Placidus semi-arc equations on (0, 60 degrees) above the polar circle, on a 20,000-point grid."""
    rows = []
    for hemi in (1, -1):
        for lat in lats:
            for th in thetas:
                cnt = [bl.baseline_ieee754_root_count(m, float(th), float(EPS_DEG), hemi * float(lat))[0] for m in (1, 2, -2, -1)]
                ends = [bl.baseline_ieee754_root_count(m, float(th), float(EPS_DEG), hemi * float(lat))[1:] for m in (1, 2, -2, -1)]
                holds = sum(1 for e in ends if e == (True, False))
                rows.append(('N' if hemi > 0 else 'S', lat, str(th), '/'.join(map(str, cnt)), f'{holds} of 4'))
    return tab(rows, ('side', 'latitude', 'sidereal angle', 'roots of F_1 / F_2 / F_-2 / F_-1 on (0, 60 degrees)', 'end signs f(0) > 0 > f(60) hold')), rows
