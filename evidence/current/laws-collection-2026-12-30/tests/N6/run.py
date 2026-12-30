# venv
"""N6 run.py. Phase 6: transference of laws and update preservation (T08, T08b, barrier synchronization, lumpability).
Parts N6.1 to N6.5 are offline exact-integer batch parts; N6.6 is the CRAM-run part (the corrected contract module, unchanged).
Integers and Fractions only (numpy int64 / bool arrays in N6.4c to N6.4e). prereg.md (registered) fixes claims, gates, windows."""
import sys, os, json, itertools, re, subprocess, time, hashlib, traceback, copy
from collections import Counter, defaultdict
from fractions import Fraction
from math import gcd, lcm, isqrt, comb
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import numpy as np
import cram_preflight as PF

N6 = "/tmp/claude-0/s/331309591101/scratchpad/tests/N6"
WORK = N6 + "/work"
REPO = "/home/user/Theory-of-the-One"
CLONE = "/tmp/claude-0/s/331309591101/scratchpad/replay/repo"
UPL = "/tmp/claude-0/s/331309591101/scratchpad/uploads_txt"
PROBE_REL = "foundations/profinite_bridge/2026-11-20/github_arbitrary_verification/dependent_sister_probe.py"
S6 = (2, 3, 5, 7, 11, 13)
RESULTS = []
FACTS = {}


def show(x):
    if isinstance(x, bool):
        return str(x)
    if isinstance(x, int):
        return "{:,}".format(x)
    if isinstance(x, Fraction):
        return "%d/%d" % (x.numerator, x.denominator)
    if isinstance(x, (list, tuple)):
        return "(" + ", ".join(show(i) for i in x) + ")"
    if isinstance(x, (set, frozenset)):
        return "{" + ", ".join(show(i) for i in sorted(x)) + "}"
    if isinstance(x, dict):
        return "{" + ", ".join("%s: %s" % (show(k), show(v)) for k, v in x.items()) + "}"
    return str(x)


class Node:
    def __init__(self, nid, kind, window):
        self.nid, self.ok, self.t0 = nid, True, time.monotonic_ns()
        print("\n== %s [%s] ==" % (nid, kind))
        print("   window: %s" % window)
        sys.stdout.flush()

    def eq(self, label, got, want):
        good = (got == want)
        self.ok = self.ok and good
        print("   gate  %-60s got %s | want %s | %s" % (label, show(got), show(want), "OK" if good else "MISMATCH"))
        return good

    def true(self, label, cond, detail=""):
        self.ok = self.ok and bool(cond)
        print("   gate  %-60s %s %s" % (label, "OK" if cond else "FAILED", detail))
        return bool(cond)

    def rec(self, label, value):
        print("   recorded %-56s %s" % (label, show(value)))

    def say(self, text):
        print("   " + text)

    def finish(self, status=None):
        st = status or ("PASS" if self.ok else "FAIL")
        ms = (time.monotonic_ns() - self.t0) // 10 ** 6
        print("   elapsed_ms %s" % show(ms))
        print("RESULT %s %s" % (self.nid, st))
        sys.stdout.flush()
        RESULTS.append((self.nid, st))
        return st


# ---------------------------------------------------------------------------------------------------------------
# Shared enumeration helpers (offline exact-integer batch)
# ---------------------------------------------------------------------------------------------------------------
def maps_table(n):
    return list(itertools.product(range(n), repeat=n))


def descent(m, n, d):
    """The induced map on Z/d if m (a table on Z/n) descends (m(x) mod d depends only on x mod d), else None."""
    h = []
    for t in range(d):
        vals = {m[x] % d for x in range(t, n, d)}
        if len(vals) != 1:
            return None
        h.append(next(iter(vals)))
    return tuple(h)


def compat_pairs(A, B):
    d = gcd(A, B)
    return [(x, y) for x in range(A) for y in range(B) if (x - y) % d == 0]


