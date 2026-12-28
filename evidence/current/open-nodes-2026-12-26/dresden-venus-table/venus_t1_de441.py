#!/usr/bin/env python3
"""venus_t1_de441.py -- open test 1 of venus_table_against_sky.md: a second, independent ephemeris.

Recomputes the Sun-Venus conjunctions of JDN 1947143..2173225 (0618-12-27 .. 1237-12-19, Julian calendar) and the four
event days (first/last morning, first/last evening appearance) with JPL DE441, read through the public Horizons API
(https://ssd.jpl.nasa.gov/api/horizons.api, retrieved 2026-12-26 by the Firecrawl research tool), and compares them with the first
run's PyEphem (VSOP-type model) numbers.

Usage:  python venus_t1_de441.py DATADIR OUTDIR PYEPHEM_PICKLE
  DATADIR: folder with horizons_{venus,sun}_{A,B,C}.json (daily TT grid, quantities 2,20) and horizons_deltaT_vectors.json
  OUTDIR : where the CSV files and the log are written
  PYEPHEM_PICKLE: cache written by the regression cell (conjunction list, events and inferior days of the first run's site)
Table side: exact integers. Every float is inside a function named baseline_ieee754_*; every number it gives is baseline (IEEE 754).
"""
import sys, os, json, math, time, csv, hashlib, pickle
import numpy as np
from scipy.optimize import brentq          # baseline (IEEE 754) only
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import venus_lib as L

X0 = 1947143.0
JDN_START = L.B0 + L.CS[0] - 1500
JDN_END = L.B0 + 185120 + L.CS[1] + L.RUN + 1500
ASEC = 206264.80624709636                   # arcsec per radian (baseline)
OUT = []
def P(s=""):
    OUT.append(s)
    print(s, flush=True)

# ---------------------- baseline (IEEE 754): reading the Horizons tables ----------------------
def baseline_ieee754_read_table(path):
    md = json.load(open(path))["markdown"]
    s, e = md.index("$$SOE"), md.index("$$EOE")
    return [ln.split(",") for ln in md[s + 5:e].strip().splitlines()]

def baseline_ieee754_load_grid(datadir):
    g = {}
    for key, body in (("V", "venus"), ("S", "sun")):
        jd, ra, dec, dl = [], [], [], []
        for ch in "ABC":
            for r in baseline_ieee754_read_table(os.path.join(datadir, "horizons_%s_%s.json" % (body, ch))):
                jd.append(float(r[0])); ra.append(float(r[3])); dec.append(float(r[4])); dl.append(float(r[5]))
        jd = np.array(jd)
        assert abs(jd[0] - X0) < 1e-9 and np.all(np.abs(np.diff(jd) - 1.0) < 1e-9), "grid not a clean daily TT grid"
        g[key] = {"ra": np.unwrap(np.radians(np.array(ra))), "dec": np.radians(np.array(dec)), "d": np.array(dl)}
    g["N"] = len(jd)
    return g

def baseline_ieee754_read_deltaT(datadir):
    rows = baseline_ieee754_read_table(os.path.join(datadir, "horizons_deltaT_vectors.json"))
    return np.array([float(r[0]) for r in rows]), np.array([float(r[2]) for r in rows])   # JD UT, TDB-UT seconds

_BW = np.array([(-1) ** j * math.comb(7, j) for j in range(8)], float)
def baseline_ieee754_weights(g, t):
    t = np.atleast_1d(np.asarray(t, float))
    k = np.floor(t - X0).astype(np.int64)
    i0 = np.clip(k - 3, 0, g["N"] - 8)
    idx = i0[:, None] + np.arange(8)[None, :]
    d = t[:, None] - (X0 + idx)
    d = np.where(d == 0.0, 1e-300, d)
    w = _BW[None, :] / d
    return idx, w / w.sum(axis=1, keepdims=True)

def baseline_ieee754_state(g, t, keys=("V", "S")):
    idx, W = baseline_ieee754_weights(g, t)
    return {k + nm: np.einsum("ij,ij->i", W, g[k][nm][idx]) for k in keys for nm in ("ra", "dec", "d")}

def baseline_ieee754_sep(ra1, de1, ra2, de2):
    dra = ra1 - ra2
    x = np.cos(de2) * np.sin(dra)
    y = np.cos(de1) * np.sin(de2) - np.sin(de1) * np.cos(de2) * np.cos(dra)
    z = np.sin(de1) * np.sin(de2) + np.cos(de1) * np.cos(de2) * np.cos(dra)
    return np.arctan2(np.hypot(x, y), z)

def baseline_ieee754_sep_at(g, t):
    s = baseline_ieee754_state(g, t)
    return baseline_ieee754_sep(s["Vra"], s["Vdec"], s["Sra"], s["Sdec"])

def baseline_ieee754_mean_obliquity(t_tt):
    T = (t_tt - 2451545.0) / 36525.0
    return np.radians((84381.448 - 46.8150 * T - 0.00059 * T * T + 0.001813 * T ** 3) / 3600.0)

