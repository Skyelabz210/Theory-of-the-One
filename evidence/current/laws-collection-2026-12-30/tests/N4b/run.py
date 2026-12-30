# N4b run.py (CRAM run). prereg.md of N4b is the registered claim list; this file only executes it.
# Exact integers only. No floats, no random module (integer LCG), no stored counters of the contract, no Garner, no Fermat inverse.
import os
import sys
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import contextlib
import io
from collections import Counter, defaultdict
from math import gcd
from cram_preflight import preflight

SMOKE = os.environ.get("N4B_SMOKE") == "1"          # debugging aid only: reduced windows. The registered run never sets it.
ORDER = ["N4b.0a", "N4b.0b", "N4b.0c", "N4b.0d", "N4b.1", "N4b.2", "N4b.3", "N4b.4", "N4b.5"]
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


print("=== N4b: corrected V1 and the single-gate guard map, follow-up of N4.1g (CRAM run) ===")
print("mode: %s" % ("SMOKE (debug only, reduced windows, results not valid)" if SMOKE else "FULL (registered windows)"))
MAIN_SIS = (260, 365, 584, 819, 242, 1332, 23, 37)
MAIN_EXT = (17, 19)
READS = ["contract-internal only: State.ingest binds the rung (the lift law); boundary_X() as the declared I/O-boundary readback (N4b.0b)",
         "no step_add, no transduction to a target b, no other K read"]
buf, err, C, cfg = io.StringIO(), None, None, None
with contextlib.redirect_stdout(buf):
    try:
        C, cfg = preflight("N4b MAIN: six-sister schedule + coprime sisters 23, 37 + extension lanes 17, 19", sisters=MAIN_SIS, extension=MAIN_EXT, carried=(), reads=READS)
    except (Exception, SystemExit) as e:
        err = e
txt = buf.getvalue()
print(txt, end="")
if err is not None:
    setres("N4b.0a", False, "preflight on MAIN raised %s; fail-closed, no data run" % (err,))
    emit_nodes(1)
setres("N4b.0a", "all four controls ran and passed: ['T05', 'T08b', 'O8', 'T03f']" in txt,
       "preflight(MAIN) returned; text 'all four controls ran and passed' present: %s; T03f off-by-one caught line: %s"
       % ("all four controls ran and passed" in txt, [l.split()[-1] for l in txt.splitlines() if "T03f off-by-one caught" in l]))

M, S6 = C.M, C.S6
Reading, State, Violation = C.Reading, C.State, C.ContractViolation
O8_MSG = "gate 4 (O8): SameSource / event binding failed"
SRC = "src"
ADJ_M = M + 1


def contract(st):
    try:
        st.admit()
    except Violation as v:
        return str(v)
    return None


def signed(c, n):
    return c if 2 * c < n else c - n


def replica(st, bind=True, lanes=True, gA=True, gB=True, gC=True, gF=True):
    """My copy of admit() with a switch per gate (A view locks, B pairwise locks, C lifted lock, F defect), same order and texts."""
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
    if gA:
        for s in views:
            d = gcd(M, s.mod)
            if (s.val - st.g.val) % d:
                return "gate 4 (T05): sister %d out of lock mod %d" % (s.mod, d)
    if gB:
        n = len(views)
        for i in range(n):
            for j in range(i + 1, n):
                d = gcd(views[i].mod, views[j].mod)
                if (views[i].val - views[j].val) % d:
                    return "gate 4 (T05): sisters %d and %d out of lock mod %d" % (views[i].mod, views[j].mod, d)
    if gC and st.star:
        for r in (st.g, st.adj):
            if st.star[0].val % r.mod != r.val:
                return "gate 4 (T05): lifted shell out of lock mod %d" % r.mod
    if gF:
        G, A = st.pair()
        kappa = signed((G.val - A.val) % G.mod, G.mod)
        for r in views:
            if (r.val - A.val - A.mod * kappa) % r.mod:
                return "gate 4 (T03f): defect D_%d != 0" % r.mod
    return None


def oracle_ok(st, xt):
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


def tray_list(st):
    return [("sis", a) for a in st.cfg.sisters] + [("ext", p) for p in st.cfg.extension] + [("adj", 0), ("low", 0)] + \
           [("star", i) for i in range(len(st.star))]


