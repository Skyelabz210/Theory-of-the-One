#!/usr/bin/env python3
"""natal_baseline_ieee754.py  --  BASELINE (IEEE 754). Floating point, kept apart from the exact run on purpose.

Nothing in this file feeds the exact engine. Every function that does float arithmetic is named baseline_ieee754_*.
Two comparators:
  (1) baseline_ieee754_* below: an own port of the house definitions (closed forms; semi-arc iteration for Placidus; bisection
      on the semi-arc equation for Koch and Alcabitius), in math.* floats;
  (2) baseline_ieee754_app(cases): the app's own house code (app_copy/houses_probe.mjs, run by node) with the sidereal angle
      and the obliquity supplied, so that it is compared on the same clocks.
Usage:  import natal_baseline_ieee754 as bl ; bl.baseline_ieee754_cusps(system, theta_deg, eps_deg, lat_deg) -> {house: degrees}
"""
import json, math, os, subprocess, tempfile

TAU = 2 * math.pi
HOUSES = ['h10', 'h11', 'h12', 'h1', 'h2', 'h3']
HERE = os.path.dirname(os.path.abspath(__file__))


def _lam(x, y):
    return math.degrees(math.atan2(y, x)) % 360


def baseline_ieee754_vec_ra(a, eps):
    return math.cos(a) * math.cos(eps), math.sin(a)


def baseline_ieee754_semi_arc_root(m, theta, eps, phi):
    """The root u in (0, 60 degrees) of sin(theta + m u) sin(eps) sin(phi) + cos(3u) cos(eps) cos(phi) = 0, by float bisection."""
    f = lambda u: math.sin(theta + m * u) * math.sin(eps) * math.sin(phi) + math.cos(3 * u) * math.cos(eps) * math.cos(phi)
    lo, hi = 0.0, math.pi / 3
    if not (f(lo) > 0 > f(hi)):
        raise ValueError('no sign change on (0, 60 degrees)')
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def baseline_ieee754_cusps(system, theta_deg, eps_deg, lat_deg):
    """The six independent cusps (houses 10, 11, 12, 1, 2, 3) as ecliptic longitudes in degrees."""
    th, ep, ph = math.radians(theta_deg), math.radians(eps_deg), math.radians(lat_deg)
    sE, cE, sF, cF = math.sin(ep), math.cos(ep), math.sin(ph), math.cos(ph)
    out = {}
    if system in ('regiomontanus', 'placidus', 'koch', 'alcabitius', 'topocentric'):
        for h, H in (('h10', 0), ('h1', 90)) if system != 'regiomontanus' else zip(HOUSES, (0, 30, 60, 90, 120, 150)):
            hh = math.radians(H)
            out[h] = _lam(math.cos(th + hh) * cE * cF - sF * math.sin(hh) * sE, math.sin(th + hh) * cF)
    if system == 'meridian':
        for s, h in enumerate(HOUSES):
            a = th + math.radians(30 * s)
            out[h] = _lam(math.cos(a) * cE, math.sin(a))
    elif system == 'morinus':
        for s, h in enumerate(HOUSES):
            a = th + math.radians(30 * s)
            out[h] = _lam(math.cos(a), math.sin(a) * cE)
    elif system == 'campanus':
        for h, v in zip(HOUSES, (90, 60, 30, 0, 330, 300)):
            vv = math.radians(v)
            x = cE * math.cos(th) * math.sin(vv) - (cE * math.sin(th) * cF + sE * sF) * math.cos(vv)
            y = cF * math.cos(th) * math.cos(vv) + math.sin(th) * math.sin(vv)
            out[h] = _lam(x, y)
    elif system == 'topocentric':
        for h, (d, j) in {'h11': (-60, 1), 'h12': (-30, 2), 'h2': (30, 2), 'h3': (60, 1)}.items():
            a = th + math.radians(d)
            out[h] = _lam(-(3 * math.sin(a) * cE * cF + j * sF * sE), 3 * math.cos(a) * cF)
    elif system == 'koch':
        u = baseline_ieee754_semi_arc_root(0, th, ep, ph)
        for h, s in {'h11': -2, 'h12': -1, 'h2': 1, 'h3': 2}.items():
            a = th + s * u
            out[h] = _lam(-(math.sin(a) * cE * cF + sF * sE), math.cos(a) * cF)
    elif system == 'alcabitius':
        u = baseline_ieee754_semi_arc_root(3, th, ep, ph)
        for h, (off, s) in {'h11': (0, 1), 'h12': (0, 2), 'h2': (math.pi / 3, 2), 'h3': (2 * math.pi / 3, 1)}.items():
            a = th + off + s * u
            out[h] = _lam(math.cos(a) * cE, math.sin(a))
    elif system == 'placidus':
        for h, (frac, noct) in {'h11': (1 / 3, False), 'h12': (2 / 3, False), 'h2': (2 / 3, True), 'h3': (1 / 3, True)}.items():
            ra = th + (frac * math.pi / 2 if not noct else math.pi - frac * math.pi / 2)
            for _ in range(400):
                lam = math.atan2(math.sin(ra), math.cos(ra) * cE)
                d = math.asin(sE * math.sin(lam))
                ad = math.asin(max(-1.0, min(1.0, math.tan(ph) * math.tan(d))))
                new = th + frac * (math.pi / 2 + ad) if not noct else th + math.pi - frac * (math.pi / 2 - ad)
                if abs(new - ra) < 1e-15:
                    ra = new
                    break
                ra = new
            out[h] = _lam(math.cos(ra) * cE, math.sin(ra))
    elif system != 'regiomontanus':
        raise ValueError(system)
    return out


