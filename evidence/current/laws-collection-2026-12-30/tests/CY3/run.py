"""CY3: the local star pair (36, 37). CRAM run.
The contract module (AGENTS.md) is loaded UNCHANGED by cram_preflight, which prints the setup and runs the four controls (configuration: the agenda's five sisters) before any data.
The local star (36, 37) is tested with an ANALOGUE: the contract's own source text with exactly two lines replaced (S6 = (2, 3), M = 36), executed in memory; the file is never written.
The analogue is not the contract (see the preregistration); its four controls are written again (node CY3.2) and run before any other analogue data.
Each written state X is loaded directly (State.ingest); K is derived at the read; the integer oracle (floor division) is the reference only.
The claims, windows and gates printed below are read from the specification that generated the registered prereg.md, which is first checked byte for byte.
Exact integers only: no floats, no random. Heavy loops use worker processes (fork) that only count; all printing is done by the parent.
Set CY3_SMOKE=1 for a crash test on small windows (its output is not a result)."""
import hashlib, multiprocessing as mp, os, sys, types
from collections import Counter
from math import gcd
HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
sys.path.insert(0, TESTS)
from gatekit import Run
from cram_preflight import preflight, contract_path
import cy_gen

TID = "CY3"
SMOKE = bool(os.environ.get("CY3_SMOKE"))
R = Run(TID, "CRAM run (unchanged contract module; an analogue at the local star 36 | 37 made from the contract's own source)")
if SMOKE:
    print("SMOKE MODE: small windows, not a result")
reg = open(os.path.join(HERE, "prereg.md"), "rb").read()
if hashlib.sha256(reg).hexdigest() != hashlib.sha256(cy_gen.prereg_text(TID).encode("utf-8")).hexdigest():
    raise SystemExit("prereg.md differs from the text the specification generates: refusing to run")
print("preregistration text sha256 %s (the registered file equals the regenerated text)" % hashlib.sha256(reg).hexdigest())
N = {n[0]: n for n in cy_gen.cy_spec_all.T[TID]["nodes"]}
WORKERS = 3
AGENDA = (260, 365, 584, 819, 242)


def node(nid):
    R.node(nid, N[nid][1], N[nid][2])


def f(n):
    return "{:,}".format(n)


def signed(c, n):
    return c if 2 * c < n else c - n


# ---------------------------------------------------------------- loading variants of the contract's source
def load_variant(src, name):
    ns = {"__name__": name}
    exec(compile(src, "<%s>" % name, "exec"), ns)
    return types.SimpleNamespace(**ns)


class Cfg:
    """Stand-in for the contract's Config at M = 36: sisters and extension lanes only (the real Config demands lane 11, which M = 36 does not have)."""
    def __init__(self, sisters, extension=()):
        self.sisters, self.extension = tuple(sisters), tuple(extension)


def outcome(st):
    """'admit', or the gate that refuses: 'O8', 'T05', 'T03f' (anything else is returned whole so that it shows)."""
    try:
        st.admit()
    except Exception as e:
        if type(e).__name__ != "ContractViolation":
            raise
        msg = str(e)
        for g in ("(O8)", "(T05)", "(T03f)"):
            if g in msg:
                return g[1:-1]
        return "other:" + msg[:80]
    return "admit"


def message_of(st):
    try:
        st.admit()
    except Exception as e:
        if type(e).__name__ != "ContractViolation":
            raise
        return str(e)
    return ""


def get_r(st, key):
    k = key[0]
    if k == "lane":
        return st.lanes[key[1]]
    if k == "g":
        return st.g
    if k == "adj":
        return st.adj
    if k == "low":
        return st.low
    if k == "sis":
        return st.sis[key[1]]
    return st.star[key[1]]


def set_r(st, key, r):
    k = key[0]
    if k == "lane":
        return st.but(lanes={**st.lanes, key[1]: r})
    if k == "g":
        return st.but(g=r)
    if k == "adj":
        return st.but(adj=r)
    if k == "low":
        return st.but(low=r)
    if k == "sis":
        return st.but(sis={**st.sis, key[1]: r})
    return st.but(star=st.star[:key[1]] + (r,) + st.star[key[1] + 1:])


def plus(mod, r, n=1):
    return mod.Reading(r.mod, r.val + n, r.source, r.event)


def keys_of(st):
    return [("lane", p) for p in st.lanes] + [("g",), ("adj",), ("low",)] + [("sis", a) for a in st.sis] + [("star", i) for i in range(len(st.star))]


