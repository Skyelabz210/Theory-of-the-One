# N4 run.py (CRAM run). prereg.md of N4 is the registered claim list; this file only executes it.
# Exact integers only. No floats, no random module (integer LCG), no stored K / counters of the contract, no Garner, no Fermat inverse.
import os
import sys
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import contextlib
import io
import re
from collections import Counter, defaultdict
from math import gcd, lcm, prod
from cram_preflight import preflight

SMOKE = os.environ.get("N4_SMOKE") == "1"          # debugging aid only: reduced windows. The registered run never sets it.
ORDER = ["N4.0a", "N4.0b", "N4.0c",
         "N4.1", "N4.1a", "N4.1b", "N4.1c", "N4.1d", "N4.1e", "N4.1f", "N4.1g", "N4.1h",
         "N4.2", "N4.2a", "N4.2b", "N4.2c", "N4.2d", "N4.2e", "N4.2f",
         "N4.3", "N4.3a", "N4.3b", "N4.3c",
         "N4.4", "N4.4a", "N4.4b", "N4.4c", "N4.4d",
         "N4.5"]
RES = {}


def setres(nid, ok, obs):
    RES[nid] = ("PASS" if ok else "FAIL", obs)
    print("  >>> %s %s | %s" % (nid, RES[nid][0], obs))


def emit_nodes(code):
    print("")
    print("=== NODES (judged by the gates of the registered prereg.md) ===")
    for nid in ORDER:
        st, obs = RES.get(nid, ("NOT_RUN", "not reached"))
        print("NODE %s %s | %s" % (nid, st, obs))
    n_pass = sum(1 for n in ORDER if RES.get(n, ("",))[0] == "PASS")
    n_fail = sum(1 for n in ORDER if RES.get(n, ("",))[0] == "FAIL")
    print("SUMMARY: PASS %d FAIL %d NOT_RUN %d of %d nodes" % (n_pass, n_fail, len(ORDER) - n_pass - n_fail, len(ORDER)))
    sys.stdout.flush()
    sys.exit(code)


def run_preflight(label, sis, ext, reads=()):
    buf, err, C_, cfg_ = io.StringIO(), None, None, None
    with contextlib.redirect_stdout(buf):
        try:
            C_, cfg_ = preflight(label, sisters=sis, extension=ext, carried=(), reads=list(reads))
        except (Exception, SystemExit) as e:
            err = e
    txt = buf.getvalue()
    print(txt, end="")
    return C_, cfg_, txt, err


# ======================================================================================================================
print("=== N4: Phase 4 mandatory fail-closed negative controls, including coverage failures (CRAM run) ===")
print("mode: %s" % ("SMOKE (debug only, reduced windows, results not valid)" if SMOKE else "FULL (registered windows)"))
MAIN_SIS = (260, 365, 584, 819, 242, 1332, 23, 37)
MAIN_EXT = (17, 19)
STD = (260, 365, 584, 819, 242)
SIX = STD + (1332,)
READS = ["contract-internal only: State.step_add reads K_signed on the active star pair and the transduction that lifts the pair",
         "boundary_X() as the declared I/O-boundary readback (N4.0b); no other K read, no transduction to a target b"]
C, cfg, txt, err = run_preflight("N4 MAIN: six-sister schedule + coprime sisters 23, 37 + extension lanes 17, 19", MAIN_SIS, MAIN_EXT, READS)
if err is not None:
    print("N4.0a FAIL: preflight on MAIN raised %r; fail-closed, no data is run" % (err,))
    setres("N4.0a", False, "preflight on MAIN raised %s; no data run" % (err,))
    emit_nodes(1)
setres("N4.0a", "all four controls ran and passed: ['T05', 'T08b', 'O8', 'T03f']" in txt,
       "preflight(MAIN) returned; text 'all four controls ran and passed' present: %s" % ("all four controls ran and passed" in txt))

# The four further configurations (N4.5, and STD for the 4,294 relation in N4.2b): their setup and four controls are printed here,
# before any data of any node, so that the controls precede the data on every configuration the script touches.
CONF5 = [("STD", STD, (), ["State.ingest / State.admit on STD states only (N4.2b); no K read, no transduction to a target"]),
         ("STD + extension (17, 19)", STD, (17, 19), []),
         ("STD + sisters 23, 37", STD + (23, 37), (), []),
         ("STD + 11960", STD + (11960,), (), [])]
PRE = {}
for nm_, sis_, ext_, rd_ in CONF5:
    PRE[nm_] = run_preflight("N4.5 " + nm_, sis_, ext_, rd_)
PRE["MAIN"] = (C, cfg, txt, err)

M, S6 = C.M, C.S6
Reading, State, Violation = C.Reading, C.State, C.ContractViolation
A_ADJ, A_LOW = C.A_ADJ, C.A_LOW
O8_MSG = "gate 4 (O8): SameSource / event binding failed"
SRC = "src"
FTAGS = [("foreign", 0), (SRC, 1), ("foreign", 1)]
TOTAL_FALSE_ADMIT = Counter()
TOTAL_FALSE_REJECT = Counter()


def contract(st):
    try:
        st.admit()
    except Violation as v:
        return str(v)
    return None


def signed(c, n):
    return c if 2 * c < n else c - n


def replica(st, bind=True, lanes=True, locks=True, pairs=True, lifted=True, defect=True):
    """My copy of admit() with a switch per gate, same order and same texts. None = admitted, else the first refusing gate's text."""
    tag = (st.source, st.event)
    if bind:
        for r in (*st.lanes.values(), st.g, st.adj, st.low, *st.sis.values(), *st.star):
            if (r.source, r.event) != tag:
                return O8_MSG
    if lanes:
        for p in S6:
            if st.g.val % p != st.lanes[p].val:
                return "gate 4 (T05): lane %d disagrees with the shell reading" % p
    views = list(st.sis.values()) + [st.lanes[p] for p in st.cfg.extension] + [st.low, *st.star[2:]]
    if locks:
        for s in views:
            d = gcd(M, s.mod)
            if (s.val - st.g.val) % d:
                return "gate 4 (T05): sister %d out of lock mod %d" % (s.mod, d)
    if pairs:
        n = len(views)
        for i in range(n):
            for j in range(i + 1, n):
                d = gcd(views[i].mod, views[j].mod)
                if (views[i].val - views[j].val) % d:
                    return "gate 4 (T05): sisters %d and %d out of lock mod %d" % (views[i].mod, views[j].mod, d)
    if lifted and st.star:
        for r in (st.g, st.adj):
            if st.star[0].val % r.mod != r.val:
                return "gate 4 (T05): lifted shell out of lock mod %d" % r.mod
    if defect:
        G, A = st.pair()
        kappa = signed((G.val - A.val) % G.mod, G.mod)
        for r in views:
            if (r.val - A.val - A.mod * kappa) % r.mod:
                return "gate 4 (T03f): defect D_%d != 0" % r.mod
    return None


def oracle_ok(st, xt):
    """Ground truth, independent of every gate: all readings equal xt mod their modulus and all tags equal."""
    tag = (st.source, st.event)
    for r in (*st.lanes.values(), st.g, st.adj, st.low, *st.sis.values(), *st.star):
        if (r.source, r.event) != tag or r.val != xt % r.mod:
            return False
    return True


def label(m):
    if m is None:
        return "ADMIT"
    for L in ("O8", "T05", "T03f"):
        if "(%s)" % L in m:
            return L
    return "OTHER"


# ---- trays ------------------------------------------------------------------------------------------------------------
def tray_list(st):
    return [("sis", a) for a in st.cfg.sisters] + [("ext", p) for p in st.cfg.extension] + [("adj", 0), ("low", 0)] + \
           [("star", i) for i in range(len(st.star))]


def is_d1_or_star(tr):
    k, key = tr
    if k in ("sis", "ext"):
        return gcd(M, key) == 1
    return k in ("adj", "low", "star")


def tray_name(tr):
    k, key = tr
    return {"adj": "adj:30031", "low": "low:30029", "g": "g:30030"}.get(k) or ("star%d" % key if k == "star" else "%s:%d" % (k, key))


def get(st, tr):
    k, key = tr
    if k == "sis":
        return st.sis[key]
    if k in ("ext", "lane"):
        return st.lanes[key]
    if k == "adj":
        return st.adj
    if k == "low":
        return st.low
    if k == "g":
        return st.g
    return st.star[key]


def put(st, tr, r):
    k, key = tr
    if k == "sis":
        return st.but(sis={**st.sis, key: r})
    if k in ("ext", "lane"):
        return st.but(lanes={**st.lanes, key: r})
    if k == "adj":
        return st.but(adj=r)
    if k == "low":
        return st.but(low=r)
    if k == "g":
        return st.but(g=r)
    return st.but(star=st.star[:key] + (r,) + st.star[key + 1:])


def shifted(st, tr, delta, tag=None):
    r = get(st, tr)
    s, e = tag if tag else (r.source, r.event)
    return put(st, tr, Reading(r.mod, r.val + delta, s, e))


def views_of(st):
    return [("sis", a) for a in st.cfg.sisters] + [("ext", p) for p in st.cfg.extension] + [("low", 0)] + \
           [("star", i) for i in range(2, len(st.star))]


