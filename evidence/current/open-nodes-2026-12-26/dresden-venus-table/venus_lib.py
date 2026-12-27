#!/usr/bin/env python3
"""venus_lib.py -- shared code for the venus agent (open tests 1-4 of venus_table_against_sky.md).

Usage: imported by the venus_t*.py scripts (`import venus_lib as L`); run on its own it prints a self-check of the
integer arithmetic of the table.

Rules kept here (his A1): the table side is exact integers (ARITHMETIC). Every float lives in a function whose name
starts with baseline_ieee754_ ; every number those functions produce is labelled "baseline (IEEE 754)" where reported.
The event logic (which day is the first morning appearance etc.) is the first run's logic, copied, so a re-run at the
first run's site reproduces the first run's rows (regression test, see venus_t34_*.py).
"""
import bisect
import math
from fractions import Fraction

# ======================= TABLE SIDE: exact integers only =======================
def maya_day(b, k, t, u, d):
    return b * 144000 + k * 7200 + t * 360 + u * 20 + d

B0 = maya_day(9, 9, 9, 16, 0)          # starting state written on F24
RING = 6 * 360 + 2 * 20 + 0            # ring number 6.2.0
B_RING = maya_day(9, 9, 16, 0, 0)
B_L = maya_day(10, 5, 6, 4, 0)         # later base proposed in the literature
RUN = 37960
CUM = (0, 236, 326, 576)
KIND = {0: "FMA", 236: "LMA", 326: "FEA", 576: "LEA"}
WORDS = {"FMA": "first morning", "LMA": "last morning", "FEA": "first evening", "LEA": "last evening"}
CS = (584283, 584285)
RULES = (45, 55, 65)                   # Sun depression rule, tenths of a degree
BASES_D = ((B0, "9.9.9.16.0"), (B_L, "10.5.6.4.0"))

def arithmetic_checks():
    return [
        ("9.9.9.16.0 = 1364360", B0 == 1364360),
        ("6.2.0 = 2200", RING == 2200),
        ("9.9.16.0.0 = 1366560 = 1364360 + 2200", B_RING == 1366560 and B_RING == B0 + RING),
        ("10.5.6.4.0 = 1478240 = 1364360 + 3 x 37960", B_L == 1478240 and B_L == B0 + 3 * RUN),
        ("236 + 90 + 250 + 8 = 584", 236 + 90 + 250 + 8 == 584),
        ("37960 = 65 x 584 = 104 x 365 = 146 x 260", RUN == 65 * 584 and RUN == 104 * 365 and RUN == 146 * 260),
    ]