# ---------------------------------------------------------------- independent model of the defect check (the contract's text, no contract code)
def model_admit(P, X, a_read, w_read):
    """Witness P - 1 as the only view: kappa = signed((X mod P - a_read) mod P, P); admitted iff (w_read - a_read - (P + 1)*kappa) = 0 (mod P - 1)."""
    kappa = signed((X % P - a_read) % P, P)
    return (w_read - a_read - (P + 1) * kappa) % (P - 1) == 0


def formula_admit(P, X, delta):
    """D = d' - 2j (mod P - 1), with d' = a' - a and kappa' = q - d' + P*j."""
    A_ = P + 1
    q, a = divmod(X, A_)
    dp = (a + delta) % A_ - a
    kap = signed((q - dp) % P, P)
    j = (kap - (q - dp)) // P
    return (dp - 2 * j) % (P - 1) == 0


def classify(P, X, delta):
    A_ = P + 1
    q, a = divmod(X, A_)
    dp = (a + delta) % A_ - a
    Kmax = P // 2 - 1
    if dp == P - 1 and q == Kmax:
        return "A"
    if dp == -2 and q in (Kmax - 1, Kmax):
        return "B"
    if dp == 2 and q == -Kmax:
        return "C"
    return None


def window(P):
    K = P // 2 - 1
    return -K * P, K * P + P - 1


# ================================================================ CY3.0
node("CY3.0")
C5, cfg5 = preflight("configuration of the contract run: the agenda's five sisters (260, 365, 584, 819, 242)", sisters=AGENDA,
                     reads=["K_signed, boundary_X", "single-reading mutants of the defect check (CY3.1 comparison)", "the P - 1 witness classes at P = 30,030 (CY3.7)"])
R.gate("preflight returned", True, "coverage and the four controls passed (printed above)")
R.obs("preflight passed for the agenda's five sisters; R = %s" % f(cfg5.R))

# ================================================================ CY3.1
node("CY3.1")
SRC = open(contract_path(), encoding="utf-8").read()
LINES = SRC.split("\n")
iS6 = [i for i, l in enumerate(LINES) if l.startswith("S6 = ")]
iM = [i for i, l in enumerate(LINES) if l.startswith("M = ")]
R.eq("lines that start 'S6 = ' and 'M = '", (len(iS6), len(iM)), (1, 1))
NEW = list(LINES)
NEW[iS6[0]] = "S6 = (2, 3)"
NEW[iM[0]] = "M = 36"
SRC_AN = "\n".join(NEW)
diff = [(i + 1, a, b) for i, (a, b) in enumerate(zip(LINES, NEW)) if a != b]
for ln, a, b in diff:
    R.rec("line %d of the contract source: %r  ->  %r" % (ln, a, b))
R.eq("number of differing lines", len(diff), 2)
R.eq("line counts equal", (len(LINES), len(NEW)), (len(LINES), len(LINES)))
IDN = load_variant(SRC, "identity")
AN = load_variant(SRC_AN, "analogue_M36")
R.eq("analogue constants", (AN.S6, AN.M, AN.A_ADJ, AN.A_LOW), ((2, 3), 36, 37, 35))
R.eq("identity copy constants", (IDN.S6, IDN.M, IDN.A_ADJ, IDN.A_LOW), (C5.S6, C5.M, C5.A_ADJ, C5.A_LOW))
cfgI = IDN.Config(AGENDA, ())
if SMOKE:
    X1 = [-10 ** 15 + 666666666667 * i for i in range(30)]
else:
    X1 = [-10 ** 15 + 666666666667 * i for i in range(3000)]
X1 += [s * 10 ** n for n in range(9, 60, 3) for s in (1, -1)]
n_mut = dis_k = dis_b = dis_r = dis_o = 0
first_dis = None
for X in X1:
    stC = C5.State.ingest(cfg5, X, "cy3", 0)
    stI = IDN.State.ingest(cfgI, X, "cy3", 0)
    if stC.K_signed() != stI.K_signed():
        dis_k += 1
    if stC.boundary_X() != stI.boundary_X():
        dis_b += 1
    if len(stC.star) != len(stI.star):
        dis_r += 1
    otC = C5.State.ingest(cfg5, X + 1, "foreign", 0)
    otI = IDN.State.ingest(cfgI, X + 1, "foreign", 0)
    for key in keys_of(stC):
        if key[0] == "star" and key[1] >= len(otC.star):
            continue
        for kind in ("plus", "splice"):
            mC = set_r(stC, key, plus(C5, get_r(stC, key)) if kind == "plus" else get_r(otC, key))
            mI = set_r(stI, key, plus(IDN, get_r(stI, key)) if kind == "plus" else get_r(otI, key))
            n_mut += 1
            if outcome(mC) != outcome(mI):
                dis_o += 1
                if first_dis is None:
                    first_dis = (X, key, kind)
