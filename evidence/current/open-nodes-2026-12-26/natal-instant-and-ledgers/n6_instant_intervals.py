#!/usr/bin/env python3
"""n6_instant_intervals.py  --  N6: UT1 - UTC and Delta T as ledger integers; each cusp over the stated minute.

Run:  nice -n 10 python3 -I n6_instant_intervals.py BIRTH_JSON OUT_DIR
  BIRTH_JSON  the instant, the sites and the ledger rows (kept in hold/, see natal_instant.load_birth)
  OUT_DIR     public files go here, files that carry birth values or numbers derived from them go to OUT_DIR/hold/
Lines that start 'H| ' on the screen are the hold/ log; every other line is the public log (no birth value in it).

The stated minute is 60 candidate instants, one per whole second. Scenarios:
  S0  every clock on UTC (n1's model; must reproduce n1 cell for cell)
  S1  the ledger: UT1 - UTC (IERS series, linear between the two 0h UTC rows) and TT - UTC = TAI - UTC + 32.184 s
  S2, S3  the ledger's TT - UTC with UT1 - UTC = +0.9 s, -0.9 s (the bound UTC keeps): the envelope the old note named
Exact integers and fractions only; the judge is the same expressions in plain integers.
"""
import sys, os, json, time, importlib.util
from fractions import Fraction as Fr
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('natal_instant', os.path.join(HERE, 'natal_instant.py'))
ni = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ni)
BIRTH_JSON, OUT = sys.argv[1], sys.argv[2]
HOLD_DIR = os.path.join(OUT, 'hold')
os.makedirs(HOLD_DIR, exist_ok=True)
PUB, HOLD = [], []


def pub(s=''):
    print(s, flush=True)
    PUB.append(s)


def hold(s=''):
    print('H| ' + s, flush=True)
    HOLD.append(s)


def prog(s):
    print(s, file=sys.stderr, flush=True)


m1 = ni.load_engine()
ct, M = m1.ct, m1.M
b = ni.load_birth(BIRTH_JSON)
md = ni.Model(m1)
cf = ni.Cfgs(m1, md)
RING, dec, show = 1296000, m1.dec, m1.show_cell
CUSPS = ni.CUSPS
SCEN = {'S0': 'every clock on UTC (n1)', 'S1': 'the ledger (UT1 - UTC from the IERS series, TT - UTC = TAI - UTC + 32.184 s)',
        'S2': 'ledger TT - UTC, UT1 - UTC = +0.9 s', 'S3': 'ledger TT - UTC, UT1 - UTC = -0.9 s'}
RES = [('1 arcsecond', 1296000, (5, 9, 10)), ('0.001 arcsecond', 1296000 * 10 ** 3, (7, 11, 14)),
       ('0.000001 arcsecond', 1296000 * 10 ** 6, (7, 13, 17))]
SITES = {'chart': ('S0', 'S1', 'S2', 'S3'), 'app': ('S0', 'S1')}
T0 = time.time()

# ------------------------------------------------------------------ setup
pub('N6 (natalInstant): the stated minute as 60 candidate instants; UT1 - UTC and TT - UTC as ledger integers')
pub('')
pub('SETUP')
pub('  contract: Theory-of-the-One AGENTS.md executed as written (not modified); kernels E (engine), JK (plain integers), EK, the lattice,')
pub('            the trig bounds and the cusp solvers are n1_natal_on_contract.py loaded as written; only the clock layer is new (natal_instant.py)')
pub(f"  primary S6 = (2, 3, 5, 7, 11, 13), M = {M:,}, intact; extension (17, 19)")
cfgA = cf.base()
pub('  sisters of the base configuration, with d = gcd(M, A) as the lanes of the Safe Basis they guard: ' +
    ', '.join(f"{a:,}: d = {gcd(M, a)}, lanes {sorted(ct._primes_of(gcd(M, a)))}" for a in cfgA.sisters))