def t05_visible(st, tr, delta):
    """gcd model (no reading is consulted): does any T05 gate see a single-tray shift by delta?"""
    k, key = tr
    a = get(st, tr).mod
    if delta % a == 0:
        return False
    vn = views_of(st)
    if tr in vn:
        if delta % gcd(M, a):
            return True
        return any(t2 != tr and delta % gcd(a, get(st, t2).mod) for t2 in vn)
    if k == "adj":
        return bool(st.star) and delta % A_ADJ != 0
    if k == "star" and key == 0:
        return delta % M != 0 or delta % A_ADJ != 0
    return False


def prereg_pred(tr, lifted):
    """The exact message the registered prereg predicts for a shift by +-1 (N4.1a, N4.1b); None = recorded, not predicted."""
    k, key = tr
    if k == "sis":
        d = gcd(M, key)
        if d > 1:
            return ("exact", "gate 4 (T05): sister %d out of lock mod %d" % (key, d))
        if lifted:
            return None
        if key == 37:
            return ("exact", "gate 4 (T05): sisters 1332 and 37 out of lock mod 37")
        return ("exact", "gate 4 (T03f): defect D_%d != 0" % key)
    if k == "ext":
        return None if lifted else ("exact", "gate 4 (T03f): defect D_%d != 0" % key)
    if k == "low":
        return None if lifted else ("exact", "gate 4 (T03f): defect D_%d != 0" % A_LOW)
    if k == "adj":
        return ("exact", "gate 4 (T05): lifted shell out of lock mod 30031") if lifted else ("prefix", "gate 4 (T03f): defect D_")
    return None


VARIANTS = {"V1": dict(locks=False, pairs=False, lifted=False),
            "V2": dict(defect=False),
            "V3": dict(locks=False, pairs=False, lifted=False, defect=False),
            "V4": dict(bind=False, lanes=False, locks=False, pairs=False, lifted=False, defect=False)}

# ---- tallies --------------------------------------------------------------------------------------------------------
T = defaultdict(Counter)       # full-contract verdict tallies: key = (section, class, sign, lifted)
V = defaultdict(Counter)       # gate-off replica tallies: key = (variant, section, class, sign)
PRED = defaultdict(Counter)    # exact-message prediction tallies: key = (section, class, lifted)
VL = defaultdict(Counter)      # gate-off replica tallies split by lifted / unlifted state: key = (variant, class, lifted)
MODEL = Counter()              # V2 gcd-model vs replica disagreement counts
REPLICA_DISAGREE = Counter()


def bump(key, msg, ok, rep=None):
    c = T[key]
    c["total"] += 1
    if msg is None:
        c["admitted"] += 1
    else:
        c["rejected"] += 1
        c["L:" + label(msg)] += 1
    if (not ok) and msg is None:
        c["false_admit"] += 1
        TOTAL_FALSE_ADMIT[key[0]] += 1
    if ok and msg is not None:
        c["false_reject"] += 1
        TOTAL_FALSE_REJECT[key[0]] += 1


def bumpv(key, vmsg):
    c = V[key]
    c["total"] += 1
    if vmsg is None:
        c["admitted"] += 1
    else:
        c["rejected"] += 1
        c["L:" + label(vmsg)] += 1


def check_pred(sec, tr, lifted, msg):
    pr = prereg_pred(tr, lifted)
    if pr is None:
        return
    c = PRED[(sec, tray_name(tr), lifted)]
    c["checked"] += 1
    if msg is not None and ((pr[0] == "exact" and msg == pr[1]) or (pr[0] == "prefix" and msg.startswith(pr[1]))):
        c["match"] += 1


# ---- windows -------------------------------------------------------------------------------------------------------
def lcg_stream(seed):
    s = seed
    while True:
        s = (6364136223846793005 * s + 1442695040888963407) % (1 << 64)
        yield s


