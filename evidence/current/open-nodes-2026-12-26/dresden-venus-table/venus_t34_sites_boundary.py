#!/usr/bin/env python3
"""venus_t34_sites_boundary.py -- venus TEST 3 (sites) and TEST 4 (day boundary).

usage: python venus_t34_sites_boundary.py PYEPHEM_PICKLE OUTDIR PREREG_FILE
Table side: exact integers (venus_lib.station_table).  Every float is inside a function whose name starts with
baseline_ieee754_ (venus_lib.py or this file); every PyEphem-derived number printed is baseline (IEEE 754).
The conjunction instants are taken from the first run's PyEphem scan (cached pickle of the regression run, which
reproduced the first run's CSV exactly); they are geocentric, so only the local day label depends on the site.  The
run checks that claim on a window of the scan (Copan, first 1500 days).
"""
import sys, os, pickle, time, csv, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import venus_lib as L

JDN_START, JDN_END = 1947143, 2173225
BASE_SITE = "Chichen Itza (first run)"
KINDS = ("FMA", "LMA", "FEA", "LEA")
MORNING = ("FMA", "LMA")
VARIANTS = ("V0", "V1", "V2", "V3")


def baseline_ieee754_minutes(a_jd, b_jd):
    return (b_jd - a_jd) * 1440.0