def baseline_ieee754_cell(lam_deg, N):
    return math.floor(lam_deg * N / 360.0)


def baseline_ieee754_app(cases):
    """The app's own house code on the supplied clocks. cases = [{id, ramc_deg, eps_deg, lat_deg}] -> {id: {system: 12 longitudes}}."""
    d = os.path.join(HERE, 'app_copy')
    with tempfile.TemporaryDirectory() as td:
        a, b = os.path.join(td, 'c.json'), os.path.join(td, 'o.json')
        json.dump(cases, open(a, 'w'))
        subprocess.run(['nice', '-n', '10', 'node', os.path.join(d, 'app_probe.mjs'), a, b], check=True, cwd=d,
                       stdout=subprocess.DEVNULL)
        return json.load(open(b))


def baseline_ieee754_app_six(app12):
    """The six independent cusps from the app's array of 12 (house 1 first)."""
    return {'h10': app12[9], 'h11': app12[10], 'h12': app12[11], 'h1': app12[0], 'h2': app12[1], 'h3': app12[2]}


def baseline_ieee754_root_count(m, theta_deg, eps_deg, lat_deg, n=20000):
    """Sign changes of F_m(u) = sin(theta + m u) sin(eps) sin(phi) + cos(3u) cos(eps) cos(phi) on (0, 60 degrees), on a grid of n points, and the sign pair at the ends."""
    th, ep, ph = math.radians(theta_deg), math.radians(eps_deg), math.radians(lat_deg)
    f = lambda u: math.sin(th + m * u) * math.sin(ep) * math.sin(ph) + math.cos(3 * u) * math.cos(ep) * math.cos(ph)
    prev = f(0.0)
    s0 = prev > 0
    ch = 0
    for i in range(1, n + 1):
        cur = f(math.pi / 3 * i / n)
        if (cur > 0) != (prev > 0):
            ch += 1
        prev = cur
    return ch, s0, prev > 0


def baseline_ieee754_spread(system, cases):
    """BASELINE (IEEE 754): largest difference, in degrees, between the app's own cusps for one system and the own float port on the same clocks.
    cases = [(theta_deg, eps_deg, lat_deg)] -> [(theta_deg, eps_deg, lat_deg, max difference over the six read cusps in degrees, or None where the app refuses)]."""
    app = baseline_ieee754_app([dict(id=str(i), ramc_deg=t, eps_deg=e, lat_deg=la) for i, (t, e, la) in enumerate(cases)])
    out = []
    for i, (t, e, la) in enumerate(cases):
        a = app[str(i)][system]
        if isinstance(a, dict):
            out.append((t, e, la, None))
            continue
        a6 = baseline_ieee754_app_six(a)
        own = baseline_ieee754_cusps(system, t, e, la)
        out.append((t, e, la, max(abs((a6[h] - own[h] + 180.0) % 360.0 - 180.0) for h in HOUSES)))
    return out


def baseline_ieee754_placidus_spread(cases):
    """BASELINE (IEEE 754): the Placidus case of baseline_ieee754_spread."""
    return baseline_ieee754_spread('placidus', cases)