def baseline_ieee754_ecl_lon(ra, dec, t_tt):
    eps = baseline_ieee754_mean_obliquity(t_tt)
    return np.arctan2(np.sin(ra) * np.cos(eps) + np.tan(dec) * np.sin(eps), np.cos(ra))

def baseline_ieee754_wrap(x):
    return (x + math.pi) % (2 * math.pi) - math.pi

# ---------------------- baseline: clocks ----------------------
def baseline_ieee754_make_clocks(jd_h, dt_h):
    """two clocks, both functions of JD(UT) returning seconds (shape of the input): Horizons' TDB-UT table (linear
    interpolation between its rows) and PyEphem's ephem.delta_t (sampled every 50 d, linear interpolation)"""
    xs = np.arange(JDN_START - 10, JDN_END + 12, 50.0)
    ys = np.array([L.baseline_ieee754_delta_t_seconds_pyephem(x) for x in xs])
    def dT_horizons(t_ut):
        return np.interp(t_ut, jd_h, dt_h)
    def dT_pyephem(t_ut):
        return np.interp(t_ut, xs, ys)
    return dT_horizons, dT_pyephem

# ---------------------- baseline: topocentric altitude from the DE441 geocentric apparent grid ----------------------
WGS_A, WGS_F, AU_KM = 6378.137, 1.0 / 298.257223563, 149597870.7
def baseline_ieee754_gast_deg(jd_ut):
    T = (jd_ut - 2451545.0) / 36525.0
    gmst = 67310.54841 + (876600.0 * 3600.0 + 8640184.812866) * T + 0.093104 * T * T - 6.2e-6 * T ** 3
    gmst_deg = np.mod(gmst, 86400.0) * (360.0 / 86400.0)
    Om = np.radians(125.04452 - 1934.136261 * T)
    Ls = np.radians(280.4665 + 36000.7698 * T)
    Lm = np.radians(218.3165 + 481267.8813 * T)
    dpsi = (-17.1996 * np.sin(Om) + 0.2062 * np.sin(2 * Om) - 1.3187 * np.sin(2 * Ls) - 0.2274 * np.sin(2 * Lm)) / 3600.0
    return gmst_deg + dpsi * np.cos(baseline_ieee754_mean_obliquity(jd_ut))

def baseline_ieee754_topo_alt(g, key, t_ut, dT, lat_deg, lon_east_deg):
    t_ut = np.atleast_1d(np.asarray(t_ut, float))
    t_tt = t_ut + dT(t_ut) / 86400.0
    st = baseline_ieee754_state(g, t_tt, keys=(key,))
    ra, dec, dist = st[key + "ra"], st[key + "dec"], st[key + "d"]
    lst = np.radians(baseline_ieee754_gast_deg(t_ut) + lon_east_deg)
    phi = math.radians(lat_deg)
    u = math.atan((1 - WGS_F) * math.tan(phi))
    f = WGS_A / AU_KM
    ox, oy, oz = math.cos(u) * f * np.cos(lst), math.cos(u) * f * np.sin(lst), math.sin(u) * (1 - WGS_F) * f * np.ones_like(lst)
    X = dist * np.cos(dec) * np.cos(ra) - ox
    Y = dist * np.cos(dec) * np.sin(ra) - oy
    Z = dist * np.sin(dec) - oz
    s = (X * math.cos(phi) * np.cos(lst) + Y * math.cos(phi) * np.sin(lst) + Z * math.sin(phi)) / np.sqrt(X * X + Y * Y + Z * Z)
    return np.arcsin(s)

def baseline_ieee754_day_arrays(g, dT, lat_deg, lon_west):
    """For every local civil day n: Venus's rise (morning) and set (evening) instant by bisection, and the Sun's depression there."""
    LF = lon_west / 360.0
    n = np.arange(JDN_START + 5, JDN_END - 4)
    res = {}
    for morning in (True, False):
        lo = (n - 0.5 + LF) if morning else (n + LF)
        lo = lo.astype(float)
        hi = lo + 0.5
        for _ in range(40):
            m = 0.5 * (lo + hi)
            f = baseline_ieee754_topo_alt(g, "V", m, dT, lat_deg, -lon_west)
            c = (f < 0.0) == morning
            lo = np.where(c, m, lo)
            hi = np.where(c, hi, m)
        t = 0.5 * (lo + hi)
        resid = np.abs(baseline_ieee754_topo_alt(g, "V", t, dT, lat_deg, -lon_west))
        dep = -np.degrees(baseline_ieee754_topo_alt(g, "S", t, dT, lat_deg, -lon_west))
        res["M" if morning else "E"] = {"t": t, "dep": dep, "valid": resid < 1e-6}
    return n, res

