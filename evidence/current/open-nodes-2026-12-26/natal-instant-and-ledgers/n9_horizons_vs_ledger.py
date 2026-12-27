#!/usr/bin/env python3
"""n9_horizons_vs_ledger.py  --  N9: the outer bodies and the node against a third source (JPL Horizons).

Run:  nice -n 10 python3 -I n9_horizons_vs_ledger.py BIRTH_JSON APP_CONVERSIONS_JSON HORIZONS_DIR OUT_DIR
  BIRTH_JSON           the instant and the ledger rows (hold/birth.json)
  APP_CONVERSIONS_JSON ledger A: his app's astronomy-engine integers (key 'ledger', longitude_arcsec)
  HORIZONS_DIR         the saved Horizons responses (one JSON per body: query_url, retrieved, text)
Lines that start 'H| ' are the hold/ log; every other line is public.

Gate: Uranus, Neptune, Pluto and the node within one arcminute (60 arcseconds) of the ledger.
Exact arithmetic (Fraction) on every comparison. The only floating-point code is baseline_ieee754_ephem (ledger B, PyEphem),
whose numbers are labelled 'baseline (IEEE 754)'.
"""
import sys, os, json, re, time, importlib.util
from fractions import Fraction as Fr
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('natal_instant', os.path.join(HERE, 'natal_instant.py'))
ni = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ni)
BIRTH_JSON, APP_JSON, HDIR, OUT = sys.argv[1:5]
HOLD_DIR = os.path.join(OUT, 'hold')
os.makedirs(HOLD_DIR, exist_ok=True)
PUB, HOLD = [], []


def pub(s=''):
    print(s, flush=True)
    PUB.append(s)


def hold(s=''):
    print('H| ' + s, flush=True)
    HOLD.append(s)


BODIES = ['Sun', 'Moon', 'Mercury', 'Venus', 'Mars', 'Jupiter', 'Saturn', 'Uranus', 'Neptune', 'Pluto']
CODES = {'Sun': 10, 'Moon': 301, 'Mercury': 199, 'Venus': 299, 'Mars': 499, 'Jupiter': 599, 'Saturn': 699, 'Uranus': 799,
         'Neptune': 899, 'Pluto': 999}
RING = 1296000
m1 = ni.load_engine()
dec = m1.dec
b = ni.load_birth(BIRTH_JSON)
md = ni.Model(m1)
x_s = ni.base_instant(m1, b)                       # the first second of the stated minute: the instant the ledgers were made for
inst = ni.candidate(m1, b, 0, 'S1')
T0 = time.time()

# ---------------------------------------------------------------- the Horizons responses
hor, urls = {}, {}
for nm in BODIES:
    d = json.load(open(os.path.join(HDIR, nm + '.json')))
    soe = d['text'].split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()
    mt = re.match(r'\s*(\d{4})-(\w{3})-(\d{2}) (\d{2}):(\d{2}):(\d{2}\.\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s*$', soe[0])
    hor[nm] = dict(stamp=mt.groups()[:6], lon=Fr(mt.group(7)), lat=Fr(mt.group(8)), lon_text=mt.group(7))
    urls[nm] = d['query_url']
    assert d['retrieved'] == '2026-12-26'
MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
y, mo, dd = b['date']
h, mi, se = b['local']
sod = h * 3600 + mi * 60 + se - b['utc_offset_s']
stamp_ok = all(hor[nm]['stamp'][:3] == (str(y), MON[mo - 1], f"{dd:02d}") and
               int(hor[nm]['stamp'][3]) * 3600 + int(hor[nm]['stamp'][4]) * 60 + Fr(hor[nm]['stamp'][5]) == sod for nm in BODIES)

# ---------------------------------------------------------------- ledger A (the app's astronomy-engine integers)
app = json.load(open(APP_JSON))
ledA = {e['body']: int(e['longitude_arcsec']) for e in app['ledger']}