P1 = M * (M + 1)
P2 = P1 * (P1 + 1)
if SMOKE:
    WA = list(range(-25, 25))
    g20 = lcg_stream(20261230)
    WB = [((next(g20) >> 20) % 900000001) - 450000000 for _ in range(30)]
    WC = [sg * (P * (P // 2 + k) + e) for P in (M, P1, P2) for k in range(-1, 2) for e in (-1, 0, 1) for sg in (1, -1)]
    WD1 = [sg * 10 ** n for n in (9, 12, 30, 60) for sg in (1, -1)]
    g7 = lcg_stream(7)
    WD2 = [sg * (10 ** n + r) for n in (10, 40) for r in [next(g7)] for sg in (1, -1)]
    WE = [k * 30031 + ((7919 * k + 12345) % 30031) for k in list(range(-15015, -15000)) + list(range(-20, 20)) + list(range(14990, 15015))]
else:
    WA = list(range(-1500, 1500))
    g20 = lcg_stream(20261230)
    WB = [((next(g20) >> 20) % 900000001) - 450000000 for _ in range(2400)]
    WC = [sg * (P * (P // 2 + k) + e) for P in (M, P1, P2) for k in range(-3, 4) for e in (-1, 0, 1) for sg in (1, -1)]
    WD1 = [sg * 10 ** n for n in range(9, 103, 3) for sg in (1, -1)]
    g7 = lcg_stream(7)
    WD2 = [sg * (10 ** n + r) for n in range(10, 103, 3) for r in [next(g7)] for sg in (1, -1)]
    WE = [k * 30031 + ((7919 * k + 12345) % 30031) for k in range(-15015, 15015)]

GROUP = {}
MAIN_STATES = []
for name, W in (("WA", WA), ("WB", WB), ("WC", WC), ("WD", WD1 + WD2)):
    for x in W:
        if x not in GROUP:
            GROUP[x] = name
            MAIN_STATES.append(x)
RAW_MAIN = len(WA) + len(WB) + len(WC) + len(WD1) + len(WD2)
E_ONLY = [x for x in WE if x not in GROUP]
print("")
print("--- windows (written states, source tag 'src', event 0) ---")
print("WA: x in [-1500, 1499] step 1: %d states" % len(WA))
print("WB: integer LCG (6364136223846793005, 1442695040888963407, 2^64), seed 20261230, x = ((s >> 20) mod 900000001) - 450000000: %d states" % len(WB))
print("WC: lift edges, P in (M, M(M+1), M(M+1)(M(M+1)+1)), k -3..3, e -1..1, both signs: %d states" % len(WC))
print("WD: deep states, +-10^n (n = 9, 12, ..., 102): %d; +-(10^n + r_n) (n = 10, 13, ..., 100, LCG seed 7): %d" % (len(WD1), len(WD2)))
print("WE: kappa-exhaustive, x = k*30031 + ((7919 k + 12345) mod 30031), k in [-15015, 15014]: %d states" % len(WE))
print("main windows WA+WB+WC+WD: %d written, %d distinct after removing %d duplicates; WE adds %d states not already in the main windows"
      % (RAW_MAIN, len(MAIN_STATES), RAW_MAIN - len(MAIN_STATES), len(E_ONLY)))

NSTATES = Counter()
NLIFT = Counter()
REFUSED_AUTH = []
READBACK_BAD = []


def authentic(x):
    try:
        st = State.ingest(cfg, x, SRC, 0)
    except Violation as v:
        REFUSED_AUTH.append((x, str(v)))
        return None
    if st.boundary_X() != x:
        READBACK_BAD.append(x)
    return st


# ---- one state of the main windows ------------------------------------------------------------------------------------
LOCKVIS = {}          # N4.1f: lock-visible generator L per sister, from the first unlifted state
NAMED = {10 ** 9, 10 ** 12, 10 ** 30, -10 ** 9, -10 ** 12, -10 ** 30}


def process_main(x, grp):
    st = authentic(x)
    if st is None:
        return
    lifted = bool(st.star)
    NSTATES[grp] += 1
    NLIFT[grp] += int(lifted)
    trays = tray_list(st)
    # ---------------- N4.1 F1: advance exactly one tray by +1 / -1, the others stay
    for tr in trays:
        cls = tray_name(tr)
        for dlt in (1, -1):
            m = shifted(st, tr, dlt)
            msg, rep, ok = contract(m), replica(m), oracle_ok(m, x)
            bump(("F1", cls, dlt, lifted), msg, ok)
            if rep != msg:
                REPLICA_DISAGREE["F1"] += 1
            check_pred("F1", tr, lifted, msg)
            vm = {}
            for vn, fl in VARIANTS.items():
                vm[vn] = replica(m, **fl)
                bumpv((vn, "F1", cls, dlt), vm[vn])
                VL[(vn, cls, lifted)]["total"] += 1
                VL[(vn, cls, lifted)]["admitted"] += int(vm[vn] is None)
            MODEL["F1_V2_pred_adm"] += int(not t05_visible(st, tr, dlt))
            if (vm["V2"] is not None) != t05_visible(st, tr, dlt):
                MODEL["F1_V2_disagree"] += 1
            if is_d1_or_star(tr):
                bump(("N42", cls, dlt, lifted), msg, ok)
                if abs(x) >= 10 ** 9 and lifted:
                    bump(("N42lift", cls, dlt, lifted), msg, ok)
                if x in NAMED:
                    bump(("N42named", "%+d*10^%d" % (1 if x > 0 else -1, len(str(abs(x))) - 1), dlt, lifted), msg, ok)
                if (vm["V2"] is not None) != t05_visible(st, tr, dlt):
                    MODEL["N42_V2_disagree"] += 1
                bumpv(("V2", "N42", cls, dlt), vm["V2"])
                bumpv(("V3", "N42", cls, dlt), vm["V3"])
    # ---------------- N4.1c: shift by a multiple of the tray's own modulus is a no-op on that tray: must be admitted
    for tr in trays:
        a = get(st, tr).mod
        for mult in (1, -1, 7):
            m = shifted(st, tr, mult * a)
            msg, ok = contract(m), oracle_ok(m, x)
            bump(("NOOP", tray_name(tr), mult, lifted), msg, ok)
    # ---------------- N4.1d: every tray but one (the contract's own form): step all trays by the Update Law, put one tray back
    for v in (1, -1):
        moved = st.step_add(v, 0)
        for tr in trays:
            if tr[0] == "star" and [r.mod for r in moved.star] != [r.mod for r in st.star]:
                T[("F2skip", "star", v, lifted)]["total"] += 1
                continue
            left = put(moved, tr, get(st, tr))
            msg, ok = contract(left), oracle_ok(left, x + v)
            bump(("F2", tray_name(tr), v, lifted), msg, ok)
            check_pred("F2", tr, lifted, msg)
    for v in (1, -1, M, -M, 12345):
        moved = st.step_add(v, 0)
        good = oracle_ok(moved, x + v)
        pc = T[("POS", "all-trays step", v, lifted)]
        pc["total"] += 1
        pc["equal_fresh"] += int(good)
        pc["readback"] += int(moved.boundary_X() == x + v)
    for tr in trays:
        a = get(st, tr).mod
        moved = st.step_add(a, 0)
        if tr[0] == "star" and [r.mod for r in moved.star] != [r.mod for r in st.star]:
            T[("F2skip", "star", "own-modulus", lifted)]["total"] += 1
            continue
        left = put(moved, tr, get(st, tr))
        msg, ok = contract(left), oracle_ok(left, x + a)
        bump(("F2own", tray_name(tr), 0, lifted), msg, ok)
    # ---------------- N4.1e Lane 1: one tray alone carries event 1 (value unchanged, and value +1); all trays event 1 by the Update Law
    for tr in trays:
        for dlt in (0, 1):
            m = shifted(st, tr, dlt, tag=(SRC, 1))
            msg = contract(m)
            bump(("EVT", tray_name(tr), dlt, lifted), msg, oracle_ok(m, x))
            c = T[("EVT", tray_name(tr), dlt, lifted)]
            c["exact_O8"] += int(msg == O8_MSG)
    for v in (1, -1):
        moved = st.step_add(v, 1)
        pc = T[("POSEVT", "all-trays event step", v, lifted)]
        pc["total"] += 1
        pc["equal_fresh"] += int(oracle_ok(moved, x + v))
    # ---------------- N4.1f lock-invisible displacement on the sisters
    vn = views_of(st)
    for tr in [("sis", a) for a in st.cfg.sisters]:
        a = get(st, tr).mod
        L = lcm(gcd(M, a), *[gcd(a, get(st, t2).mod) for t2 in vn if t2 != tr])
        if not lifted:
            LOCKVIS.setdefault(a, L)
        if L < a:
            for k in range(1, a // L):
                s = k * L
                if s % a == 0:
                    continue
                m = shifted(st, tr, s)
                msg = contract(m)
                t05only = replica(m, defect=False)
                c = T[("LOCKINV", tray_name(tr), 0, lifted)]
                c["total"] += 1
                c["refused_exact_T03f"] += int(msg == "gate 4 (T03f): defect D_%d != 0" % a)
                c["T05_admits"] += int(t05only is None)
                c["false_admit"] += int((not oracle_ok(m, x)) and msg is None)
                TOTAL_FALSE_ADMIT["LOCKINV"] += int((not oracle_ok(m, x)) and msg is None)
        else:
            T[("LOCKINV_none", tray_name(tr), 0, lifted)]["states"] += 1
    # ---------------- N4.1h primary-side extras (WA + WB, unlifted)
    if grp in ("WA", "WB"):
        for dlt in (1, -1):
            m = shifted(st, ("g", 0), dlt)
            msg = contract(m)
            bump(("PRIM", "g alone", dlt, lifted), msg, oracle_ok(m, x))
            T[("PRIM", "g alone", dlt, lifted)]["exact"] += int(msg == "gate 4 (T05): lane 2 disagrees with the shell reading")
            for p in S6:
                m = shifted(st, ("lane", p), dlt)
                msg = contract(m)
                bump(("PRIM", "lane alone", dlt, lifted), msg, oracle_ok(m, x))
                T[("PRIM", "lane alone", dlt, lifted)]["exact"] += int(msg == "gate 4 (T05): lane %d disagrees with the shell reading" % p)
            m = st.but(g=Reading(M, st.g.val + dlt, SRC, 0), lanes={**st.lanes, **{p: Reading(p, st.lanes[p].val + dlt, SRC, 0) for p in S6}})
            msg = contract(m)
            bump(("PRIM", "S6 stepped alone", dlt, lifted), msg, oracle_ok(m, x))
            T[("PRIM", "S6 stepped alone", dlt, lifted)]["exact"] += int(msg == "gate 4 (T05): sister 260 out of lock mod 130")
    # ---------------- N4.3a splice of a foreign reading of x + 30030 (and tag-only controls) onto the coprime trays
    xf = x + 30030
    cop = [("adj", 0), ("low", 0), ("sis", 23), ("sis", 37), ("ext", 17), ("ext", 19)] + [("star", i) for i in range(len(st.star))]
    for tr in cop:
        a = get(st, tr).mod
        for tg in FTAGS:
            m = put(st, tr, Reading(a, xf, tg[0], tg[1]))
            msg = contract(m)
            bump(("SPL", tray_name(tr), 0, lifted), msg, oracle_ok(m, x))
            T[("SPL", tray_name(tr), 0, lifted)]["exact_O8"] += int(msg == O8_MSG)
            m2 = put(st, tr, Reading(a, x, tg[0], tg[1]))                       # N4.3b: authentic value, foreign tag
            msg2 = contract(m2)
            bump(("TAGONLY", tray_name(tr), 0, lifted), msg2, oracle_ok(m2, x))
            T[("TAGONLY", tray_name(tr), 0, lifted)]["exact_O8"] += int(msg2 == O8_MSG)
        m3 = put(st, tr, Reading(a, x, SRC, 0))                                  # N4.3b: authentic reading, correct tag (no-op splice)
        msg3 = contract(m3)
        bump(("SAMETAG", tray_name(tr), 0, lifted), msg3, oracle_ok(m3, x))
    # ---------------- N4.3c on WA: what each guard lets through, with the gcd model
    if grp == "WA":
        for tr in cop[:6]:
            a = get(st, tr).mod
            for tg in FTAGS:
                m = put(st, tr, Reading(a, xf, tg[0], tg[1]))
                v_o8off = replica(m, bind=False)
                v_o8t03off = replica(m, bind=False, defect=False)
                v_alloff = replica(m, bind=False, locks=False, pairs=False, lifted=False, defect=False)
                bumpv(("O8off", "SPLWA", tray_name(tr), 0), v_o8off)
                bumpv(("O8T03off", "SPLWA", tray_name(tr), 0), v_o8t03off)
                bumpv(("ALLoff", "SPLWA", tray_name(tr), 0), v_alloff)
                if (v_o8t03off is not None) != t05_visible(st, tr, 30030):
                    MODEL["SPL_disagree"] += 1


def process_e(x):
    """WE: kappa-exhaustive window, only the N4.2 population (d = 1 readings and star readings) with the full contract and the oracle."""
    st = authentic(x)
    if st is None:
        return
    lifted = bool(st.star)
    NSTATES["WE"] += 1
    NLIFT["WE"] += int(lifted)
    for tr in tray_list(st):
        if not is_d1_or_star(tr):
            continue
        cls = tray_name(tr)
        for dlt in (1, -1):
            m = shifted(st, tr, dlt)
            msg, ok = contract(m), oracle_ok(m, x)
            bump(("N42", cls, dlt, lifted), msg, ok)
            bump(("N42E", cls, dlt, lifted), msg, ok)
            if abs(x) >= 10 ** 9 and lifted:
                bump(("N42lift", cls, dlt, lifted), msg, ok)


print("")
print("--- sweeps over the main windows (all of N4.1, N4.3a, N4.3b, N4.3c, N4.1h) ---")
for x in MAIN_STATES:
    process_main(x, GROUP[x])
print("main windows processed: states admitted %d (WA %d, WB %d, WC %d, WD %d), lifted %d (WC %d, WD %d); authentic refused %d; readback mismatches %d"
      % (sum(NSTATES[g] for g in ("WA", "WB", "WC", "WD")), NSTATES["WA"], NSTATES["WB"], NSTATES["WC"], NSTATES["WD"],
         sum(NLIFT[g] for g in ("WA", "WB", "WC", "WD")), NLIFT["WC"], NLIFT["WD"], len(REFUSED_AUTH), len(READBACK_BAD)))
print("--- sweep over WE (kappa-exhaustive, N4.2 population) ---")
for x in E_ONLY:
    process_e(x)
print("WE processed: states admitted %d (lifted %d); authentic refused so far %d; readback mismatches so far %d"
      % (NSTATES["WE"], NLIFT["WE"], len(REFUSED_AUTH), len(READBACK_BAD)))
for x, why in REFUSED_AUTH[:5]:
    print("  authentic state refused: x = %d: %s" % (x, why))
for x in READBACK_BAD[:5]:
    print("  readback mismatch: x = %d" % x)

# ======================================================================================================================
CLASSES = ["sis:260", "sis:365", "sis:584", "sis:819", "sis:242", "sis:1332", "sis:23", "sis:37", "ext:17", "ext:19", "adj:30031", "low:30029",
           "star0", "star1", "star2"]
OVERLAP = ["sis:260", "sis:365", "sis:584", "sis:819", "sis:242", "sis:1332"]
D1CLS = ["adj:30031", "low:30029", "sis:23", "sis:37", "ext:17", "ext:19"]
STARCLS = ["star0", "star1", "star2"]


def agg(sec, cls, signs=(1, -1), lift=(False, True), keys=("total", "rejected", "admitted", "false_admit", "false_reject")):
    out = Counter()
    for s in signs:
        for lf in lift:
            c = T.get((sec, cls, s, lf))
            if c:
                for k, val in c.items():
                    out[k] += val
    return out


def aggv(var, sec, cls, signs=(1, -1)):
    out = Counter()
    for s in signs:
        c = V.get((var, sec, cls, s))
        if c:
            for k, val in c.items():
                out[k] += val
    return out


n_main = sum(NSTATES[g] for g in ("WA", "WB", "WC", "WD"))
n_main_lift = sum(NLIFT[g] for g in ("WA", "WB", "WC", "WD"))
n_e_all = n_main + NSTATES["WE"]

print("")
print("=== N4.1 (T08b) F1: advance exactly one tray by +1 / -1, the others stay (main windows: %d states, %d lifted) ===" % (n_main, n_main_lift))
print("%-10s %-7s %-22s %-22s %s" % ("tray", "d", "+1 rejected/total", "-1 rejected/total", "labels (both signs, unlifted | lifted)"))
f1_total = f1_rej = 0
for cls in CLASSES:
    row = []
    for s in (1, -1):
        a_ = agg("F1", cls, signs=(s,))
        row.append("%d/%d" % (a_["rejected"], a_["total"]))
    both = agg("F1", cls)
    f1_total += both["total"]
    f1_rej += both["rejected"]
    lab_u = Counter()
    lab_l = Counter()
    for s in (1, -1):
        for k, val in T.get(("F1", cls, s, False), {}).items():
            if k.startswith("L:"):
                lab_u[k[2:]] += val
        for k, val in T.get(("F1", cls, s, True), {}).items():
            if k.startswith("L:"):
                lab_l[k[2:]] += val
    dd = gcd(M, int(cls.split(":")[1])) if ":" in cls and cls.split(":")[0] in ("sis", "ext") else (1 if cls in ("adj:30031", "low:30029") else "-")
    print("%-10s %-7s %-22s %-22s %s | %s   false_admit %d" % (cls, dd, row[0], row[1], dict(lab_u), dict(lab_l), both["false_admit"]))
expect_f1_total = 2 * (12 * n_main + 3 * n_main_lift)
print("F1 total mutants %d, rejected %d; formula 2 (12 n_states + 3 n_lifted) = %d" % (f1_total, f1_rej, expect_f1_total))
fa_f1 = TOTAL_FALSE_ADMIT["F1"]
ok_n41 = f1_rej == f1_total == expect_f1_total and fa_f1 == 0
setres("N4.1", ok_n41, "F1 single-tray +-1 on 12 trays (+3 star at lifted states): rejected %d/%d over %d states (%d lifted), formula total %d, false_admit %d"
       % (f1_rej, f1_total, n_main, n_main_lift, expect_f1_total, fa_f1))

# N4.1a
bad = []
tot_a = match_a = 0
for cls in OVERLAP:
    for lf in (False, True):
        c = PRED.get(("F1", cls, lf))
        if c:
            tot_a += c["checked"]
            match_a += c["match"]
            if c["checked"] != c["match"]:
                bad.append((cls, lf, c["checked"], c["match"]))
for cls in OVERLAP:
    c = Counter()
    for lf in (False, True):
        for k, val in PRED.get(("F1", cls, lf), {}).items():
            c[k] += val
    print("  N4.1a %-9s exact message 'sister a out of lock mod d' matched %d/%d" % (cls, c["match"], c["checked"]))
setres("N4.1a", tot_a > 0 and not bad and tot_a == 2 * 6 * n_main,
       "six overlapping sisters +-1 refused with exactly 'gate 4 (T05): sister a out of lock mod d': %d/%d (expected total %d)" % (match_a, tot_a, 2 * 6 * n_main))

# N4.1b
tot_b = match_b = 0
parts_b = []
for cls in ["sis:23", "sis:37", "ext:17", "ext:19", "low:29", "adj:30031"]:
    cls = {"low:29": "low:30029"}.get(cls, cls)
    for lf in (False, True):
        c = PRED.get(("F1", cls, lf))
        if c:
            tot_b += c["checked"]
            match_b += c["match"]
            parts_b.append("%s%s %d/%d" % (cls, " lifted" if lf else "", c["match"], c["checked"]))
print("  N4.1b predicted-label matches: " + "; ".join(parts_b))
rec_lift = {}
for cls in D1CLS + STARCLS:
    lab = Counter()
    for s in (1, -1):
        for k, val in T.get(("F1", cls, s, True), {}).items():
            if k.startswith("L:"):
                lab[k[2:]] += val
    rec_lift[cls] = dict(lab)
print("  N4.1b recorded (not predicted) labels at lifted states: %s" % rec_lift)
exp_b_total = 2 * (6 * n_main) + 0
exp_b_pred = 2 * ((n_main - n_main_lift) * 5 + n_main_lift * 1) - 0   # unlifted: 23, 37, 17, 19, low exact + adj prefix => 6 per state; lifted: adj => 1
exp_b_pred = 2 * ((n_main - n_main_lift) * 6 + n_main_lift * 1)
setres("N4.1b", tot_b == match_b == exp_b_pred and tot_b > 0,
       "d = 1 readings at the predicted gate: %d/%d (expected %d: 6 classes per unlifted state, 30031 at lifted); 23, 17, 19, 30029 T03f exact; 37 T05 pairwise with 1332 exact"
       % (match_b, tot_b, exp_b_pred))

# N4.1c
noop_tot = noop_adm = noop_fr = 0
for key, c in T.items():
    if key[0] == "NOOP":
        noop_tot += c["total"]
        noop_adm += c["admitted"]
        noop_fr += c["false_reject"]
exp_noop = 3 * (12 * n_main + 3 * n_main_lift)
print("N4.1c no-op shifts (a, -a, 7a on every tray): admitted %d/%d (formula %d), false_reject %d" % (noop_adm, noop_tot, exp_noop, noop_fr))
setres("N4.1c", noop_adm == noop_tot == exp_noop and noop_fr == 0,
       "shift by a multiple of the tray's own modulus admitted %d/%d (formula %d), false_reject %d" % (noop_adm, noop_tot, exp_noop, noop_fr))

# N4.1d
f2_tot = f2_rej = 0
f2_pred_tot = f2_pred_match = 0
f2_skip = 0
for key, c in T.items():
    if key[0] == "F2":
        f2_tot += c["total"]
        f2_rej += c["rejected"]
    if key[0] == "F2skip":
        f2_skip += c["total"]
for key, c in PRED.items():
    if key[0] == "F2" and key[1] in OVERLAP:
        f2_pred_tot += c["checked"]
        f2_pred_match += c["match"]
pos_tot = pos_eq = pos_rb = 0
for key, c in T.items():
    if key[0] == "POS":
        pos_tot += c["total"]
        pos_eq += c["equal_fresh"]
        pos_rb += c["readback"]
own_tot = own_adm = 0
for key, c in T.items():
    if key[0] == "F2own":
        own_tot += c["total"]
        own_adm += c["admitted"]
fa_f2 = TOTAL_FALSE_ADMIT["F2"] + TOTAL_FALSE_ADMIT["F2own"]
print("N4.1d (i) left-behind tray after step_add(+-1): refused %d/%d (star trays skipped because the rung changed: %d); exact T05 message for the six overlapping sisters %d/%d"
      % (f2_rej, f2_tot, f2_skip, f2_pred_match, f2_pred_tot))
print("N4.1d (ii) all-trays Update-Law step v in (+1, -1, M, -M, 12345): equals a fresh reading of x + v on every tray %d/%d, boundary_X readback %d/%d" % (pos_eq, pos_tot, pos_rb, pos_tot))
print("N4.1d (iii) tray left behind after a step by its own modulus: admitted %d/%d" % (own_adm, own_tot))
ok_d = f2_rej == f2_tot > 0 and f2_pred_match == f2_pred_tot > 0 and pos_eq == pos_tot == pos_rb and own_adm == own_tot > 0 and fa_f2 == 0
setres("N4.1d", ok_d, "left-behind refused %d/%d; exact T05 text on overlapping sisters %d/%d; all-trays step equals fresh ingest %d/%d (readback %d/%d); left behind after own-modulus step admitted %d/%d"
       % (f2_rej, f2_tot, f2_pred_match, f2_pred_tot, pos_eq, pos_tot, pos_rb, pos_tot, own_adm, own_tot))

# N4.1e
evt_tot = evt_rej = evt_exact = 0
for key, c in T.items():
    if key[0] == "EVT":
        evt_tot += c["total"]
        evt_rej += c["rejected"]
        evt_exact += c["exact_O8"]
pe_tot = pe_eq = 0
for key, c in T.items():
    if key[0] == "POSEVT":
        pe_tot += c["total"]
        pe_eq += c["equal_fresh"]
exp_evt = 2 * (12 * n_main + 3 * n_main_lift)
print("N4.1e one tray alone with event 1: refused %d/%d, exactly the O8 text %d/%d (formula %d); all trays to event 1 by step_add: admitted and equal fresh %d/%d"
      % (evt_rej, evt_tot, evt_exact, evt_tot, exp_evt, pe_eq, pe_tot))
setres("N4.1e", evt_rej == evt_tot == evt_exact == exp_evt and pe_eq == pe_tot > 0 and TOTAL_FALSE_ADMIT["EVT"] == 0,
       "one tray alone on event 1 refused %d/%d with exactly the O8 text %d/%d; all trays on event 1 admitted %d/%d" % (evt_rej, evt_tot, evt_exact, evt_tot, pe_eq, pe_tot))

# N4.1f
print("N4.1f lock-visible generator L per sister (first unlifted state; L = a means every nonzero shift is seen by a lock): %s" % {a: (L, a // L) for a, L in sorted(LOCKVIS.items(), key=lambda kv: list(MAIN_SIS).index(kv[0]))})
inv_ok = True
inv_parts = []
for a in (584, 242):
    tot = ref = t05adm = fa = 0
    for lf in (False, True):
        c = T.get(("LOCKINV", "sis:%d" % a, 0, lf))
        if c:
            tot += c["total"]
            ref += c["refused_exact_T03f"]
            t05adm += c["T05_admits"]
            fa += c["false_admit"]
    print("  N4.1f sister %d: lock-invisible shifts %d, refused with exactly the T03f text %d, admitted by the T05 gates alone %d, false_admit %d" % (a, tot, ref, t05adm, fa))
    inv_ok = inv_ok and tot > 0 and ref == tot == t05adm and fa == 0
    inv_parts.append("%d: %d/%d refused by T03f, %d admitted by T05 alone" % (a, ref, tot, t05adm))
pred_L = {260: 260, 365: 365, 584: 292, 819: 819, 242: 22, 1332: 1332, 37: 37}
inv_ok = inv_ok and all(LOCKVIS.get(a) == L for a, L in pred_L.items())
setres("N4.1f", inv_ok, "lock-invisible shifts on 584 and 242 (L = %s): %s; L from gcds %s (predicted %s)"
       % ((LOCKVIS.get(584), LOCKVIS.get(242)), "; ".join(inv_parts), {a: LOCKVIS.get(a) for a in pred_L}, pred_L))

# N4.1g
print("N4.1g sensitivity: F1 +-1 mutants under gate-off replicas (main windows)")
g_ok = True
gparts = []
tot_all = 0
v_adm = {vn: 0 for vn in VARIANTS}
v_rej = {vn: 0 for vn in VARIANTS}
v_lab = {vn: Counter() for vn in VARIANTS}
for vn in VARIANTS:
    for cls in CLASSES:
        c = aggv(vn, "F1", cls)
        v_adm[vn] += c["admitted"]
        v_rej[vn] += c["rejected"]
        for k, val in c.items():
            if k.startswith("L:"):
                v_lab[vn][k[3:] if False else k[2:]] += val
tot_all = v_adm["V1"] + v_rej["V1"]
print("  V1 (T05 sister-lock gates off: view locks, pairwise locks, lifted lock; T03f on): refused %d/%d, admitted %d, labels of the refusals %s" % (v_rej["V1"], tot_all, v_adm["V1"], dict(v_lab["V1"])))
print("  V2 (T03f off, T05 on): refused %d/%d, admitted %d (gcd-model predicted admitted %d); labels %s; gcd-model disagreements %d"
      % (v_rej["V2"], tot_all, v_adm["V2"], MODEL["F1_V2_pred_adm"], dict(v_lab["V2"]), MODEL["F1_V2_disagree"]))
print("  V3 (T05 locks and T03f off; O8, lane-vs-shell kept): admitted %d/%d" % (v_adm["V3"], tot_all))
print("  V4 (every gate off): admitted %d/%d" % (v_adm["V4"], tot_all))
print("  per tray, mutants admitted / total, split unlifted | lifted states:")
print("    %-10s %-18s %-18s %-18s %-18s" % ("tray", "V1", "V2", "V3", "V4"))
for cls in CLASSES:
    cells = []
    for vn in ("V1", "V2", "V3", "V4"):
        u, l_ = VL.get((vn, cls, False), Counter()), VL.get((vn, cls, True), Counter())
        cells.append("%d/%d | %d/%d" % (u["admitted"], u["total"], l_["admitted"], l_["total"]))
    print("    %-10s %-18s %-18s %-18s %-18s" % (cls, cells[0], cells[1], cells[2], cells[3]))
p1 = v_rej["V1"] == tot_all and set(v_lab["V1"]) == {"T03f"}
p2 = MODEL["F1_V2_disagree"] == 0 and v_adm["V2"] == MODEL["F1_V2_pred_adm"]
p3 = v_adm["V3"] == tot_all
p4 = v_adm["V4"] == tot_all
print("  registered parts: V1 (100%% refused, all by T03f) %s; V2 (admitted count equals the gcd model) %s; V3 (admitted n/n) %s; V4 (admitted n/n) %s; total equals F1 total %s"
      % ("PASS" if p1 else "FAIL", "PASS" if p2 else "FAIL", "PASS" if p3 else "FAIL", "PASS" if p4 else "FAIL", tot_all == f1_total))
g_ok = p1 and p2 and p3 and p4 and tot_all == f1_total
setres("N4.1g", g_ok, "gate-off replicas on %d single-tray mutants: V1 refused %d, admitted %d (labels of refusals %s); V2 admitted %d (gcd-model predicted %d, disagreements %d); V3 admitted %d/%d; V4 admitted %d/%d"
       % (tot_all, v_rej["V1"], v_adm["V1"], dict(v_lab["V1"]), v_adm["V2"], MODEL["F1_V2_pred_adm"], MODEL["F1_V2_disagree"], v_adm["V3"], tot_all, v_adm["V4"], tot_all))

# N4.1h
prim_ok = True
pparts = []
for nm in ("g alone", "lane alone", "S6 stepped alone"):
    tot = ex = rej = 0
    for s in (1, -1):
        c = T.get(("PRIM", nm, s, False))
        if c:
            tot += c["total"]
            ex += c["exact"]
            rej += c["rejected"]
    print("N4.1h %-18s refused %d/%d, exact message %d/%d" % (nm, rej, tot, ex, tot))
    pparts.append("%s %d/%d exact" % (nm, ex, tot))
    prim_ok = prim_ok and tot > 0 and rej == tot == ex
setres("N4.1h", prim_ok and TOTAL_FALSE_ADMIT["PRIM"] == 0, "primary-side single-tray steps refused with the exact T05 text: " + "; ".join(pparts))

# ======================================================================================================================
print("")
print("=== N4.2 (T03f) off-by-one defect on every d = 1 reading and star reading (main windows + WE: %d states) ===" % n_e_all)
print("%-10s %-24s %-24s %s" % ("class", "+1 caught/total", "-1 caught/total", "labels (unlifted | lifted)"))
n42_tot = n42_caught = 0
for cls in D1CLS + STARCLS:
    row = []
    for s in (1, -1):
        a_ = agg("N42", cls, signs=(s,))
        row.append("%d/%d" % (a_["rejected"], a_["total"]))
    both = agg("N42", cls)
    n42_tot += both["total"]
    n42_caught += both["rejected"]
    lab_u, lab_l = Counter(), Counter()
    for s in (1, -1):
        for k, val in T.get(("N42", cls, s, False), {}).items():
            if k.startswith("L:"):
                lab_u[k[2:]] += val
        for k, val in T.get(("N42", cls, s, True), {}).items():
            if k.startswith("L:"):
                lab_l[k[2:]] += val
    print("%-10s %-24s %-24s %s | %s" % (cls, row[0], row[1], dict(lab_u), dict(lab_l)))
n_e_lift = n_main_lift + NLIFT["WE"]
exp_n42 = 2 * (6 * n_e_all + 3 * n_e_lift)
print("N4.2 total mutants %d, caught %d; formula 2 (6 n_states + 3 n_lifted) = %d with n_states %d, n_lifted %d" % (n42_tot, n42_caught, exp_n42, n_e_all, n_e_lift))
fa42 = TOTAL_FALSE_ADMIT["N42"]
setres("N4.2", n42_caught == n42_tot == exp_n42 and fa42 == 0,
       "+-1 on 30031, 30029, 23, 37, 17, 19 and the star readings: caught %d/%d over %d states (%d lifted), formula total %d, false_admit %d"
       % (n42_caught, n42_tot, n_e_all, n_e_lift, exp_n42, fa42))

# N4.2a
l_tot = l_caught = 0
for key, c in T.items():
    if key[0] == "N42lift":
        l_tot += c["total"]
        l_caught += c["rejected"]
nm_parts = []
for key in sorted(k for k in T if k[0] == "N42named"):
    pass
named = defaultdict(Counter)
for key, c in T.items():
    if key[0] == "N42named":
        named[key[1]]["total"] += c["total"]
        named[key[1]]["rejected"] += c["rejected"]
for nm in sorted(named):
    nm_parts.append("%s %d/%d" % (nm, named[nm]["rejected"], named[nm]["total"]))
print("N4.2a past the first lift (lifted states with |x| >= 10^9): caught %d/%d; named magnitudes: %s" % (l_caught, l_tot, "; ".join(nm_parts)))
setres("N4.2a", l_tot > 0 and l_caught == l_tot and all(named[n]["rejected"] == named[n]["total"] > 0 for n in named) and len(named) == 6,
       "lifted states |x| >= 10^9: caught %d/%d; named %s" % (l_caught, l_tot, "; ".join(nm_parts)))

# N4.2b
XL = [*range(-100000, 100000, 97), *(s * 10 ** n for n in range(9, 60, 3) for s in (1, -1))]
if SMOKE:
    XL = XL[::40] + [s * 10 ** n for n in (9, 30) for s in (1, -1)]


def count_contract_mutants(cfgX, deltas):
    total = caught = 0
    cop_s = [c for c in cfgX.sisters if gcd(M, c) == 1]
    cop_l = [p for p in cfgX.extension if gcd(M, p) == 1]
    for x in XL:
        st = State.ingest(cfgX, x, "ctl", 0)
        trs = [("adj", 0), ("low", 0)] + [("sis", c) for c in cop_s] + [("ext", p) for p in cop_l] + [("star", i) for i in range(len(st.star))]
        for tr in trs:
            for dlt in deltas:
                msg = contract(shifted(st, tr, dlt))
                total += 1
                caught += int(msg is not None and msg.startswith("gate 4 (T0"))
    return caught, total


cfg_std = C.Config(STD)
c_std_p1 = count_contract_mutants(cfg_std, (1,))
c_std_pm = count_contract_mutants(cfg_std, (1, -1))
c_main_pm = count_contract_mutants(cfg, (1, -1))
n_range = len(range(-100000, 100000, 97))
n_deep = len([s * 10 ** n for n in range(9, 60, 3) for s in (1, -1)])
print("N4.2b the contract's own list: %d states in range(-100000, 100000, 97) and %d deep states (n = 9..57 step 3, both signs); 2*%d + 5*%d = %d" % (n_range, n_deep, n_range, n_deep, 2 * n_range + 5 * n_deep))
print("N4.2b STD +1 only (the contract's enumeration): caught %d/%d" % c_std_p1)
print("N4.2b STD +1 and -1: caught %d/%d" % c_std_pm)
print("N4.2b MAIN +1 and -1 on the same list: caught %d/%d (formula 2 (6*%d + 9*%d) = %d)" % (c_main_pm[0], c_main_pm[1], n_range, n_deep, 2 * (6 * n_range + 9 * n_deep)))
m_std = re.search(r"T03f off-by-one caught\s+(\d+)/(\d+)", PRE["STD"][2])
print("N4.2b preflight(STD) (printed before any data) prints T03f off-by-one caught: %s" % (m_std.group(0) if m_std else "NOT FOUND"))
ok_b = (m_std is not None and (int(m_std.group(1)), int(m_std.group(2))) == (4294, 4294) and c_std_p1 == (4294, 4294) and c_std_pm == (8588, 8588)
        and c_main_pm == (2 * (6 * n_range + 9 * n_deep),) * 2) if not SMOKE else True
setres("N4.2b", ok_b, "STD +1 only %d/%d (contract prints %s); STD +-1 %d/%d; MAIN +-1 on the contract's list %d/%d" %
       (c_std_p1[0], c_std_p1[1], (m_std.group(0).split()[-1] if m_std else "NOT FOUND"), c_std_pm[0], c_std_pm[1], c_main_pm[0], c_main_pm[1]))

# N4.2c
print("N4.2c sensitivity on the N4.2 population of the main windows:")
cv2 = Counter()
cv3 = Counter()
for cls in D1CLS + STARCLS:
    a2, a3 = aggv("V2", "N42", cls), aggv("V3", "N42", cls)
    cv2["admitted"] += a2["admitted"]
    cv2["total"] += a2["total"]
    cv3["admitted"] += a3["admitted"]
    cv3["total"] += a3["total"]
    print("    %-10s T03f off: admitted %d/%d ; T05 and T03f off: admitted %d/%d" % (cls, a2["admitted"], a2["total"], a3["admitted"], a3["total"]))
print("  T03f off: admitted %d/%d (gcd-model disagreements %d); T05 and T03f off: admitted %d/%d" % (cv2["admitted"], cv2["total"], MODEL["N42_V2_disagree"], cv3["admitted"], cv3["total"]))
setres("N4.2c", MODEL["N42_V2_disagree"] == 0 and cv3["admitted"] == cv3["total"] > 0 and cv2["admitted"] > 0,
       "with T03f off %d/%d of the coprime and star +-1 mutants are admitted (gcd-model disagreements %d); with T05 and T03f off %d/%d admitted"
       % (cv2["admitted"], cv2["total"], MODEL["N42_V2_disagree"], cv3["admitted"], cv3["total"]))

# N4.2d toy tray (plain integers, not the contract module)
MT, AT = 30, 31
auth_tot = auth_bad = wrong_tot = wrong_ref = 0
mut_a_flag = mut_b_flag = 0
pairs_seen = set()
for X in range(MT * AT):
    g_, s_ = X % MT, X % AT
    pairs_seen.add((g_, s_))
    kap = (g_ - s_) % MT
    kap_swapped = (s_ - g_) % MT
    for a in (4, 6, 10, 12):
        ra = X % a
        auth_tot += 1
        auth_bad += int((ra - s_ - AT * (kap % a)) % a != 0)
        mut_a_flag += int((ra - s_ - AT * (kap_swapped % a)) % a != 0)
        mut_b_flag += int((ra - s_ - (kap % a)) % a != 0)
        for w in range(a):
            if w != ra:
                wrong_tot += 1
                wrong_ref += int((w - s_ - AT * (kap % a)) % a != 0)
print("N4.2d toy tray (plain integers): (g, s) pairs realized %d of %d; authentic D_a != 0 on %d of %d; wrong r_a refused %d/%d (930*(3+5+9+11) = %d);"
      " mutant formula 'kappa sign-swapped' flags %d authentic readings, mutant 'kappa without the factor A' flags %d" % (len(pairs_seen), MT * AT, auth_bad, auth_tot, wrong_ref, wrong_tot, 930 * 28, mut_a_flag, mut_b_flag))
setres("N4.2d", len(pairs_seen) == 930 and auth_bad == 0 and wrong_tot == wrong_ref == 26040 and mut_a_flag > 0 and mut_b_flag > 0,
       "toy tray M = 30, A = 31: wrong r_a refused %d/%d, authentic D_a != 0 on %d of %d, 930 (g, s) pairs; defective formulas flag %d and %d authentic readings"
       % (wrong_ref, wrong_tot, auth_bad, auth_tot, mut_a_flag, mut_b_flag))

# N4.2e
e_parts = []
e_ok = True
for cls in ("adj:30031", "low:30029"):
    a_ = Counter()
    for s in (1, -1):
        for lf in (False, True):
            c = T.get(("N42E", cls, s, lf))
            if c:
                for k, val in c.items():
                    a_[k] += val
    e_parts.append("%s %d/%d" % (cls, a_["rejected"], a_["total"]))
    e_ok = e_ok and a_["rejected"] == a_["total"] == 2 * len(E_ONLY) and a_["total"] > 0
print("N4.2e kappa-exhaustive WE (%d states beyond the main windows; %d signed windings in all): %s" % (len(E_ONLY), len(WE), "; ".join(e_parts)))
setres("N4.2e", e_ok, "WE kappa-exhaustive (%d states of the %d windings not already in the main windows): +-1 on 30031 and 30029 caught %s" % (len(E_ONLY), len(WE), "; ".join(e_parts)))

# N4.2f
f_tot = f_match = 0
f_parts = []
for cls, want in (("adj:30031", "T03f"), ("low:30029", "T03f"), ("sis:23", "T03f"), ("ext:17", "T03f"), ("ext:19", "T03f"), ("sis:37", "T05")):
    t_ = k_ = 0
    for s in (1, -1):
        c = T.get(("N42", cls, s, False))
        if c:
            t_ += c["total"]
            k_ += c["L:" + want]
    f_tot += t_
    f_match += k_
    f_parts.append("%s %s %d/%d" % (cls, want, k_, t_))
print("N4.2f label attribution at unlifted states (all windows): " + "; ".join(f_parts))
setres("N4.2f", f_tot == f_match > 0, "unlifted states, first refusing gate: " + "; ".join(f_parts))

# ======================================================================================================================
print("")
print("=== N4.3 (O8) foreign-source splice ===")
base = State.ingest(cfg, 0, SRC, 0)
foreign = State.ingest(cfg, 30030, "foreign", 0)
print("base: X = 0, source 'src', event 0, admitted; foreign: X' = 30030 (reads %d on 30031, %d on 30029, %d on 23, %d on 37, %d on 17, %d on 19)"
      % (30030 % 30031, 30030 % 30029, 30030 % 23, 30030 % 37, 30030 % 17, 30030 % 19))
b_ok = contract(base) is None
base_rows = []
cop6 = [("adj", 0), ("low", 0), ("sis", 23), ("sis", 37), ("ext", 17), ("ext", 19)]
n_ref = n_exact = 0
for tr in cop6:
    for tg in FTAGS:
        m = put(base, tr, Reading(get(base, tr).mod, 30030, tg[0], tg[1]))
        msg = contract(m)
        n_ref += int(msg is not None)
        n_exact += int(msg == O8_MSG)
        base_rows.append((tray_name(tr), tg, msg, [replica(m, bind=False), replica(m, bind=False, defect=False),
                                                     replica(m, bind=False, locks=False, pairs=False, lifted=False, defect=False)], t05_visible(base, tr, 30030)))
        print("  splice X'=30030 onto %-10s tag %-14s -> %s" % (tray_name(tr), tg, msg))
for tg in FTAGS:
    m = base
    for tr in cop6:
        m = put(m, tr, Reading(get(base, tr).mod, 30030, tg[0], tg[1]))
    msg = contract(m)
    n_ref += int(msg is not None)
    n_exact += int(msg == O8_MSG)
    base_rows.append(("all six", tg, msg, [replica(m, bind=False), replica(m, bind=False, defect=False),
                                           replica(m, bind=False, locks=False, pairs=False, lifted=False, defect=False)], any(t05_visible(base, tr, 30030) for tr in cop6)))
    print("  splice X'=30030 onto all six at once, tag %-14s -> %s" % (tg, msg))
print("N4.3 base case: unspliced X = 0 admitted: %s; refused %d/21, exactly the O8 text %d/21" % (b_ok, n_ref, n_exact))
setres("N4.3", b_ok and n_ref == 21 and n_exact == 21, "X' = 30030 spliced into the 0 event on the six coprime trays x 3 tags + all six x 3 tags: refused %d/21 with exactly '%s' %d/21; unspliced X = 0 admitted: %s"
       % (n_ref, O8_MSG, n_exact, b_ok))

spl_tot = spl_ex = spl_rej = 0
spl_parts = []
for key, c in T.items():
    if key[0] == "SPL":
        spl_tot += c["total"]
        spl_ex += c["exact_O8"]
        spl_rej += c["rejected"]
exp_spl = 3 * (6 * n_main + 3 * n_main_lift)
print("N4.3a windows: foreign reading of x + 30030 on the coprime trays (+ star readings at lifted states) x 3 tags: refused %d/%d, exact O8 text %d/%d (formula %d)" % (spl_rej, spl_tot, spl_ex, spl_tot, exp_spl))
setres("N4.3a", spl_rej == spl_tot == spl_ex == exp_spl and TOTAL_FALSE_ADMIT["SPL"] == 0,
       "main windows, X' = x + 30030 spliced on the coprime trays and star readings x 3 tags: refused %d/%d, exact O8 text %d/%d, formula %d" % (spl_rej, spl_tot, spl_ex, spl_tot, exp_spl))

tg_tot = tg_ex = same_tot = same_adm = 0
for key, c in T.items():
    if key[0] == "TAGONLY":
        tg_tot += c["total"]
        tg_ex += c["exact_O8"]
    if key[0] == "SAMETAG":
        same_tot += c["total"]
        same_adm += c["admitted"]
exp_tg = 3 * (6 * n_main + 3 * n_main_lift)
exp_same = 6 * n_main + 3 * n_main_lift
print("N4.3b provenance, not value: authentic value with a foreign tag refused (O8) %d/%d (formula %d); authentic reading with the correct tag admitted %d/%d (formula %d)"
      % (tg_ex, tg_tot, exp_tg, same_adm, same_tot, exp_same))
setres("N4.3b", tg_ex == tg_tot == exp_tg and same_adm == same_tot == exp_same and TOTAL_FALSE_ADMIT["TAGONLY"] == 0 and TOTAL_FALSE_REJECT["SAMETAG"] == 0,
       "authentic value with a foreign tag refused by O8 %d/%d; authentic reading with the correct tag admitted %d/%d" % (tg_ex, tg_tot, same_adm, same_tot))

# N4.3c
r1 = sum(1 for row in base_rows if row[3][0] is not None)                      # O8 off, T03f and T05 on: refused
r2_adm = sum(1 for row in base_rows if row[3][1] is None)                      # O8 and T03f off, T05 on: admitted
r3_adm = sum(1 for row in base_rows if row[3][2] is None)                      # all three off: admitted
model_ok = all((row[3][1] is not None) == row[4] for row in base_rows)
print("N4.3c base 21 splices: O8 off (T03f, T05 on): refused %d/21; O8 and T03f off (T05 on): admitted %d, refused %d; O8, T03f and T05 off: admitted %d/21; gcd-model agrees: %s"
      % (r1, r2_adm, 21 - r2_adm, r3_adm, model_ok))
wa_tot = wa_o8 = wa_t = wa_all = 0
for key, c in V.items():
    if key[1] == "SPLWA":
        if key[0] == "O8off":
            wa_o8 += c["rejected"]
            wa_tot += c["total"]
        if key[0] == "O8T03off":
            wa_t += c["admitted"]
        if key[0] == "ALLoff":
            wa_all += c["admitted"]
print("N4.3c WA window (%d states x 6 trays x 3 tags = %d splices): O8 off refused %d; O8 and T03f off admitted %d; all three off admitted %d; gcd-model disagreements %d"
      % (len(WA), wa_tot, wa_o8, wa_t, wa_all, MODEL["SPL_disagree"]))
ok_c = (r1 == 21 and r2_adm == 15 and r3_adm == 21 and model_ok and wa_o8 == wa_tot and wa_all == wa_tot and MODEL["SPL_disagree"] == 0 and 0 < wa_t < wa_tot)
setres("N4.3c", ok_c, "base 21 splices: O8 off refused %d/21; O8 and T03f off admitted %d, refused %d; all three off admitted %d/21; WA %d splices: O8 off refused %d, O8 and T03f off admitted %d, all off admitted %d"
       % (r1, r2_adm, 21 - r2_adm, r3_adm, wa_tot, wa_o8, wa_t, wa_all))

# ======================================================================================================================
print("")
print("=== N4.4 incomplete coverage (gate 3); plain exact-integer set arithmetic compared with the contract's Config ===")
MM = 2 * 3 * 5 * 7 * 11 * 13


def euclid(a, b):
    while b:
        a, b = b, a % b
    return a


def guard_oracle(a):
    g_ = euclid(MM, a)
    return {p for p in (2, 3, 5, 7, 11, 13) if g_ % p == 0}


def guard_direct(a):
    return {p for p in (2, 3, 5, 7, 11, 13) if a % p == 0}


def guard_wrong(a):
    return {p for p in (2, 3, 5, 7, 11, 13) if (a // euclid(MM, a)) % p == 0}


def union(sched, fn=guard_oracle):
    u = set()
    for a in sched:
        u |= fn(a)
    return u


def expect_msg(sched, fn=guard_oracle):
    u = union(sched, fn)
    if u == {2, 3, 5, 7, 11, 13}:
        return None
    return "gate 3 coverage: sisters guard %s, missing %s" % (sorted(u), sorted({2, 3, 5, 7, 11, 13} - u))


def config_msg(sched, ext=()):
    try:
        C.Config(tuple(sched), tuple(ext))
    except Violation as v:
        return str(v)
    return None


ALL_MSGS = []
all_guard_agree = all(guard_oracle(a) == guard_direct(a) == {p for p in S6 if gcd(M, a) % p == 0} for a in (260, 365, 584, 819, 242, 1332, 23, 37, 17, 19, 11960, 30031, 30029))
print("guard sets (Euclid gcd + trial division): " + ", ".join("%d:%s" % (a, sorted(guard_oracle(a))) for a in (260, 365, 584, 819, 242, 1332)) + "   cross-check with p | a and with math.gcd: %s" % all_guard_agree)
PRED_COVER = {
    ("STD", None): None, ("STD", 260): None, ("STD", 365): None, ("STD", 584): None,
    ("STD", 819): "gate 3 coverage: sisters guard [2, 5, 11, 13], missing [3, 7]",
    ("STD", 242): "gate 3 coverage: sisters guard [2, 3, 5, 7, 13], missing [11]",
    ("SIX", None): None, ("SIX", 260): None, ("SIX", 365): None, ("SIX", 584): None, ("SIX", 1332): None,
    ("SIX", 819): "gate 3 coverage: sisters guard [2, 3, 5, 11, 13], missing [7]",
    ("SIX", 242): "gate 3 coverage: sisters guard [2, 3, 5, 7, 13], missing [11]"}
print("%-5s %-9s %-26s %-9s %s" % ("sched", "dropped", "guarded union", "Config", "message / agreement"))
n_rows = n_agree = 0
for nm, sched in (("STD", STD), ("SIX", SIX)):
    for dropped in [None] + list(sched):
        sub = tuple(a for a in sched if a != dropped)
        cm, em, pm = config_msg(sub), expect_msg(sub), PRED_COVER[(nm, dropped)]
        ALL_MSGS.append(cm)
        n_rows += 1
        agree = (cm == em == pm)
        n_agree += int(agree)
        print("%-5s %-9s %-26s %-9s %s | oracle==Config==prereg: %s" % (nm, "none" if dropped is None else dropped, sorted(union(sub)), "covered" if cm is None else "REFUSED", cm or "-", agree))
crit = {}
for nm, sched in (("STD", STD), ("SIX", SIX)):
    cl = []
    for a in sched:
        rest = tuple(b for b in sched if b != a)
        if expect_msg(rest) is not None:
            uniq = sorted(p for p in guard_oracle(a) if not any(p in guard_oracle(b) for b in rest))
            cl.append((a, uniq))
    crit[nm] = cl
    print("coverage-critical sisters of %s (removal breaks coverage): %s ; the others are not critical: %s" % (nm, cl, [a for a in sched if a not in [c[0] for c in cl]]))
crit_ok = crit["STD"] == [(819, [3, 7]), (242, [11])] and crit["SIX"] == [(819, [7]), (242, [11])]
setres("N4.4", n_rows == 13 and n_agree == 13 and crit_ok and all_guard_agree,
       "single removals: Config verdict and message equal the oracle and the prereg on %d/%d rows; critical sisters STD %s, SIX %s" % (n_agree, n_rows, crit["STD"], crit["SIX"]))

# N4.4a
sub_rows = sub_agree = 0
covers = {"STD": [], "SIX": []}
for nm, sched in (("STD", STD), ("SIX", SIX)):
    for mask in range(1 << len(sched)):
        sub = tuple(a for i, a in enumerate(sched) if mask >> i & 1)
        cm, em = config_msg(sub), expect_msg(sub)
        ALL_MSGS.append(cm)
        sub_rows += 1
        sub_agree += int(cm == em)
        if em is None:
            covers[nm].append(sub)
minimal = {}
for nm in covers:
    minimal[nm] = [s for s in covers[nm] if all(expect_msg(tuple(b for b in s if b != a)) is not None for a in s)]
print("N4.4a all sub-schedules (2^5 + 2^6 = %d, the empty one included): Config verdict and message equal the oracle on %d/%d" % (32 + 64, sub_agree, sub_rows))
print("  covering sub-schedules: STD %d of 32, SIX %d of 64" % (len(covers["STD"]), len(covers["SIX"])))
print("  minimal covering sub-schedules: STD %s ; SIX %s" % (minimal["STD"], minimal["SIX"]))
setres("N4.4a", sub_rows == 96 and sub_agree == 96,
       "all 96 sub-schedules: Config equals the oracle %d/%d; covering %d of 32 (STD) and %d of 64 (SIX); minimal covers STD %s, SIX %s" % (sub_agree, sub_rows, len(covers["STD"]), len(covers["SIX"]), minimal["STD"], minimal["SIX"]))

# N4.4b
g_rows = g_ok_rows = n_refused = 0
for mask in range(64):
    G = {S6[i] for i in range(6) if mask >> i & 1}
    a_G = 23 * prod(G)
    cm = config_msg((a_G,))
    ALL_MSGS.append(cm)
    em = None if G == set(S6) else "gate 3 coverage: sisters guard %s, missing %s" % (sorted(G), sorted(set(S6) - G))
    g_rows += 1
    g_ok_rows += int(cm == em)
    n_refused += int(cm is not None)
    if G == set(S6) - {2} or G == set(S6) - {11}:
        print("  schedule guarding S6 minus a lane: sister %d guards %s -> %s" % (a_G, sorted(G), cm))
ext_msg = config_msg((260, 365, 584, 819), (242,))
ALL_MSGS.append(ext_msg)
not_hooked = sum(1 for m_ in ALL_MSGS if m_ and "not hooked" in m_)
print("N4.4b 64 guard sets (one sister 23 prod(G) each): Config equals the oracle on %d/64; refused %d (expected 63); messages containing 'not hooked': %d of %d recorded Config messages" % (g_ok_rows, n_refused, not_hooked, len(ALL_MSGS)))
print("  extension lanes are not counted as guards: Config((260, 365, 584, 819), ext (242,)) -> %s" % ext_msg)
setres("N4.4b", g_ok_rows == 64 and n_refused == 63 and not_hooked == 0 and ext_msg == "gate 3 coverage: sisters guard [2, 3, 5, 7, 13], missing [11]",
       "64 guard sets: Config equals the oracle %d/64, refused %d (63 expected), 'not hooked' text seen %d times in %d Config messages (branch unreachable); extension lane 242 does not guard: %s"
       % (g_ok_rows, n_refused, not_hooked, len(ALL_MSGS), ext_msg))

# N4.4c
tab = {p: sorted(a for a in SIX if p in guard_oracle(a)) for p in (2, 3, 5, 7, 11, 13)}
want = {2: [242, 260, 584, 1332], 3: [819, 1332], 5: [260, 365], 7: [819], 11: [242], 13: [260, 819]}
tab_std = {p: sorted(a for a in STD if p in guard_oracle(a)) for p in (2, 3, 5, 7, 11, 13)}
distinct = len({tuple(v) for v in tab.values()}) == 6
print("N4.4c SIX lane -> guarding sisters: %s ; equals the agenda lists (:0093, :0097..0103): %s ; pairwise distinct: %s" % (tab, tab == want, distinct))
print("  STD lane -> guarding sisters: %s ; lanes 3 and 7 both -> %s (localization control :0103)" % (tab_std, tab_std[3]))
setres("N4.4c", tab == want and distinct and tab_std[3] == [819] and tab_std[7] == [819],
       "SIX lane -> sisters %s equals the agenda lists, 6 distinct signatures: %s; STD lanes 3 and 7 both -> %s" % (tab, distinct, tab_std[3]))

# N4.4d
dis = 0
rows_d = 0
for nm, sched in (("STD", STD), ("SIX", SIX)):
    for mask in range(1 << len(sched)):
        sub = tuple(a for i, a in enumerate(sched) if mask >> i & 1)
        rows_d += 1
        dis += int(expect_msg(sub, guard_wrong) != config_msg(sub))
print("N4.4d wrong coverage rule (primes of a / gcd(M, a)) disagrees with Config on %d of %d sub-schedule rows" % (dis, rows_d))
setres("N4.4d", dis > 0, "the deliberately wrong coverage rule disagrees with Config on %d of %d sub-schedule rows (the comparison can fail)" % (dis, rows_d))

# ======================================================================================================================
print("")
print("=== N4.5 the contract's own run_controls on further configurations (preflight prints setup and the four controls) ===")
CONF5_ALL = [(nm_, sis_, ext_) for nm_, sis_, ext_, rd_ in CONF5] + [("MAIN", MAIN_SIS, MAIN_EXT)]
n5_ok = 0
parts5 = []
print("(the setups and the four controls of these five configurations were printed at the top of this output, before any data)")
for nm, sis, ext in CONF5_ALL:
    C5, cfg5, txt5, err5 = PRE[nm]
    mt = re.search(r"T03f off-by-one caught\s+(\d+)/(\d+)", txt5)
    c5 = 2 + sum(1 for a in sis if gcd(M, a) == 1) + sum(1 for p in ext if gcd(M, p) == 1)
    exp5 = 2062 * c5 + 34 * (c5 + 3)
    four = "all four controls ran and passed: ['T05', 'T08b', 'O8', 'T03f']" in txt5
    got = (int(mt.group(1)), int(mt.group(2))) if mt else None
    good = err5 is None and four and got == (exp5, exp5)
    n5_ok += int(good)
    parts5.append("%s: T03f %s (formula %d)%s" % (nm, "%d/%d" % got if got else "none", exp5, "" if good else " MISMATCH/RAISED %r" % (err5,)))
    print("N4.5 %-26s four controls passed: %s; T03f total %s; formula 2062 c + 34 (c + 3) with c = %d gives %d; %s" % (nm, four, "%d/%d" % got if got else "none", c5, exp5, "OK" if good else "FAIL"))
setres("N4.5", n5_ok == len(CONF5_ALL), "run_controls via preflight on %d configurations, %d of %d pass with T03f totals equal to the formula: %s" % (len(CONF5_ALL), n5_ok, len(CONF5_ALL), "; ".join(parts5)))

# ======================================================================================================================
print("")
print("=== N4.0 preconditions and fidelity ===")
n_auth = n_main + NSTATES["WE"]
print("N4.0b authentic states admitted by State.ingest: %d admitted, %d refused, readback boundary_X() == x mismatches %d (windows WA..WE)" % (n_auth, len(REFUSED_AUTH), len(READBACK_BAD)))
setres("N4.0b", len(REFUSED_AUTH) == 0 and len(READBACK_BAD) == 0 and n_auth > 0, "authentic states admitted %d, refused %d, boundary_X readback mismatches %d" % (n_auth, len(REFUSED_AUTH), len(READBACK_BAD)))
fa_sum = sum(TOTAL_FALSE_ADMIT.values())
fr_sum = sum(TOTAL_FALSE_REJECT.values())
print("N4.0c replica (all gates on) vs State.admit on the F1 mutants: %d disagreements of %d; oracle vs contract: false_admit %d, false_reject %d (by section %s | %s)"
      % (REPLICA_DISAGREE["F1"], f1_total, fa_sum, fr_sum, dict(TOTAL_FALSE_ADMIT), dict(TOTAL_FALSE_REJECT)))
setres("N4.0c", REPLICA_DISAGREE["F1"] == 0 and fa_sum == 0 and fr_sum == 0,
       "replica vs contract disagreements %d of %d mutants; oracle vs contract false_admit %d, false_reject %d" % (REPLICA_DISAGREE["F1"], f1_total, fa_sum, fr_sum))

claimed = 30030 * 30031
covered = n_e_all
print("")
print("coverage of the claimed total: %d distinct authentic states of the first rung's %d (integer parts per million: %d); WE covers all %d signed windings kappa; "
      "rungs above |x| = 10^102 and states between the sampled magnitudes are not observed" % (covered, claimed, covered * 10 ** 6 // claimed, len(WE)))
fails = [n for n in ORDER if RES.get(n, ("",))[0] != "PASS"]
emit_nodes(0 if not fails else 1)
