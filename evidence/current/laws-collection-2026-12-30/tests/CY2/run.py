"""CY2: the cylinder as sister trays 36, 37, 73 and 1332 of the 30,030 tray, under the unchanged contract (AGENTS.md, loaded read only by cram_preflight).
CRAM run: the setup is printed and the four controls T05, T08b, O8, T03f pass for each configuration BEFORE any data is read. Each written state X is loaded directly
(State.ingest, the Update Law for independent states); nothing is carried; K is derived at the read. The integer oracle (floor division) is the reference only.
The claims, windows and gates printed below are read from the specification that generated the registered prereg.md, which is first checked byte for byte."""
import hashlib, os, sys
from collections import Counter
from math import gcd, lcm
HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
sys.path.insert(0, TESTS)
from gatekit import Run
from cram_preflight import preflight
import cy_gen

TID = "CY2"
R = Run(TID, "CRAM run (unchanged contract module; sisters 36, 37, 73, 1332 on the 30,030 tray)")
reg = open(os.path.join(HERE, "prereg.md"), "rb").read()
if hashlib.sha256(reg).hexdigest() != hashlib.sha256(cy_gen.prereg_text(TID).encode("utf-8")).hexdigest():
    raise SystemExit("prereg.md differs from the text the specification generates: refusing to run")
print("preregistration text sha256 %s (the registered file equals the regenerated text)" % hashlib.sha256(reg).hexdigest())
N = {n[0]: n for n in cy_gen.cy_spec_all.T[TID]["nodes"]}
M = 30030
AGENDA = (260, 365, 584, 819, 242)
SIS_A = AGENDA + (36, 37, 73, 1332)
SIS_B = AGENDA + (36, 37, 73)


def node(nid):
    R.node(nid, N[nid][1], N[nid][2])


def f(n):
    return "{:,}".format(n)


# ---- the X of CY2.1 (also used by CY2.2 and CY2.3)
XS = set(-10 ** 7 + 500 * i for i in range(40000)) | set(range(-700, 701))
for m in range(-40, 41):
    for t in (-1, 0, 1):
        for d in (36, 37, 1332):
            XS.add(d * m + t)
XS = sorted(XS)