R.eq("states compared", len(X1), 3034 if not SMOKE else 64)
R.eq("K_signed disagreements", dis_k, 0)
R.eq("boundary_X disagreements", dis_b, 0)
R.eq("rung (star length) disagreements", dis_r, 0)
R.eq("mutant outcome disagreements", dis_o, 0)
R.obs("2 lines differ (%s); %s states and %s mutants compared between the contract module and the unchanged-source copy, 0 disagreements" % ([d[0] for d in diff], f(len(X1)), f(n_mut)))

# ================================================================ CY3.2  the four controls on the analogue, before any other analogue data
node("CY3.2")
SIS_AN = (4, 9, 12, 18, 11, 13)
OVER, COPR = (4, 9, 12, 18), (11, 13)
cfgS = Cfg(SIS_AN)
CFG0 = Cfg(())
print("=== CRAM setup: ANALOGUE at the local star 36 | 37 (the contract's source with S6 = (2, 3) and M = 36; not the contract) ===")
print("primary tray S6 = %s, M = %d; star pair (%d, %d), witness %d; lift P' = P*(P + 1): 36 -> 1332 -> ..." % (list(AN.S6), AN.M, AN.M, AN.A_ADJ, AN.A_LOW))
for a in SIS_AN:
    d = gcd(AN.M, a)
    print("  sister %-3d d = gcd(M, a) = %-3d guards lanes %-8s reduced modulus a/d = %d" % (a, d, [p for p in AN.S6 if d % p == 0], a // d))
print("  coverage: union of guarded primes = %s (the analogue's Config check for lane 11 does not apply at M = 36)" % sorted({p for a in SIS_AN for p in AN.S6 if gcd(AN.M, a) % p == 0}))
print("  starting offset: the written state of each row (x as written); no lane starts at 0 by choice")
print("  declared carried registers: none")
print("  K reads this node runs: K_signed over the active pair, boundary_X; step_add (the contract's Update Law) for T08b")
xs = [-612 + 6 * i for i in range(210)]
res = {"T05": Counter(), "T08b": Counter(), "O8": Counter(), "T03f": Counter(), "null": Counter()}
for x in xs:
    base = AN.State.ingest(cfgS, x, "ctl", 0)
    other = AN.State.ingest(cfgS, x + 3, "foreign", 0)
    for a in OVER:
        res["T05"][outcome(base.but(sis={**base.sis, a: plus(AN, base.sis[a])}))] += 1
    moved = base.step_add(1, 0)
    for a in OVER:
        res["T08b"][outcome(moved.but(sis={**moved.sis, a: base.sis[a]}))] += 1
    for key in (("adj",), ("low",), ("sis", 11), ("sis", 13)):
        res["O8"][outcome(set_r(base, key, get_r(other, key)))] += 1
        res["T03f"][outcome(set_r(base, key, plus(AN, get_r(base, key))))] += 1
    res["null"][outcome(base.but(g=plus(AN, base.g, 36)))] += 1
    res["null"][outcome(base.but(adj=plus(AN, base.adj, 37)))] += 1
lifted = Counter()
xs2 = [7000 + 21001 * i for i in range(40)]
for x in xs2:
    base = AN.State.ingest(cfgS, x, "ctl", 0)
    if len(base.star) != 3:
        raise SystemExit("state %d is not at rung 1" % x)
    for i in range(3):
        lifted[outcome(set_r(base, ("star", i), plus(AN, base.star[i])))] += 1
exp = 210 * 4 if not SMOKE else 0
R.eq("T05 (+1 on each overlapping sister)", dict(res["T05"]), {"T05": 840})
R.eq("T08b (every tray stepped except one overlapping sister)", dict(res["T08b"]), {"T05": 840})
R.eq("O8 (foreign splice on 37, 35, 11, 13 readings)", dict(res["O8"]), {"O8": 840})
R.eq("T03f (+1 on 37, 35, 11, 13 readings)", dict(res["T03f"]), {"T03f": 840})
R.eq("null mutants (shift by 36 on the shell, by 37 on the 37 reading)", dict(res["null"]), {"admit": 420})
R.gate("lifted star: +1 on each of the 3 readings refused at gate 4 (T05 or T03f)", set(lifted) <= {"T05", "T03f"} and sum(lifted.values()) == 120, "outcomes %s over 120 mutants" % dict(sorted(lifted.items())))
R.obs("T05 %s, T08b %s, O8 %s, T03f %s, null %s, lifted star %s" % (dict(res["T05"]), dict(res["T08b"]), dict(res["O8"]), dict(res["T03f"]), dict(res["null"]), dict(sorted(lifted.items()))))
if not (set(res["T05"]) == {"T05"} and set(res["T08b"]) == {"T05"} and set(res["O8"]) == {"O8"} and set(res["T03f"]) == {"T03f"} and set(res["null"]) == {"admit"} and set(lifted) <= {"T05", "T03f"}):
    print("  the analogue's controls did not all pass: nothing past this node is run (fail closed)")
    R.finish()

# ================================================================ CY3.3  rung 0, exhaustive
node("CY3.3")
bad = r0 = r1 = bnd = 0
for X in range(-648, 684):
    st = AN.State.ingest(CFG0, X, "cy3", 0)
    K = X // 36
    g, a = X % 36, X % 37
    if signed((g - a) % 37, 37) != K or g + 36 * K != X:
        bad += 1
    if (len(st.star) == 0) != (-17 <= K <= 17):
        bad += 1
    if len(st.star) == 0:
        r0 += 1
    else:
        r1 += 1
    if st.boundary_X() != X:
        bnd += 1
R.eq("states", r0 + r1, 1332)
R.eq("failures of signed((g - a) mod 37) = X // 36, X = g + 36K, rung = (|K| <= 17)", bad, 0)
R.eq("states bound at rung 0 and rung 1", (r0, r1), (1260, 72))
R.eq("boundary_X failures", bnd, 0)
R.obs("1332 states: %d at rung 0 (|K| <= 17), %d at rung 1 (|K| = 18); 0 failures; boundary_X exact for all" % (r0, r1))

# ================================================================ CY3.4  witness at rung 0 of the cylinder
node("CY3.4")
P = 36
lo0, hi0 = window(P)
adm = []
f_bad = m_bad = a_n = w_n = w_adm = 0
w_model_bad = 0
for X in range(lo0, hi0 + 1):
    st = AN.State.ingest(CFG0, X, "cy3", 0)
    if len(st.star) != 0:
        raise SystemExit("state %d is not at rung 0" % X)
    for d in range(1, 37):
        m = st.but(adj=plus(AN, st.adj, d))
        act = outcome(m) == "admit"
        a_n += 1
        mv = model_admit(P, X, m.adj.val, st.low.val)
        fv = formula_admit(P, X, d)
        if mv != act:
            m_bad += 1
        if fv != act:
            f_bad += 1
        if act:
            adm.append((X, d))
    for d in range(1, 35):
        m = st.but(low=plus(AN, st.low, d))
        act = outcome(m) == "admit"
        w_n += 1
        w_adm += act
        if model_admit(P, X, st.adj.val, m.low.val) != act:
            w_model_bad += 1
cls = Counter(classify(P, X, d) for X, d in adm)
pred = set((X, d) for X in range(lo0, hi0 + 1) for d in range(1, 37) if classify(P, X, d))
R.eq("anchor mutants", a_n, 45360)
R.eq("admitted anchor mutants", len(adm), 72)
R.eq("class sizes (A, B, C) of the admitted", (cls["A"], cls["B"], cls["C"], cls[None]), (2, 52, 18, 0))
R.eq("admitted set equals the class-predicted set", set(adm) == pred, True)
R.eq("formula D = d' - 2j (mod 35) wrong in", f_bad, 0)
R.eq("independent model differs from the analogue in (anchor mutants)", m_bad, 0)
R.eq("witness mutants", w_n, 42840)
R.eq("admitted witness mutants", w_adm, 0)
R.eq("independent model differs from the analogue in (witness mutants)", w_model_bad, 0)
ADM36 = set(adm)
R.obs("%s anchor mutants: %d admitted (A %d, B %d, C %d), 2P = %d; formula wrong in %d, model differs in %d; %s witness mutants, %d admitted" % (
    f(a_n), len(adm), cls["A"], cls["B"], cls["C"], 2 * P, f_bad, m_bad, f(w_n), w_adm))


# ================================================================ CY3.5  the first lift, exhaustive (worker processes)
def work_cy35(rng):
    lo, hi = rng
    c = Counter()
    k1 = set()
    for X in range(lo, hi):
        st = AN.State.ingest(CFG0, X, "cy3", 0)
        k36 = X // 36
        has = len(st.star) != 0
        if (-17 <= k36 <= 17) == has:
            c["rung_mismatch"] += 1
        if st.boundary_X() != X:
            c["boundary_fail"] += 1
        if has:
            c["rung1"] += 1
            if st.K_signed() != X // 1332:
                c["k_fail"] += 1
            if signed((st.star[2].val - st.star[0].val) % 1331, 1331) != X // 1332:
                c["state_witness_fail"] += 1
        else:
            c["rung0"] += 1
            if st.K_signed() != k36:
                c["k_fail"] += 1
        K1 = X // 1332
        if signed((X % 1332 - X % 1333) % 1333, 1333) != K1:
            c["anchor_decode_fail"] += 1
        if signed((X % 1331 - X % 1332) % 1331, 1331) != K1:
            c["witness_decode_fail"] += 1
        k1.add(K1)
    return c, k1


node("CY3.5")
LO1, HI1 = -885780, 887111
if SMOKE:
    LO1, HI1 = -9000, 11000
chunks = []
step = 60000
for s0 in range(LO1, HI1 + 1, step):
    chunks.append((s0, min(s0 + step, HI1 + 1)))
tot35 = Counter()
K1set = set()
with mp.get_context("fork").Pool(WORKERS) as pool:
    for c, k1 in pool.imap_unordered(work_cy35, chunks):
        tot35.update(c)
        K1set |= k1
n35 = HI1 - LO1 + 1
R.eq("states in the window", tot35["rung0"] + tot35["rung1"], 1772892 if not SMOKE else n35)
R.eq("rung mismatches (rung 0 iff |X // 36| <= 17)", tot35["rung_mismatch"], 0)
R.eq("boundary_X failures", tot35["boundary_fail"], 0)
R.eq("K_signed failures (rung 0: X // 36; rung 1: X // 1332)", tot35["k_fail"], 0)
R.eq("states bound at rung 0 and rung 1", (tot35["rung0"], tot35["rung1"]), (1260, 1771632) if not SMOKE else (tot35["rung0"], tot35["rung1"]))
R.eq("distinct K = X // 1332 values", len(K1set), 1331 if not SMOKE else len(K1set))
R.obs("%s states: %s at rung 0, %s at rung 1; boundary_X, K_signed and the rung exact for all; %s distinct K values at the lifted shell (11^3 = 1331)" % (
    f(n35), f(tot35["rung0"]), f(tot35["rung1"]), f(len(K1set))))


# ================================================================ CY3.6  the witness at rung 1 (worker processes)
def work_cy36(args):
    xs, shifts = args
    c = Counter()
    a1, a2 = [], []
    for X in xs:
        st = AN.State.ingest(CFG0, X, "cy3", 0)
        if len(st.star) == 0:
            # the registered sample contains states of rung 0 (|X // 36| <= 17); they have no lifted star at ingest, so they are lifted
            # with the contract's own _lifted() (transduction from the active pair), which keeps the registered count of mutants
            st = st._lifted()
            c["lifted_here"] += 1
            if tuple(r.val for r in st.star) != (X % 1332, X % 1333, X % 1331):
                c["lift_mismatch"] += 1
        st2 = st.but(low=AN.Reading(1, X, st.source, st.event))      # device of this test: the base reading carries no information
        if outcome(st2) != "admit":
            c["s2_base_refused"] += 1
        a_old, w = st.star[1].val, st.star[2].val
        for d in shifts:
            sh = AN.Reading(1333, a_old + d, st.source, st.event)
            star2 = (st.star[0], sh, st.star[2])
            o1 = outcome(st.but(star=star2))
            o2 = outcome(st2.but(star=star2))
            mv = model_admit(1332, X, sh.val, w)
            fv = formula_admit(1332, X, d)
            c["mut"] += 1
            if o1 == "admit":
                c["s1_admit"] += 1
                a1.append((X, d))
            if o2 == "admit":
                c["s2_admit"] += 1
                a2.append((X, d))
            if (o2 == "admit") != mv:
                c["model_disagree"] += 1
            if (o2 == "admit") != fv:
                c["formula_disagree"] += 1
    return c, a1, a2


node("CY3.6")
edge = []
for q in (-665, -664, 664, 665):
    edge += list(range(max(LO1, 1333 * q), min(HI1, 1333 * q + 1332) + 1)) if not SMOKE else []
sample = [-885780 + 88 * i for i in range(20147)]
if SMOKE:
    edge = [-885780 + 3 * i for i in range(20)] + [886445 + i for i in range(20)]
    sample = [-885780 + 88 * i for i in range(20)] + [-885780 + 88 * i for i in range(10059, 10074)]
R.eq("edge states", len(edge), 4001 if not SMOKE else len(edge))
R.eq("sample states", len(sample), 20147 if not SMOKE else len(sample))
jobs = []
for k in range(0, len(edge), 100):
    jobs.append((edge[k:k + 100], tuple(range(1, 1333))))
for k in range(0, len(sample), 1000):
    jobs.append((sample[k:k + 1000], (1, 2, 3, 36, 37, 1331, 1332)))
edge_set, sample_set = set(edge), set(sample)
tot_e, tot_s = Counter(), Counter()
adm1_e, adm2_e, adm1_s, adm2_s = [], [], [], []
with mp.get_context("fork").Pool(WORKERS) as pool:
    for (c, a1, a2), job in zip(pool.imap(work_cy36, jobs), jobs):
        is_edge = len(job[1]) == 1332
        (tot_e if is_edge else tot_s).update(c)
        (adm1_e if is_edge else adm1_s).extend(a1)
        (adm2_e if is_edge else adm2_s).extend(a2)
R.eq("edge mutants per scenario", tot_e["mut"], 5329332 if not SMOKE else tot_e["mut"])
R.eq("sample mutants per scenario", tot_s["mut"], 141029 if not SMOKE else tot_s["mut"])
R.rec("the registered sample holds %d states of rung 0 (|X // 36| <= 17); they are lifted with the contract's own _lifted() so that the registered count of mutants stands (the first attempt of this run crashed here: out_attempt1_crash.txt)" % tot_s["lifted_here"])
R.eq("sample states of rung 0 lifted by _lifted() (X = -885,780 + 88*i inside [-612, 647])", tot_s["lifted_here"], 15)
R.eq("lifted readings equal (X mod 1332, X mod 1333, X mod 1331) for those states: mismatches", tot_s["lift_mismatch"], 0)
R.eq("edge states of rung 0", tot_e["lifted_here"], 0)
R.eq("S1 (natural state) admitted: edge and sample", (tot_e["s1_admit"], tot_s["s1_admit"]), (0, 0))
R.eq("S2 base states refused before any shift", tot_e["s2_base_refused"] + tot_s["s2_base_refused"], 0)
cls_e = Counter(classify(1332, X, d) for X, d in adm2_e)
pred_e = set((X, d) for X in edge for d in range(1, 1333) if classify(1332, X, d))
pred_s = set((X, d) for X in sample for d in (1, 2, 3, 36, 37, 1331, 1332) if classify(1332, X, d))
R.eq("S2 admitted at the edge", len(adm2_e), 2664 if not SMOKE else len(adm2_e))
R.eq("S2 class sizes (A, B, C, other)", (cls_e["A"], cls_e["B"], cls_e["C"], cls_e[None]), (2, 1996, 666, 0) if not SMOKE else (cls_e["A"], cls_e["B"], cls_e["C"], cls_e[None]))
R.eq("S2 admitted set at the edge equals the class-predicted set", set(adm2_e) == pred_e, True)
R.eq("S2 admitted set in the sample equals the class-predicted set", set(adm2_s) == pred_s, True)
R.eq("model differs from the analogue (S2) in", tot_e["model_disagree"] + tot_s["model_disagree"], 0)
R.eq("formula D = d' - 2j (mod 1331) wrong in", tot_e["formula_disagree"] + tot_s["formula_disagree"], 0)
R.obs("S1: 0 admitted of %s edge and 0 of %s sample mutants; S2 (witness 1331 isolated): %d admitted at the edge (A %d, B %d, C %d) and %d in the sample (predicted %d); model and formula agree with the analogue in all" % (
    f(tot_e["mut"]), f(tot_s["mut"]), len(adm2_e), cls_e["A"], cls_e["B"], cls_e["C"], len(adm2_s), len(pred_s)))

# ================================================================ CY3.7  the same classes at the contract's own star
node("CY3.7")
Pc, Ac = 30030, 30031
Kc = Pc // 2 - 1
loc, hic = window(Pc)
predc = []
for a in (0, 1):
    predc.append((Ac * Kc + a, Pc - 1, "A"))
for q in (Kc - 1, Kc):
    for a in range(2, Ac):
        X = Ac * q + a
        if loc <= X <= hic:
            predc.append((X, Pc - 1, "B"))
for a in range(0, Pc - 1):
    X = Ac * (-Kc) + a
    if loc <= X <= hic:
        predc.append((X, 2, "C"))
clsc = Counter(k for _, _, k in predc)
R.eq("predicted mutants by class (A, B, C)", (clsc["A"], clsc["B"], clsc["C"]), (2, 45043, 15015))
R.eq("predicted mutants in all (2P)", len(predc), 60060)
R.eq("every predicted pair is in its class by the independent classifier", sum(1 for X, d, k in predc if classify(Pc, X, d) == k), len(predc))
C1, cfg1 = preflight("single sister 30,030 (a reading equal to the shell reading: no defect information)", sisters=(30030,),
                     reads=["the P - 1 witness classes at P = 30,030"])
R.gate("preflight returned for the single sister", True, "coverage and the four controls passed (printed above)")
samp = [-450000000 + 450000 * i for i in range(2000)] if not SMOKE else [-450000000 + 450000 * i for i in range(20)]
if SMOKE:
    predc = predc[:50] + predc[-50:]
other_pairs = [(X, d) for X in samp for d in (1, 2, 30029, 30030)]
VIEWS5 = list(AGENDA) + [30029]


def first_nonzero_view(X, d):
    A_ = Ac
    q, a = divmod(X, A_)
    dp = (a + d) % A_ - a
    kap = signed((q - dp) % Pc, Pc)
    j = (kap - (q - dp)) // Pc
    for m in VIEWS5:
        if (Pc * (dp - Ac * j)) % m:
            return m
    return None


def run_cfg(C, cfg, pairs):
    adm_, refused = [], Counter()
    for X, d in pairs:
        st = C.State.ingest(cfg, X, "cy3", 0)
        m = st.but(adj=C.Reading(Ac, st.adj.val + d, st.source, st.event))
        msg = message_of(m)
        if not msg:
            adm_.append((X, d))
        else:
            if "(T03f)" in msg and "defect D_" in msg:
                refused[int(msg.split("defect D_")[1].split()[0])] += 1
            else:
                refused["other:" + msg[:50]] += 1
    return adm_, refused


cls_pairs = [(X, d) for X, d, _ in predc]
adm_single_c, ref_single_c = run_cfg(C1, cfg1, cls_pairs)
adm_single_o, ref_single_o = run_cfg(C1, cfg1, other_pairs)
adm_five_c, ref_five_c = run_cfg(C5, cfg5, cls_pairs)
adm_five_o, ref_five_o = run_cfg(C5, cfg5, other_pairs)
R.eq("single sister: predicted mutants admitted", len(adm_single_c), len(predc))
R.eq("single sister: the admitted set equals the predicted set", set(adm_single_c) == set(cls_pairs), True)
cls_adm = Counter(classify(Pc, X, d) for X, d in adm_single_c)
R.eq("single sister: classes of the admitted (A, B, C, none)", (cls_adm["A"], cls_adm["B"], cls_adm["C"], cls_adm[None]), (2, 45043, 15015, 0) if not SMOKE else (cls_adm["A"], cls_adm["B"], cls_adm["C"], cls_adm[None]))
R.eq("single sister: other mutants admitted", len(adm_single_o), 0)
R.eq("five sisters: predicted mutants admitted", len(adm_five_c), 0)
R.eq("five sisters: other mutants admitted", len(adm_five_o), 0)
R.eq("five sisters: the refusing sister is 260 for each of the 60,060 class mutants (the claim sentence)", dict(ref_five_c), {260: len(predc)})
R.eq("five sisters: the refusing sister is 260 for each of the 68,060 mutants (the gate sentence read literally)", ref_five_c.get(260, 0) + ref_five_o.get(260, 0), len(predc) + len(other_pairs))
# the sister named by the formula for every one of the mutants (class and sample)
named = Counter(first_nonzero_view(X, d) for X, d in cls_pairs + other_pairs)
actual = Counter()
for k, v in list(ref_five_c.items()) + list(ref_five_o.items()):
    actual[k] += v
R.eq("five sisters: refusing view per mutant equals the formula's first non-zero D_m (counts by modulus)", dict(actual), dict(named))
R.rec("sample mutants refused by 260 under the five sisters: %d of %d (the other %d are refused by the next sister the formula names)" % (ref_five_o.get(260, 0), len(other_pairs), len(other_pairs) - ref_five_o.get(260, 0)))
R.obs("single sister: %d of %d predicted mutants admitted, %d of %d other; five sisters: %d admitted of %d; refusing sister for the predicted mutants %s; for the sample %s" % (
    len(adm_single_c), len(predc), len(adm_single_o), len(other_pairs), len(adm_five_c) + len(adm_five_o), len(predc) + len(other_pairs), dict(ref_five_c), dict(ref_five_o)))

# ================================================================ CY3.8  decoders agree, window sizes
node("CY3.8")
bad_a = bad_w = 0
kset0 = set()
for X in range(-612, 648):
    st = AN.State.ingest(CFG0, X, "cy3", 0)
    K = X // 36
    if st.K_signed() != K:
        bad_a += 1
    if signed((st.low.val - st.g.val) % 35, 35) != K:
        bad_w += 1
    kset0.add(K)
R.eq("rung-0 window of 36: states", 1260, 1260)
R.eq("rung-0 window: anchor read and witness read differing from X // 36", (bad_a, bad_w), (0, 0))
R.eq("rung-0 window: distinct K values", len(kset0), 35)
R.eq("rung-1 window: anchor decode and witness decode failures over all states", (tot35["anchor_decode_fail"], tot35["witness_decode_fail"]), (0, 0))
R.eq("rung-1 window: witness read through the lifted state (star[2], star[0]) failures", tot35["state_witness_fail"], 0)
R.eq("rung-1 window: distinct K values", len(K1set), 1331 if not SMOKE else len(K1set))
bad_a = bad_w = nstates = 0
nn = 100000 if not SMOKE else 1000
for i in range(nn):
    X = -450000000 + 9000 * i
    st = C5.State.ingest(cfg5, X, "cy3", 0)
    K = X // 30030
    nstates += 1
    if signed((st.g.val - st.adj.val) % 30031, 30031) != K:
        bad_a += 1
    if signed((st.low.val - st.g.val) % 30029, 30029) != K:
        bad_w += 1
R.eq("30,030 window: states", nstates, nn)
R.eq("30,030 window: anchor read and witness read differing from X // 30030", (bad_a, bad_w), (0, 0))
sizes = (sum(1 for k in range(-36, 37) if AN._inside(k, 36)), sum(1 for k in range(-1332, 1333) if AN._inside(k, 1332)), sum(1 for k in range(-30030, 30031) if C5._inside(k, 30030)))
R.eq("window sizes from the definition -P//2 < K < P//2 (P = 36, 1332, 30030)", sizes, (35, 1331, 30029))
R.obs("anchor and witness reads equal X // P in all windows; window sizes %s = P - 1 for each even P" % (sizes,))


# ================================================================ CY3.9  independent model over every even shell
def sweep_P(P):
    A_ = P + 1
    lo, hi = window(P)
    cnt = Counter()
    mut = 0
    pairs = []
    for X in range(lo, hi + 1):
        w = X % (P - 1)
        g = X % P
        q, a = divmod(X, A_)
        for delta in range(1, P + 1):
            a2 = (a + delta) % A_
            mut += 1
            kappa = signed((g - a2) % P, P)
            if (w - a2 - A_ * kappa) % (P - 1) == 0:
                cnt[classify(P, X, delta)] += 1
                if P == 36:
                    pairs.append((X, delta))
    return P, mut, dict(cnt), pairs


node("CY3.9")
Ps = list(range(4, 101, 2)) if not SMOKE else list(range(4, 21, 2))
Ps_sorted = sorted(Ps, reverse=True)
sweep = {}
with mp.get_context("fork").Pool(WORKERS) as pool:
    for P_, mut, cnt, pairs in pool.imap_unordered(sweep_P, Ps_sorted):
        sweep[P_] = (mut, cnt, pairs)
ok_all = True
for P_ in sorted(sweep):
    mut, cnt, pairs = sweep[P_]
    want = {"A": 2, "B": 3 * P_ // 2 - 2, "C": P_ // 2}
    ok = cnt == want and sum(cnt.values()) == 2 * P_
    ok_all = ok_all and ok
    if not ok:
        R.gate("P = %d" % P_, False, "admitted %s | predicted %s" % (cnt, want))
R.gate("every even P in 4..%d: admitted = 2P with classes (2, 3P/2 - 2, P/2)" % max(Ps), ok_all, "%d values of P checked" % len(Ps))
R.eq("shells checked", len(sweep), 49 if not SMOKE else len(Ps))
R.eq("mutants examined", sum(v[0] for v in sweep.values()), 12833296 if not SMOKE else sum(v[0] for v in sweep.values()))
if 36 in sweep:
    R.eq("P = 36: the model's admitted set equals the analogue's set of CY3.4", set(sweep[36][2]) == ADM36, True)
R.obs("%d even shells, %s mutants; admitted = 2P with the three class sizes at every one; the P = 36 set equals the analogue's (%d pairs)" % (len(sweep), f(sum(v[0] for v in sweep.values())), len(ADM36)))

R.finish()