pub('  plus one clock sister per lattice, A = Q x L (Q = one turn in clock units); for every lattice used here d = gcd(M, A) is listed below')
pub('  starting offset and source: each candidate instant X (UTC ticks since Julian Day 0.0) is ingested once; source tag \'candidate instant\', starting offset X itself (values in hold/)')
pub('  declared dependent register for the clocks: 487 (36,525 days = 3 x 5^2 x 487); the calendar register 73 is not used in N6')
pub(f"  tick: 1/(86400 x 10^7) s; one Julian century = {md.C:,} ticks; one turn = {md.QQ:,} clock units")
pub('  K reads and transductions that run: every sign read is the winding K of the active star pair (one subtraction), derived at the read, never stored;')
pub('            every clock-angle read is the fifth operator (two transductions through the clock sister, x never formed); counts are given below')
t0 = time.perf_counter_ns()
ctlA = ct.run_controls(cfgA)
pub('  controls on the base configuration, run first: ' + json.dumps(ctlA) + f" -> all pass: {ni.controls_ok(ctlA)}  [{(time.perf_counter_ns() - t0) // 10 ** 6} ms]")
pub('  model: sidereal angle = IAU 1982 GMST polynomial of UT1; obliquity = IAU 1976 polynomial of TT; nutation = IAU 1980, the 20 largest terms, arguments of TT')
pub('         (ERFA eraGmst82 takes a UT1 date, eraObl80 and eraNut80 take TT dates; sources read 2026-12-26 from the liberfa/erfa repository)')

# ------------------------------------------------------------------ ledger integers (hold) and which of them change
inst0 = {s: ni.candidate(m1, b, 59 if s == 'e' else 0, 'S1') for s in ('b', 'e')}
U = ni.TICK_PER_S
hold('LEDGER INTEGERS (ticks of 1/(86400 x 10^7) s)')
for tag, nm in (('b', 'first second'), ('e', 'last second')):
    i = inst0[tag]
    hold(f"  {nm}: X = {i['x']:,} ticks ({i['x_s']:,} s since JD 0.0); UT1 - UTC = {i['dut1']:,} ticks = {dec(Fr(i['dut1'], U), 12)} s; "
         f"TT - UTC = {i['ttmutc']:,} ticks = {dec(Fr(i['ttmutc'], U), 6)} s; Delta T = TT - UT1 = {i['ttmutc'] - i['dut1']:,} ticks = {dec(Fr(i['ttmutc'] - i['dut1'], U), 12)} s")
dd = inst0['e']['dut1'] - inst0['b']['dut1']
hold(f"  change of UT1 - UTC over the 59 s from the first to the last second: {dd:,} ticks = {Fr(dd, U)} s = {dec(Fr(dd, U), 12)} s (exact fraction {Fr(dd, U)})")
rows_ = {int(r['mjd']): Fr(r['value_s']) for r in b['ledger']['ut1_minus_utc_rows']}
day_, _ = ni.mjd_split(inst0['b']['x_s'])
sd_ = rows_[day_ - 1] - 2 * rows_[day_] + rows_[day_ + 1]
hold(f"  second difference of the three 0h rows around the instant: {dec(sd_, 7)} s; linear interpolation errs by at most one eighth of it: {dec(abs(sd_) / 8, 9)} s")
hold(f"  the series' own error on UT1 - UTC at these rows: {b['ledger']['ut1_minus_utc_error_s']} s")

# ------------------------------------------------------------------ the runs
data = {}
tot = dict(engine_runs=0, same=0, sign_diff=0, sign_reads=0, cell_calls=0, ingests=0, admits=0, tray_steps=0, lifts=0,
           max_rung=0, max_pair=0, judge_runs=0, tries_max=0)
for site, scens in SITES.items():
    for scen in scens:
        for rname, N, notch in RES:
            d = {}
            full = (site == 'chart' and scen in ('S0', 'S1') and rname == '1 arcsecond')
            for s in range(60):
                inst = ni.candidate(m1, b, s, scen)
                eng = full or s in (0, 59)
                rec = ni.run_instant(m1, md, cf, b['sites'][site], N, notch, inst, engine=eng)
                tot['judge_runs'] += 1
                tot['tries_max'] = max(tot['tries_max'], rec['tries'])
                if eng:
                    tot['engine_runs'] += 1
                    tot['same'] += 1 if rec['same'] else 0
                    tot['sign_diff'] += rec['sign_diff']
                    for k in ('sign_reads', 'cell_calls', 'ingests', 'admits', 'tray_steps', 'lifts'):
                        tot[k] += rec['counts'][k]
                    tot['max_rung'] = max(tot['max_rung'], rec['rung'])
                    tot['max_pair'] = max(tot['max_pair'], rec['pair_bits'])
                d[s] = dict(cells=dict(rec['rj']['cells']), rj=rec['rj'] if s in (0, 59) else None, par=rec['par'] if s in (0, 59) else None,
                            tries=rec['tries'], same=rec.get('same'), inst=inst if s in (0, 59) else None)
            data[(site, scen, rname)] = d
            prog(f"  done {site} {scen} {rname} at {time.time() - T0:.0f} s")