def closed_form_full(A, B):
    d = gcd(A, B)
    return d ** d * (A // d) ** A * (B // d) ** B


ENUM = {}


def enum_pairs(A, B):
    """Literal enumeration of ALL pairs (f, g) of maps on Z/A, Z/B. Counts D1, D2, D3, WEAK, PW and every pairwise disagreement."""
    if (A, B) in ENUM:
        return ENUM[(A, B)]
    d, L = gcd(A, B), lcm(A, B)
    FA, GB = maps_table(A), maps_table(B)
    CP = compat_pairs(A, B)
    PRE = {(W % A, W % B) for W in range(L)}
    WA = [W % A for W in range(L)]
    WB = [W % B for W in range(L)]
    DF = [descent(f, A, d) for f in FA]
    DG = [descent(g, B, d) for g in GB]
    GM = [[v % d for v in g] for g in GB]
    m = min(A, B)
    r = dict(A=A, B=B, d=d, L=L, nf=len(FA), ng=len(GB), n=0, d1=0, d2=0, d3=0, weak=0, pw=0, dis=0,
             d2_not_weak=0, weak_ne_d3=0, pw_ne_d3=0, nf_desc=sum(1 for x in DF if x is not None),
             ng_desc=sum(1 for x in DG if x is not None), compat_eq_crt=(set(CP) == PRE), ncompat=len(CP))
    for fi, f in enumerate(FA):
        df = DF[fi]
        fmd = [v % d for v in f]
        for gi in range(len(GB)):
            g, gm, dg = GB[gi], GM[gi], DG[gi]
            a = (df is not None) and (df == dg)
            b = True
            for (x, y) in CP:
                if fmd[x] != gm[y]:
                    b = False
                    break
            c = True
            for W in range(L):
                if (f[WA[W]], g[WB[W]]) not in PRE:
                    c = False
                    break
            w = (df is not None) and (dg is not None)
            p = True
            for x in range(m):
                if fmd[x] != gm[x]:
                    p = False
                    break
            r["d1"] += a
            r["d2"] += b
            r["d3"] += c
            r["weak"] += w
            r["pw"] += p
            if not (a == b == c):
                r["dis"] += 1
            if b and not w:
                r["d2_not_weak"] += 1
            if w != c:
                r["weak_ne_d3"] += 1
            if p != c:
                r["pw_ne_d3"] += 1
    r["n"] = len(FA) * len(GB)
    ENUM[(A, B)] = r
    return r


# ---------------------------------------------------------------------------------------------------------------
# N6.1
# ---------------------------------------------------------------------------------------------------------------
def n61():
    nd = Node("N6.1", "offline exact-integer batch", "ALL 256 maps f of Z/4 x ALL 46,656 maps g of Z/6 = 11,943,936 pairs, literal enumeration")
    A, B = 4, 6
    R = enum_pairs(A, B)
    nd.eq("number of f, g, pairs (stated 11,943,936 pairs)", (R["nf"], R["ng"], R["n"]), (256, 46656, 11943936))
    nd.true("compatible set {x = y mod 2} equals CRT image of Z/12, size 12", R["compat_eq_crt"] and R["ncompat"] == 12)
    nd.eq("n(D1 descend + agree) (stated 46,656 preserving)", R["d1"], 46656)
    nd.eq("n(D2 preserves every compatible pair)", R["d2"], 46656)
    nd.eq("n(D3 a joint update on Z/12 exists)", R["d3"], 46656)
    nd.eq("pairs where D1, D2, D3 disagree", R["dis"], 0)
    FA, GB, CP = maps_table(A), maps_table(B), compat_pairs(A, B)
    cf = Counter(tuple(f[x] % 2 for (x, y) in CP) for f in FA)
    cg = Counter(tuple(g[y] % 2 for (x, y) in CP) for g in GB)
    grouping = sum(cf[s] * cg[s] for s in cf if s in cg)
    nd.eq("class grouping by signature vector over the 12 compatible pairs", grouping, 46656)
    nd.rec("signature vectors seen on f side / g side / both", (len(cf), len(cg), len([s for s in cf if s in cg])))
    DFa = Counter(descent(f, A, 2) for f in FA)
    DGb = Counter(descent(g, B, 2) for g in GB)
    ind = sum(DFa[h] * DGb[h] for h in DFa if h is not None and h in DGb)
    nd.eq("sum over the 4 maps h of Z/2 of (#f inducing h) * (#g inducing h)", ind, 46656)
    nd.eq("#f inducing each h (4 maps) / #g inducing each h", (sorted(v for h, v in DFa.items() if h is not None), sorted(v for h, v in DGb.items() if h is not None)),
          ([16, 16, 16, 16], [729, 729, 729, 729]))
    nd.eq("closed form 2^2 * 2^4 * 3^6", closed_form_full(A, B), 46656)
    nd.eq("fraction preserving / all pairs (Fraction)", Fraction(R["d3"], R["n"]), Fraction(1, 256))
    nd.rec("arithmetic observation only: 46,656 = 6^6 = 36^3", (6 ** 6, 36 ** 3, 6 ** 6 == 46656 == 36 ** 3))
    nd.say("-- mutants and controls (each must NOT equal 46,656 unless stated) --")
    nd.eq("#f descending / #g descending (each descends, no agreement)", (R["nf_desc"], R["ng_desc"]), (64, 2916))
    nd.eq("MUTANT WEAK (agreement clause dropped) count", R["weak"], 186624)
    nd.true("MUTANT WEAK differs from the stated 46,656", R["weak"] != 46656)
    nd.eq("MUTANT PW (pointwise parity on x = 0..3) count", R["pw"], 746496)
    nd.true("MUTANT PW differs from the stated 46,656", R["pw"] != 46656)
    nd.eq("WEAK minus D3", R["weak"] - R["d3"], 139968)
    nd.eq("D2 pairs that are not WEAK", R["d2_not_weak"], 0)
    c43 = enum_pairs(4, 3)
    nd.eq("coprime control Z/4 x Z/3 (d = 1): preserving / all pairs", (c43["d3"], c43["n"]), (6912, 6912))
    c42 = enum_pairs(4, 2)
    nd.eq("Z/4 x Z/2: preserving / all pairs / WEAK", (c42["d3"], c42["n"], c42["weak"]), (64, 1024, 256))
    return nd.finish()


# ---------------------------------------------------------------------------------------------------------------
# N6.2a: locate and reproduce the 77/143 probe
# ---------------------------------------------------------------------------------------------------------------
def run_cmd(args, cwd=None, timeout=900):
    p = subprocess.run(args, cwd=cwd, capture_output=True, text=True, errors="replace", timeout=timeout)
    return p.returncode, p.stdout, p.stderr


def git(*a):
    return run_cmd(["git", "--no-optional-locks", "-C", REPO] + list(a))


def load_uploads():
    docs = {}
    for fn in sorted(os.listdir(UPL)):
        if fn.endswith(".txt"):
            t = open(os.path.join(UPL, fn), encoding="utf-8", errors="replace").read()
            t = re.sub(r"[\$\{\}\\\*]", "", t)
            docs[fn] = re.sub(r"\s+", " ", t)
    return docs


def n62a():
    nd = Node("N6.2a", "offline exact-integer batch", "git grep (read only) of the repository at its HEAD, the uploads text, and a rerun of the clone's copy of the probe")
    rc, head, _ = git("rev-parse", "HEAD")
    rc2, head2, _ = run_cmd(["git", "--no-optional-locks", "-C", CLONE, "rev-parse", "HEAD"])
    nd.rec("repository HEAD / clone HEAD", (head.strip(), head2.strip()))
    rc, out, _ = git("ls-files", "*dependent_sister_probe.py")
    probe_files = [l for l in out.splitlines() if l]
    nd.rec("tracked files named dependent_sister_probe.py", probe_files)
    nd.true("probe file found in the repository", len(probe_files) >= 1 and probe_files[0] == PROBE_REL)
    rc, out, _ = git("grep", "-l", "-I", "-F", "dependent_sister_probe")
    mention = [l for l in out.splitlines() if l]
    nd.rec("files whose text mentions dependent_sister_probe", len(mention))
    for f in mention[:12]:
        nd.say("   mention: " + f)
    rc, out, _ = git("grep", "-n", "-I", "-i", "-E", r"20,?000 (affine |map )*pairs")
    hits20 = [l for l in out.splitlines() if l]
    FACTS["hits20"] = len(hits20)
    nd.rec("repo hits of the pattern '20,000 [affine|map] pairs' (predicted 0)", len(hits20))
    for l in hits20[:8]:
        nd.say("   hit20: " + l[:170])
    rc, out, _ = git("grep", "-n", "-I", "-i", "-E", r"1,?001 compatible")
    hits1001 = [l for l in out.splitlines() if l]
    nd.rec("repo hits of the pattern '1,001 compatible'", len(hits1001))
    nd.rec("files with '1,001 compatible'", sorted({l.split(":")[0] for l in hits1001}))
    for l in hits1001[:14]:
        nd.say("   hit1001: " + l[:200])
    docs = load_uploads()
    cnt20 = {fn: len(re.findall(r"20,?000[^.]{0,40}?pairs", t, re.I)) for fn, t in docs.items()}
    nd.rec("uploads files read / files with '20,000 ... pairs' text", (len(docs), {k[:8]: v for k, v in cnt20.items() if v}))
    shown = 0
    for fn, t in docs.items():
        for m_ in re.finditer(r"20,?000[^.]{0,40}?pairs", t, re.I):
            if shown < 6:
                s0 = max(0, m_.start() - 120)
                nd.say("   upload %s: ...%s" % (fn[:8], t[s0:m_.end() + 120]))
                shown += 1
    FACTS["uploads20"] = sum(cnt20.values())
    t08b = {fn[:8]: len(re.findall(r"T08b", t)) for fn, t in docs.items() if "T08b" in t}
    nd.rec("uploads files mentioning T08b (file prefix: count)", t08b)
    # rerun of the clone's copy
    os.makedirs(WORK, exist_ok=True)
    outp = WORK + "/dsp_rerun.json"
    rcp, so, se = run_cmd([sys.executable, "-I", "-B", CLONE + "/" + PROBE_REL, "--output", outp], cwd=WORK)
    nd.eq("probe rerun exit code", rcp, 0)
    nd.eq("probe stderr empty", se.strip(), "")
    rerun = json.load(open(outp))
    recorded = json.load(open(REPO + "/" + os.path.dirname(PROBE_REL) + "/dependent_sister_probe_results.json"))
    nd.eq("rerun status", rerun.get("status"), "PASS")
    fp = rerun["fiber_product"]
    nd.eq("fiber_product carrier_moduli / shared_modulus / joint_period", (fp["carrier_moduli"], fp["shared_modulus"], fp["joint_period"]), ([77, 143], 11, 1001))
    nd.eq("fiber_product all / compatible / incompatible pairs", (fp["all_pairs_checked"], fp["compatible_pairs"], fp["incompatible_pairs"]), (11011, 1001, 10010))
    pp = rerun["phase_preservation"]
    nd.rec("phase_preservation operator / inputs checked / matches oracle / negative control", (pp["operator"], pp["compatible_inputs_checked"], pp["lane_results_match_integer_oracle"], pp["negative_control"]))

    def norm(j):
        j = json.loads(json.dumps(j))
        j["reproducibility"].pop("python", None)
        return j
    nd.true("rerun JSON equals the recorded JSON in every field except reproducibility.python", norm(rerun) == norm(recorded))
    nd.rec("python: recorded / rerun", (recorded["reproducibility"]["python"], rerun["reproducibility"]["python"]))
    sha_clone = hashlib.sha256(open(CLONE + "/" + PROBE_REL, "rb").read()).hexdigest()
    sha_repo = hashlib.sha256(open(REPO + "/" + PROBE_REL, "rb").read()).hexdigest()
    nd.true("script sha256 (clone copy, repo copy) equals recorded script_sha256", sha_clone == sha_repo == recorded["reproducibility"]["script_sha256"], sha_clone[:16])
    alt1 = copy.deepcopy(rerun)
    alt1["fiber_product"]["compatible_pairs"] = 1002
    alt2 = copy.deepcopy(rerun)
    alt2["phase_preservation"]["operator"] = "F(x) = x^2 + 3*x + 8"
    nd.true("MUTANT compatible_pairs 1001 -> 1002 is flagged by the comparator", norm(alt1) != norm(recorded))
    nd.true("MUTANT operator text changed is flagged by the comparator", norm(alt2) != norm(recorded))
    nd.say("note: the manifest.json next to the probe names the source repository of the recorded run (Skyelabz210/NINE65_v7, a commit that is not this repository)")
    return nd.finish()


# ---------------------------------------------------------------------------------------------------------------
# N6.2b: independent exact recomputation of the 77/143 claims and the census numbers
# ---------------------------------------------------------------------------------------------------------------
def n62b():
    nd = Node("N6.2b", "offline exact-integer batch", "all 11,011 state pairs of Z/77 x Z/143; 220 residues for the descent of F; all 1,001 compatible pairs; delta in [0,143); (a,b,c) in [0,11)^3")
    allp = [(a, b) for a in range(77) for b in range(143)]
    comp = [p for p in allp if (p[0] - p[1]) % 11 == 0]
    nd.eq("state pairs / compatible / incompatible", (len(allp), len(comp), len(allp) - len(comp)), (11011, 1001, 10010))
    img = {(W % 77, W % 143): W for W in range(1001)}
    nd.true("compatible set equals the CRT image of Z/1001 and W -> pair is injective", set(comp) == set(img) and len(img) == 1001)

    def F(x):
        return x * x + 3 * x + 7
    d77 = all((F(x) % 77) % 11 == F(x % 11) % 11 for x in range(77))
    d143 = all((F(y) % 143) % 11 == F(y % 11) % 11 for y in range(143))
    nd.true("F descends consistently to Z/11 from Z/77 (77 checks) and Z/143 (143 checks)", d77 and d143, "(220 checks)")
    outs = [(F(a) % 77, F(b) % 143) for (a, b) in comp]
    nd.eq("F: outputs compatible, of 1,001 inputs", sum(1 for (u, v) in outs if (u - v) % 11 == 0), 1001)
    nd.eq("F: outputs equal the reading of F(W) of the CRT source W", sum(1 for (a, b), (u, v) in zip(comp, outs) if (u, v) == (F(img[(a, b)]) % 77, F(img[(a, b)]) % 143)), 1001)
    nd.eq("F: distinct outputs / collisions (census U07-emission-census:0054 states 168 and 833)", (len(set(outs)), 1001 - len(set(outs))), (168, 833))
    nd.eq("168 = product of (p + 1)/2 over p = 7, 11, 13", ((7 + 1) // 2) * ((11 + 1) // 2) * ((13 + 1) // 2), 168)

    def census(name, fa, fb):
        o = [(fa(a), fb(b)) for (a, b) in comp]
        return (sum(1 for (u, v) in o if (u - v) % 11 == 0), len(set(o)))
    L1 = census("L1", lambda a: (a + 1) % 77, lambda b: (b + 1) % 143)
    L2 = census("L2", lambda a: (a + 1) % 77, lambda b: b)
    L3 = census("L3", lambda a: F(a) % 77, lambda b: F(b) % 143)
    L4 = census("L4", lambda a: a * a % 77, lambda b: (b * b + 1) % 143)
    nd.eq("census L1 shared +1: outputs agreeing mod 11 / distinct outputs", L1, (1001, 1001))
    nd.eq("census L2 +1 on 77 alone: agreeing / distinct", L2, (0, 1001))
    nd.eq("census L3 F on both: agreeing / distinct", L3, (1001, 168))
    nd.eq("census L4 x^2 on 77 vs x^2 + 1 on 143: agreeing / distinct", L4, (0, 168))
    caught = sum(1 for (a, b) in comp if ((a + 1) % 77 - b) % 11 != 0)
    nd.eq("T08b: compatible pairs whose single-tray image (a + 1, b) is NOT compatible (Off_by_one 5.2: caught 1,001/1,001)", (caught, len(comp)), (1001, 1001))
    pres = [dl for dl in range(143) if all((F(a) % 77 - (F(b) + dl) % 143) % 11 == 0 for (a, b) in comp)]
    nd.eq("F on 77, F + delta on 143: preserved deltas", pres, list(range(0, 143, 11)))
    nd.eq("number of preserving deltas / refused deltas", (len(pres), 143 - len(pres)), (13, 130))
    nd.true("for delta != 0 the two trays carry different functions", all(any((F(y) + dl) % 143 != F(y) % 143 for y in range(143)) for dl in range(1, 143)))
    tot_pres = 0
    all_same = 0
    for a_ in range(11):
        for b_ in range(11):
            for c_ in range(11):
                def P(x):
                    return a_ * x * x + b_ * x + c_
                pa = [P(a) % 77 for (a, b) in comp]
                pb = [P(b) % 143 for (a, b) in comp]
                if all((u - v) % 11 == 0 for u, v in zip(pa, pb)):
                    all_same += 1
                for dl in range(143):
                    if all((u - (v + dl) % 143) % 11 == 0 for u, v in zip(pa, pb)):
                        tot_pres += 1
    nd.eq("quadratic family: same polynomial on both trays preserves all 1,001 pairs (polynomials)", all_same, 1331)
    nd.eq("quadratic family with delta: preserving (polynomial, delta) cases of 190,333", (tot_pres, 1331 * 143), (17303, 190333))
    nd.eq("MUTANT +1 on tray 77 alone: outputs compatible of 1,001", L2[0], 0)
    nd.eq("MUTANT F on 77 with F + 1 on 143: compatible of 1,001", sum(1 for (a, b) in comp if (F(a) % 77 - (F(b) + 1) % 143) % 11 == 0), 0)
    return nd.finish()


# ---------------------------------------------------------------------------------------------------------------
# N6.2c: all affine map pairs on Z/77 x Z/143
# ---------------------------------------------------------------------------------------------------------------
def induced_affine(a, b, n, d):
    return descent(tuple((a * x + b) % n for x in range(n)), n, d)


def affine_literal_and_grouping(A, B):
    d, L = gcd(A, B), lcm(A, B)
    CPs = [(W % A, W % B) for W in range(L)]
    FA = [(a, b) for a in range(A) for b in range(A)]
    GB = [(a, b) for a in range(B) for b in range(B)]
    lit = 0
    for (a1, b1) in FA:
        for (a2, b2) in GB:
            ok = True
            for (x, y) in CPs:
                if ((a1 * x + b1) % A - (a2 * y + b2) % B) % d:
                    ok = False
                    break
            lit += ok
    cf = Counter(bytes(((a * x + b) % A) % d for (x, y) in CPs) for (a, b) in FA)
    cg = Counter(bytes(((a * y + b) % B) % d for (x, y) in CPs) for (a, b) in GB)
    grp = sum(cf[s] * cg[s] for s in cf if s in cg)
    return len(FA) * len(GB), lit, grp, (A * B) ** 2 // d ** 2


def n62c():
    nd = Node("N6.2c", "offline exact-integer batch", "all 5,929 affine maps of Z/77 x all 20,449 of Z/143 (121,242,121 pairs) by exact class grouping; literal enumerations of analogues and of a 285-map slice")
    X = [W % 77 for W in range(1001)]
    Y = [W % 143 for W in range(1001)]
    F77 = [(a, b) for a in range(77) for b in range(77)]
    F143 = [(a, b) for a in range(143) for b in range(143)]
    nd.eq("affine maps of Z/77, Z/143, all pairs (= 11,011^2)", (len(F77), len(F143), len(F77) * len(F143)), (5929, 20449, 121242121))
    sig77 = {m_: bytes(((m_[0] * x + m_[1]) % 77) % 11 for x in X) for m_ in F77}
    sig143 = {m_: bytes(((m_[0] * y + m_[1]) % 143) % 11 for y in Y) for m_ in F143}
    c77, c143 = Counter(sig77.values()), Counter(sig143.values())
    cnt_i = sum(c77[s] * c143[s] for s in c77 if s in c143)
    nd.eq("(i) direct-definition grouping: sum over signatures of c77 * c143", cnt_i, 1002001)
    h77 = {m_: induced_affine(m_[0], m_[1], 77, 11) for m_ in F77}
    h143 = {m_: induced_affine(m_[0], m_[1], 143, 11) for m_ in F143}
    nd.true("every affine map of Z/77 and of Z/143 descends to Z/11", all(v is not None for v in h77.values()) and all(v is not None for v in h143.values()))
    k77, k143 = Counter(h77.values()), Counter(h143.values())
    cnt_ii = sum(k77[h] * k143[h] for h in k77 if h in k143)
    nd.eq("(ii) descent grouping: sum over induced maps of c77 * c143", cnt_ii, 1002001)
    nd.eq("(iii) closed form (77 * 143)^2 / 11^2 = 1001^2", (77 * 143) ** 2 // 11 ** 2, 1002001)
    nd.eq("induced-map classes / maps of Z/77 per class / maps of Z/143 per class", (len(k77), sorted(set(k77.values())), sorted(set(k143.values()))), (121, [49], [169]))
    nd.eq("121 * 49 * 169", 121 * 49 * 169, 1002001)
    m77, m143 = defaultdict(set), defaultdict(set)
    for m_ in F77:
        m77[sig77[m_]].add(h77[m_])
    for m_ in F143:
        m143[sig143[m_]].add(h143[m_])
    one = all(len(v) == 1 for v in m77.values()) and all(len(v) == 1 for v in m143.values())
    same_keys = set(m77) == set(m143) and all(m77[s] == m143[s] for s in m77) and len(m77) == 121
    nd.true("signature classes and induced-map classes coincide (each signature is one induced map, same on both trays, 121 classes)", one and same_keys)
    nd.eq("fraction compatible / all pairs (Fraction)", Fraction(cnt_i, 121242121), Fraction(1, 121))
    nd.say("-- literal validation of the grouping method on analogues (full pair enumeration, D2 element by element) --")
    for (A, B, want) in [(6, 9, 324), (10, 15, 900), (14, 21, 1764), (15, 21, 11025)]:
        tot, lit, grp, cf_ = affine_literal_and_grouping(A, B)
        nd.eq("Z/%d x Z/%d: pairs, literal D2 count, grouping count, (AB)^2/d^2" % (A, B), (tot, lit, grp, cf_), (tot, want, want, want))
    G285 = sorted({(1, b) for b in range(143)} | {(c, 0) for c in range(143)})
    lit = 0
    for (a1, b1) in F77:
        for (a2, b2) in G285:
            ok = True
            for x, y in zip(X, Y):
                if ((a1 * x + b1) % 77 - (a2 * y + b2) % 143) % 11:
                    ok = False
                    break
            lit += ok
    expect_slice = sum(k77[h143[g]] for g in G285)
    nd.eq("literal slice: maps of 143 in the slice / pairs / literal D2 count", (len(G285), len(F77) * len(G285), lit), (285, 1689765, 13965))
    nd.eq("literal slice count equals the descent count sum over g of #f inducing h(g)", lit, expect_slice)
    nd.say("-- mutants (each must differ from 1,002,001) --")
    sl77 = Counter(a % 11 for (a, b) in F77)
    sl143 = Counter(a % 11 for (a, b) in F143)
    slope_only = sum(sl77[t] * sl143[t] for t in sl77)
    nd.eq("MUTANT agreement on the slope only (intercept ignored)", slope_only, 11022011)
    nd.eq("MUTANT no lock (d = 1): every pair counted", len(F77) * len(F143), 121242121)
    t77, t143 = Counter(s[:3] for s in sig77.values()), Counter(s[:3] for s in sig143.values())
    trunc = sum(t77[s] * t143[s] for s in t77 if s in t143)
    nd.true("MUTANT signature truncated to its first 3 compatible pairs exceeds 1,002,001", trunc > 1002001, "count %s" % show(trunc))
    nd.rec("truncated-signature count", trunc)
    return nd.finish()


# ---------------------------------------------------------------------------------------------------------------
# N6.2d: the stated "20,000 pairs, 1,001 compatible"
# ---------------------------------------------------------------------------------------------------------------
def n62d():
    nd = Node("N6.2d", "offline exact-integer batch", "exact statistics of the stated experiment and the compatible counts of the natural candidate families")
    n, k = 20000, 1001
    mean = Fraction(n, 121)
    var = Fraction(n * 120, 121 * 121)
    z2 = (k - mean) ** 2 / var
    zi = z2.numerator // z2.denominator
    nd.rec("expectation of compatible among 20,000 uniform affine pairs (Fraction) = 165 + 35/121", (mean, n // 121, mean - n // 121))
    nd.rec("variance (Fraction)", var)
    nd.eq("integer part of z^2 for 1,001 observed / isqrt of it (floor of z)", (zi, isqrt(zi)), (4260, 65))
    nd.rec("Chebyshev bound 1/z^2 (Fraction, numerator/denominator digits)", (len(str(z2.denominator)), len(str(z2.numerator))))
    C = comb(n, k)
    D = 121 ** k
    nd.eq("digits of C(20,000, 1,001) and of 121^1,001", (len(str(C)), len(str(D))), (1724, 2085))
    nd.true("union bound C(20,000, 1,001) / 121^1,001 is below 10^-360", C * 10 ** 360 < D)
    CP = [(W % 77, W % 143) for W in range(1001)]
    trans = sum(1 for b1 in range(77) for b2 in range(143) if all(((x + b1) % 77 - (y + b2) % 143) % 11 == 0 for (x, y) in CP))
    nd.rec("translation pairs x -> x + b1 (Z/77), y -> y + b2 (Z/143): compatible of 11,011", (trans, 77 * 143))
    u77 = [c for c in range(77) if gcd(c, 77) == 1]
    u143 = [c for c in range(143) if gcd(c, 143) == 1]
    scal = sum(1 for c1 in u77 for c2 in u143 if all(((c1 * x) % 77 - (c2 * y) % 143) % 11 == 0 for (x, y) in CP))
    nd.rec("unit scalings: compatible of 60 * 120 pairs", (scal, len(u77) * len(u143)))
    nd.rec("state pairs (a, b): compatible of 11,011", (sum(1 for a in range(77) for b in range(143) if (a - b) % 11 == 0), 77 * 143))
    nd.rec("same-slope slice (a1 = a2 mod 11 fixed): compatible (b1, b2) of 11,011", sum(1 for b1 in range(77) for b2 in range(143) if (b1 - b2) % 11 == 0))
    nd.say("reading: 1,001 reproduces as the compatible count of the 11,011 state pairs, of the 11,011 translation pairs and of any same-slope slice, i.e. as lcm(77, 143) = 1,001;")
    nd.say("as a count among 20,000 uniformly drawn affine pairs it would be about 65 standard deviations above the mean. HYPOTHESIS until the T08b ledger line or the owner's generator is seen.")
    nd.say("repo hits of '20,000 [affine|map] pairs' (from N6.2a): %s; uploads text hits of '20,000 ... pairs' (numbers only, no generator): %s" % (show(FACTS.get("hits20")), show(FACTS.get("uploads20"))))
    if FACTS.get("hits20") == 0:
        return nd.finish("BLOCKED(experiment undefined: no generator for the 20,000 pairs in the repository or the uploads; the T08b ledger is not in scope)")
    nd.say("UNEXPECTED: the pattern has repo hits; the prediction of zero hits failed, this node needs a successor test N6b")
    return nd.finish("FAIL")


# ---------------------------------------------------------------------------------------------------------------
# N6.3a to N6.3d
# ---------------------------------------------------------------------------------------------------------------
def n63a():
    nd = Node("N6.3a", "offline exact-integer batch", "all pairs of full maps for (A,B) in 14 tray pairs up to Z/4 x Z/6 (11,943,936 pairs); D1 vs D2 vs D3 pair by pair")
    plist = [(2, 2), (3, 3), (4, 4), (2, 4), (4, 2), (2, 3), (3, 4), (4, 3), (2, 6), (6, 2), (3, 6), (6, 3), (4, 6), (6, 4)]
    tot_pairs = 0
    for (A, B) in plist:
        R = enum_pairs(A, B)
        tot_pairs += R["n"]
        f_ = closed_form_full(A, B)
        nd.eq("Z/%d x Z/%d (d = %d): pairs, D1, D2, D3, closed form, disagreements" % (A, B, R["d"]), (R["n"], R["d1"], R["d2"], R["d3"], f_, R["dis"]), (R["n"], f_, f_, f_, f_, 0))
    nd.rec("total pairs enumerated over the 14 tray pairs (the (4,6) pass is the one of N6.1)", tot_pairs)
    R46 = enum_pairs(4, 6)
    nd.eq("MUTANT WEAK differs from D3 on exactly 186,624 - 46,656 pairs of Z/4 x Z/6", R46["weak_ne_d3"], 139968)
    nd.rec("MUTANT PW differs from D3 on this many pairs of Z/4 x Z/6", R46["pw_ne_d3"])
    nd.true("MUTANT PW differs from D3", R46["pw_ne_d3"] > 0)
    nd.eq("spot values (6,3): 1,728 of 1,259,712; (2,6): 2,916 of 186,624; (4,4): 256 of 65,536; (2,4): 64 of 1,024; (2,3): 108 of 108",
          [(enum_pairs(6, 3)["d3"], enum_pairs(6, 3)["n"]), (enum_pairs(2, 6)["d3"], enum_pairs(2, 6)["n"]), (enum_pairs(4, 4)["d3"], enum_pairs(4, 4)["n"]),
           (enum_pairs(2, 4)["d3"], enum_pairs(2, 4)["n"]), (enum_pairs(2, 3)["d3"], enum_pairs(2, 3)["n"])],
          [(1728, 1259712), (2916, 186624), (256, 65536), (64, 1024), (108, 108)])
    return nd.finish()


def affine_table(n, a, b):
    return tuple((a * x + b) % n for x in range(n))


def n63b():
    nd = Node("N6.3b", "offline exact-integer batch", "all 100 affine maps of Z/10 x all 225 of Z/15 = 22,500 pairs (d = 5, L = 30)")
    A, B, d, L = 10, 15, 5, 30
    FA = [(a, b, affine_table(A, a, b)) for a in range(A) for b in range(A)]
    GB = [(a, b, affine_table(B, a, b)) for a in range(B) for b in range(B)]
    nd.true("all 100 + 225 maps descend to Z/5", all(descent(t, A, d) is not None for (_, _, t) in FA) and all(descent(t, B, d) is not None for (_, _, t) in GB))
    CP = compat_pairs(A, B)
    PRE = {(W % A, W % B): W for W in range(L)}
    n = c1 = c2 = c3 = dis = 0
    unique_ok = none_ok = 0
    for (a1, b1, f) in FA:
        df = descent(f, A, d)
        for (a2, b2, g) in GB:
            n += 1
            a = df == descent(g, B, d)
            b = all((f[x] - g[y]) % d == 0 for (x, y) in CP)
            c = all((f[W % A], g[W % B]) in PRE for W in range(L))
            c1 += a
            c2 += b
            c3 += c
            if not (a == b == c):
                dis += 1
            Acand = [t for t in range(L) if t % A == a1 and t % B == a2]
            Bcand = [t for t in range(L) if t % A == b1 and t % B == b2]
            if c:
                if len(Acand) == 1 and len(Bcand) == 1 and all(PRE[(f[W % A], g[W % B])] == (Acand[0] * W + Bcand[0]) % L for W in range(L)):
                    unique_ok += 1
            else:
                if not Acand or not Bcand:
                    none_ok += 1
    nd.eq("pairs / D1 / D2 / D3 / disagreements", (n, c1, c2, c3, dis), (22500, 900, 900, 900, 0))
    nd.eq("count equals (AB)^2 / d^2", (A * A * B * B) // (d * d), 900)
    nd.eq("compatible pairs whose joint update is the affine map W -> A W + B with unique A, B in [0,30)", unique_ok, 900)
    nd.eq("other pairs for which no affine (A, B) lifting both maps exists", none_ok, 21600)
    nd.say("-- single-tray step mutants (x + s on one tray, identity on the other), literal D2 and D3 --")
    for (name, ff, gg, nS) in [("(x + s on Z/10, identity on Z/15)", lambda s: tuple((x + s) % A for x in range(A)), lambda s: tuple(range(B)), A),
                               ("(identity on Z/10, y + s on Z/15)", lambda s: tuple(range(A)), lambda s: tuple((y + s) % B for y in range(B)), B)]:
        good = [s for s in range(nS) if all((ff(s)[x] - gg(s)[y]) % d == 0 for (x, y) in CP)]
        good3 = [s for s in range(nS) if all((ff(s)[W % A], gg(s)[W % B]) in PRE for W in range(L))]
        nd.eq("%s preserved shifts by D2 and by D3" % name, (good, good3), (list(range(0, nS, d)), list(range(0, nS, d))))
        nd.eq("MUTANT 'any step is fine (d ignored)' disagrees with the literal verdict on shifts", nS - len(good), nS - nS // d)
    return nd.finish()


def n63c():
    nd = Node("N6.3c", "offline exact-integer batch", "(A,B) in [2,36]^2, all shifts s of the A-shift and of the B-shift (46,550 triples); shared increments on [2,24]^2; mismatched increments on 5 tray pairs")
    famA = [0, 0, 0, 0]
    famB = [0, 0, 0, 0]
    for A in range(2, 37):
        for B in range(2, 37):
            d = gcd(A, B)
            CP = compat_pairs(A, B)
            for s in range(A):
                ok = all(((x + s) % A - y) % d == 0 for (x, y) in CP)
                famA[0] += 1
                famA[1] += (not ok)
                famA[2] += (ok != (s % d == 0))
                famA[3] += ((s == 0) != ok)
            for s in range(B):
                ok = all((x - (y + s) % B) % d == 0 for (x, y) in CP)
                famB[0] += 1
                famB[1] += (not ok)
                famB[2] += (ok != (s % d == 0))
                famB[3] += ((s == 0) != ok)
    nd.eq("A-shift triples / non-compatible / disagreements with 'non-compatible iff s != 0 mod d'", famA[:3], [23275, 6612, 0])
    nd.eq("B-shift triples / non-compatible / disagreements with 'non-compatible iff s != 0 mod d'", famB[:3], [23275, 6612, 0])
    nd.eq("triples in all / non-compatible in all", (famA[0] + famB[0], famA[1] + famB[1]), (46550, 13224))
    nd.eq("MUTANT predicate 'non-compatible iff s != 0' (d ignored): disagreements (A-shift, B-shift, total)", (famA[3], famB[3], famA[3] + famB[3]), (15438, 15438, 30876))
    cases = 0
    bad = 0
    for A in range(2, 25):
        for B in range(2, 25):
            d, Lc = gcd(A, B), lcm(A, B)
            CP = compat_pairs(A, B)
            for s in range(Lc):
                cases += 1
                if not all(((x + s) % A - (y + s) % B) % d == 0 for (x, y) in CP):
                    bad += 1
    nd.eq("shared increments on [2,24]^2: cases / not compatible", (cases, bad), (cases, 0))
    for (A, B, want) in [(4, 6, 12), (10, 15, 30), (6, 9, 18), (12, 18, 36), (77, 143, 1001)]:
        d = gcd(A, B)
        CP = compat_pairs(A, B)
        comp = 0
        wrong = 0
        for s in range(A):
            for s2 in range(B):
                ok = all(((x + s) % A - (y + s2) % B) % d == 0 for (x, y) in CP)
                comp += ok
                wrong += (ok != ((s - s2) % d == 0))
        nd.eq("mismatched increments (s on %d, s' on %d): compatible (A*B/d) / disagreements with s = s' mod d" % (A, B), (comp, wrong), (want, 0))
    return nd.finish()


def n63d():
    nd = Node("N6.3d", "offline exact-integer batch", "all affine map triples on the tray triples (4,6,10), (6,10,15), (4,6,9)")
    for trays, want_joint, want_p12, want_total in [((4, 6, 10), 3600, 14400, 57600), ((6, 10, 15), 900, 202500, 810000), ((4, 6, 9), 1296, 11664, 46656)]:
        L = lcm(*trays)
        gs = {(0, 1): gcd(trays[0], trays[1]), (0, 2): gcd(trays[0], trays[2]), (1, 2): gcd(trays[1], trays[2])}
        res = {tuple(W % n for n in trays) for W in range(L)}
        Ws = [tuple(W % n for n in trays) for W in range(L)]
        maps = [[affine_table(n, a, b) for a in range(n) for b in range(n)] for n in trays]
        D = []
        for i, mm in enumerate(maps):
            D.append([{(i, j): descent(t, trays[i], gs[tuple(sorted((i, j)))]) for j in range(3) if j != i} for t in mm])
        total = joint = pairall = p12 = dis = 0
        for i0, f0 in enumerate(maps[0]):
            for i1, f1 in enumerate(maps[1]):
                ok01 = D[0][i0][(0, 1)] is not None and D[0][i0][(0, 1)] == D[1][i1][(1, 0)]
                for i2, f2 in enumerate(maps[2]):
                    total += 1
                    ok02 = D[0][i0][(0, 2)] is not None and D[0][i0][(0, 2)] == D[2][i2][(2, 0)]
                    ok12 = D[1][i1][(1, 2)] is not None and D[1][i1][(1, 2)] == D[2][i2][(2, 1)]
                    dp = ok01 and ok02 and ok12
                    d3 = True
                    for w in Ws:
                        if (f0[w[0]], f1[w[1]], f2[w[2]]) not in res:
                            d3 = False
                            break
                    joint += d3
                    pairall += dp
                    p12 += ok01
                    if d3 != dp:
                        dis += 1
        nd.eq("trays %s (lcm %d): triples, joint updates (D3k), all-pairs agreement, disagreements" % (trays, L), (total, joint, pairall, dis), (want_total, want_joint, want_joint, 0))
        nd.eq("MUTANT check only the pair (1,2): admitted / wrongly admitted", (p12, p12 - joint), (want_p12, want_p12 - want_joint))
    return nd.finish()


# ---------------------------------------------------------------------------------------------------------------
# N6.4: the six trays {35, 55, 77, 260, 385, 819}
# ---------------------------------------------------------------------------------------------------------------
T6 = (35, 55, 77, 260, 385, 819)
G6 = [[gcd(a, b) for b in T6] for a in T6]
L6 = lcm(*T6)


def factor(n):
    f = {}
    p = 2
    while p * p <= n:
        while n % p == 0:
            f[p] = f.get(p, 0) + 1
            n //= p
        p += 1
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f


def lanes_of_int(g):
    return [p for p in S6 if g % p == 0]


def n64a():
    nd = Node("N6.4a", "offline exact-integer batch", "the six trays {35, 55, 77, 260, 385, 819}")
    nd.eq("lcm by math.lcm (stated 180,180)", L6, 180180)
    t = 1
    while any(t % a for a in T6):
        t += 1
    nd.eq("smallest t >= 1 divisible by every tray, found by scanning", t, 180180)
    nd.eq("prime factorization of 180,180 / 180,180 = 6 * 30,030", (factor(180180), 180180 == 6 * 30030), ({2: 2, 3: 2, 5: 1, 7: 1, 11: 1, 13: 1}, True))
    allp = sorted({p for a in T6 for p in factor(a)})
    nd.eq("primes dividing some tray equal S6", allp, list(S6))
    nd.say("gcd table (tray pair: gcd, S6 lanes of the gcd):")
    for i in range(6):
        for j in range(i + 1, 6):
            nd.say("   (%d, %d): g = %d, lanes %s" % (T6[i], T6[j], G6[i][j], lanes_of_int(G6[i][j])))
    pr = 1
    for a in T6:
        pr *= a
    nd.eq("product of the six trays / product divided by lcm (remainder)", (pr, pr // L6, pr % L6), (12151767127500, 67442375, 0))
    return nd.finish()


def n64b():
    nd = Node("N6.4b", "offline exact-integer batch", "git grep -l (read only) for the five named functions and neighbours; uploads text count")
    names = ["synchronize_shell_barrier", "heal_shared_factor_phase_slip", "OnlineTopologyGuard", "check_sparse_labeled_lumpability", "SparseCollisionWitness",
             "quotient_transition_exists_iff", "nnp_arrow"]
    docs = load_uploads()
    total_files = 0
    for nm in names:
        rc, out, _ = git("grep", "-l", "-I", "-F", nm)
        fl = [l for l in out.splitlines() if l]
        total_files += len(fl)
        up = {fn[:8]: len(re.findall(re.escape(nm), t)) for fn, t in docs.items() if nm in t}
        nd.rec("%s: repo files / uploads (file prefix: count)" % nm, (len(fl), up))
    nd.eq("repo files that contain any of the names", total_files, 0)
    if total_files == 0:
        return nd.finish("BLOCKED(source not in repo: the five named functions and nnp_arrow_scale.py are not in this repository; the natural claims are tested in N6.4c, N6.4d, N6.4e and N6.5)")
    return nd.finish("FAIL")


def locked_py(t, G=G6):
    n = len(t)
    return all((t[i] - t[j]) % G[i][j] == 0 for i in range(n) for j in range(i + 1, n))


def locked_np(arr, G=G6):
    n = arr.shape[1]
    ok = np.ones(arr.shape[0], dtype=bool)
    for i in range(n):
        for j in range(i + 1, n):
            ok &= ((arr[:, i] - arr[:, j]) % G[i][j] == 0)
    return ok


def n64c():
    nd = Node("N6.4c", "offline exact-integer batch", "depth-first enumeration of pairwise-locked 6-tuples; CRT image of Z/180,180; joint-step orbits; 1,081,080 single-tray steps")
    parts = None
    counts = []
    for k, a in enumerate(T6):
        if k == 0:
            parts = np.arange(a, dtype=np.int64).reshape(-1, 1)
        else:
            new = []
            for r in range(a):
                mask = np.ones(parts.shape[0], dtype=bool)
                for j in range(k):
                    mask &= ((parts[:, j] - r) % G6[j][k] == 0)
                sel = parts[mask]
                if sel.shape[0]:
                    new.append(np.concatenate([sel, np.full((sel.shape[0], 1), r, dtype=np.int64)], axis=1))
            parts = np.concatenate(new, axis=0)
        counts.append(int(parts.shape[0]))
    nd.eq("partial locked counts after 1..6 trays", counts, [35, 385, 385, 20020, 20020, 180180])
    nd.eq("final locked count equals lcm", counts[-1], L6)
    lockedset = set(map(tuple, parts.tolist()))
    img = [tuple(W % a for a in T6) for W in range(L6)]
    nd.eq("CRT image: distinct tuples / equals the locked set", (len(set(img)), set(img) == lockedset), (180180, True))
    nd.eq("W = 180,180 gives the tuple of W = 0", tuple(L6 % a for a in T6), tuple(0 for a in T6))
    # joint step orbit from the zero tuple
    cur = tuple(0 for a in T6)
    seen = [cur]
    n = 0
    while True:
        cur = tuple((s + 1) % a for s, a in zip(cur, T6))
        n += 1
        if cur == seen[0] or n > L6 + 5:
            break
        seen.append(cur)
    nd.eq("joint step from the zero tuple: first return / distinct states / all locked / equals locked set", (n, len(set(seen)), all(locked_py(t) for t in seen), set(seen) == lockedset), (180180, 180180, True, True))
    cur = (1, 0, 0, 0, 0, 0)
    seen2 = [cur]
    n2 = 0
    while True:
        cur = tuple((s + 1) % a for s, a in zip(cur, T6))
        n2 += 1
        if cur == seen2[0] or n2 > L6 + 5:
            break
        seen2.append(cur)
    nd.eq("unlocked start (1,0,0,0,0,0): first return / distinct states / locked states among them", (n2, len(set(seen2)), sum(1 for t in seen2 if locked_py(t))), (180180, 180180, 0))
    SW = np.stack([np.arange(L6, dtype=np.int64) % a for a in T6], axis=1)
    nd.true("array of CRT-image tuples is entirely locked", bool(locked_np(SW).all()))
    still = 0
    for i, a in enumerate(T6):
        S2 = SW.copy()
        S2[:, i] = (S2[:, i] + 1) % a
        still += int(np.count_nonzero(locked_np(S2)))
    nd.eq("single-tray +1 steps (6 trays x 180,180 locked states = 1,081,080): still locked afterwards", (6 * L6, still), (1081080, 0))
    flagged = np.zeros(L6, dtype=bool)
    for i in range(6):
        for j in range(i + 1, 6):
            flagged |= ((SW[:, i] - SW[:, j]) % lcm(T6[i], T6[j]) != 0)
    nd.eq("MUTANT lock modulus lcm(a_i, a_j) instead of gcd: admitted valid states / rejected valid states", (L6 - int(np.count_nonzero(flagged)), int(np.count_nonzero(flagged))), (35, 180145))
    nd.true("MUTANT admits 35, which differs from 180,180", L6 - int(np.count_nonzero(flagged)) != L6)
    return nd.finish()


def pred_detect(i, delta, G=G6, n=6):
    return any(delta % G[i][j] != 0 for j in range(n) if j != i)


def n64d():
    nd = Node("N6.4d", "offline exact-integer batch", "6 trays, all slips delta in [1, a_i), all 180,180 locked bases: 292,792,500 slip cases (numpy int64), pure-Python cross-check on 1,001 bases")
    N = L6
    SW = np.stack([np.arange(N, dtype=np.int64) % a for a in T6], axis=1)
    SM = np.arange(N, dtype=np.int64) % 30030
    idx = np.arange(0, N, 180)
    nd.eq("bases in the cross-check subset W = 0, 180, ..., 180,000", int(idx.shape[0]), 1001)
    cases = sum(a - 1 for a in T6) * N
    nd.eq("slip cases: sum of (a_i - 1) times 180,180", cases, 292792500)
    Gs = [int(np.lcm.reduce([G6[i][j] for j in range(6) if j != i])) for i in range(6)]
    nd.eq("G_i = lcm over partners of gcd(a_i, a_j)", Gs, [35, 55, 77, 65, 385, 91])
    mism = 0
    det_total = [0] * 6
    undet = [[] for _ in range(6)]
    sub_store = {}
    mism_none = mism_first = 0
    mism7 = 0
    und7 = [0] * 6
    for i, a in enumerate(T6):
        j0 = next(j for j in range(6) if j != i and G6[i][j] > 1)
        gM = gcd(a, 30030)
        for delta in range(1, a):
            sp = (SW[:, i] + delta) % a
            det = np.zeros(N, dtype=bool)
            for j in range(6):
                if j == i:
                    continue
                det |= (((sp - SW[:, j]) % G6[i][j]) != 0)
            pr = pred_detect(i, delta)
            cnt = int(np.count_nonzero(det))
            mism += int(np.count_nonzero(det != pr))
            det_total[i] += cnt
            if cnt != N:
                undet[i].append(delta)
            sub_store[(i, delta)] = det[idx].copy()
            mism_none += (N if pr else 0)
            d1 = (((sp - SW[:, j0]) % G6[i][j0]) != 0)
            mism_first += int(np.count_nonzero(d1 != pr))
            det7 = det | (((sp - SM) % gM) != 0)
            pr7 = pr or (delta % gM != 0)
            mism7 += int(np.count_nonzero(det7 != pr7))
            und7[i] += N - int(np.count_nonzero(det7))
    nd.eq("mismatches between the computed detection and the predicate 'exists partner with delta != 0 mod gcd' over all 292,792,500 cases", mism, 0)
    nd.eq("detected slips in all / undetected in all", (sum(det_total), cases - sum(det_total)), (290810520, 1981980))
    nd.eq("undetected delta values per tray (35, 55, 77, 260, 385, 819)", undet, [[], [], [], [65, 130, 195], [], list(range(91, 819, 91))])
    nd.eq("undetected cases tray 260 / tray 819", (len(undet[3]) * N, len(undet[5]) * N), (540540, 1441440))
    nd.eq("detected cases per tray", det_total, [34 * N, 54 * N, 76 * N, 256 * N, 384 * N, 810 * N])
    # cross-check in pure python on the subset
    sub_bad = 0
    for k, W in enumerate(range(0, N, 180)):
        s = [W % a for a in T6]
        for i, a in enumerate(T6):
            for delta in range(1, a):
                dp = any((((s[i] + delta) % a) - s[j]) % G6[i][j] != 0 for j in range(6) if j != i)
                if dp != bool(sub_store[(i, delta)][k]):
                    sub_bad += 1
    nd.eq("pure-Python vs numpy differences on the 1,001-base subset (1,625 * 1,001 cases)", (sub_bad, 1625 * 1001), (0, 1626625))
    nd.eq("false alarms on the unslipped locked states", int(np.count_nonzero(~locked_np(SW))), 0)
    nd.say("-- mutants --")
    nd.eq("MUTANT no locks: mismatches with the predicate (equals the detected cases)", mism_none, 290810520)
    nd.rec("MUTANT first partner with gcd > 1 only: mismatches with the predicate", mism_first)
    nd.true("MUTANT first-partner-only mismatches the predicate", mism_first > 0)
    flag = np.zeros(N, dtype=bool)
    for i in range(6):
        for j in range(i + 1, 6):
            flag |= ((SW[:, i] - SW[:, j]) % lcm(T6[i], T6[j]) != 0)
    nd.rec("MUTANT lock modulus lcm: false alarms on unslipped locked states", int(np.count_nonzero(flag)))
    nd.say("-- variant with the primary tray M = 30,030 as one more partner (bases W, s_M = W mod 30,030) --")
    nd.eq("variant: mismatches with its predicate (exists partner incl. M with delta != 0 mod gcd)", mism7, 0)
    nd.eq("variant: undetected cases in all / detected in all", (sum(und7), cases - sum(und7)), (540540, 292251960))
    nd.rec("variant: undetected cases per tray", und7)
    nd.say("reading: the undetected slips are the multiples of G_i; they move only the 2^2 part of tray 260 and the 3^2 part of tray 819 (no partner holds a lock on the second power).")
    FACTS["det_total"] = det_total
    return nd.finish()


def n64e():
    nd = Node("N6.4e", "offline exact-integer batch", "6 trays, all 180,180 locked bases, candidate sets C = {c in Z/a_i : tuple with s_i replaced by c is locked} by testing every c")
    N = L6
    SW = np.stack([np.arange(N, dtype=np.int64) % a for a in T6], axis=1)
    sizes = []
    restored = []
    cons = []
    sub_bad = 0
    for i, a in enumerate(T6):
        cnt = np.zeros(N, dtype=np.int64)
        first = np.full(N, -1, dtype=np.int64)
        true_in = np.zeros(N, dtype=bool)
        for c in range(a):
            ok = np.ones(N, dtype=bool)
            for j in range(6):
                if j == i:
                    continue
                ok &= ((c - SW[:, j]) % G6[i][j] == 0)
            cnt += ok
            nf = ok & (first < 0)
            first[nf] = c
            true_in |= ok & (SW[:, i] == c)
        u = np.unique(cnt)
        sizes.append(sorted(int(v) for v in u))
        restored.append(int(np.count_nonzero(first == SW[:, i])))
        cons.append(int(np.sum(a - cnt)))
        if not bool(true_in.all()):
            sub_bad += 1
        # pure-python check on the 1,001-base subset
        for W in range(0, N, 180):
            s = [W % x for x in T6]
            C = [c for c in range(a) if all((c - s[j]) % G6[i][j] == 0 for j in range(6) if j != i)]
            if len(C) != int(cnt[W]) or s[i] not in C:
                sub_bad += 1
    nd.eq("|C| over all bases per tray (a_i / G_i)", sizes, [[1], [1], [1], [4], [1], [9]])
    nd.eq("true value inside C on every base / pure-Python differences on the subset (counted together)", sub_bad, 0)
    nd.eq("smallest-candidate rule restores the true value: bases per tray", restored, [180180, 180180, 180180, 45045, 180180, 20020])
    det = FACTS.get("det_total")
    nd.eq("sum over bases of (a_i - |C|) per tray", cons, [34 * N, 54 * N, 76 * N, 256 * N, 384 * N, 810 * N])
    nd.eq("consistency: equals the detected slips per tray of N6.4d", cons, det)
    nd.eq("46,126,080 = 256 * 180,180 (tray 260) and 145,945,800 = 810 * 180,180 (tray 819)", (cons[3], cons[5]), (46126080, 145945800))
    single = []
    for i, a in enumerate(T6):
        jmax = max((j for j in range(6) if j != i), key=lambda j: (G6[i][j], -j))
        s0 = [0 % x for x in T6]
        C1 = [c for c in range(a) if (c - s0[jmax]) % G6[i][jmax] == 0]
        single.append(len(C1))
    nd.rec("MUTANT heal with the single partner of largest gcd: |C'| per tray", single)
    nd.true("MUTANT single-partner heal is ambiguous (|C'| > 1) for tray 385, where the full lock set gives 1", single[4] > 1 and sizes[4] == [1])
    return nd.finish()


# ---------------------------------------------------------------------------------------------------------------
# N6.5: lumpability and cadence typing
# ---------------------------------------------------------------------------------------------------------------
def lump_test(fl, gl):
    """Literal block test of the product map on the partition (x mod 2, y mod 2) of Z/4 x Z/6. Returns (lumpable, diagonal blocks to diagonal)."""
    labs = []
    for t in range(2):
        for u in range(2):
            l0 = None
            for x in range(t, 4, 2):
                for y in range(u, 6, 2):
                    lab = (fl[x], gl[y])
                    if l0 is None:
                        l0 = lab
                    elif lab != l0:
                        return False, False
            labs.append(l0)
    return True, (labs[0][0] == labs[0][1] and labs[3][0] == labs[3][1])


def n65():
    nd = Node("N6.5", "offline exact-integer batch", "all 1,332 states of the (36, 37) chart; partitions by r, a, q, r mod m, a mod m; all 11,943,936 map pairs of Z/4 x Z/6 for the Update Law link")
    states = [(r, a) for r in range(36) for a in range(37)]

    def U(s):
        return ((s[0] + 1) % 36, (s[1] + 1) % 37)

    def q(s):
        return (s[0] - s[1]) % 37
    cur = (0, 0)
    n = 0
    walked = [(0, 0)]
    while True:
        cur = U(cur)
        n += 1
        if cur == (0, 0):
            break
        walked.append(cur)
    nd.eq("U from (0,0): first return / distinct states (a single cycle)", (n, len(set(walked))), (1332, 1332))
    nd.true("q(U(s)) = (q(s) + [r = 35]) mod 37 and r(U(s)) = (r + 1) mod 36 for all 1,332 states", all(q(U(s)) == (q(s) + (1 if s[0] == 35 else 0)) % 37 and U(s)[0] == (s[0] + 1) % 36 for s in states))

    def witnesses(label):
        cl = defaultdict(Counter)
        for s in states:
            cl[label(s)][label(U(s))] += 1
        w = 0
        for lab, cnt in cl.items():
            tot = sum(cnt.values())
            w += (tot * tot - sum(v * v for v in cnt.values())) // 2
        return w
    nd.eq("witness pairs for the partition by r / by a", (witnesses(lambda s: s[0]), witnesses(lambda s: s[1])), (0, 0))
    wq = witnesses(q)
    nd.eq("witness pairs for q at unit cadence (35 per q class * 37 classes)", wq, 1295)
    nd.true("the source's pair (0,0), (35,35): equal q, successors (1,1) and (0,36 mod 37) have q = 0 and q = 1", q((0, 0)) == q((35, 35)) == 0 and q(U((0, 0))) == 0 and q(U((35, 35))) == 1)
    nd.eq("MUTANT 'q alone predicts the next q at unit cadence' is refused by its witnesses", wq > 0, True)
    lum_r = [m for m in range(1, 37) if witnesses(lambda s, m=m: s[0] % m) == 0]
    lum_a = [m for m in range(1, 38) if witnesses(lambda s, m=m: s[1] % m) == 0]
    nd.eq("r mod m lumpable exactly for m dividing 36 (count in [1,36])", (lum_r, len(lum_r)), ([m for m in range(1, 37) if 36 % m == 0], 9))
    nd.eq("a mod m lumpable exactly for m dividing 37 (count in [1,37])", (lum_a, len(lum_a)), ([1, 37], 2))
    nd.eq("MUTANT r mod 5 (5 does not divide 36) is refused", witnesses(lambda s: s[0] % 5) > 0, True)
    ok_cs = True
    for a in range(37):
        s = (0, a)
        for _ in range(36):
            s = U(s)
        ok_cs = ok_cs and s == (0, (a - 1) % 37) and (q(s) - q((0, a))) % 37 == 1
    nd.true("closed-shell cadence: U^36(0, a) = (0, a - 1) and q advances by +1, for all 37 values of a", ok_cs)
    nd.eq("q is injective on the r = 0 slice (37 values)", len({q((0, a)) for a in range(37)}), 37)
    changes = sum(1 for s in walked if q(U(s)) != q(s))
    nd.eq("q changes along the 1,332-cycle exactly at the r = 35 -> 0 steps", changes, 37)
    # link to the Update Law on Z/4 x Z/6 (literal block test, all pairs)
    FA, GB = maps_table(4), maps_table(6)
    GL = [[v % 2 for v in g] for g in GB]
    lump = lump_diag = 0
    total = 0
    for f in FA:
        fl = [v % 2 for v in f]
        for gl in GL:
            total += 1
            a, b = lump_test(fl, gl)
            lump += a
            lump_diag += (a and b)
    nd.eq("pairs, lumpable for the (x mod 2, y mod 2) partition, lumpable with diagonal blocks to diagonal blocks", (total, lump, lump_diag), (11943936, 186624, 46656))
    nd.eq("lumpable but not preserving", lump - lump_diag, 139968)
    fstep = [v % 2 for v in tuple((x + 1) % 4 for x in range(4))]
    gid = [v % 2 for v in range(6)]
    nd.eq("single-tray step (x + 1 on Z/4, identity on Z/6): (lumpable, diagonal preserved)", lump_test(fstep, gid), (True, False))
    return nd.finish()


# ---------------------------------------------------------------------------------------------------------------
# N6.6: the Update Law on the unchanged contract module (CRAM run)
# ---------------------------------------------------------------------------------------------------------------
BASES = [-100000, 0, 12345, 450900449, 450900450, 10 ** 12, -10 ** 12]
X0S = [-10 ** 12, -450900450, -450900449, -100000, -30031, -30030, -12345, -1, 0, 1, 7, 12345, 30029, 30030, 30031, 450900449, 450900450, 901830930, 10 ** 12]
VS = [-901830930, -30031, -30030, -1, 0, 1, 2, 7, 11, 13, 17, 30029, 30030, 30031, 450900450, 901830930, 10 ** 12 + 17]


def verdict(C, st):
    try:
        st.admit()
        return "ADMIT", ""
    except C.ContractViolation as e:
        s = str(e)
        for tag, name in (("(O8)", "O8"), ("(T05)", "T05"), ("(T03f)", "T03f")):
            if tag in s:
                return name, s
        return "OTHER", s


def replica(C, st, t05=True, t03f=True):
    """A copy of the contract's admit control flow with switches for the two guards (verdict tag only)."""
    M = C.M
    tag = (st.source, st.event)
    every = list(st.lanes.values()) + [st.g, st.adj, st.low] + list(st.sis.values()) + list(st.star)
    if any((r.source, r.event) != tag for r in every):
        return "O8"
    if t05:
        for p in C.S6:
            if st.g.val % p != st.lanes[p].val:
                return "T05"
    views = list(st.sis.values()) + [st.lanes[p] for p in st.cfg.extension] + [st.low, *st.star[2:]]
    if t05:
        for s in views:
            d = gcd(M, s.mod)
            if (s.val - st.g.val) % d:
                return "T05"
        for i in range(len(views)):
            for j in range(i + 1, len(views)):
                d = gcd(views[i].mod, views[j].mod)
                if (views[i].val - views[j].val) % d:
                    return "T05"
        for r in (st.g, st.adj) if st.star else ():
            if st.star[0].val % r.mod != r.val:
                return "T05"
    if t03f:
        G, A = st.pair()
        kappa = C._signed((G.val - A.val) % G.mod, G.mod)
        for r in views:
            if (r.val - A.val - A.mod * kappa) % r.mod:
                return "T03f"
    return "ADMIT"


def Lstate(C, st, a):
    parts = [gcd(C.M, a)] + [gcd(a, b) for b in st.cfg.sisters if b != a] + [gcd(a, st.low.mod)] + [gcd(a, s.mod) for s in st.star[2:]]
    return lcm(*parts)


def predict(a, v, L):
    if v % L:
        return "T05"
    if v % a:
        return "T03f"
    return "ADMIT"


def map_state(C, st, c, b):
    f = lambda r: C.Reading(r.mod, c * r.val + b, r.source, r.event)
    return st.but(lanes={p: f(r) for p, r in st.lanes.items()}, g=f(st.g), adj=f(st.adj), low=f(st.low),
                  sis={a: f(r) for a, r in st.sis.items()}, star=tuple(f(r) for r in st.star))


def n66(ctx):
    nd = Node("N6.6", "CRAM run: corrected contract module, unchanged", "STD (260,365,584,819,242) and PAIR (77,143,260,819); 7 base states; v in [1,a) for every sister; shared steps 19 x 17; shared affine maps; heterogeneous maps")
    expect_tot = {"STD": ((2252, 13), (15764, 91), 15855), "PAIR": ((1292, 3), (9044, 21), 9065)}
    expect_per = {"STD": {260: (259, 0), 365: (364, 0), 584: (582, 1), 819: (816, 2), 242: (231, 10)},
                  "PAIR": {77: (76, 0), 143: (142, 0), 260: (258, 1), 819: (816, 2)}}
    for name in ("STD", "PAIR"):
        C, cfg = ctx[name]
        nd.say("---- configuration %s: sisters %s ----" % (name, show(cfg.sisters)))
        for a in cfg.sisters:
            d = gcd(C.M, a)
            nd.say("   sister %d: d = gcd(M, a) = %d lanes %s ; lock modulus L_a at the unlifted states = %d lanes %s" %
                   (a, d, lanes_of_int(d), Lstate(C, C.State.ingest(cfg, 0, "n6", 0), a), lanes_of_int(Lstate(C, C.State.ingest(cfg, 0, "n6", 0), a))))
        # (a) shared steps
        bad = 0
        first = []
        ncomb = 0
        for x0 in X0S:
            for v in VS:
                ncomb += 1
                try:
                    st = C.State.ingest(cfg, x0, "n6", 0).step_add(v, 1)
                    if st.boundary_X() != x0 + v:
                        bad += 1
                        first.append((x0, v, "X mismatch"))
                except Exception as e:
                    bad += 1
                    first.append((x0, v, repr(e)[:80]))
        nd.eq("%s shared step_add: combinations / failures (admitted and boundary_X = x0 + v)" % name, (ncomb, bad), (323, 0))
        if first:
            nd.say("   first failures: %s" % show(first[:3]))
        # (b) displacement sweep with replicas
        tab = defaultdict(Counter)
        pred_bad = rep_bad = ncase = 0
        guard = {"both_off": Counter(), "t05_off": Counter(), "t03f_off": Counter()}
        admitted_ctl = 0
        ctl_n = 0
        for x in BASES:
            base = C.State.ingest(cfg, x, "n6", 0)
            for a in cfg.sisters:
                L = Lstate(C, base, a)
                for v in range(1, a):
                    st = base.but(sis={**base.sis, a: C.Reading(a, x + v, "n6", 0)})
                    real, _ = verdict(C, st)
                    ncase += 1
                    tab[a][real] += 1
                    if real != predict(a, v, L):
                        pred_bad += 1
                    if replica(C, st, True, True) != real:
                        rep_bad += 1
                    guard["both_off"][replica(C, st, False, False)] += 1
                    guard["t05_off"][replica(C, st, False, True)] += 1
                    guard["t03f_off"][replica(C, st, True, False)] += 1
                for v in (0, a, 2 * a, -a):
                    ctl_n += 1
                    st = base.but(sis={**base.sis, a: C.Reading(a, x + v, "n6", 0)})
                    admitted_ctl += (verdict(C, st)[0] == "ADMIT")
        want_cases = expect_tot[name][2]
        nd.eq("%s displacement cases (7 bases x sum of (a - 1))" % name, ncase, want_cases)
        nd.eq("%s verdicts: case-by-case disagreements with the prediction (T05 iff v != 0 mod L_a, else T03f)" % name, pred_bad, 0)
        nd.eq("%s replica of admit (both guards on) vs the real admit: disagreements" % name, rep_bad, 0)
        t05 = sum(tab[a]["T05"] for a in cfg.sisters)
        t03 = sum(tab[a]["T03f"] for a in cfg.sisters)
        nd.eq("%s refused by T05 / by T03f / admitted (7 bases)" % name, (t05, t03, sum(tab[a]["ADMIT"] for a in cfg.sisters)), (expect_tot[name][1][0], expect_tot[name][1][1], 0))
        for a in cfg.sisters:
            nd.eq("   %s sister %d per base (T05, T03f): over 7 bases / 7" % (name, a), (tab[a]["T05"], tab[a]["T03f"]), (7 * expect_per[name][a][0], 7 * expect_per[name][a][1]))
        nd.eq("%s expected-admitted control: v in {0, a, 2a, -a} admitted" % name, (admitted_ctl, ctl_n), (ctl_n, ctl_n))
        nd.eq("%s guard removed (both T05 and T03f off): admitted / displaced cases" % name, (guard["both_off"]["ADMIT"], ncase), (ncase, ncase))
        nd.eq("%s T05 off, T03f on: refused by T03f / admitted" % name, (guard["t05_off"]["T03f"], guard["t05_off"]["ADMIT"]), (ncase, 0))
        nd.eq("%s T03f off, T05 on: admitted (v = 0 mod L_a) / refused by T05" % name, (guard["t03f_off"]["ADMIT"], guard["t03f_off"]["T05"]), (expect_tot[name][1][1], expect_tot[name][1][0]))
        # (d) shared affine map and heterogeneous maps
        bad = n = 0
        for x0 in range(-50, 51):
            base = C.State.ingest(cfg, x0, "n6", 0)
            for c in range(-6, 7):
                for b in range(-20, 21):
                    n += 1
                    st = map_state(C, base, c, b)
                    v, _ = verdict(C, st)
                    if v != "ADMIT" or st.boundary_X() != c * x0 + b:
                        bad += 1
        nd.eq("%s shared affine map (c, b) on every tray: states / failures" % name, (n, bad), (53833, 0))
        het_n = het_bad = 0
        het_cnt = Counter()
        for a in cfg.sisters:
            d = gcd(C.M, a)
            L0 = Lstate(C, C.State.ingest(cfg, 0, "n6", 0), a)
            dv = sorted({v % a for v in (0, 1, 2, 3, 5, 7, 11, 13, d, L0, a - 1)})
            for x0 in range(-50, 51):
                base = C.State.ingest(cfg, x0, "n6", 0)
                mapped = map_state(C, base, 3, 5)
                pre = x0 % a
                for dc in dv:
                    for db in dv:
                        r_ = C.Reading(a, (3 + dc) * pre + (5 + db), "n6", 0)
                        st = mapped.but(sis={**mapped.sis, a: r_})
                        e = (dc * x0 + db) % a
                        want = "ADMIT" if e == 0 else ("T05" if e % L0 else "T03f")
                        got, _ = verdict(C, st)
                        het_n += 1
                        het_cnt[got] += 1
                        if got != want:
                            het_bad += 1
        nd.eq("%s heterogeneous affine map on one sister: cases / disagreements with the formula" % name, (het_n, het_bad), (het_n, 0))
        nd.rec("%s heterogeneous grid verdict totals" % name, dict(het_cnt))
    # (e) the 77/143 example
    C, cfg = ctx["PAIR"]
    st0 = C.State.ingest(cfg, 0, "n6", 0)
    moved = st0.step_add(1, 0)
    nd.eq("PAIR x = 0: shared +1 step admitted, readings on trays (77, 143)", (moved.sis[77].val, moved.sis[143].val), (1, 1))
    m77 = moved.but(sis={**moved.sis, 143: st0.sis[143]})
    m143 = moved.but(sis={**moved.sis, 77: st0.sis[77]})
    v77, t77 = verdict(C, m77)
    v143, t143 = verdict(C, m143)
    nd.eq("PAIR +1 on tray 77 alone: readings (77, 143) / verdict", ((m77.sis[77].val, m77.sis[143].val), v77), ((1, 0), "T05"))
    nd.eq("PAIR +1 on tray 143 alone: readings (77, 143) / verdict", ((m143.sis[77].val, m143.sis[143].val), v143), ((0, 1), "T05"))
    nd.say("   gate text (77 alone): " + t77)
    nd.say("   gate text (143 alone): " + t143)
    return nd.finish()


# ---------------------------------------------------------------------------------------------------------------
def main():
    t00 = time.monotonic_ns()
    ctx = {}
    print("N6 run: part 'CRAM run' = contract preflight and N6.6; every other node is an 'offline exact-integer batch' part (not a CRAM run).")
    ctx["STD"] = PF.preflight("N6 STD config (sisters 260, 365, 584, 819, 242)", sisters=(260, 365, 584, 819, 242))
    ctx["PAIR"] = PF.preflight("N6 PAIR config (sisters 77, 143, 260, 819)", sisters=(77, 143, 260, 819))
    sys.stdout.flush()
    nodes = [("N6.1", n61), ("N6.2a", n62a), ("N6.2b", n62b), ("N6.2c", n62c), ("N6.2d", n62d), ("N6.3a", n63a), ("N6.3b", n63b), ("N6.3c", n63c), ("N6.3d", n63d),
             ("N6.4a", n64a), ("N6.4b", n64b), ("N6.4c", n64c), ("N6.4d", n64d), ("N6.4e", n64e), ("N6.5", n65), ("N6.6", lambda: n66(ctx))]
    for nid, fn in nodes:
        try:
            fn()
        except Exception as e:
            print("EXCEPTION in %s: %r" % (nid, e))
            traceback.print_exc(file=sys.stdout)
            print("RESULT %s FAIL" % nid)
            RESULTS.append((nid, "FAIL"))
        sys.stdout.flush()
    print("\n== SUMMARY ==")
    for nid, st in RESULTS:
        print("  %-7s %s" % (nid, st))
    print("total elapsed_ms %s" % show((time.monotonic_ns() - t00) // 10 ** 6))
    return 1 if any(st == "FAIL" for _, st in RESULTS) else 0


if __name__ == "__main__":
    sys.exit(main())