# ---------------------- baseline: conjunctions from the DE441 grid ----------------------
def baseline_ieee754_de441_conjunctions(g):
    st = {k: g[k] for k in ("V", "S")}
    s = baseline_ieee754_sep(st["V"]["ra"], st["V"]["dec"], st["S"]["ra"], st["S"]["dec"])
    k = np.nonzero((s[1:-1] < s[:-2]) & (s[1:-1] <= s[2:]))[0] + 1
    gr = (math.sqrt(5.0) - 1.0) / 2.0
    f = lambda t: float(baseline_ieee754_sep_at(g, t)[0])
    out = []
    for i in k:
        a, b = X0 + i - 1.0, X0 + i + 1.0
        c = b - gr * (b - a); d = a + gr * (b - a)
        fc, fd = f(c), f(d)
        for _ in range(70):
            if fc < fd:
                b, d, fd = d, c, fc
                c = b - gr * (b - a); fc = f(c)
            else:
                a, c, fc = c, d, fd
                d = a + gr * (b - a); fd = f(d)
        t = 0.5 * (a + b)
        sv = baseline_ieee754_state(g, t)
        out.append({"jd_tt": t, "sep_arcsec": f(t) * ASEC, "kind": "inf" if float(sv["Vd"][0]) < 1.0 else "sup", "delta_au": float(sv["Vd"][0])})
    return out

def baseline_ieee754_de441_lon_conj(g, t0):
    def fn(t):
        st = baseline_ieee754_state(g, t)
        lv = baseline_ieee754_ecl_lon(st["Vra"][0], st["Vdec"][0], t)
        ls = baseline_ieee754_ecl_lon(st["Sra"][0], st["Sdec"][0], t)
        return float(baseline_ieee754_wrap(lv - ls))
    for w in (1.5, 3.0, 6.0):
        a, b = t0 - w, t0 + w
        if fn(a) * fn(b) < 0:
            return brentq(fn, a, b, xtol=1e-10)
    return float("nan")

def baseline_ieee754_py_lon_conj(t0_ut):
    def fn(t):
        v_ra, v_de, s_ra, s_de = L.baseline_ieee754_pyephem_geocentric_apparent(t)[:4]
        r = np.radians
        return float(baseline_ieee754_wrap(baseline_ieee754_ecl_lon(r(v_ra), r(v_de), t) - baseline_ieee754_ecl_lon(r(s_ra), r(s_de), t)))
    for w in (1.5, 3.0, 6.0):
        a, b = t0_ut - w, t0_ut + w
        if fn(a) * fn(b) < 0:
            return brentq(fn, a, b, xtol=1e-10)
    return float("nan")