# ------------------------------------------------------------------ regression: S0 equals n1 at all 60 seconds (judge, 1 arcsecond, chart site)
ok0 = 0
par1 = ni.make_par(m1, b['sites']['chart'], 1296000, 5, 9, 10)
for s in range(60):
    for tries in range(9):
        par = ni.make_par(m1, b['sites']['chart'], 1296000, 5 + 2 * tries, 9 + 2 * tries, 10 + 3 * tries)
        m1.JK.signs.clear(); m1.JK.bits.clear()
        try:
            rn = m1.chart(m1.JK, par, m1.X0 + s)
            break
        except (m1.Undecided, m1.Straddle):
            continue
    ok0 += 1 if rn['cells'] == data[('chart', 'S0', '1 arcsecond')][s]['cells'] else 0
pub('')
pub('REGRESSION AND CHECKS')
pub(f"  n1's hard-coded instant equals the birth file's instant: {m1.X0 == ni.base_instant(m1, b)}")
pub(f"  scenario S0 (every clock on UTC) gives the same ten cusp cells as n1's own chart() at 1 arcsecond: {ok0} of 60 seconds")
engine_cfgs = sorted(cf.cache)
pub(f"  clock configurations used by the engine: {len(engine_cfgs)}; controls run first on each; all pass: {all(ni.controls_ok(v[1]) for v in cf.cache.values())}")
for L_ in engine_cfgs:
    cfg, ctl, msec = cf.cache[L_]
    A = md.QQ * L_
    pub(f"    clock sister Q x L ({A.bit_length()} bits): d = gcd(M, A) = {gcd(M, A)}, lanes {sorted(ct._primes_of(gcd(M, A)))}; controls {json.dumps(ctl)} [{msec} ms]")
pub(f"  runs: {tot['judge_runs']} candidate-instant charts by the judge (plain exact integers), {tot['engine_runs']} of them also by the engine on the contract")
pub(f"  engine equals judge (all ten cusp cells, the clock bounds, nutation bounds, every sign read): {tot['same']} of {tot['engine_runs']} runs; sign reads that differ: {tot['sign_diff']}")
pub(f"  work on the trays over all engine runs: {tot['sign_reads']:,} sign reads (K), {tot['cell_calls']:,} cell reads = {2 * tot['cell_calls']:,} transductions, "
    f"{tot['ingests']:,} ingests, {tot['admits']:,} admissions, {tot['tray_steps']:,} tray steps, {tot['lifts']:,} star lifts; highest star rung {tot['max_rung']} (pair of {tot['max_pair']:,} bits)")
pub(f"  notch escalations needed (largest number of raises for one candidate): {tot['tries_max']}")