def julian_calendar(jdn):              # integer algorithm, Julian calendar
    c = jdn + 32082
    d = (4 * c + 3) // 1461
    e = c - (1461 * d) // 4
    m = (5 * e + 2) // 153
    return (d - 4800 + m // 10, m + 3 - 12 * (m // 10), e - (153 * m + 2) // 5 + 1)

def jdn_from_julian(y, m, d):
    a = (14 - m) // 12
    yy = y + 4800 - a
    mm = m + 12 * a - 3
    return d + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - 32083

def jul_str(jdn):
    return "%04d-%02d-%02d" % julian_calendar(jdn)

def nearest_event(lst, x):             # lst sorted integers; ties keep the earlier event (first run's rule)
    i = bisect.bisect_left(lst, x)
    best = None
    for j in (i - 1, i):
        if 0 <= j < len(lst) and (best is None or abs(x - lst[j]) < abs(x - best)):
            best = lst[j]
    return best

def mid(vals):                         # middle element (lower one for even counts)
    s = sorted(vals)
    return s[(len(s) - 1) // 2]

def station_table(EV, inf_days):
    """Exact-integer station offsets for the two bases x two C x 65 cycles x 4 stations.
    EV[rule][kind] = sorted list of actual event day numbers (ints).  Returns (rows, stats):
    rows: list of dicts (one per base,C,cycle,station); stats[(base,C,st,rule)] = dict(min,mid,max,c0,c64)."""
    rows, stats = [], {}
    for base, label in BASES_D:
        for C in CS:
            recs = {}
            for cyc in range(65):
                for st in CUM:
                    tday = base + 584 * cyc + st
                    jdn = tday + C
                    off = {r: jdn - nearest_event(EV[r][KIND[st]], jdn) for r in RULES}
                    recs[(cyc, st)] = (jdn, off)
                    rows.append({"base": base, "base_label": label, "C": C, "cycle": cyc, "station": st, "table_jdn": jdn,
                                 "offset_45": off[45], "offset_55": off[55], "offset_65": off[65]})
            for st in CUM:
                for r in RULES:
                    offs = [recs[(cyc, st)][1][r] for cyc in range(65)]
                    stats[(base, C, st, r)] = {"min": min(offs), "mid": mid(offs), "max": max(offs), "c0": offs[0], "c64": offs[64]}
            # closing day (start + 37960)
            jdn = base + 65 * 584 + C
            off = {r: jdn - nearest_event(EV[r]["FMA"], jdn) for r in RULES}
            stats[(base, C, "close", 55)] = {"c65": off[55], "c0": recs[(0, 0)][1][55]}
    return rows, stats

# ======================= BASELINE (IEEE 754): PyEphem =======================
# every function below is baseline (IEEE 754); the first run's algorithms, with the site as an argument
import ephem

EPHEM_ORIGIN = 2415020.0               # JD of ephem.Date 0

SITES = {   # name: (lat north string, lon west string, source)
    "Chichen Itza (first run)": ("20.683", "88.569", "first run's pick; Wikipedia https://en.wikipedia.org/wiki/Chichen_Itza gives 20.68306 N 88.56861 W"),
    "Copan": ("14.8375", "89.1425", "Wikipedia https://en.wikipedia.org/wiki/Cop%C3%A1n : 14 50 15 N 89 08 33 W = 14.83750 N 89.14250 W"),
    "Tikal": ("17.22194", "89.62361", "Wikipedia https://en.wikipedia.org/wiki/Tikal : 17 13 19 N 89 37 25 W = 17.22194 N 89.62361 W"),
    "Mayapan": ("20.62944", "89.46056", "Wikipedia https://en.wikipedia.org/wiki/Mayapan : 20 37 46 N 89 27 38 W = 20.62944 N 89.46056 W"),
}

def baseline_ieee754_make_sky(lat_north, lon_west):
    o = ephem.Observer()
    o.lat = lat_north
    o.lon = "-" + lon_west
    o.elevation = 0
    o.pressure = 0
    return {"obs": o, "V": ephem.Venus(), "S": ephem.Sun(), "LF": float(lon_west) / 360.0,
            "DM": {}, "DE": {}, "TM": {}, "TE": {}, "stats": {"roots": 0, "worst_residual_rad": 0.0},
            "lat": lat_north, "lon_west": lon_west}

def baseline_ieee754_local_day(sky, jd_ut):
    return int(math.floor(jd_ut + 0.5 - sky["LF"]))

def baseline_ieee754_sep_rad(sky, jd):
    d = ephem.Date(jd - EPHEM_ORIGIN)
    V, S = sky["V"], sky["S"]
    V.compute(d)
    S.compute(d)
    return float(ephem.separation((V.g_ra, V.g_dec), (S.g_ra, S.g_dec)))

def baseline_ieee754_conjunctions(sky, jdn_start, jdn_end):
    """first run's algorithm: daily minima of the Sun-Venus separation, golden section then parabola vertex"""
    seps = [baseline_ieee754_sep_rad(sky, float(n)) for n in range(jdn_start, jdn_end + 1)]
    g = (math.sqrt(5.0) - 1.0) / 2.0
    out = []
    worst_shift_s = 0.0
    for i in range(1, len(seps) - 1):
        if seps[i] < seps[i - 1] and seps[i] <= seps[i + 1]:
            a = float(jdn_start + i - 1)
            b = float(jdn_start + i + 1)
            c = b - g * (b - a)
            d = a + g * (b - a)
            fc = baseline_ieee754_sep_rad(sky, c)
            fd = baseline_ieee754_sep_rad(sky, d)
            for _ in range(35):
                if fc < fd:
                    b, d, fd = d, c, fc
                    c = b - g * (b - a)
                    fc = baseline_ieee754_sep_rad(sky, c)
                else:
                    a, c, fc = c, d, fd
                    d = a + g * (b - a)
                    fd = baseline_ieee754_sep_rad(sky, d)
            t = 0.5 * (a + b)
            t_gold = t
            for _ in range(2):
                h = 0.05
                y0 = baseline_ieee754_sep_rad(sky, t - h) ** 2
                y1 = baseline_ieee754_sep_rad(sky, t) ** 2
                y2 = baseline_ieee754_sep_rad(sky, t + h) ** 2
                den = (y0 - 2.0 * y1 + y2)
                if den > 0.0:
                    t = t - h * (y2 - y0) / (2.0 * den)
            worst_shift_s = max(worst_shift_s, abs(t - t_gold) * 86400.0)
            dd = ephem.Date(t - EPHEM_ORIGIN)
            sky["V"].compute(dd)
            sep_deg = math.degrees(baseline_ieee754_sep_rad(sky, t))
            out.append({"jd": t, "kind": "inf" if float(sky["V"].earth_distance) < 1.0 else "sup", "sep_deg": sep_deg,
                        "sep_tenth_arcsec": int(round(sep_deg * 36000.0)), "ut_minute": int(round((t + 0.5) * 1440.0)),
                        "day": baseline_ieee754_local_day(sky, t)})
    return out, worst_shift_s

def baseline_ieee754_cross_jd(sky, n, rising):
    """instant (JD, UT) at which the centre of Venus crosses the geometric horizon: morning of local civil day n
    (rising) or evening of local civil day n (setting).  Same bracketing as the first run."""
    LF, obs, V = sky["LF"], sky["obs"], sky["V"]
    lo = (n - 0.5 + LF) if rising else (n + LF)
    hi = lo + 0.5
    def f(jd):
        obs.date = ephem.Date(jd - EPHEM_ORIGIN)
        V.compute(obs)
        return float(V.alt)
    for _ in range(9):
        m = 0.5 * (lo + hi)
        if (f(m) < 0.0) == rising:
            lo = m
        else:
            hi = m
    flo = f(lo)
    fhi = f(hi)
    for _ in range(2):
        x = lo - flo * (hi - lo) / (fhi - flo)
        fx = f(x)
        if (fx < 0.0) == rising:
            lo, flo = x, fx
        else:
            hi, fhi = x, fx
    return lo - flo * (hi - lo) / (fhi - flo)

def baseline_ieee754_depression(sky, n, morning):
    cache = sky["DM"] if morning else sky["DE"]
    tcache = sky["TM"] if morning else sky["TE"]
    v = cache.get(n)
    if v is None:
        t = baseline_ieee754_cross_jd(sky, n, morning)
        sky["obs"].date = ephem.Date(t - EPHEM_ORIGIN)
        sky["V"].compute(sky["obs"])
        sky["S"].compute(sky["obs"])
        r = abs(float(sky["V"].alt))
        sky["stats"]["roots"] += 1
        if r > sky["stats"]["worst_residual_rad"]:
            sky["stats"]["worst_residual_rad"] = r
        if r > 1e-6:
            raise RuntimeError("horizon crossing not bracketed on day %d" % n)
        v = -math.degrees(float(sky["S"].alt))
        cache[n] = v
        tcache[n] = t
    return v

def baseline_ieee754_sun_cross_jd(sky, n, rising, alt_deg=-0.8333):
    """instant (JD, UT) at which the Sun's centre has altitude alt_deg (standard -0 50') on local civil day n:
    sunrise (rising, local 0-12 h) or sunset (local 12-24 h).  Used only for the day-boundary test."""
    LF, obs, S = sky["LF"], sky["obs"], sky["S"]
    lo = (n - 0.5 + LF) if rising else (n + LF)
    hi = lo + 0.5
    target = math.radians(alt_deg)
    def f(jd):
        obs.date = ephem.Date(jd - EPHEM_ORIGIN)
        S.compute(obs)
        return float(S.alt) - target
    for _ in range(40):
        m = 0.5 * (lo + hi)
        if (f(m) < 0.0) == rising:
            lo = m
        else:
            hi = m
    return 0.5 * (lo + hi)

def baseline_ieee754_events(conj, depression_fn, day_lo, day_hi, tenths):
    """first run's event logic.  depression_fn(n, morning) -> Sun depression in degrees at Venus's horizon crossing.
    Returns ev: kind -> sorted day numbers, and fills conj entries c[(kind, tenths)]."""
    h = tenths / 10.0
    ev = {"FMA": [], "LMA": [], "FEA": [], "LEA": []}
    for c in conj:
        d = c["day"]
        if not (day_lo <= d <= day_hi):
            continue
        if c["kind"] == "inf":
            n = d - 30
            while depression_fn(n, True) < h:
                n += 1
                if n > d + 60:
                    raise RuntimeError("no first morning near %d" % d)
            fma = n
            n = d + 30
            while depression_fn(n, False) < h:
                n -= 1
                if n < d - 60:
                    raise RuntimeError("no last evening near %d" % d)
            ev["FMA"].append(fma)
            ev["LEA"].append(n)
            c[("FMA", tenths)] = fma
            c[("LEA", tenths)] = n
        else:
            n = d
            while depression_fn(n, True) < h:
                n -= 1
                if n < d - 250:
                    raise RuntimeError("no last morning near %d" % d)
            lma = n
            n = d
            while depression_fn(n, False) < h:
                n += 1
                if n > d + 250:
                    raise RuntimeError("no first evening near %d" % d)
            ev["LMA"].append(lma)
            ev["FEA"].append(n)
            c[("LMA", tenths)] = lma
            c[("FEA", tenths)] = n
    for k in ev:
        ev[k].sort()
    return ev

def baseline_ieee754_delta_t_seconds_pyephem(jd_ut):
    return float(ephem.delta_t(ephem.Date(jd_ut - EPHEM_ORIGIN)))

def baseline_ieee754_pyephem_geocentric_apparent(jd_ut):
    """PyEphem's apparent geocentric RA/DEC (g_ra, g_dec) of Venus and the Sun, degrees, at ephem.Date = jd_ut"""
    v, s = ephem.Venus(), ephem.Sun()
    d = ephem.Date(jd_ut - EPHEM_ORIGIN)
    v.compute(d)
    s.compute(d)
    return (math.degrees(float(v.g_ra)), math.degrees(float(v.g_dec)), math.degrees(float(s.g_ra)), math.degrees(float(s.g_dec)),
            float(v.earth_distance), float(v.sun_distance), float(s.earth_distance))

if __name__ == "__main__":
    for name, ok in arithmetic_checks():
        print("%s: %s" % (name, ok))
    print("PyEphem", ephem.__version__)