# ---------------------- main ----------------------
def main(datadir, outdir, pypickle):
    t0 = time.time()
    os.makedirs(outdir, exist_ok=True)
    g = baseline_ieee754_load_grid(datadir)
    jd_h, dt_h = baseline_ieee754_read_deltaT(datadir)
    dT_H, dT_A = baseline_ieee754_make_clocks(jd_h, dt_h)
    pk = pickle.load(open(pypickle, "rb"))
    conj_py = pk["conj"]
    P("VENUS TEST 1: second ephemeris | table side exact integers | sky side baseline (IEEE 754): JPL DE441 via Horizons vs PyEphem %s" % L.ephem.__version__)
    P("Horizons: ssd.jpl.nasa.gov/api/horizons.api, retrieved 2026-12-26 through the Firecrawl research tool; target {source: DE441}, centre GEOCENTRIC (500@399), TIME_TYPE TT, quantities 2 (airless apparent RA/DEC: light time, light deflection, stellar aberration, precession-nutation) and 20 (delta)")
    P("grid: %d daily rows, JD(TT) %.1f to %.1f; 8-point barycentric Lagrange interpolation between rows" % (g["N"], X0, X0 + g["N"] - 1))
    # ---- A. smoothness and interpolation of the daily grid
    rng = np.random.default_rng(12345)
    N = g["N"]
    sepdeg = baseline_ieee754_sep(g["V"]["ra"], g["V"]["dec"], g["S"]["ra"], g["S"]["dec"]) * ASEC / 3600.0
    nodes1 = np.array([-4, -3, -2, -1, 1, 2, 3, 4], float)
    w1 = np.array([np.prod([(0 - nodes1[m]) for m in range(8) if m != j]) / np.prod([(nodes1[j] - nodes1[m]) for m in range(8) if m != j]) for j in range(8)])
    P("")
    P("A. DAILY GRID: SMOOTHNESS (baseline). Leave-one-out: predict each daily row from its 8 neighbours (+-1..+-4 d) and compare; residuals in arcsec (RA times cos DEC, and DEC)")
    cls = {}
    for key in ("V", "S"):
        for nm in ("ra", "dec"):
            y = g[key][nm]
            pred = sum(w1[j] * y[4 + int(nodes1[j]): N - 4 + int(nodes1[j])] for j in range(8))
            res = np.abs(pred - y[4:N - 4]) * ASEC * (np.cos(g[key]["dec"][4:N - 4]) if nm == "ra" else 1.0)
            cls[(key, nm)] = res
    dV = g["V"]["d"][4:N - 4]; sp = sepdeg[4:N - 4]
    for label, msk in (("Venus, inferior side (delta < 1 AU)", dV < 1.0), ("Venus, superior side, Sun-Venus separation > 1.5 deg", (dV >= 1.0) & (sp > 1.5)),
                       ("Venus, superior side, separation <= 1.5 deg (light-deflection region)", (dV >= 1.0) & (sp <= 1.5))):
        r = np.maximum(cls[("V", "ra")][msk], cls[("V", "dec")][msk])
        P("   %-78s rows %6d | residual median %.1e  max %.1e arcsec" % (label, msk.sum(), np.median(r), r.max()))
    r = np.maximum(cls[("S", "ra")], cls[("S", "dec")])
    P("   %-78s rows %6d | residual median %.1e  max %.1e arcsec" % ("Sun, all rows", len(r), np.median(r), r.max()))
    P("   (the 0.5 arcsec alternating-sign residuals of Venus sit in rows within 1.3 deg of the Sun at superior conjunction, where Horizons' light deflection by the Sun changes quickly; they are a property of the Horizons table, not of the interpolation, and they touch only the superior conjunctions)")
    P("   Hold-out at larger spacing, rows with separation > 1.5 deg (8-point interpolant from every h-th row, query halfway between two nodes), max error arcsec over 4000 random rows")
    for hstep in (2, 4):
        errs = {k: [] for k in ("Vra", "Vdec", "Sra", "Sdec", "sep")}
        cnt = 0
        while cnt < 4000:
            j0 = int(rng.integers(5, (N - 12) // hstep))
            q = hstep * j0 + hstep // 2
            if sepdeg[q] <= 1.5:
                continue
            cnt += 1
            nodes = np.array([hstep * (j0 + j) for j in range(-3, 5)])
            w = np.array([(-1) ** j * math.comb(7, j) for j in range(8)], float) / ((X0 + q) - (X0 + nodes))
            interp = {k + nm: float(np.dot(w, g[k][nm][nodes]) / w.sum()) for k in ("V", "S") for nm in ("ra", "dec")}
            tru = {k + nm: float(g[k][nm][q]) for k in ("V", "S") for nm in ("ra", "dec")}
            for k in ("Vra", "Vdec", "Sra", "Sdec"):
                e = (interp[k] - tru[k]) * ASEC
                if k.endswith("ra"):
                    e *= math.cos(tru[k[0] + "dec"])
                errs[k].append(abs(e))
            errs["sep"].append(abs(float(baseline_ieee754_sep(interp["Vra"], interp["Vdec"], interp["Sra"], interp["Sdec"])) - float(baseline_ieee754_sep(tru["Vra"], tru["Vdec"], tru["Sra"], tru["Sdec"]))) * ASEC)
        P("      spacing %d d: Venus RA*cos %.2e  Venus DEC %.2e  Sun RA*cos %.2e  Sun DEC %.2e  separation %.2e" % (hstep, max(errs["Vra"]), max(errs["Vdec"]), max(errs["Sra"]), max(errs["Sdec"]), max(errs["sep"])))
    # ---- A2. direct off-grid values from Horizons against the interpolant
    P("")
    P("A2. DIRECT HORIZONS VALUES AT OFF-GRID INSTANTS against the interpolation of the daily grid (30 TT instants around six inferior conjunctions, TLIST query, retrieved 2026-12-26)")
    dv = {k: baseline_ieee754_read_table(os.path.join(datadir, "horizons_tlist_%s.json" % k)) for k in ("venus", "sun")}
    tv = np.array([float(r[0]) for r in dv["venus"]])
    assert np.allclose(tv, [float(r[0]) for r in dv["sun"]])
    stt = baseline_ieee754_state(g, tv)
    err = {}
    for key, nm in (("V", "venus"), ("S", "sun")):
        ra_d = np.radians(np.array([float(r[3]) for r in dv[nm]])); de_d = np.radians(np.array([float(r[4]) for r in dv[nm]])); d_d = np.array([float(r[5]) for r in dv[nm]])
        ra_i, de_i, d_i = stt[key + "ra"], stt[key + "dec"], stt[key + "d"]
        dra = np.mod(ra_i - ra_d + math.pi, 2 * math.pi) - math.pi
        err[key] = (np.abs(dra) * ASEC * np.cos(de_d), np.abs(de_i - de_d) * ASEC, np.abs(d_i - d_d) * AU_KM)
        P("   %s: %d instants | interpolated minus direct: RA*cos max %.2e arcsec, DEC max %.2e arcsec, delta max %.2e km" % ("Venus" if key == "V" else "Sun", len(tv), err[key][0].max(), err[key][1].max(), err[key][2].max()))
    # separation from direct values vs interpolated
    sd = baseline_ieee754_sep(np.radians(np.array([float(r[3]) for r in dv["venus"]])), np.radians(np.array([float(r[4]) for r in dv["venus"]])),
                              np.radians(np.array([float(r[3]) for r in dv["sun"]])), np.radians(np.array([float(r[4]) for r in dv["sun"]])))
    si = baseline_ieee754_sep(stt["Vra"], stt["Vdec"], stt["Sra"], stt["Sdec"])
    P("   Sun-Venus separation, interpolated minus direct: max |.| %.2e arcsec over the %d instants (separations %.3f to %.3f deg)" % (np.abs(si - sd).max() * ASEC, len(tv), sd.min() * ASEC / 3600, sd.max() * ASEC / 3600))
    # ---- clocks
    P("")
    P("B. CLOCKS (baseline). Horizons' own TDB-UT (VEC_DELTA_T) against PyEphem's ephem.delta_t, seconds")
    pyv = np.array([L.baseline_ieee754_delta_t_seconds_pyephem(x) for x in jd_h])
    dd = dt_h - pyv
    for k in range(0, len(jd_h), 113):
        P("   JD(UT) %.1f (%s): Horizons %.3f  PyEphem %.3f  Horizons - PyEphem %.3f" % (jd_h[k], L.jul_str(int(math.floor(jd_h[k] + 0.5))), dt_h[k], pyv[k], dd[k]))
    P("   over %d samples: Horizons - PyEphem min %.3f  max %.3f  mean %.3f s" % (len(jd_h), dd.min(), dd.max(), dd.mean()))
    chk = np.array([float(dT_A(x)) - L.baseline_ieee754_delta_t_seconds_pyephem(x) for x in rng.uniform(JDN_START, JDN_END, 300)])
    P("   linear-interpolated PyEphem delta T against direct ephem.delta_t on 300 random dates: max |difference| %.4f s" % np.abs(chk).max())
    # ---- DE441 conjunctions
    conj_de = baseline_ieee754_de441_conjunctions(g)
    inf_de = [c for c in conj_de if c["kind"] == "inf"]
    sup_de = [c for c in conj_de if c["kind"] == "sup"]
    P("")
    P("C. CONJUNCTIONS. DE441 grid: %d minima of the Sun-Venus separation: inferior %d, superior %d. PyEphem (first run): inferior %d, superior %d"
      % (len(conj_de), len(inf_de), len(sup_de), sum(c["kind"] == "inf" for c in conj_py), sum(c["kind"] == "sup" for c in conj_py)))
    tt_py = np.array([c["jd"] + float(dT_A(c["jd"])) / 86400.0 for c in conj_py])
    tt_de = np.array([c["jd_tt"] for c in conj_de])
    pairs = []
    used = set()
    for j, c in enumerate(conj_de):
        i = int(np.argmin(np.abs(tt_py - c["jd_tt"])))
        if abs(tt_py[i] - c["jd_tt"]) < 0.5 and conj_py[i]["kind"] == c["kind"] and i not in used:
            pairs.append((i, j)); used.add(i)
    P("   matched pairs (same kind, instants within 0.5 d on the TT clock): %d of %d DE441 and %d PyEphem conjunctions" % (len(pairs), len(conj_de), len(conj_py)))
    un_py = [i for i in range(len(conj_py)) if i not in used]
    un_de = [j for j in range(len(conj_de)) if j not in {p[1] for p in pairs}]
    P("   unmatched PyEphem: %s | unmatched DE441: %s" % ([(conj_py[i]["kind"], L.jul_str(conj_py[i]["day"])) for i in un_py], [(conj_de[j]["kind"], round(conj_de[j]["jd_tt"], 2)) for j in un_de]))
    # per-conjunction records
    LFc = 88.569 / 360.0
    py_sky = L.baseline_ieee754_make_sky(*L.SITES["Chichen Itza (first run)"][:2])
    rec = []
    for (i, j) in pairs:
        cp, cd = conj_py[i], conj_de[j]
        t_dt = cd["jd_tt"]
        # PyEphem least separation, arcsec; DE441 least separation
        sp = cp["sep_deg"] * 3600.0
        sd = cd["sep_arcsec"]
        dt_min = (cd["jd_tt"] - tt_py[i]) * 1440.0
        # slope of the separation-curve difference at the PyEphem minimum -> predicted instant shift (diagnostic)
        h = 0.05
        tq = np.array([tt_py[i] - h, tt_py[i], tt_py[i] + h])
        s_de = baseline_ieee754_sep_at(g, tq) * ASEC
        s_py = np.array([L.baseline_ieee754_sep_rad(py_sky, float(x - float(dT_A(x)) / 86400.0)) for x in tq]) * ASEC
        dl = s_de - s_py
        slope = (dl[2] - dl[0]) / (2 * h)
        curv = (s_de[2] - 2 * s_de[1] + s_de[0]) / (h * h)
        pred_min = -slope / curv * 1440.0 if curv > 0 else float("nan")
        # ecliptic-longitude conjunction
        tl_de = baseline_ieee754_de441_lon_conj(g, cd["jd_tt"])
        tl_py_ut = baseline_ieee754_py_lon_conj(cp["jd"])
        tl_py_tt = tl_py_ut + float(dT_A(tl_py_ut)) / 86400.0
        rec.append({"kind": cp["kind"], "py_jd_ut": cp["jd"], "py_day": cp["day"], "py_sep_arcsec": sp, "de_jd_tt": cd["jd_tt"], "de_sep_arcsec": sd,
                    "d_sep_arcsec": sd - sp, "d_t_min": dt_min, "pred_d_t_min": pred_min, "slope_dsep_arcsec_per_day": slope, "curv_arcsec_per_day2": curv,
                    "de_lon_jd_tt": tl_de, "py_lon_jd_tt": tl_py_tt, "d_lon_t_min": (tl_de - tl_py_tt) * 1440.0,
                    "de_jd_ut_clockA": cd["jd_tt"] - float(dT_A(cd["jd_tt"])) / 86400.0, "de_jd_ut_clockB": cd["jd_tt"] - float(dT_H(cd["jd_tt"])) / 86400.0,
                    "delta_au": cd["delta_au"]})
    for r in rec:
        r["de_day_clockA"] = int(math.floor(r["de_jd_ut_clockA"] + 0.5 - LFc))
        r["de_day_clockB"] = int(math.floor(r["de_jd_ut_clockB"] + 0.5 - LFc))
    # ---- summary statistics
    def stats(sel, key):
        v = np.array([r[key] for r in rec if sel(r)])
        return v
    for label, sel in (("inferior (387 expected)", lambda r: r["kind"] == "inf"), ("superior", lambda r: r["kind"] == "sup"), ("all", lambda r: True)):
        ds, dtm, dtl = stats(sel, "d_sep_arcsec"), stats(sel, "d_t_min"), stats(sel, "d_lon_t_min")
        P("   %-24s n=%3d | least separation DE441 - PyEphem, arcsec: mean %+.3f  min %+.3f  max %+.3f  max|.| %.3f | instant of least separation (TT clock), minutes: mean %+.3f  max|.| %.3f | instant of equal ecliptic longitude, minutes: mean %+.3f  max|.| %.3f"
          % (label, len(ds), ds.mean(), ds.min(), ds.max(), np.abs(ds).max(), dtm.mean(), np.abs(dtm).max(), dtl.mean(), np.abs(dtl).max()))
    inf_rec = [r for r in rec if r["kind"] == "inf"]
    n_sep = sum(abs(r["d_sep_arcsec"]) <= 2.0 for r in inf_rec)
    n_t = sum(abs(r["d_t_min"]) <= 2.0 for r in inf_rec)
    n_tl = sum(abs(r["d_lon_t_min"]) <= 2.0 for r in inf_rec)
    P("   inferior conjunctions inside the pass bands: separation within 2 arcsec: %d of %d | instant of least separation within 2 min: %d of %d | instant of equal ecliptic longitude within 2 min: %d of %d"
      % (n_sep, len(inf_rec), n_t, len(inf_rec), n_tl, len(inf_rec)))
    # why the instants differ: prediction from the separation-curve difference
    pr = np.array([r["pred_d_t_min"] for r in inf_rec]); ob = np.array([r["d_t_min"] for r in inf_rec])
    ok = np.isfinite(pr)
    P("   why: predicted shift of the least-separation instant from the slope of (DE441 - PyEphem) separation at the minimum, minutes, against the observed shift: correlation %.4f, max |observed - predicted| %.3f min (inferior)" % (np.corrcoef(pr[ok], ob[ok])[0, 1], np.abs(pr[ok] - ob[ok]).max()))
    sm = np.array([r["de_sep_arcsec"] for r in inf_rec])
    P("   least separation DE441 over the inferior conjunctions runs %.1f to %.1f arcsec (%.2f to %.2f deg); the curvature of the separation curve at the minimum is s''=v^2/s_min, so an instant shift = -(slope of the separation difference)/s''" % (sm.min(), sm.max(), sm.min() / 3600, sm.max() / 3600))
    big = sorted(inf_rec, key=lambda r: -abs(r["d_t_min"]))[:8]
    P("   the eight inferior conjunctions with the largest instant shift (least separation): date, least separation deg, shift min, predicted min, slope arcsec/day, shift of the equal-ecliptic-longitude instant min")
    for r in big:
        P("      %s  s_min %.3f deg  %+.2f  %+.2f  slope %+.3f  lon-instant %+.3f" % (L.jul_str(r["py_day"]), r["de_sep_arcsec"] / 3600, r["d_t_min"], r["pred_d_t_min"], r["slope_dsep_arcsec_per_day"], r["d_lon_t_min"]))
    # trend of the instant difference along the scan (clock check)
    xs = np.array([r["py_jd_ut"] for r in inf_rec])
    for lo_, hi_ in ((1.94e6, 2.0e6), (2.0e6, 2.06e6), (2.06e6, 2.12e6), (2.12e6, 2.18e6)):
        m = (xs >= lo_) & (xs < hi_)
        P("   JD %.2e to %.2e: n %d | mean shift least separation %+.3f min | mean shift equal ecliptic longitude %+.4f min | mean separation difference %+.3f arcsec"
          % (lo_, hi_, m.sum(), np.mean([r["d_t_min"] for r, k in zip(inf_rec, m) if k]), np.mean([r["d_lon_t_min"] for r, k in zip(inf_rec, m) if k]), np.mean([r["d_sep_arcsec"] for r, k in zip(inf_rec, m) if k])))
    dut = np.array([(r["de_jd_ut_clockB"] - r["py_jd_ut"]) * 1440.0 for r in inf_rec])
    P("   on UT with each model's own delta T (DE441 with Horizons' delta T minus PyEphem with its delta T), minutes, inferior: min %+.2f  max %+.2f  max|.| %.2f ; the common-clock (TT) differences above are the ephemeris difference, this one adds the delta T tables' difference (Horizons - PyEphem %.0f to %.0f s over the scan)" % (dut.min(), dut.max(), np.abs(dut).max(), dd.min(), dd.max()))
    # day assignment of the conjunctions
    dA = [r["de_day_clockA"] - r["py_day"] for r in rec]
    dB = [r["de_day_clockB"] - r["py_day"] for r in rec]
    P("   local day of the conjunction (first run's definition, Chichen Itza): DE441 with PyEphem's delta T minus PyEphem: %s | DE441 with Horizons' delta T minus PyEphem: %s"
      % (dict(sorted({v: dA.count(v) for v in set(dA)}.items())), dict(sorted({v: dB.count(v) for v in set(dB)}.items()))))
    # ---- NASA transit cross-check on the TT clock
    P("")
    P("D. NASA GSFC catalog of Venus transits (667-1153), the first run's cross-check, against DE441")
    NASA = [(667, 11, 23, 22, 24, 992), (789, 5, 24, 15, 24, 3076), (797, 5, 22, 8, 32, 8666), (910, 11, 23, 21, 28, 2079),
            (1032, 5, 24, 19, 3, 3734), (1040, 5, 22, 12, 23, 7918), (1153, 11, 23, 20, 38, 3076)]
    for (y, m, d, hh, mi, s10) in NASA:
        jd_cat = L.jdn_from_julian(y, m, d) - 0.5 + (hh * 60 + mi) / 1440.0
        c = min(inf_de, key=lambda q: abs(q["jd_tt"] - jd_cat))
        implied = (c["jd_tt"] - jd_cat) * 86400.0
        P("   %04d-%02d-%02d catalog %02d:%02d, least separation %.1f arcsec | DE441 least separation %.1f arcsec (diff %+.1f) | DE441 instant on TT clock minus catalog clock reading = %.0f s (a catalog on UT would imply delta T = this); Horizons delta T %.0f s, PyEphem delta T %.0f s"
          % (y, m, d, hh, mi, s10 / 10.0, c["sep_arcsec"], c["sep_arcsec"] - s10 / 10.0, implied, float(dT_H(jd_cat)), float(dT_A(jd_cat))))
    # ---- topocentric implementation check against PyEphem at the first run's site
    P("")
    P("E. DE441 TOPOCENTRIC ALTITUDE (own implementation) against PyEphem at Chichen Itza (20.683 N, 88.569 W), 400 random UT instants, PyEphem's delta T; arcsec")
    sky = L.baseline_ieee754_make_sky("20.683", "88.569")
    tq = rng.uniform(JDN_START + 20, JDN_END - 20, 400)
    for key, body in (("V", sky["V"]), ("S", sky["S"])):
        mine = np.degrees(baseline_ieee754_topo_alt(g, key, tq, dT_A, 20.683, -88.569)) * 3600
        ref = []
        for x in tq:
            sky["obs"].date = L.ephem.Date(float(x) - L.EPHEM_ORIGIN)
            body.compute(sky["obs"])
            ref.append(math.degrees(float(body.alt)) * 3600)
        diff = mine - np.array(ref)
        P("   %s altitude, DE441-based minus PyEphem: mean %+.2f  max|.| %.2f arcsec" % ("Venus" if key == "V" else "Sun", diff.mean(), np.abs(diff).max()))
    # ---- DE441 event days
    P("")
    P("F. THE FOUR EVENT DAYS with DE441 (first run's rule: Sun's centre at least h degrees below the horizon at the moment Venus's centre crosses it; Chichen Itza; no refraction)")
    results = {}
    for cname, dT in (("A: PyEphem delta T (first run's clock)", dT_A), ("B: Horizons delta T", dT_H)):
        nday, arr = baseline_ieee754_day_arrays(g, dT, 20.683, 88.569)
        inval = int((~arr["M"]["valid"]).sum() + (~arr["E"]["valid"]).sum())
        P("   clock %s: %d local days solved for rise and set, %d days with a horizon crossing outside the bracket" % (cname, len(nday), inval))
        DM, DE_ = arr["M"]["dep"], arr["E"]["dep"]
        n0 = int(nday[0])
        dep_fn = lambda n, mor, DM=DM, DE_=DE_, n0=n0: float((DM if mor else DE_)[n - n0])
        conj_clock = []
        for cd in conj_de:
            ut = cd["jd_tt"] - float(dT(cd["jd_tt"])) / 86400.0
            conj_clock.append({"jd": ut, "kind": cd["kind"], "day": int(math.floor(ut + 0.5 - LFc))})
        EVd = {r: L.baseline_ieee754_events(conj_clock, dep_fn, JDN_START + 300, JDN_END - 300, r) for r in L.RULES}
        results[cname] = (conj_clock, EVd)
    # compare with PyEphem events, conjunction by conjunction (matched pairs)
    EVp = pk["EV"]
    ev_rows = []
    P("   event day, DE441 minus PyEphem, by kind and rule (counts of each difference in whole days)")
    summary_ok = True
    for cname, (conj_clock, EVd) in results.items():
        P("   clock " + cname)
        allmax = 0
        for r in L.RULES:
            for kind in ("FMA", "LMA", "FEA", "LEA"):
                diffs = []
                for (i, j) in pairs:
                    cp, cdc = conj_py[i], conj_clock[j]
                    if (kind, r) in cp and (kind, r) in cdc:
                        diffs.append(cdc[(kind, r)] - cp[(kind, r)])
                        ev_rows.append((cname[0], r, kind, cp["kind"], i, cp[(kind, r)], cdc[(kind, r)]))
                cnt = {v: diffs.count(v) for v in sorted(set(diffs))}
                allmax = max(allmax, max(abs(v) for v in diffs) if diffs else 0)
                P("      rule %d.%d %s: n %d, differences %s" % (r // 10, r % 10, kind, len(diffs), cnt))
        P("      largest |difference| over all events and rules: %d day(s)" % allmax)
        summary_ok = summary_ok and allmax <= 1
        # station tables
        _, stats_d = L.station_table(EVd, sorted(c["day"] for c in conj_clock if c["kind"] == "inf"))
        _, stats_p = L.station_table(EVp, pk["inf_days"])
        mv = []
        for key in stats_p:
            if key[3] == 55 and key[2] != "close":
                mv.append((key, stats_d[key]["mid"] - stats_p[key]["mid"]))
        P("      station middle offsets (5.5 rule): DE441 minus PyEphem over %d (base, C, station) entries: %s" % (len(mv), {v: [x[1] for x in mv].count(v) for v in sorted({x[1] for x in mv})}))
    P("   PASS CONDITION (every event day within 1 day): %s" % ("PASS" if summary_ok else "FAIL"))
    # ---- write CSV files
    fields = ["index", "kind", "py_jd_ut", "py_local_day", "py_sep_arcsec_baseline", "de441_jd_tt", "de441_sep_arcsec_baseline", "d_sep_arcsec",
              "d_instant_min_least_sep", "pred_d_instant_min", "slope_dsep_arcsec_per_day", "py_equal_lon_jd_tt", "de441_equal_lon_jd_tt", "d_instant_min_equal_lon",
              "de441_jd_ut_pyephem_clock", "de441_local_day_pyephem_clock", "de441_jd_ut_horizons_clock", "de441_local_day_horizons_clock", "delta_au"]
    with open(os.path.join(outdir, "venus_t1_conjunctions_two_ephemerides.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(fields)
        for k, r in enumerate(rec):
            w.writerow([k, r["kind"], "%.6f" % r["py_jd_ut"], r["py_day"], "%.3f" % r["py_sep_arcsec"], "%.6f" % r["de_jd_tt"], "%.3f" % r["de_sep_arcsec"], "%.3f" % r["d_sep_arcsec"],
                        "%.3f" % r["d_t_min"], "%.3f" % r["pred_d_t_min"], "%.4f" % r["slope_dsep_arcsec_per_day"], "%.6f" % r["py_lon_jd_tt"], "%.6f" % r["de_lon_jd_tt"], "%.4f" % r["d_lon_t_min"],
                        "%.6f" % r["de_jd_ut_clockA"], r["de_day_clockA"], "%.6f" % r["de_jd_ut_clockB"], r["de_day_clockB"], "%.6f" % r["delta_au"]])
    with open(os.path.join(outdir, "venus_t1_events_two_ephemerides.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["clock", "rule_tenths_deg", "event", "conjunction_kind", "pyephem_conjunction_index", "pyephem_day", "de441_day", "difference_days"])
        for (cl, r, kind, ck, i, dp, dd_) in ev_rows:
            w.writerow([cl, r, kind, ck, i, dp, dd_, dd_ - dp])
    P("")
    P("files: venus_t1_conjunctions_two_ephemerides.csv (%d rows), venus_t1_events_two_ephemerides.csv (%d rows)" % (len(rec), len(ev_rows)))
    P("seconds %.1f" % (time.time() - t0))
    with open(os.path.join(outdir, "venus_t1_log.txt"), "w") as f:
        f.write("\n".join(OUT) + "\n")
    return rec, g

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