# ------------------------------------------------------------------ tables (hold)
def mono(cells, N):
    """cells over s: nondecreasing on the ring (steps read in (-N/2, N/2])"""
    ok = True
    for s in range(59):
        step = (cells[s + 1] - cells[s] + N // 2) % N - N // 2
        ok = ok and step >= 0
    return ok

with open(os.path.join(HOLD_DIR, 'n6_cells_by_second.csv'), 'w') as f:
    f.write('site,scenario,resolution_N,second,' + ','.join(CUSPS) + ',notch_raises\n')
    for (site, scen, rname), d in data.items():
        N = next(r[1] for r in RES if r[0] == rname)
        for s in range(60):
            f.write(f"{site},{scen},{N},{s}," + ','.join(str(d[s]['cells'][c]) for c in CUSPS) + f",{d[s]['tries']}\n")

opp = lambda k, N: (k + N // 2) % N
def houses(c, N):
    plac = [c['ASC'], c['P2'], c['P3'], opp(c['MC'], N), opp(c['P11'], N), opp(c['P12'], N), opp(c['ASC'], N), opp(c['P2'], N),
            opp(c['P3'], N), c['MC'], c['P11'], c['P12']]
    regi = [c['ASC'], c['R2'], c['R3'], opp(c['MC'], N), opp(c['R11'], N), opp(c['R12'], N), opp(c['ASC'], N), opp(c['R2'], N),
            opp(c['R3'], N), c['MC'], c['R11'], c['R12']]
    return plac, regi

hold('')
hold('CUSP INTERVALS OVER THE STATED MINUTE, scenario S1 (the ledger), site "chart"; each interval is [lower edge of the first second\'s cell, upper edge of the last second\'s cell)')
for rname, N, notch in RES:
    d = data[('chart', 'S1', rname)]
    hold(f"  resolution {rname} (cell index k of N = {N:,} on the ring)")
    for cu in CUSPS:
        cs = [d[s]['cells'][cu] for s in range(60)]
        lo, hi = cs[0], cs[59]
        hold(f"    {cu:<4} s=0: k = {lo:>16,}  s=59: k = {hi:>16,}  moves {Fr(hi - lo, 59)} cells per second on average; nondecreasing over the 60 seconds: {mono(cs, N)}")
        hold(f"         interval [{show(lo, N)} , {show(hi + 1, N)})  width {hi - lo + 1:,} cells")
hold('')
hold('TWELVE HOUSES, scenario S1, site "chart", 1 arcsecond: interval over the minute, [first second\'s cell edge, last second\'s cell edge)')
d = data[('chart', 'S1', '1 arcsecond')]
pl0, rg0 = houses(d[0]['cells'], 1296000)
pl1, rg1 = houses(d[59]['cells'], 1296000)
for h in range(12):
    hold(f"  house {h + 1:>2}  Placidus [{show(pl0[h], 1296000)} , {show(pl1[h] + 1, 1296000)})   Regiomontanus [{show(rg0[h], 1296000)} , {show(rg1[h] + 1, 1296000)})")
hold('')
hold('SITE "app" (the app\'s own coordinates), scenario S1: ends of the interval')
for rname, N, notch in RES:
    d = data[('app', 'S1', rname)]
    hold(f"  resolution {rname}: " + '; '.join(f"{cu} [{show(d[0]['cells'][cu], N)} , {show(d[59]['cells'][cu] + 1, N)})" for cu in CUSPS))

# ------------------------------------------------------------------ what the ledger changes (S1 - S0) and the envelope (S2, S3 - S1)
hold('')
hold('WHAT THE LEDGER CHANGES: S1 minus S0 at the first and last second, in arcseconds (cell difference / cells per arcsecond), 0.000001 arcsecond lattice, site "chart"')
rname, N, _ = RES[2]
q = N // RING
for cu in CUSPS:
    r0 = Fr(data[('chart', 'S1', rname)][0]['cells'][cu] - data[('chart', 'S0', rname)][0]['cells'][cu], q)
    r1 = Fr(data[('chart', 'S1', rname)][59]['cells'][cu] - data[('chart', 'S0', rname)][59]['cells'][cu], q)
    hold(f"  {cu:<4} first second {dec(r0, 6):>12}   last second {dec(r1, 6):>12}")
hold('')
hold('ENVELOPE: UT1 - UTC = +0.9 s and -0.9 s against the ledger value, arcseconds, 0.000001 arcsecond lattice, first second, site "chart"')
for cu in CUSPS:
    p = Fr(data[('chart', 'S2', rname)][0]['cells'][cu] - data[('chart', 'S1', rname)][0]['cells'][cu], q)
    m = Fr(data[('chart', 'S3', rname)][0]['cells'][cu] - data[('chart', 'S1', rname)][0]['cells'][cu], q)
    hold(f"  {cu:<4} +0.9 s {dec(p, 4):>12}   -0.9 s {dec(m, 4):>12}")
hold('  at 1 arcsecond, over all 60 seconds, the largest |S2 - S1| and |S3 - S1| in cells: ' + ', '.join(
    f"{cu} {max(abs(data[('chart', 'S2', '1 arcsecond')][s]['cells'][cu] - data[('chart', 'S1', '1 arcsecond')][s]['cells'][cu]) for s in range(60))}/"
    f"{max(abs(data[('chart', 'S3', '1 arcsecond')][s]['cells'][cu] - data[('chart', 'S1', '1 arcsecond')][s]['cells'][cu]) for s in range(60))}" for cu in CUSPS))

# ------------------------------------------------------------------ exact quantities at the first and last second
hold('')
hold('QUANTITIES AT THE FIRST AND LAST SECOND (scenario S1, site "chart", 0.000001 arcsecond lattice; exact fractions in n6_values.json; digits cut, not rounded)')
Q = {}
d = data[('chart', 'S1', rname)]
for tag, s in (('first', 0), ('last', 59)):
    rj, par, inst = d[s]['rj'], d[s]['par'], d[s]['inst']
    Q[tag] = {
        'UTC instant X (s since JD 0.0)': Fr(inst['x_s']),
        'UT1 - UTC (s)': Fr(inst['dut1'], U),
        'TT - UTC (s)': Fr(inst['ttmutc'], U),
        'Delta T = TT - UT1 (s)': Fr(inst['ttmutc'] - inst['dut1'], U),
        'mean local sidereal angle (arcsec of the turn)': rj['thm'] * RING,
        'mean obliquity (arcsec)': rj['epm'] * RING,
        'nutation in longitude, lower bound (arcsec)': rj['dpsi'][0] * RING,
        'nutation in longitude, upper bound (arcsec)': rj['dpsi'][1] * RING,
        'nutation in obliquity, lower bound (arcsec)': rj['deps'][0] * RING,
        'nutation in obliquity, upper bound (arcsec)': rj['deps'][1] * RING,
        'equation of the equinoxes, lower bound (arcsec)': rj['ee'][0] * RING,
        'equation of the equinoxes, upper bound (arcsec)': rj['ee'][1] * RING,
        'true sidereal angle, lower bound (arcsec)': Fr(rj['t'][0], par.L) * RING,
        'true sidereal angle, upper bound (arcsec)': Fr(rj['t'][1], par.L) * RING,
        'true obliquity, lower bound (arcsec)': Fr(rj['e'][0], par.L) * RING,
        'true obliquity, upper bound (arcsec)': Fr(rj['e'][1], par.L) * RING,
    }
    for cu in CUSPS:
        Q[tag][f'cusp {cu} (lower edge of its cell, arcsec)'] = Fr(rj['cells'][cu], q)
Q['site'] = {'latitude (degrees)': b['sites']['chart']['lat'], 'longitude east (degrees)': b['sites']['chart']['lon_east']}
changes = {}
for k in Q['first']:
    a, z = Q['first'][k], Q['last'][k]
    diff = z - a
    if 'sidereal angle' in k or 'cusp' in k:
        diff = (diff + Fr(RING, 2)) % RING - Fr(RING, 2)
    changes[k] = diff
    hold(f"  {k:<52} first {dec(a, 9):>22}  last {dec(z, 9):>22}  change {dec(diff, 9):>20}")
hold('  site: latitude and longitude do not change')
chg_names = []
for k in Q['first']:
    base = k.replace(', lower bound', '').replace(', upper bound', '').split(' (')[0]
    moved = changes[k] != 0
    chg_names.append((base, moved))
seen, rows = set(), []
for base, moved in chg_names:
    if base not in seen:
        seen.add(base)
        rows.append((base, moved))
pub('')
pub('WHICH QUANTITIES CHANGE ACROSS THE STATED MINUTE (first second against last second, exact; the amounts are in hold/)')
for base, moved in rows:
    pub(f"  {base:<40} {'changes' if moved else 'does not change'}")
pub(f"  {'latitude, longitude of the site':<40} does not change")
pub(f"  {'the ten cusps (all three lattices)':<40} change: {all(changes[f'cusp {cu} (lower edge of its cell, arcsec)'] != 0 for cu in CUSPS)}; each is nondecreasing over the 60 seconds: "
    f"{all(mono([data[('chart', 'S1', r[0])][s]['cells'][cu] for s in range(60)], r[1]) for cu in CUSPS for r in RES)}")

# ------------------------------------------------------------------ gate
all_decided = all(len(data[('chart', 'S1', r[0])]) == 60 for r in RES)
gate = (ni.controls_ok(ctlA) and all(ni.controls_ok(v[1]) for v in cf.cache.values()) and ok0 == 60 and tot['same'] == tot['engine_runs']
        and tot['sign_diff'] == 0 and all_decided)
pub('')
pub('GATE N6 (an interval per cusp, exact ends)')
pub(f"  ten cusps x 60 candidate seconds decided on three lattices (1, 0.001, 0.000001 arcsecond), ends exact on each lattice: {all_decided}")
pub(f"  controls pass, S0 reproduces n1, engine equals judge on every compared run, no sign read differs: {gate}")
pub(f"  N6 status: {'PASS' if gate else 'FAIL'}")
pub(f"  elapsed {time.time() - T0:.0f} s")

json.dump({'quantities': {t: {k: [str(v.numerator), str(v.denominator)] for k, v in Q[t].items()} for t in ('first', 'last')},
           'changes': {k: str(v) for k, v in changes.items()}}, open(os.path.join(HOLD_DIR, 'n6_values.json'), 'w'), indent=1)
open(os.path.join(OUT, 'n6_public_log.txt'), 'w').write('\n'.join(PUB) + '\n')
open(os.path.join(HOLD_DIR, 'n6_values_log.txt'), 'w').write('\n'.join(HOLD) + '\n')