# ---------------------------------------------------------------- ledger B: baseline (IEEE 754), PyEphem floor integers
def baseline_ieee754_ephem(x_seconds, lat, lon_east):
    """baseline (IEEE 754): PyEphem apparent geocentric ecliptic longitude of date, floor to integer arcseconds."""
    import math
    import ephem
    obs = ephem.Observer()
    obs.lat, obs.lon, obs.elevation, obs.pressure = str(float(lat)), str(float(lon_east)), 0, 0
    obs.date = ephem.Date(x_seconds / 86400.0 - 2415020.0)
    out = {}
    for nm in BODIES:
        bd = getattr(ephem, nm)()
        bd.compute(obs.date, epoch=obs.date)
        ecl = ephem.Ecliptic(ephem.Equatorial(bd.g_ra, bd.g_dec, epoch=obs.date))
        out[nm] = int(math.floor(math.degrees(float(ecl.lon)) % 360 * 3600))
    return ephem.__version__, out


ephver, ledB = baseline_ieee754_ephem(x_s, b['sites']['chart']['lat'], b['sites']['chart']['lon_east'])
ledC = {nm: int(hor[nm]['lon'] * 3600 // 1) for nm in BODIES}        # the Horizons floor integers: a third ledger

# ---------------------------------------------------------------- public: method
pub('N9 (natalInstant): the outer bodies and the node against JPL Horizons, a third source')
pub('')
pub('SOURCE')
pub("  host: ssd.jpl.nasa.gov (JPL Horizons API v1.2, reached through the Firecrawl scrape tool); retrieved 2026-12-26; no host was refused")
pub("  query, one per body (percent-encoding of the quotes omitted here; the full URLs with the instant are in hold/horizons_raw/):")
pub("    https://ssd.jpl.nasa.gov/api/horizons.api?format=text&COMMAND='<code>'&OBJ_DATA='NO'&MAKE_EPHEM='YES'&EPHEM_TYPE='OBSERVER'&CENTER='500@399'")
pub("      &TLIST='<the instant, UT>'&TLIST_TYPE='CAL'&TIME_TYPE='UT'&QUANTITIES='31'&ANG_FORMAT='DEG'&CSV_FORMAT='NO'&TIME_DIGITS='SECONDS'")
pub("    codes: " + ', '.join(f"{nm} {CODES[nm]}" for nm in BODIES) + "; quantity 31 = observer-centered IAU76/80 ecliptic-of-date longitude and latitude of the target center's apparent position")
pub("      with light-time, gravitational deflection of light and stellar aberration (Horizons API documentation, ssd-api.jpl.nasa.gov/doc/horizons.html); UT is UTC after 1962; ephemeris DE441 (stated in each response)")
pub(f"  all ten response time stamps equal the instant of the ledgers: {stamp_ok}")
pub("  ledger A = the app's astronomy-engine 2.1.19 integers (nearest arcsecond, from the earlier app run); ledger B = PyEphem " + ephver + " floor integers, baseline (IEEE 754);")
pub("  ledger C = floor of the Horizons longitude in arcseconds (the Horizons longitudes are decimal strings of 7 decimals of a degree, read as exact fractions)")

# ---------------------------------------------------------------- the ten bodies
hold('TEN BODIES: Horizons longitude (exact decimal of the response) in arcseconds, against ledger A and ledger B (arcseconds, exact)')
hold(f"  {'body':<8} {'Horizons (arcsec)':>20} {'ledger A':>10} {'ledger B':>10} {'ledger C':>10} {'H - A':>14} {'H - B':>14} {'A - B':>8}")
dA, dB = {}, {}
for nm in BODIES:
    H = hor[nm]['lon'] * 3600
    dA[nm], dB[nm] = H - ledA[nm], H - ledB[nm]
    hold(f"  {nm:<8} {dec(H, 4):>20} {ledA[nm]:>10,} {ledB[nm]:>10,} {ledC[nm]:>10,} {dec(dA[nm], 4):>14} {dec(dB[nm], 4):>14} {ledA[nm] - ledB[nm]:>8}")
hold(f"  ledger A against ledger B: largest |A - B| = {max(abs(ledA[n] - ledB[n]) for n in BODIES)} arcseconds (baseline (IEEE 754) for B)")
hold(f"  Horizons against A: largest |H - A| = {dec(max(abs(v) for v in dA.values()), 4)} arcseconds; against B: {dec(max(abs(v) for v in dB.values()), 4)} arcseconds")
hold(f"  ledger C against ledger A: largest |C - A| = {max(abs(ledC[n] - ledA[n]) for n in BODIES)}; against B: {max(abs(ledC[n] - ledB[n]) for n in BODIES)} arcseconds")
hold(f"  the March 2026 record's Uranus, 224.3025 degrees (from the earlier report): record - Horizons = {dec(Fr('224.3025') - hor['Uranus']['lon'], 6)} degrees")

# ---------------------------------------------------------------- the lunar node
hold('')
hold('THE LUNAR NODE')

def T_tt(inst_):
    return Fr(inst_['x_s'] * ni.TICK_PER_S + inst_['ttmutc'] - m1.J2000 * ni.TICK_PER_S, md.C)


def om_engine(T):
    a = m1.POLY['Om']
    return (Fr(a[0] + a[1] * T + a[2] * T ** 2 + a[3] * T ** 3, 10 ** 7)) % RING


def om_iers2003(T):
    return (Fr('450160.398036') + T * (Fr('-6962890.5431') + T * (Fr('7.4722') + T * (Fr('0.007702') + T * Fr('-0.00005939'))))) % RING


T = T_tt(inst)
Tn1 = Fr(inst['x_s'] - m1.J2000, m1.C)                      # n1's old all-UTC argument
omE, omI, omE0 = om_engine(T), om_iers2003(T), om_engine(Tn1)
diff = (omE - omI + Fr(RING, 2)) % RING - Fr(RING, 2)
hold(f"  engine: IAU 1980 mean ascending node, argument TT (ledger): {dec(omE / 3600, 9)} degrees = {m1.show_cell(int(omE // 1), RING)}")
hold(f"  engine, n1's old all-UTC argument: {dec(omE0 / 3600, 9)} degrees; difference from the TT value {dec((omE0 - omE), 6)} arcseconds")
hold(f"  IERS Conventions 2003 mean node (ERFA eraFaom03: 450160.398036 - 6962890.5431 t + 7.4722 t^2 + 0.007702 t^3 - 0.00005939 t^4 arcsec, t in TT centuries): {dec(omI / 3600, 9)} degrees")
hold(f"  engine minus IERS 2003: {dec(diff, 6)} arcseconds")
node_gate = abs(diff) <= 60
# Horizons osculating node of the Moon about the Earth (elements, ecliptic of J2000.0, TDB), moved to the ecliptic of date by the general precession in longitude
de = json.load(open(os.path.join(HDIR, 'Moon_elements.json')))
txt = de['text']
OMh = Fr(Decimal(re.search(r'OM=\s*([-+0-9.Ee]+)', txt).group(1)))
INh = Fr(Decimal(re.search(r'IN=\s*([-+0-9.Ee]+)', txt).group(1)))
jd_tdb = Fr(Decimal(re.search(r'^\s*(\d+\.\d+) = A\.D\.', txt, re.M).group(1)))
Tj = (jd_tdb - 2451545) / 36525
pa = Tj * (Fr('5028.796195') + Tj * (Fr('1.1054348') + Tj * (Fr('0.00007964') + Tj * (Fr('-0.000023857') + Tj * Fr('-0.0000000383')))))
om_date = (OMh * 3600 + pa) % RING
hold(f"  Horizons osculating node of the Moon (J2000.0 ecliptic, element OM at the same instant, TDB): {dec(OMh, 9)} degrees; inclination {dec(INh, 6)} degrees")
hold(f"  general precession in longitude to the date (ERFA eraP06e): {dec(pa, 4)} arcseconds; osculating node moved to the ecliptic of date: {dec(om_date / 3600, 6)} degrees")
hold(f"  osculating minus engine mean node: {dec((om_date - omE) / 3600, 6)} degrees")
rec_node = Fr(120) + Fr(6) + Fr(29, 60)
hold(f"  the March 2026 record's node (6d 29' of the sign Leo = 126.4833 degrees, from the earlier report): record - engine mean node = {dec(rec_node - omE / 3600, 4)} degrees; record - osculating = {dec(rec_node - om_date / 3600, 4)} degrees")
pia = abs(Tj) * Fr('46.998973')
x_i = INh * Fr(355, 113) / 180                       # the inclination in radians, with pi taken as 355/113 (exact fraction, good to 3e-7)
sin_i = x_i * (1 - x_i * x_i / 6)                    # sin x to the x^3 term; only the size of the estimate below depends on it
hold(f"  size of what the plane tilt of the ecliptic does to the moved node: about pi_A / sin i = {dec(pia / sin_i, 1)} arcseconds (pi_A leading term 46.998973 t arcsec, ERFA eraP06e; estimate)")

# ---------------------------------------------------------------- the gate
gate_out = {nm: abs(dA[nm]) <= 60 for nm in ('Uranus', 'Neptune', 'Pluto')}
all10 = {nm: abs(dA[nm]) <= 60 for nm in BODIES}
pub('')
pub('GATE N9: Uranus, Neptune, Pluto and the node within one arcminute (60 arcseconds) of the ledger')
for nm in ('Uranus', 'Neptune', 'Pluto'):
    pub(f"  {nm:<8} Horizons within 60 arcseconds of ledger A: {gate_out[nm]}; of ledger B: {abs(dB[nm]) <= 60}")
pub(f"  all ten bodies within 60 arcseconds of ledger A: {sum(all10.values())} of 10; within 10 arcseconds: {sum(1 for nm in BODIES if abs(dA[nm]) <= 10)} of 10; within 2 arcseconds: {sum(1 for nm in BODIES if abs(dA[nm]) <= 2)} of 10")
pub(f"  node: Horizons has no mean-node quantity (its Moon elements are osculating). The ledger's node is the engine's IAU 1980 mean node; it is compared with the published IERS 2003 mean-node polynomial (ERFA eraFaom03), formula against formula:")
pub(f"    within 60 arcseconds: {node_gate}")
pub(f"    Horizons' osculating node, moved to the ecliptic of date, differs from the mean node by an amount of the size the Moon's orbit makes it (value in hold/); the March 2026 record's node differs from both by a larger amount (values in hold/)")
pub(f"  N9 status: Uranus, Neptune, Pluto against Horizons: {'PASS' if all(gate_out.values()) else 'FAIL'}; node against the published formula: {'PASS' if node_gate else 'FAIL'}; node against a Horizons mean node: BLOCKED (Horizons offers none)")
pub(f"  elapsed {time.time() - T0:.1f} s")
json.dump(dict(H_minus_A={k: str(v) for k, v in dA.items()}, H_minus_B={k: str(v) for k, v in dB.items()}, ledgerA=ledA, ledgerB=ledB, ledgerC=ledC,
               horizons_longitude_degrees={k: hor[k]['lon_text'] for k in BODIES}, queries=urls),
          open(os.path.join(HOLD_DIR, 'n9_values.json'), 'w'), indent=1)
open(os.path.join(OUT, 'n9_public_log.txt'), 'w').write('\n'.join(PUB) + '\n')
open(os.path.join(HOLD_DIR, 'n9_values_log.txt'), 'w').write('\n'.join(HOLD) + '\n')