# ---- CY2.0 preflight, both configurations
node("CY2.0")
READS = ["K36 from sisters 36 and 37 and from sister 1332", "K_overlap at sisters 36, 37, 73, 1332", "transduction to 28 targets", "guard map of shifted sister readings"]
CA, cfgA = preflight("configuration A: agenda (260, 365, 584, 819, 242) + cylinder (36, 37, 73, 1332)", sisters=SIS_A, reads=READS)
R.gate("preflight A returned", True, "coverage and the four controls passed (printed above)")
CB, cfgB = preflight("configuration B: agenda + cylinder without 1332 (36, 37, 73)", sisters=SIS_B, reads=READS)
R.gate("preflight B returned", True, "coverage and the four controls passed (printed above)")
indepA = lcm(*[a // gcd(M, a) for a in SIS_A + (30031, 30029)])
indepB = lcm(*[a // gcd(M, a) for a in SIS_B + (30031, 30029)])
R.eq("R (A) equals the independent lcm", cfgA.R, indepA)
R.eq("R (B) equals the independent lcm", cfgB.R, indepB)
R.eq("R in both configurations", (cfgA.R, cfgB.R), (321520878122268, 321520878122268))
R.eq("guarded lanes (A)", list(cfgA.guarded), [2, 3, 5, 7, 11, 13])
R.eq("guarded lanes (B)", list(cfgB.guarded), [2, 3, 5, 7, 11, 13])
R.obs("R = %s in A and in B; both configurations guard all six lanes" % f(cfgA.R))

# ---- CY2.1 K36 read three ways
node("CY2.1")
bad = bad_ab = bad_ac = ingest_refused = mut = 0
for X in XS:
    try:
        st = CA.State.ingest(cfgA, X, "cy2", 0)
    except Exception as e:
        ingest_refused += 1
        continue
    s36, s37, s1332 = st.sis[36].val, st.sis[37].val, st.sis[1332].val
    ra = (s36 - s37) % 37               # the one subtraction between two readings
    rb = s1332 // 36                     # floor(X/d) mod b from a reading at d*b (d = 36, b = 37)
    rc = (X // 36) % 37                  # oracle
    if ra != rb:
        bad_ab += 1
    if ra != rc:
        bad_ac += 1
    if rb != rc:
        bad += 1
    if (s37 - s36) % 37 != rc:           # mutant: opposite orientation
        mut += 1
R.eq("distinct X", len(XS), 41870)
R.eq("refusals at ingest", ingest_refused, 0)
R.eq("reads A and B differ", bad_ab, 0)
R.eq("reads A and oracle differ", bad_ac, 0)
R.eq("reads B and oracle differ", bad, 0)
R.mutant("opposite orientation (s37 - s36) mod 37", mut > 0, "disagrees with the oracle at %s of %s X" % (f(mut), f(len(XS))))
R.obs("%s X, 0 disagreements among the three reads, 0 refusals at ingest; mutant disagrees at %s X" % (f(len(XS)), f(mut)))

# ---- CY2.2 K_overlap at the four cylinder sisters
node("CY2.2")
res = {}
for a in (36, 37, 73, 1332):
    d = gcd(M, a)
    aa = a // d
    inv = pow(M // d, -1, aa) if aa > 1 else 0
    bad_a = mut_a = 0
    for X in XS:
        st = CA.State.ingest(cfgA, X, "cy2", 0)
        q, a_red = st.K_overlap(a)
        want = (X // M) % a_red
        if a_red != aa or q != want:
            bad_a += 1
        s, g = st.sis[a].val, st.g.val
        if ((s - g) // d) % aa != want:       # mutant: the inverse factor left out
            mut_a += 1
    res[a] = (d, aa, inv, bad_a, mut_a)
    R.eq("sister %d (d = %d, a = %d): K_overlap vs oracle (X // 30030) mod %d, exceptions" % (a, d, aa, aa), bad_a, 0)
    R.mutant("sister %d inverse factor left out (pow(%d, -1, %d) = %d)" % (a, M // d, aa, inv), mut_a > 0,
             "disagrees with the oracle at %s of %s X" % (f(mut_a), f(len(XS))))
R.obs("exceptions per sister %s; mutant disagreements per sister %s; inverse factors %s" % (
    {a: v[3] for a, v in res.items()}, {a: v[4] for a, v in res.items()}, {a: v[2] for a, v in res.items()}))

# ---- CY2.3 transduction under configuration A
node("CY2.3")
TARGETS = [1, 2, 3, 4, 6, 9, 12, 18, 36, 37, 74, 111, 148, 222, 333, 444, 666, 1332, 73, 5, 7, 11, 13, 2664, 17, 19, 23, 29]
DIV1332 = [d for d in range(1, 1333) if 1332 % d == 0]
WANT_READ = sorted(set(DIV1332) | {73, 5, 7, 11, 13})
WANT_REFUSED = {2664: 2664, 17: 17, 19: 19, 23: 23, 29: 29}
mismatch = Counter()
refused = Counter()
declared = {}
forced_bad = 0
for X in XS:
    st = CA.State.ingest(cfgA, X, "cy2", 0)
    for b in TARGETS:
        try:
            v = st.transduce(b)
        except Exception as e:
            refused[b] += 1
            msg = str(e)
            if "gate 3 readability" in msg and "declare a sister at " in msg:
                declared[b] = int(msg.rsplit("declare a sister at ", 1)[1].split()[0].rstrip(".;,"))
            else:
                declared[b] = msg
            continue
        if v != X % b:
            mismatch[b] += 1
    q, _ = st.K_overlap(1332)                       # K mod 222 only
    forced = ((st.g.val % 2664) + (M % 2664) * (q % 2664)) % 2664
    if forced != X % 2664:
        forced_bad += 1
read_targets = sorted(b for b in TARGETS if refused[b] == 0)
refused_targets = sorted(b for b in TARGETS if refused[b] == len(XS))
partial = sorted(b for b in TARGETS if 0 < refused[b] < len(XS))
R.eq("readable targets", read_targets, WANT_READ)
R.eq("targets refused at every X", refused_targets, sorted(WANT_REFUSED))
R.eq("targets refused at some X only", partial, [])
R.eq("readable targets whose value differs from X mod b", sum(mismatch.values()), 0)
R.eq("declare-a-sister numbers", {b: declared.get(b) for b in sorted(WANT_REFUSED)}, {b: WANT_REFUSED[b] for b in sorted(WANT_REFUSED)})
R.eq("cfg.readable agrees with the transduction on every target", [b for b in TARGETS if cfgA.readable(b)], sorted(read_targets, key=TARGETS.index))
R.mutant("2664 read with q = K mod 222 as if it were K mod 444", forced_bad > 0, "disagrees with the oracle at %s of %s X" % (f(forced_bad), f(len(XS))))
R.obs("%d readable targets, %d refused (%s); %s transductions compared; forced reading of 2664 disagrees at %s X" % (
    len(read_targets), len(refused_targets), refused_targets, f(len(XS) * len(read_targets)), f(forced_bad)))

# ---- CY2.4 guard map
node("CY2.4")
SHIFTS = (1, 36, 37, 1332)
XS4 = [-2 * 10 ** 8 + 2000003 * i for i in range(200)]
LOW = 30029


def model_gate(sisters, a, delta):
    """Predicted gate for the reading of sister a shifted by delta (same source and event), from the contract's text only."""
    if delta % a == 0:
        return "admit"                                     # the reading did not change
    if delta % gcd(M, a):                                  # s = r (mod d), d = gcd(M, a)
        return "T05"
    for b in list(sisters) + [LOW]:                        # pairwise s_i = s_j (mod gcd(A_i, A_j))
        if b != a and delta % gcd(a, b):
            return "T05"
    return "T03f"                                          # the defect check is all that is left


def actual_gate(st):
    try:
        st.admit()
    except Exception as e:
        msg = str(e)
        for g in ("(O8)", "(T05)", "(T03f)"):
            if g in msg:
                return g[1:-1]
        return "other: " + msg
    return "admit"


totals = {}
nonnull_admitted = 0
null_refused = 0
for label, C, cfg, cyl, sis in (("A", CA, cfgA, (36, 37, 73, 1332), SIS_A), ("B", CB, cfgB, (36, 37, 73), SIS_B)):
    states = [C.State.ingest(cfg, X, "cy2", 0) for X in XS4]
    tot = Counter()
    for a in cyl:
        for sh in SHIFTS:
            cell = Counter()
            for st in states:
                shifted = C.Reading(a, st.sis[a].val + sh, st.source, st.event)
                cell[actual_gate(st.but(sis={**st.sis, a: shifted}))] += 1
            want = model_gate(sis, a, sh)
            tot.update(cell)
            R.gate("%s: sister %d shifted by %+d" % (label, a, sh), cell == Counter({want: len(XS4)}), "gate %s over %d states | model %s" % (dict(cell), len(XS4), want))
            if want != "admit":
                nonnull_admitted += cell.get("admit", 0)
            else:
                null_refused += len(XS4) - cell.get("admit", 0)
    totals[label] = tot
R.eq("totals A (mutants)", dict(sorted(totals["A"].items())), {"T05": 2200, "admit": 1000})
R.eq("totals B (mutants)", dict(sorted(totals["B"].items())), {"T03f": 400, "T05": 1200, "admit": 800})
R.eq("changed readings admitted", nonnull_admitted, 0)
R.eq("null shifts refused", null_refused, 0)
R.obs("A %s; B %s; changed readings admitted %d; null shifts refused %d" % (dict(sorted(totals["A"].items())), dict(sorted(totals["B"].items())), nonnull_admitted, null_refused))

# ---- CY2.5 X and X + 1332
node("CY2.5")
same_lane = {p: 0 for p in (2, 3, 5, 7, 11, 13)}
same_sis = {a: 0 for a in (36, 37, 1332)}
n = 0
g_same = 0
for i in range(5000):
    X = -10 ** 7 + 4001 * i
    s1 = CA.State.ingest(cfgA, X, "cy2", 0)
    s2 = CA.State.ingest(cfgA, X + 1332, "cy2", 0)
    n += 1
    for p in same_lane:
        same_lane[p] += s1.lanes[p].val == s2.lanes[p].val
    for a in same_sis:
        same_sis[a] += s1.sis[a].val == s2.sis[a].val
    g_same += s1.g.val == s2.g.val
R.eq("pairs", n, 5000)
R.eq("lanes 2 and 3 equal in every pair", (same_lane[2], same_lane[3]), (5000, 5000))
R.eq("lanes 5, 7, 11, 13 equal in no pair", (same_lane[5], same_lane[7], same_lane[11], same_lane[13]), (0, 0, 0, 0))
R.eq("sisters 36, 37, 1332 equal in every pair", (same_sis[36], same_sis[37], same_sis[1332]), (5000, 5000, 5000))
R.eq("1332 mod 5, 7, 11, 13", tuple(1332 % p for p in (5, 7, 11, 13)), (2, 2, 1, 6))
R.obs("%d pairs; equal readings: lanes %s, sisters %s; shell readings equal in %d pairs" % (n, same_lane, same_sis, g_same))

R.finish()