def tray_name(tr):
    k, key = tr
    return {"adj": "adj:30031", "low": "low:30029"}.get(k) or ("star%d" % key if k == "star" else "%s:%d" % (k, key))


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
    return st.but(star=st.star[:key] + (r,) + st.star[key + 1:])


def shifted(st, tr, delta):
    r = get(st, tr)
    return put(st, tr, Reading(r.mod, r.val + delta, r.source, r.event))


def views_trs(st):
    return [("sis", a) for a in st.cfg.sisters] + [("ext", p) for p in st.cfg.extension] + [("low", 0)] + [("star", i) for i in range(2, len(st.star))]


# ---- the model: from the moduli and the shift only, no reading is consulted ----------------------------------------------------
def vis_A(st, tr, d):
    if tr not in views_trs(st):
        return False
    return d % gcd(M, get(st, tr).mod) != 0


def vis_B(st, tr, d):
    vs = views_trs(st)
    if tr not in vs:
        return False
    a = get(st, tr).mod
    return any(d % gcd(a, get(st, t2).mod) != 0 for t2 in vs if t2 != tr)


def vis_C(st, tr, d):
    if not st.star:
        return False
    k, key = tr
    if k == "adj":
        return d % ADJ_M != 0
    if k == "star" and key == 0:
        return d % M != 0 or d % ADJ_M != 0
    return False


def vis_F(st, tr, d, w2=False):
    k, key = tr
    if tr in views_trs(st):
        return d % get(st, tr).mod != 0
    if k == "adj":
        return (not st.star) or w2
    if k == "star" and key in (0, 1):
        return bool(st.star)
    return False


def predict_text(st, tr, d, drop_star2=False):
    vs = views_trs(st)
    if drop_star2:
        vs = [t for t in vs if t != ("star", 2)]
    k, key = tr
    if tr in vs:
        a = get(st, tr).mod
        dd = gcd(M, a)
        if d % dd != 0:
            return ("exact", "gate 4 (T05): sister %d out of lock mod %d" % (a, dd))
        for i in range(len(vs)):
            for j in range(i + 1, len(vs)):
                if tr not in (vs[i], vs[j]):
                    continue
                mi, mj = get(st, vs[i]).mod, get(st, vs[j]).mod
                g_ = gcd(mi, mj)
                if d % g_ != 0:
                    return ("exact", "gate 4 (T05): sisters %d and %d out of lock mod %d" % (mi, mj, g_))
        return ("exact", "gate 4 (T03f): defect D_%d != 0" % a)
    if k == "adj":
        return ("exact", "gate 4 (T05): lifted shell out of lock mod 30031") if st.star else ("prefix", "gate 4 (T03f): defect D_")
    if k == "star" and key == 0:
        return ("exact", "gate 4 (T05): lifted shell out of lock mod 30030")
    if k == "star" and key == 1:
        return ("prefix", "gate 4 (T03f): defect D_")
    return None


def text_ok(pred, msg):
    if pred is None or msg is None:
        return False
    return msg == pred[1] if pred[0] == "exact" else msg.startswith(pred[1])


# ---- windows ---------------------------------------------------------------------------------------------------------------
def lcg_stream(seed):
    s = seed
    while True:
        s = (6364136223846793005 * s + 1442695040888963407) % (1 << 64)
        yield s