def baseline_ieee754_stats(xs):
    s = sorted(xs)
    n = len(s)
    return (s[0], s[(n - 1) // 2], s[-1], sum(s) / n)


def run_site(name, lat, lon, conj0):
    sky = L.baseline_ieee754_make_sky(lat, lon)
    conj = []
    for c in conj0:
        d = {k: v for k, v in c.items() if isinstance(k, str)}
        d["day"] = L.baseline_ieee754_local_day(sky, d["jd"])
        conj.append(d)
    dep = lambda n, morning: L.baseline_ieee754_depression(sky, n, morning)
    t0 = time.time()
    EV = {r: L.baseline_ieee754_events(conj, dep, JDN_START + 300, JDN_END - 300, r) for r in L.RULES}
    rows, stats = L.station_table(EV, None)
    return {"name": name, "sky": sky, "conj": conj, "EV": EV, "rows": rows, "stats": stats, "seconds": time.time() - t0}


def mids_line(res, rule=55):
    out = []
    for base, label in L.BASES_D:
        for C in L.CS:
            vals = ["%s %+d" % (L.KIND[st], res["stats"][(base, C, st, rule)]["mid"]) for st in L.CUM]
            out.append("   base %-10s C=%d : %s" % (label, C, "  ".join(vals)))
    return out


def main(pypickle, outdir, prereg):
    P_lines = []

    def P(s=""):
        print(s)
        P_lines.append(s)

    P("venus TEST 3 and TEST 4   (cell start %s container clock)" % time.strftime("%Y-%m-%d %H:%M:%S"))
    P("---- statements written before the run (file %s) ----" % os.path.basename(prereg))
    for line in open(prereg).read().splitlines():
        P(line)
    P("---- end of statements; computation starts now ----")
    P()
    pk = pickle.load(open(pypickle, "rb"))
    conj0 = pk["conj"]
    P("cached first-run scan (PyEphem, baseline IEEE 754): %d conjunctions, site %s" % (len(conj0), pk["site"]))
    P("PyEphem version %s | the table side below is exact integers" % L.ephem.__version__)
    P()

    # ---- independence of the conjunction instants from the site ----
    P("0. CHECK: conjunction instants do not depend on the site (Copan, scan days %d..%d)" % (JDN_START, JDN_START + 1500))
    sky_c = L.baseline_ieee754_make_sky(L.SITES["Copan"][0], L.SITES["Copan"][1])
    cj, _ = L.baseline_ieee754_conjunctions(sky_c, JDN_START, JDN_START + 1500)
    a = [c["jd"] for c in cj if JDN_START + 2 <= c["jd"] <= JDN_START + 1498]
    b = [c["jd"] for c in conj0 if JDN_START + 2 <= c["jd"] <= JDN_START + 1498]
    P("   conjunctions in window: Copan %d | first run %d | instants identical (exact float equality): %s" % (len(a), len(b), a == b))
    P()

    # ---- run the four sites ----
    results = {}
    for name, (lat, lon, src) in L.SITES.items():
        r = run_site(name, lat, lon, conj0)
        results[name] = r
        P("site %-26s lat %s N lon %s W | roots solved %d | %.1f s | source: %s" % (name, lat, lon, r["sky"]["stats"]["roots"], r["seconds"], src))
    P()
    base = results[BASE_SITE]
    same = all(base["EV"][rr][k] == pk["EV"][rr][k] for rr in L.RULES for k in KINDS)
    P("REGRESSION at the first run's site: event days of all 3 rules x 4 kinds identical to the first run's cached events: %s" % same)
    P()

    # ================= TEST 3 =================
    P("TEST 3 (sites). Middle offsets (table day - actual event day, 5.5 rule), days; middle = 33rd of 65 sorted cycles")
    for name in L.SITES:
        P(" site %s" % name)
        for ln in mids_line(results[name]):
            P(ln)
    P()
    P("differences of the middle offset, site minus Chichen Itza (5.5 rule); 16 per site")
    worst = 0
    t3_rows = []
    for name in L.SITES:
        if name == BASE_SITE:
            continue
        dd = collections.Counter()
        parts = []
        for base_v, label in L.BASES_D:
            for C in L.CS:
                for st in L.CUM:
                    d = results[name]["stats"][(base_v, C, st, 55)]["mid"] - base["stats"][(base_v, C, st, 55)]["mid"]
                    dd[d] += 1
                    worst = max(worst, abs(d))
                    parts.append(d)
        P("   %-10s differences over the 16 (base, C, station): %s | largest |difference| %d" % (name, dict(sorted(dd.items())), max(abs(x) for x in parts)))
    spread_max = 0
    for base_v, label in L.BASES_D:
        for C in L.CS:
            for st in L.CUM:
                vals = [results[n]["stats"][(base_v, C, st, 55)]["mid"] for n in L.SITES]
                spread_max = max(spread_max, max(vals) - min(vals))
    P("   largest spread (max - min over the four sites) of any of the 16 middle offsets: %d day(s)" % spread_max)
    # per cycle offsets and the 4.5 / 6.5 rules
    P()
    P("per-cycle offsets (1040 per rule), site minus Chichen Itza: histogram of the difference, by rule")
    for name in L.SITES:
        if name == BASE_SITE:
            continue
        for rule in L.RULES:
            h = collections.Counter(rw_s["offset_%d" % rule] - rw_b["offset_%d" % rule]
                                    for rw_s, rw_b in zip(results[name]["rows"], base["rows"]))
            P("   %-8s rule %.1f: %s" % (name, rule / 10.0, dict(sorted(h.items()))))
    P()
    P("middle offsets for the 4.5 and 6.5 rules: largest |site - Chichen| over 16 x 3 sites")
    for rule in (45, 65):
        w = 0
        for name in L.SITES:
            if name == BASE_SITE:
                continue
            for base_v, label in L.BASES_D:
                for C in L.CS:
                    for st in L.CUM:
                        w = max(w, abs(results[name]["stats"][(base_v, C, st, rule)]["mid"] - base["stats"][(base_v, C, st, rule)]["mid"]))
        P("   rule %.1f: %d" % (rule / 10.0, w))
    # event level
    P()
    P("event level (conjunction by conjunction, same conjunction), event day at site minus event day at Chichen Itza, rule 5.5:")
    for name in L.SITES:
        if name == BASE_SITE:
            continue
        P("  site %s" % name)
        cd = collections.Counter(cs["day"] - cb["day"] for cs, cb in zip(results[name]["conj"], base["conj"]))
        P("   local day label of the conjunction itself, site - Chichen: %s" % dict(sorted(cd.items())))
        for k in KINDS:
            h = collections.Counter()
            for cs, cb in zip(results[name]["conj"], base["conj"]):
                if (k, 55) in cs and (k, 55) in cb:
                    h[cs[(k, 55)] - cb[(k, 55)]] += 1
            P("   %s: n=%d  %s" % (k, sum(h.values()), dict(sorted(h.items()))))
    # why: depression at the same crossing day
    P()
    P("why (baseline IEEE 754): Sun depression at Venus's horizon crossing on the same civil day, site minus Chichen, degrees")
    for name in L.SITES:
        if name == BASE_SITE:
            continue
        for key, lab in (("DM", "morning"), ("DE", "evening")):
            common = sorted(set(results[name]["sky"][key]) & set(base["sky"][key]))
            diffs = [results[name]["sky"][key][n] - base["sky"][key][n] for n in common]
            mn, md, mx, av = baseline_ieee754_stats(diffs)
            P("   %-8s %-8s days %d: min %+.3f  median %+.3f  max %+.3f  mean %+.3f" % (name, lab, len(common), mn, md, mx, av))
    P()
    t3_pass = worst <= 1 and spread_max <= 1
    P("TEST 3 largest |middle-offset difference| vs Chichen Itza: %d day(s); largest spread over four sites: %d day(s)" % (worst, spread_max))
    P("TEST 3 STATUS: %s   (criterion: every difference <= 1 day and spread <= 1 day)" % ("PASS" if t3_pass else "FAIL"))
    if not t3_pass:
        P("   FAIL diagnostics: events whose day differs by more than 1 (kind, conj day, event day Chichen, event day site):")
        shown = 0
        for name in L.SITES:
            if name == BASE_SITE:
                continue
            for cs, cb in zip(results[name]["conj"], base["conj"]):
                for k in KINDS:
                    if (k, 55) in cs and (k, 55) in cb and abs(cs[(k, 55)] - cb[(k, 55)]) > 1 and shown < 30:
                        P("     %s %s %s: %s %d vs %d" % (name, k, L.jul_str(cb["day"]), "", cb[(k, 55)], cs[(k, 55)]))
                        shown += 1
    P()

    # ================= TEST 4 =================
    P("TEST 4 (day boundary). Actual instants (baseline IEEE 754): Venus horizon crossing, sunrise, sunset (Sun centre altitude -0.8333 deg)")
    ev_rows = []
    t4 = {}
    for name in L.SITES:
        sky = results[name]["sky"]
        EV = results[name]["EV"]
        rise, sset = {}, {}

        def sun_rs(n):
            if n not in rise:
                rise[n] = L.baseline_ieee754_sun_cross_jd(sky, n, True)
                sset[n] = L.baseline_ieee754_sun_cross_jd(sky, n, False)
            return rise[n], sset[n]
        lab = {v: {r: {k: [] for k in KINDS} for r in L.RULES} for v in VARIANTS}
        gaps = {r: {k: [] for k in KINDS} for r in L.RULES}
        wrong_side = 0
        for r in L.RULES:
            for k in KINDS:
                for n in EV[r][k]:
                    morning = k in MORNING
                    t = (sky["TM"] if morning else sky["TE"])[n]
                    sr, ss = sun_rs(n)
                    gap = baseline_ieee754_minutes(t, sr) if morning else baseline_ieee754_minutes(ss, t)
                    gaps[r][k].append(gap)
                    if gap <= 0.0:
                        wrong_side += 1
                    l0 = n
                    l1 = n if t >= sr else n - 1
                    l2 = n + 1 if t >= ss else n
                    l3 = n if t >= ss else n - 1
                    for v, l in (("V0", l0), ("V1", l1), ("V2", l2), ("V3", l3)):
                        lab[v][r][k].append(l)
                    if r == 55:
                        ev_rows.append([name, r, k, n, "%.6f" % t, "%.6f" % sr, "%.6f" % ss, "%.2f" % gap, l1, l2, l3])
        P(" site %s: events with the crossing on the wrong side of sunrise/sunset: %d of %d" % (name, wrong_side, sum(len(EV[r][k]) for r in L.RULES for k in KINDS)))
        for r in L.RULES:
            parts = []
            for k in KINDS:
                mn, md, mx, av = baseline_ieee754_stats(gaps[r][k])
                parts.append("%s min %.1f med %.1f max %.1f" % (k, mn, md, mx))
            P("   rule %.1f minutes (morning: Venus crossing before sunrise; evening: after sunset): %s" % (r / 10.0, " | ".join(parts)))
        for v in VARIANTS:
            for r in L.RULES:
                for k in KINDS:
                    lab[v][r][k].sort()
        # station tables
        tabs = {}
        for v in VARIANTS:
            tabs[v] = L.station_table(lab[v], None)
        t4[name] = {"lab": lab, "tabs": tabs}
        P("   label identity: V3 labels == V1 labels for every event: %s" % all(lab["V3"][r][k] == lab["V1"][r][k] for r in L.RULES for k in KINDS))
        for v in ("V1", "V2", "V3"):
            h = collections.defaultdict(collections.Counter)
            for rw, rw0 in zip(tabs[v][0], tabs["V0"][0]):
                for rule in L.RULES:
                    h[L.KIND[rw["station"]]][rw["offset_%d" % rule] - rw0["offset_%d" % rule]] += 1
            P("   %s offset change vs midnight, all 1040 x 3 per-cycle offsets, by station: %s" % (v, {k: dict(sorted(h[k].items())) for k in KINDS}))
        # also the V0 table equals the Test-3 table
        P("   V0 (midnight) table equals the Test-3 site table: %s" % (tabs["V0"][1] == results[name]["stats"]))
    P()
    P("TEST 4 middle offsets (5.5 rule) at the first run's site, midnight V0 and change under V1, V2, V3 (days)")
    nm = BASE_SITE
    worst4 = 0
    for base_v, label in L.BASES_D:
        for C in L.CS:
            parts = []
            for st in L.CUM:
                m0 = t4[nm]["tabs"]["V0"][1][(base_v, C, st, 55)]["mid"]
                ch = {v: t4[nm]["tabs"][v][1][(base_v, C, st, 55)]["mid"] - m0 for v in ("V1", "V2", "V3")}
                parts.append("%s %+d (V1 %+d, V2 %+d, V3 %+d)" % (L.KIND[st], m0, ch["V1"], ch["V2"], ch["V3"]))
            P("   base %-10s C=%d : %s" % (label, C, "; ".join(parts)))
    for name in L.SITES:
        for base_v, label in L.BASES_D:
            for C in L.CS:
                for st in L.CUM:
                    for rule in L.RULES:
                        m0 = t4[name]["tabs"]["V0"][1][(base_v, C, st, rule)]["mid"]
                        for v in ("V1", "V2", "V3"):
                            worst4 = max(worst4, abs(t4[name]["tabs"][v][1][(base_v, C, st, rule)]["mid"] - m0))
    allmax = 0
    for name in L.SITES:
        for v in ("V1", "V2", "V3"):
            for rw, rw0 in zip(t4[name]["tabs"][v][0], t4[name]["tabs"]["V0"][0]):
                for rule in L.RULES:
                    allmax = max(allmax, abs(rw["offset_%d" % rule] - rw0["offset_%d" % rule]))
    P("TEST 4 largest |middle-offset change| over 4 sites x 16 x 3 rules x V1,V2,V3: %d day(s); largest |per-cycle offset change|: %d day(s)" % (worst4, allmax))
    t4_pass = worst4 <= 1 and allmax <= 1
    P("TEST 4 STATUS: %s   (criterion: every move <= 1 day)" % ("PASS" if t4_pass else "FAIL"))

    # ---- files ----
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "venus_t3_sites_station_offsets.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["site", "base", "C", "station", "rule_tenths_deg", "off_min", "off_mid", "off_max", "off_cycle0", "off_cycle64", "d_mid_vs_chichen"])
        for name in L.SITES:
            for base_v, label in L.BASES_D:
                for C in L.CS:
                    for st in L.CUM:
                        for rule in L.RULES:
                            s = results[name]["stats"][(base_v, C, st, rule)]
                            s0 = base["stats"][(base_v, C, st, rule)]
                            w.writerow([name, label, C, L.KIND[st], rule, s["min"], s["mid"], s["max"], s["c0"], s["c64"], s["mid"] - s0["mid"]])
    with open(os.path.join(outdir, "venus_t4_boundary_station_offsets.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["site", "variant", "base", "C", "station", "rule_tenths_deg", "off_min", "off_mid", "off_max", "d_mid_vs_V0"])
        for name in L.SITES:
            for v in VARIANTS:
                for base_v, label in L.BASES_D:
                    for C in L.CS:
                        for st in L.CUM:
                            for rule in L.RULES:
                                s = t4[name]["tabs"][v][1][(base_v, C, st, rule)]
                                s0 = t4[name]["tabs"]["V0"][1][(base_v, C, st, rule)]
                                w.writerow([name, v, label, C, L.KIND[st], rule, s["min"], s["mid"], s["max"], s["mid"] - s0["mid"]])
    with open(os.path.join(outdir, "venus_t4_event_instants_rule55.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["site", "rule_tenths_deg", "kind", "event_day_midnight_label", "venus_crossing_jd_ut_baseline", "sunrise_jd_ut_baseline",
                    "sunset_jd_ut_baseline", "minutes_before_sunrise_or_after_sunset_baseline", "label_V1", "label_V2", "label_V3"])
        w.writerows(ev_rows)
    P()
    P("files: venus_t3_sites_station_offsets.csv, venus_t4_boundary_station_offsets.csv, venus_t4_event_instants_rule55.csv (%d rows)" % len(ev_rows))
    with open(os.path.join(outdir, "venus_t3_t4_log.txt"), "w") as f:
        f.write("\n".join(P_lines) + "\n")
    return t3_pass, t4_pass


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