def rung_of(x):
    P, t = M, 0
    while not (-(P // 2) < x // P < P // 2):
        P *= P + 1
        t += 1
    return t, P


PT = [M]
for _ in range(9):
    PT.append(PT[-1] * (PT[-1] + 1))

gA_ = lcg_stream(424242)
XA = [((next(gA_) >> 20) % 1800000001) - 900000000 for _ in range(60 if SMOKE else 1500)]
NLIST = (9, 12, 15, 18, 21, 27, 33, 40, 50, 60, 70, 80, 100, 120, 140, 150, 200, 250, 280, 300, 400, 500, 570, 600, 800, 1000, 1140, 1200, 1500, 2000, 2280)
if SMOKE:
    NLIST = (9, 18, 40, 80, 150, 300, 600, 1200)
gB_ = lcg_stream(99)
XB = []
for n in NLIST:
    rn = next(gB_) % 10 ** 9
    for sg in (1, -1):
        XB += [sg * 10 ** n, sg * (10 ** n + rn)]
XC = [sg * (PT[t] * (PT[t] // 2 + k) + e) for t in (3, 4, 5) for k in range(-2, 3) for e in (-1, 0, 1) for sg in (1, -1)]
if SMOKE:
    XC = XC[::6]
WIN = {}
STATES = []
for name, W in (("XA", XA), ("XB", XB), ("XC", XC)):
    for x in W:
        if x not in WIN:
            WIN[x] = name
            STATES.append(x)
print("")
print("--- windows (written states, source tag 'src', event 0), all fresh relative to N4 ---")
print("XA: integer LCG (6364136223846793005, 1442695040888963407, 2^64), seed 424242, x = ((s >> 20) mod 1800000001) - 900000000: %d states" % len(XA))
print("XB: deep, +-10^n and +-(10^n + r_n), r_n = LCG seed 99 mod 10^9, n in %s: %d states" % (list(NLIST), len(XB)))
print("XC: lift edges of rungs 3, 4, 5, x = sign (P_t (P_t // 2 + k) + e), k -2..2, e -1..1: %d states" % len(XC))
print("distinct states %d (written %d, duplicates removed %d)" % (len(STATES), len(XA) + len(XB) + len(XC), len(XA) + len(XB) + len(XC) - len(STATES)))

# ---- tallies ---------------------------------------------------------------------------------------------------------------
GATES = ("A", "B", "C", "F")
FLAGS = {"A": "gA", "B": "gB", "C": "gC", "F": "gF"}
FULL = defaultdict(Counter)        # (cls, lifted) -> total, rejected, admitted, false_admit, false_reject
ALONE = defaultdict(Counter)       # (G, cls, lifted) -> total, refused, model, disagree
WITHOUT = defaultdict(Counter)     # (G, cls, lifted, r48) -> total, admitted, model_sole
V1P = defaultdict(Counter)         # (cls, lifted) -> total, admitted, L:...
TEXT = defaultdict(Counter)        # (cls, lifted) -> total, match
RUNGLAB = defaultdict(Counter)     # (cls, rung) -> label counts, for ext:19 and star2
PAIRS = {}                         # (t, m) -> gcd(m, P_t - 1) > 1, by the run's own gcd loop
RUNG_STATES = Counter()            # rung -> states (all windows)
RUNG_XB = Counter()                # rung -> states of XB
RUNG_MODEL_OK = Counter()          # rung -> states whose contract star[0].mod equals the lift law P_t
W = Counter()                      # W1, W2, W3 counters
REPLICA_DISAGREE = Counter()
FALSE = Counter()
REFUSED_AUTH = []
READBACK_BAD = []
NAME2 = {"ext:19", "star2"}


def sweep_state(x):
    try:
        st = State.ingest(cfg, x, SRC, 0)
    except Violation as v:
        REFUSED_AUTH.append((x, str(v)))
        return None
    if st.boundary_X() != x:
        READBACK_BAD.append(x)
    lifted = bool(st.star)
    t, P = rung_of(x)
    RUNG_STATES[t] += 1
    if WIN[x] == "XB":
        RUNG_XB[t] += 1
    if lifted and st.star[0].mod == PT[t]:
        RUNG_MODEL_OK[t] += 1
    r48 = t in (4, 8)
    if lifted:
        vmods = [get(st, tr).mod for tr in views_trs(st) if tr != ("star", 2)]
        for m in vmods:
            if gcd(m, st.star[0].mod - 1) > 1:
                PAIRS[(t, m)] = gcd(m, st.star[0].mod - 1)
    for tr in tray_list(st):
        cls = tray_name(tr)
        for d in (1, -1):
            m = shifted(st, tr, d)
            msg, rep, ok = contract(m), replica(m), oracle_ok(m, x)
            c = FULL[(cls, lifted)]
            c["total"] += 1
            c["rejected" if msg is not None else "admitted"] += 1
            if msg is not None:
                c["L:" + label(msg)] += 1
            if (not ok) and msg is None:
                c["false_admit"] += 1
                FALSE["admit"] += 1
            if ok and msg is not None:
                c["false_reject"] += 1
                FALSE["reject"] += 1
            if rep != msg:
                REPLICA_DISAGREE["F1"] += 1
            vis = {"A": vis_A(st, tr, d), "B": vis_B(st, tr, d), "C": vis_C(st, tr, d), "F": vis_F(st, tr, d)}
            for G in GATES:
                only = {FLAGS[g]: (g == G) for g in GATES}
                al = replica(m, **only) is not None
                a_ = ALONE[(G, cls, lifted)]
                a_["total"] += 1
                a_["refused"] += int(al)
                a_["model"] += int(vis[G])
                a_["disagree"] += int(al != vis[G])
                wo = replica(m, **{FLAGS[g]: (g != G) for g in GATES}) is None
                model_sole = vis[G] and not any(vis[g] for g in GATES if g != G)
                w_ = WITHOUT[(G, cls, lifted, r48)]
                w_["total"] += 1
                w_["admitted"] += int(wo)
                w_["model_sole"] += int(model_sole)
                w_["disagree"] += int(wo != model_sole)
            v1 = replica(m, gA=False, gB=False, gC=False, gF=True)
            c1 = V1P[(cls, lifted)]
            c1["total"] += 1
            c1["admitted"] += int(v1 is None)
            if v1 is not None:
                c1["L:" + label(v1)] += 1
            pred = predict_text(st, tr, d)
            tc = TEXT[(cls, lifted)]
            tc["total"] += 1
            tc["match"] += int(text_ok(pred, msg))
            if lifted and cls in NAME2:
                RUNGLAB[(cls, t)][label(msg)] += 1
            # mutants of my own model (N4b.5)
            al_c = replica(m, gA=False, gB=False, gC=True, gF=False) is not None
            W["W1_total"] += int(al_c)
            W["W1_disagree"] += int(al_c != False)                      # the model without vis_C says: never refused by C alone
            al_f = replica(m, gA=False, gB=False, gC=False, gF=True) is not None
            w2 = vis_F(st, tr, d, w2=True)
            W["W2_disagree"] += int(al_f != w2)
            if lifted and cls in NAME2 and r48:
                p3 = predict_text(st, tr, d, drop_star2=True)
                W["W3_total"] += 1
                W["W3_disagree"] += int(not text_ok(p3, msg))
    return st


def sweep_extra(x):
    """N4b.4 on XA states: tag-only mutants and S6-lane shifts."""
    st = State.ingest(cfg, x, SRC, 0)
    for tr in tray_list(st):
        a = get(st, tr).mod
        m = put(st, tr, Reading(a, x, "foreign", 0))
        msg = contract(m)
        c = FULL[("TAGONLY", tray_name(tr))]
        c["total"] += 1
        c["exact_O8"] += int(msg == O8_MSG)
        c["bind_off_admits"] += int(replica(m, bind=False) is None)
        c["false_admit"] += int(msg is None and not oracle_ok(m, x))
    for p in S6:
        for d in (1, -1):
            m = shifted(st, ("lane", p), d)
            msg = contract(m)
            c = FULL[("LANE", "S6 lane")]
            c["total"] += 1
            c["exact"] += int(msg == "gate 4 (T05): lane %d disagrees with the shell reading" % p)
            c["lanes_off_admits"] += int(replica(m, lanes=False) is None)


print("")
print("--- sweeps ---")
for x in STATES:
    sweep_state(x)
for x in [v for v in STATES if WIN[v] == "XA"]:
    sweep_extra(x)

n_states = len(STATES) - len(REFUSED_AUTH)
n_lifted = sum(c for t, c in RUNG_STATES.items() if t >= 1)
n_unlifted = RUNG_STATES[0]
print("authentic states admitted %d (rung 0: %d, lifted: %d), refused %d, boundary_X readback mismatches %d" % (n_states, n_unlifted, n_lifted, len(REFUSED_AUTH), len(READBACK_BAD)))
print("states per rung (all windows): %s ; XB states per rung: %s" % (dict(sorted(RUNG_STATES.items())), dict(sorted(RUNG_XB.items()))))
print("lift-law check: contract star[0].mod equals P_t (P' = P (P + 1)) at lifted states per rung: %s of %s" % (dict(sorted(RUNG_MODEL_OK.items())), {t: c for t, c in sorted(RUNG_STATES.items()) if t >= 1}))
for x, why in REFUSED_AUTH[:5]:
    print("  authentic state refused: %d digits: %s" % (len(str(abs(x))), why))

CLASSES = ["sis:260", "sis:365", "sis:584", "sis:819", "sis:242", "sis:1332", "sis:23", "sis:37", "ext:17", "ext:19", "adj:30031", "low:30029", "star0", "star1", "star2"]
UNL = {c: False for c in CLASSES}


def cell(dct, key_fn, cls, lifted):
    return dct.get(key_fn(cls, lifted), Counter())


# N4b.0 ------------------------------------------------------------------------------------------------------------------------
setres("N4b.0b", len(REFUSED_AUTH) == 0 and len(READBACK_BAD) == 0 and n_states > 0,
       "authentic states admitted %d, refused %d, boundary_X readback mismatches %d" % (n_states, len(REFUSED_AUTH), len(READBACK_BAD)))
n_mut = sum(c["total"] for k, c in FULL.items() if len(k) == 2 and isinstance(k[1], bool))
setres("N4b.0c", REPLICA_DISAGREE["F1"] == 0 and FALSE["admit"] == 0 and FALSE["reject"] == 0 and n_mut > 0,
       "replica (all gates on) vs State.admit disagreements %d of %d single-tray mutants; oracle vs contract false_admit %d, false_reject %d"
       % (REPLICA_DISAGREE["F1"], n_mut, FALSE["admit"], FALSE["reject"]))
pred_xb = {1: 12, 2: 16, 3: 16, 4: 16, 5: 16, 6: 16, 7: 16, 8: 16}
occ_ok = all(RUNG_XB[t] >= 4 for t in range(1, 9))
setres("N4b.0d", occ_ok if not SMOKE else True,
       "XB states per rung 1..8: %s (each at least 4: %s; predicted %s: equal %s)" % ([RUNG_XB[t] for t in range(1, 9)], occ_ok, list(pred_xb.values()), [RUNG_XB[t] for t in range(1, 9)] == list(pred_xb.values())))

# N4b.1 ------------------------------------------------------------------------------------------------------------------------
print("")
print("=== N4b.1 corrected V1: gates A, B, C off, F (T03f) on; single-tray +-1 mutants admitted / total, unlifted | lifted ===")
adm_tot = tot_tot = 0
adm_cells = []
lab1 = Counter()
for cls in CLASSES:
    u, l_ = V1P.get((cls, False), Counter()), V1P.get((cls, True), Counter())
    print("  %-10s %6d/%-6d | %6d/%-6d   labels of refusals: %s" % (cls, u["admitted"], u["total"], l_["admitted"], l_["total"],
                                                                  dict(Counter({k[2:]: v for k, v in (u + l_).items() if k.startswith("L:")}))))
    for lf, c in ((False, u), (True, l_)):
        adm_tot += c["admitted"]
        tot_tot += c["total"]
        if c["admitted"]:
            adm_cells.append((cls, lf, c["admitted"], c["total"]))
        for k, v in c.items():
            if k.startswith("L:"):
                lab1[k[2:]] += v
only_adj = [(c_, lf) for c_, lf, a_, t_ in adm_cells] == [("adj:30031", True)] and all(a_ == t_ for c_, lf, a_, t_ in adm_cells)
print("V1' total: admitted %d of %d; admitted cells %s; predicted admitted 2 n_lifted = %d; labels of the refusals %s" % (adm_tot, tot_tot, adm_cells, 2 * n_lifted, dict(lab1)))
setres("N4b.1", adm_tot == 2 * n_lifted and only_adj and set(lab1) == {"T03f"},
       "gates A, B, C off: admitted %d of %d single-tray mutants, predicted 2 n_lifted = %d, admitted set = %s, labels of refusals %s"
       % (adm_tot, tot_tot, 2 * n_lifted, [(c_, "lifted" if lf else "unlifted", a_, t_) for c_, lf, a_, t_ in adm_cells], dict(lab1)))

# N4b.2 ------------------------------------------------------------------------------------------------------------------------
print("")
print("=== N4b.2 single-gate map: for each gate G, alone_G (only G on among A, B, C, F) refused / model vis_G; disagreements ===")
dis_total = 0
print("  %-10s %s" % ("tray", "   ".join("%s: unl refused/model | lift refused/model" % G for G in GATES)))
for cls in CLASSES:
    cells = []
    for G in GATES:
        u, l_ = ALONE.get((G, cls, False), Counter()), ALONE.get((G, cls, True), Counter())
        cells.append("%d/%d | %d/%d" % (u["refused"], u["model"], l_["refused"], l_["model"]))
        dis_total += u["disagree"] + l_["disagree"]
    print("  %-10s %s" % (cls, "   ".join(cells)))
dis_by_gate = {G: sum(c["disagree"] for k, c in ALONE.items() if k[0] == G) for G in GATES}
n_alone = {G: sum(c["total"] for k, c in ALONE.items() if k[0] == G) for G in GATES}
print("alone_G vs vis_G: disagreements per gate %s of %s mutants each" % (dis_by_gate, n_alone))
print("")
print("  without_G (G off, the other three on): mutants admitted = mutants whose only refusing gate is G; cells with admissions (class, lifted, rung in 4/8):")
sole_obs = {}
sole_dis = 0
for G in GATES:
    cells = {}
    for (g_, cls, lf, r48), c in WITHOUT.items():
        if g_ == G:
            sole_dis += c["disagree"]
            if c["admitted"]:
                cells[(cls, lf, r48)] = (c["admitted"], c["total"])
    sole_obs[G] = cells
    full_cells = sorted(k for k, v in cells.items() if v[0] == v[1])
    part_cells = sorted(k for k, v in cells.items() if v[0] != v[1])
    print("   without_%s: %d cells with admissions (all-admitted cells %d, partial cells %d)" % (G, len(cells), len(full_cells), len(part_cells)))
    by_cls = defaultdict(list)
    for (cls, lf, r48), (a_, t_) in sorted(cells.items()):
        by_cls[cls].append("%s%s %d/%d" % ("lifted" if lf else "unlifted", " rung4/8" if r48 else "", a_, t_))
    for cls in CLASSES:
        if cls in by_cls:
            print("      %-10s %s" % (cls, "; ".join(by_cls[cls])))
print("  without_G vs model sole-guard predicate: disagreements %d" % sole_dis)


def classes_of(G):
    return sorted({k[0] for k in sole_obs[G]})


pred_F = sorted(["sis:23", "ext:17", "ext:19", "low:30029", "adj:30031", "star1", "star2"])
pred_C = ["adj:30031"]
obs_F, obs_C, obs_A, obs_B = classes_of("F"), classes_of("C"), classes_of("A"), classes_of("B")
# cell-level predicted lists for F: ext:19 and star2 must not appear at rungs 4 and 8; adj only unlifted; star1 only lifted
F_cell_bad = [k for k in sole_obs["F"] if (k[0] in NAME2 and k[1] and k[2]) or (k[0] == "adj:30031" and k[1]) or (k[0] == "star1" and not k[1])]
F_full = all(v[0] == v[1] for v in sole_obs["F"].values())
C_cells_ok = all(k[0] == "adj:30031" and k[1] for k in sole_obs["C"]) and all(v[0] == v[1] for v in sole_obs["C"].values())
print("  classes admitted by without_F: %s (predicted %s); cell violations of the rung/lifted rules: %s; all admitted cells 100%%: %s" % (obs_F, pred_F, F_cell_bad, F_full))
print("  classes admitted by without_C: %s (predicted %s); without_A: %s (predicted none); without_B: %s (predicted none)" % (obs_C, pred_C, obs_A, obs_B))
ok2 = sum(dis_by_gate.values()) == 0 and sole_dis == 0 and obs_F == pred_F and not F_cell_bad and F_full and obs_C == pred_C and C_cells_ok and not obs_A and not obs_B
setres("N4b.2", ok2, "alone_G vs vis_G disagreements %s; without_F admits classes %s; without_C admits %s; without_A admits %s; without_B admits %s; sole-guard predicate disagreements %d"
       % (dis_by_gate, obs_F, obs_C, obs_A, obs_B, sole_dis))

# N4b.3 ------------------------------------------------------------------------------------------------------------------------
print("")
print("=== N4b.3 first refusing gate and exact text predicted from the moduli, for every single-tray +-1 mutant of the full contract ===")
tx_tot = tx_ok = 0
for cls in CLASSES:
    u, l_ = TEXT.get((cls, False), Counter()), TEXT.get((cls, True), Counter())
    tx_tot += u["total"] + l_["total"]
    tx_ok += u["match"] + l_["match"]
    print("  %-10s predicted text matches %d/%d unlifted | %d/%d lifted" % (cls, u["match"], u["total"], l_["match"], l_["total"]))
print("text match: %d/%d" % (tx_ok, tx_tot))
rung_rows = []
for t in sorted({k[1] for k in RUNGLAB}):
    rung_rows.append((t, {cls: dict(RUNGLAB[(cls, t)]) for cls in ("ext:19", "star2") if (cls, t) in RUNGLAB}))
for t, d_ in rung_rows:
    print("  rung %d: labels ext:19 %s | star2 %s" % (t, d_.get("ext:19"), d_.get("star2")))
pair_set = sorted(k for k in PAIRS if 1 <= k[0] <= 8)
print("(t, m) pairs with gcd(m, P_t - 1) > 1 found by the run's own gcd loop, t in 1..8: %s (predicted [(4, 19), (8, 19)])" % ([(t, m, PAIRS[(t, m)]) for t, m in pair_set]))
rung_ok = True
for t, d_ in rung_rows:
    for cls, labs in d_.items():
        want = "T05" if t in (4, 8) else "T03f"
        if set(labs) != {want}:
            rung_ok = False
print("ext:19 and star2 labels exactly T05 at rungs 4 and 8 and T03f elsewhere: %s" % rung_ok)
setres("N4b.3", tx_ok == tx_tot > 0 and (pair_set == [(4, 19), (8, 19)] or SMOKE) and rung_ok,
       "predicted text equals observed on %d/%d mutants; (t, m) pairs with a shared factor %s; ext:19 and star2 labels T05 exactly at rungs 4 and 8: %s"
       % (tx_ok, tx_tot, pair_set, rung_ok))

# N4b.4 ------------------------------------------------------------------------------------------------------------------------
print("")
print("=== N4b.4 sole guards beyond value shifts (XA states) ===")
tag_tot = tag_exact = tag_off = 0
for k, c in FULL.items():
    if k[0] == "TAGONLY":
        tag_tot += c["total"]
        tag_exact += c["exact_O8"]
        tag_off += c["bind_off_admits"]
        if c["false_admit"]:
            FALSE["admit"] += c["false_admit"]
ln = FULL.get(("LANE", "S6 lane"), Counter())
print("tag-only mutants (authentic value, tag foreign/0) on every tray: refused with exactly the O8 text %d/%d; admitted when only the binding gate is off %d/%d" % (tag_exact, tag_tot, tag_off, tag_tot))
print("S6 lane +-1 (6 lanes x 2 signs per state): refused with exactly the lane text %d/%d; admitted when only the lanes-vs-shell gate is off %d/%d" % (ln["exact"], ln["total"], ln["lanes_off_admits"], ln["total"]))
setres("N4b.4", tag_tot > 0 and tag_exact == tag_tot == tag_off and ln["total"] > 0 and ln["exact"] == ln["total"] == ln["lanes_off_admits"],
       "tag-only mutants refused by O8 %d/%d, admitted with O8 off %d/%d; S6 lane +-1 refused %d/%d, admitted with the lanes gate off %d/%d"
       % (tag_exact, tag_tot, tag_off, tag_tot, ln["exact"], ln["total"], ln["lanes_off_admits"], ln["total"]))

# N4b.5 ------------------------------------------------------------------------------------------------------------------------
print("")
print("=== N4b.5 power of the comparison: mutants of my own model must disagree with the contract ===")
print("W1 (model without vis_C): disagrees with alone_C on %d mutants (the adj and star0 mutants at lifted states: %d + %d)"
      % (W["W1_disagree"], sum(c["refused"] for k, c in ALONE.items() if k[0] == "C" and k[1] == "adj:30031"), sum(c["refused"] for k, c in ALONE.items() if k[0] == "C" and k[1] == "star0")))
print("W2 (model with vis_F(adj, lifted) = True, the N4.1g assumption): disagrees with alone_F on %d mutants; 2 n_lifted = %d" % (W["W2_disagree"], 2 * n_lifted))
print("W3 (model view list without star[2]): disagrees with the contract's text on %d of %d ext:19 and star[2] mutants at rung-4 and rung-8 states" % (W["W3_disagree"], W["W3_total"]))
setres("N4b.5", W["W1_disagree"] > 0 and W["W2_disagree"] == 2 * n_lifted and W["W3_disagree"] > 0,
       "W1 disagreements %d (> 0); W2 disagreements %d, 2 n_lifted = %d; W3 disagreements %d of %d" % (W["W1_disagree"], W["W2_disagree"], 2 * n_lifted, W["W3_disagree"], W["W3_total"]))

fails = [n for n in ORDER if RES.get(n, ("",))[0] != "PASS"]
emit_nodes(0 if not fails else 1)
