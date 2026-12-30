"""N7 run.py -- CRAM run (see prereg.md, registered before any result). Phase 7: fifth operator (transduction) across lanes, rungs, trays.

Loads S6, M = 30,030 and the sisters through the corrected contract module (AGENTS.md reference module) by way of cram_preflight.py:
preflight() prints the setup and runs the four controls T05, T08b, O8, T03f before any data, for every named configuration; run_controls
is run again for every per-target repair configuration. Exact integers only: no floats, no random module (integer LCG), no mixed-radix
reconstruction, no stored K / epoch, no X += step accumulation (the oracle x is always a loop index or a written integer).
Two processes at most: the main process and one worker, tasks split deterministically. Nothing is capped silently: every window prints
its range, its count and its share of the claimed total.
Development switches (never set in the registered run): N7_QUICK=1 shrinks every window; N7_ONLY=a,b runs the named tasks only.
"""
import os, re, subprocess, sys, time
sys.dont_write_bytecode = True
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as CP
import multiprocessing as mp
from math import gcd, lcm, prod

QUICK = os.environ.get("N7_QUICK") == "1"
ONLY = [s for s in os.environ.get("N7_ONLY", "").split(",") if s]
S = "/tmp/claude-0/s/331309591101/scratchpad"
HERE = S + "/tests/N7"
REPLAY = S + "/replay/repo"
REPO = "/home/user/Theory-of-the-One"
COMMIT = "4f1ea6198712233ea602472cf4925887bbb9adc7"
UPLOADS = S + "/uploads_txt"
PROG = HERE + "/_progress.txt"


def now_ms():
    return time.monotonic_ns() // 10 ** 6


def prog(msg):
    with open(PROG, "a") as f:
        f.write("%d pid=%d %s\n" % (now_ms(), os.getpid(), msg))


def Q(full, small):
    return small if QUICK else full


def pct(n, t):
    v = n * 10 ** 6 // t
    return "%d.%04d%%" % (v // 10 ** 4, v % 10 ** 4)


def factor(n):
    f = {}
    p = 2
    while p * p <= n:
        while n % p == 0:
            f[p] = f.get(p, 0) + 1
            n //= p
        p += 1 if p == 2 else 2
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f


class LCG:
    """s <- (6364136223846793005*s + 1442695040888963407) mod 2^64, output s >> 16 (48-bit integers)."""
    def __init__(self, seed):
        self.s = seed % (1 << 64)

    def next(self):
        self.s = (6364136223846793005 * self.s + 1442695040888963407) % (1 << 64)
        return self.s >> 16

    def below(self, n):
        return self.next() % n

    def bits(self, nb):
        v = 0
        got = 0
        while got < nb:
            v = (v << 48) | self.next()
            got += 48
        return v & ((1 << nb) - 1)

    def sample(self, maxbits):
        nb = 1 + self.below(maxbits)
        v = self.bits(nb)
        return -v if self.below(2) else v


def samples(seed, start, count, maxbits):
    g = LCG(seed)
    out = []
    for i in range(start + count):
        v = g.sample(maxbits)
        if i >= start:
            out.append(v)
    return out


# ------------------------------------------------------------------------------------------------ setup (main, before any fork)
SCHED = (260, 365, 584, 819, 242)
T426 = list(range(1, 421)) + [484, 1955, 2920, 11960, 37960, 60061]
print("=== N7 run: Phase 7 fifth operator (transduction) across lanes, rungs and trays ===")
print("run kind: CRAM run (contract module loaded through cram_preflight; arithmetic nodes N7.2.2 to N7.2.6 are exact-integer arithmetic inside it)")
print("python %s ; QUICK=%s ; ONLY=%s" % (sys.version.split()[0], QUICK, ONLY or "all"))
open(PROG, "w").close()
C, CFG1 = CP.preflight("N7 C1 = schedule (260, 365, 584, 819, 242)", sisters=SCHED, reads=[
    "K_overlap(a) for the covering reading a of each target (q = K mod a/gcd(M,a)), State.transduce(b) for every readable target of 1..420 + 6",
    "K_overlap(30031) for the targets 59,118,177,295,354,413 (implicit reading M+1)", "State.K_star(Reading(A_t), c_t, +1) for the tower rungs t = 0..5",
    "State.K_signed() on the active pair; K0 = (g - adj) mod 30031 derived at the read; boundary_X() as the I/O boundary check"])
CP.preflight("N7 C2 = C1 + (60061,)  (exterior sister: 60061 = 17 * 3533)", sisters=SCHED + (60061,),
             reads=["K_overlap(60061) for the targets with h_b dividing 60061; transduce(b) for them"])
CP.preflight("N7 C3 = C1 + (60061, 391, 184)  (repairs named in the brief: 1955 needs 391, 11960 needs 184)", sisters=SCHED + (60061, 391, 184),
             reads=["transduce(1955) via 391, transduce(11960) via 184"])
M = C.M
A_ADJ, A_LOW = C.A_ADJ, C.A_LOW
CFG2 = C.Config(SCHED + (60061,))
CFG3 = C.Config(SCHED + (60061, 391, 184))
for nm, cf in (("C1", CFG1), ("C2", CFG2), ("C3", CFG3)):
    rep = C.run_controls(cf)       # on this module instance (the one every test below uses)
    print("run_controls on %s (this instance): %s" % (nm, "; ".join("%s=%s" % (k, v) for k, v in rep.items())))


def tinfo(cfg, b):
    g = gcd(M, b)
    h = b // g
    return {"b": b, "g": g, "h": h, "cov": cfg.covering(b), "pr": sorted(factor(h))}


READ1 = [b for b in T426 if CFG1.readable(b)]
REFUSED1 = [b for b in T426 if not CFG1.readable(b)]
HONE = [tinfo(CFG1, b) for b in READ1 if b // gcd(M, b) == 1]
TL = [tinfo(CFG1, b) for b in READ1 if b // gcd(M, b) > 1]
READ2 = [b for b in T426 if CFG2.readable(b)]
NEW2 = [b for b in READ2 if not CFG1.readable(b)]
TL2 = [tinfo(CFG2, b) for b in NEW2]
COVERS = sorted({t["cov"] for t in TL})
R_SCHED = lcm(*[a // gcd(M, a) for a in SCHED])


# ------------------------------------------------------------------------------------------------ shared window machinery
def new_acc(hone, tl):
    return {"n": 0, "refused": 0, "beyond": 0, "kbad": 0,
            "bad": {t["b"]: 0 for t in hone + tl},
            "om_w": {t["b"]: 0 for t in tl}, "om_p": {t["b"]: 0 for t in tl}, "om_d": {t["b"]: 0 for t in tl},
            "un_w": {(t["b"], p): 0 for t in tl for p in t["pr"]}, "un_p": {(t["b"], p): 0 for t in tl for p in t["pr"]},
            "un_d": {(t["b"], p): 0 for t in tl for p in t["pr"]}}


def merge_acc(a, b):
    out = {}
    for k in a:
        if isinstance(a[k], dict):
            out[k] = {kk: a[k][kk] + b[k].get(kk, 0) for kk in a[k]}
            for kk in b[k]:
                if kk not in out[k]:
                    out[k][kk] = b[k][kk]
        else:
            out[k] = a[k] + b[k]
    return out


def run_states(cfg, xs, hone, tl, mut):
    """Ingest every written state x, transduce every target through State.transduce and compare with x % b. With mut: also the omitted-K
    and the under-resolved-K mutants against their closed forms (prereg N7.1.3) and the K read against (x // M) mod a."""
    ing = C.State.ingest
    acc = new_acc(hone, tl)
    bad = acc["bad"]
    covs = sorted({t["cov"] for t in tl})
    acov = {cv: cv // gcd(M, cv) for cv in covs}
    for x in xs:
        try:
            st = ing(cfg, x, "N7", 0)
        except C.ContractViolation:
            acc["refused"] += 1
            continue
        acc["n"] += 1
        K = x // M
        if K >= 15015 or K <= -15015:
            acc["beyond"] += 1
        for t in hone:
            b = t["b"]
            if st.transduce(b) != x % b:
                bad[b] += 1
        qd = {}
        if mut:
            for cv in covs:
                q = st.K_overlap(cv)[0]
                qd[cv] = q
                if q != K % acov[cv]:
                    acc["kbad"] += 1
        g = st.g.val
        for t in tl:
            b = t["b"]
            o = x % b
            if st.transduce(b) != o:
                bad[b] += 1
            if mut:
                h = t["h"]
                q = qd[t["cov"]]
                gb = g % b
                bm = M % b
                wo = gb != o
                po = K % h != 0
                acc["om_w"][b] += wo
                acc["om_p"][b] += po
                acc["om_d"][b] += wo != po
                for p in t["pr"]:
                    hp = h // p
                    mu = (gb + bm * ((q % hp) % b)) % b
                    wu = mu != o
                    pu = (K // hp) % p != 0
                    key = (b, p)
                    acc["un_w"][key] += wu
                    acc["un_p"][key] += pu
                    acc["un_d"][key] += wu != pu
    return acc


P1 = M * (M + 1)                       # 901,830,930 = P_1
HALF1 = 450915465                      # P_1 // 2
LIFT_CENTERS = [("+first lift 15015*M", 15015 * M), ("-first lift -(15014*M+1)", -(15014 * M + 1)),
                ("+P_1 = M(M+1)", P1), ("-P_1", -P1),
                ("+second lift 450915465*P_1", HALF1 * P1), ("-second lift -(450915464*P_1+1)", -((HALF1 - 1) * P1 + 1))]


def xs_dense():
    return range(-65000, 65000) if not QUICK else range(-300, 300)


def xs_kslice(ks=None):
    lo, hi = (-15014, 15015) if not QUICK else (-40, 40)
    return [g0 + M * K for g0 in (0, 12345, M - 1) for K in range(lo, hi)]


def line_acc(label, acc, hone, tl, expect_n=None):
    bad_total = sum(acc["bad"].values())
    s = "%s: states=%d refused=%d beyond_first_lift(|K0|>=15015)=%d targets=%d mismatches=%d" % (
        label, acc["n"], acc["refused"], acc["beyond"], len(hone) + len(tl), bad_total)
    return s


# ------------------------------------------------------------------------------------------------ tasks
def task_result(lines, verdicts, data=None):
    return {"lines": lines, "verdicts": verdicts, "data": data or {}}


def t_oracle():
    """N7.0 (i): local generic transduction function vs State.transduce vs x % b."""
    L, V = [], []
    def gtrans(P, r, A, s, b):
        d = gcd(P, A)
        a = A // d
        h = b // gcd(P, b)
        if h == 1:
            return r % b
        if a % h:
            return None
        q = (((s - r) // d) * pow(P // d, -1, a)) % a
        return ((r % b) + (P % b) * (q % b)) % b
    xs = samples(700001, 0, Q(10000, 500), 200)
    mism = refused = n = 0
    for x in xs:
        st = C.State.ingest(CFG1, x, "N7", 0)
        for b in READ1:
            cov = CFG1.covering(b)
            s = st.sis[cov].val if cov in st.sis else (st.adj.val if cov == A_ADJ else st.low.val)
            v = gtrans(M, st.g.val, cov, s, b)
            n += 1
            if v is None or v != st.transduce(b) or v != x % b:
                mism += 1
    L.append("N7.0 (i) local gtrans(P, r, A, s, b) vs State.transduce vs x %% b: states=%d targets=%d comparisons=%d disagreements=%d" % (len(xs), len(READ1), n, mism))
    V.append(("N7.0", "gtrans oracle (i)", mism == 0))
    return task_result(L, V)


def t_fibre():
    """N7.0 (ii): brute-force fibre oracle for single-sister configurations."""
    L, V = [], []
    tot = dis = 0
    for A in (260, 819, 242):
        d = gcd(M, A)
        a = A // d
        Lp = M * a
        if QUICK:
            Lp = min(Lp, 4000)
        pairs = {(x % M, x % A) for x in range(Lp)}
        inj = len(pairs) == Lp
        per = all((x % M, x % A) == ((x + Lp) % M, (x + Lp) % A) for x in range(Lp))
        det_n = 0
        dis_A = 0
        for b in T426:
            h = b // gcd(M, b)
            rule = (a % h == 0)
            det = all((x % b) == ((x + Lp) % b) for x in range(Lp))
            if QUICK:
                det = (Lp % b == 0)
            tot += 1
            det_n += det
            if det != rule:
                dis_A += 1
                dis += 1
        L.append("N7.0 (ii) A=%d d=%d a=%d period L=M*a=%d: injective on [0,L)=%s, periodic=%s, targets determined by the two readings=%d of %d, disagreements with 'h_b divides a'=%d" % (A, d, a, Lp, inj, per, det_n, len(T426), dis_A))
        V.append(("N7.0", "fibre A=%d" % A, inj and per and dis_A == 0))
    L.append("N7.0 (ii) total target/sister pairs=%d disagreements=%d" % (tot, dis))
    return task_result(L, V)


def sister_reading(st, a):
    return st.sis[a].val if a in st.sis else (st.adj.val if a == A_ADJ else st.low.val)


def t_classify():
    L, V = [], []
    # sources: R and L by two routes
    reds = [a // gcd(M, a) for a in SCHED]
    pp = {}
    for r_ in reds:
        for p, e in factor(r_).items():
            pp[p] = max(pp.get(p, 0), e)
    R_pp = prod(p ** e for p, e in pp.items())
    L.append("N7.1.1 reduced moduli a/gcd(M,a) of the schedule %s = %s ; R by lcm = %d ; R by maximal prime powers %s = %d ; L = M*R = %d (source: R = 9,636, L = 289,369,080)" % (
        list(SCHED), reds, R_SCHED, dict(sorted(pp.items())), R_pp, M * R_SCHED))
    V.append(("N7.1.1", "R_sched 9636 two routes", R_SCHED == R_pp == 9636 and M * R_SCHED == 289369080))
    cop = gcd(R_SCHED, A_ADJ) == 1 and gcd(R_SCHED * A_ADJ, A_LOW) == 1 and gcd(A_ADJ, A_LOW) == 1
    L.append("N7.1.1 contract cfg.R(C1) = %d ; R_sched * 30031 * 30029 = %d ; pairwise coprime = %s" % (CFG1.R, R_SCHED * A_ADJ * A_LOW, cop))
    V.append(("N7.1.1", "cfg.R = R_sched*30031*30029", cop and CFG1.R == R_SCHED * A_ADJ * A_LOW))
    L.append("N7.1.1 cfg.R(C2) = %d ; cfg.R(C3) = %d" % (CFG2.R, CFG3.R))
    V.append(("N7.1.1", "target count 426", len(T426) == 426 and len(set(T426)) == 426))
    L.append("N7.1.1 targets: 1..420 plus 484, 1955, 2920, 11960, 37960, 60061 -> count %d (source states 426+)" % len(T426))
    exc = 0
    rows = {}
    for cname, cfg in (("C1", CFG1), ("C2", CFG2)):
        for b in T426:
            g = gcd(M, b)
            h = b // g
            f = factor(h)
            ins = sorted(p for p in f if p in C.S6)
            out = sorted(p for p in f if p not in C.S6)
            cls = "A" if h == 1 else ("B" if not out else ("C" if not ins else "D"))
            cov = cfg.covering(b)
            rd1 = cov is not None
            rd2 = (R_SCHED % h == 0)
            rd3 = (cfg.R % h == 0)
            st_ = "single" if rd1 else ("joint-only" if rd3 else "unreadable")
            if (rd1 and not rd3) or (rd2 and not rd3):
                exc += 1
            for R_ in (R_SCHED, CFG1.R, CFG2.R):
                if ((M * R_) % b == 0) != (R_ % h == 0):
                    exc += 1
            rows[(cname, b)] = dict(g=g, h=h, cls=cls, cov=cov, rd1=rd1, rd2=rd2, rd3=rd3, st=st_, ins=ins, out=out)
    V.append(("N7.1.1", "containments and (M*R)%b identity", exc == 0))
    L.append("N7.1.1 containment RD1 within RD3, RD2 within RD3, and (M*R)%%b==0 <=> R%%h==0 (R in {R_sched, cfg.R(C1), cfg.R(C2)}): exceptions=%d" % exc)
    L.append("N7.1.1 per-target table for C1 (b g h class status covering-reading lanes-in-S6 primes-outside-S6 RD2):")
    for b in T426:
        r = rows[("C1", b)]
        L.append("T b=%d g=%d h=%d cls=%s status=%s cov=%s inS6=%s outS6=%s rd2=%d" % (b, r["g"], r["h"], r["cls"], r["st"], r["cov"], r["ins"], r["out"], int(r["rd2"])))
    for cname in ("C1", "C2"):
        cnt = {"A": 0, "B": 0, "C": 0, "D": 0}
        stc = {"single": 0, "joint-only": 0, "unreadable": 0}
        tab = {}
        for b in T426:
            r = rows[(cname, b)]
            cnt[r["cls"]] += 1
            stc[r["st"]] += 1
            tab[(r["cls"], r["st"])] = tab.get((r["cls"], r["st"]), 0) + 1
        rd2n = sum(1 for b in T426 if rows[(cname, b)]["rd2"])
        rd3n = sum(1 for b in T426 if rows[(cname, b)]["rd3"])
        L.append("N7.1.1 %s: class counts %s (sum %d) ; status counts %s ; class x status %s ; RD2 (h | R_sched) count %d ; RD3 (h | cfg.R) count %d ; unreadable under RD2 %d, under RD3 %d" % (
            cname, cnt, sum(cnt.values()), stc, dict(sorted(tab.items())), rd2n, rd3n, len(T426) - rd2n, len(T426) - rd3n))
        if cname == "C1":
            V.append(("N7.1.1", "class counts sum 426", sum(cnt.values()) == 426))
    jo = [b for b in T426 if rows[("C1", b)]["st"] == "joint-only"]
    only30031 = [b for b in T426 if rows[("C1", b)]["cov"] == A_ADJ]
    L.append("N7.1.1 C1 joint-only (RD3 true, no single reading) %d: %s ; read only through the implicit reading 30031: %s" % (len(jo), jo, only30031))
    L.append("N7.1.1 C1 source-readable (RD2) but no single reading: %s" % [b for b in T426 if rows[("C1", b)]["rd2"] and not rows[("C1", b)]["rd1"]])
    L.append("N7.1.1 C2 adds (single-readable in C2, refused in C1): %d %s ; covering readings %s" % (len(NEW2), NEW2, sorted({CFG2.covering(b) for b in NEW2})))
    covd = {}
    for b in T426:
        cv = rows[("C1", b)]["cov"]
        covd.setdefault(cv, []).append(b)
    L.append("N7.1.1 sister -> targets it covers (first covering reading), C1: " + "; ".join("%s: %d%s" % (k, len(v), (" " + str([b for b in v if b // gcd(M, b) > 1][:20])) if k not in (None,) and len([b for b in v if b // gcd(M, b) > 1]) <= 20 else "") for k, v in sorted(covd.items(), key=lambda kv: str(kv[0]))))
    # named examples (brief)
    def R(c, b): return rows[(c, b)]
    ex = {
        "242 single via 242 (class B)": R("C1", 242)["cov"] == 242 and R("C1", 242)["cls"] == "B",
        "484 class B, not single in C1": R("C1", 484)["cls"] == "B" and not R("C1", 484)["rd1"],
        "34 class C h=17 refused in C1, single via 60061 in C2": R("C1", 34)["cls"] == "C" and R("C1", 34)["h"] == 17 and not R("C1", 34)["rd1"] and R("C2", 34)["cov"] == 60061,
        "391 unreadable in C1 and C2": R("C1", 391)["st"] == "unreadable" and R("C2", 391)["st"] == "unreadable" and R("C1", 391)["h"] == 391,
        "1955 h=391 unreadable in C1": R("C1", 1955)["h"] == 391 and R("C1", 1955)["st"] == "unreadable",
        "11960 h=92 unreadable in C1": R("C1", 11960)["h"] == 92 and R("C1", 11960)["st"] == "unreadable",
        "2920 and 37960 h=292 single via 584": R("C1", 2920)["cov"] == 584 and R("C1", 37960)["cov"] == 584 and R("C1", 2920)["h"] == 292 == R("C1", 37960)["h"],
        "60061 single in C2 only": R("C1", 60061)["st"] != "single" and R("C2", 60061)["cov"] == 60061,
    }
    for k, v in ex.items():
        L.append("N7.1.1 named example: %-62s %s" % (k, "holds" if v else "DOES NOT HOLD"))
    V.append(("N7.1.1", "named examples", all(ex.values())))
    L.append("N7.1.1 source ledger counts T06i = 93,601 and T07 = 3,888 exhaustive checks: printed as stated by the source; the ledger is not in this repository and they are not reproduced here")
    # lanes needed (connections, COMPUTED)
    lane_need = {p: [b for b in T426 if rows[("C1", b)]["h"] % p == 0] for p in C.S6}
    L.append("N7.1.1 lane -> number of targets whose h_b needs that S6 lane (p | h_b): " + "; ".join("%d: %d" % (p, len(v)) for p, v in lane_need.items()))
    outp = {}
    for b in T426:
        for p in rows[("C1", b)]["out"]:
            outp.setdefault(p, []).append(b)
    L.append("N7.1.1 primes outside S6 needed by some h_b (count of targets): %d distinct primes; smallest 12: %s" % (len(outp), {p: len(outp[p]) for p in sorted(outp)[:12]}))
    return task_result(L, V, {"rows": {k: (v["st"], v["cls"], v["cov"]) for k, v in rows.items()}})


def t_guards():
    L, V = [], []
    base = {b for b in T426 if CFG1.readable(b)}
    readings = list(SCHED) + [A_ADJ, A_LOW]
    anyc = {a: [b for b in T426 if b // gcd(M, b) > 1 and (a // gcd(M, a)) % (b // gcd(M, b)) == 0] for a in readings}
    sole = {a: [b for b in anyc[a] if all(o == a or (o // gcd(M, o)) % (b // gcd(M, b)) for o in readings)] for a in readings}
    first = {a: [b for b in T426 if b // gcd(M, b) > 1 and CFG1.covering(b) == a] for a in readings}
    refused_drops = []
    for A in SCHED:
        rest = tuple(a for a in SCHED if a != A)
        guarded = sorted({p for a in rest for p in C.S6 if gcd(M, a) % p == 0})
        try:
            cfgd = C.Config(rest)
        except C.ContractViolation as e:
            refused_drops.append(A)
            L.append("N7.1.6 drop %d (guards lanes %s): coverage gate REFUSES: %s  [NEGATIVE CONTROL: a refused drop is what the sister guards, not a candidate basis]" % (A, sorted(p for p in C.S6 if gcd(M, A) % p == 0), e))
            continue
        lost = sorted(b for b in T426 if CFG1.readable(b) and not cfgd.readable(b))
        # independent computation from reduced moduli
        others = list(rest) + [A_ADJ, A_LOW]
        lost_ind = sorted(b for b in base if not any(((a // gcd(M, a)) % (b // gcd(M, b)) == 0) for a in others))
        st = C.State.ingest(cfgd, 12345, "N7", 0)
        refused_n = 0
        for b in lost:
            try:
                st.transduce(b)
            except C.ContractViolation as e:
                refused_n += "gate 3 readability" in str(e)
        L.append("N7.1.6 drop %d (guards %s): coverage gate accepts; targets that lose every single reading: %d %s ; independent set equal=%s ; transduce refuses them %d of %d  [NEGATIVE CONTROL]" % (
            A, sorted(p for p in C.S6 if gcd(M, A) % p == 0), len(lost), lost[:40], lost == lost_ind, refused_n, len(lost)))
        V.append(("N7.1.6", "drop %d lost-set independent and equal to the sole-cover set" % A, lost == lost_ind and lost == sole[A] and refused_n == len(lost)))
    L.append("N7.1.6 coverage gate refused exactly the drops %s (prediction: [819, 242])" % refused_drops)
    V.append(("N7.1.6", "coverage refusals = [819, 242]", sorted(refused_drops) == [242, 819]))
    for a in readings:
        L.append("N7.1.6 reading %d (reduced modulus %d): covers %d targets with h_b > 1 ; is the ONLY covering reading for %d of them %s ; is the first covering reading (the one transduce uses) for %d" % (
            a, a // gcd(M, a), len(anyc[a]), len(sole[a]), sole[a][:24], len(first[a])))
    for extra in (60061, 391, 184):
        cf = C.Config(SCHED + (extra,))
        gain = [b for b in T426 if cf.readable(b) and not CFG1.readable(b)]
        L.append("N7.1.6 adding sister %d to C1 makes readable %d new targets: %s" % (extra, len(gain), gain))
    return task_result(L, V)


# ---- N7.1.2 sweeps ---------------------------------------------------------------------------------------------------
def t_sweep(A, part):
    """Full signed period of sister A centred on 0, in the stated part; every state ingested and every covered target transduced."""
    a = A // gcd(M, A)
    Lp = M * a
    tl = [t for t in TL if t["cov"] == A]
    hone = HONE if A == 260 else []
    for t in tl + hone:
        assert Lp % t["b"] == 0, ("period argument b | L fails", A, t["b"])
    lo = -(Lp // 2)
    hi = lo + Lp
    if part == "a":
        lo, hi = lo, 0
    elif part == "b":
        lo, hi = 0, hi
    full_lo, full_hi = lo, hi
    if QUICK:
        mid = (lo + hi) // 2
        lo, hi = mid - 300, mid + 300
    t0 = now_ms()
    acc = run_states(CFG1, range(lo, hi), hone, tl, False)
    ms = now_ms() - t0
    ok = sum(acc["bad"].values()) == 0 and acc["refused"] == 0 and acc["n"] == hi - lo
    L = ["N7.1.2 SWEEP A=%d part=%s d=%d a=%d L=M*a=%d range=[%d,%d) states=%d of full period %d (%s) targets=%d(+%d in-basis) assertion b|L holds mismatches=%d refused=%d ms=%d" % (
        A, part or "full", gcd(M, A), a, Lp, lo, hi, acc["n"], Lp, pct(acc["n"], Lp), len(tl), len(hone), sum(acc["bad"].values()), acc["refused"], ms)]
    L.append("N7.1.2 SWEEP A=%d part=%s covered targets: %s" % (A, part or "full", [t["b"] for t in tl][:60]))
    return task_result(L, [("N7.1.2", "sweep %d%s" % (A, part), ok)], {"n": acc["n"]})


def t_xlate():
    """Translation control: transduction at x and at x + j*L (j = 1, -1, 7, 10^6) agree for every covered target."""
    L, V = [], []
    g = LCG(700002)
    tot = bad = 0
    for A in SCHED + (A_ADJ,):
        a = A // gcd(M, A)
        Lp = M * a
        tl = [t for t in TL if t["cov"] == A]
        nb = 0
        for _ in range(Q(5000, 100)):
            x = g.next() % Lp - Lp // 2
            s0 = C.State.ingest(CFG1, x, "N7", 0)
            v0 = [s0.transduce(t["b"]) for t in tl]
            for j in (1, -1, 7, 10 ** 6):
                s1 = C.State.ingest(CFG1, x + j * Lp, "N7", 0)
                v1 = [s1.transduce(t["b"]) for t in tl]
                tot += len(tl)
                if v0 != v1 or any(v1[i] != (x + j * Lp) % tl[i]["b"] for i in range(len(tl))):
                    bad += 1
                    nb += 1
        L.append("N7.1.2 translation control A=%d L=%d offsets=%d shifts j in {1,-1,7,10^6}: targets=%d disagreements(x vs x+jL, or vs oracle)=%d" % (A, Lp, Q(5000, 100), len(tl), nb))
    V.append(("N7.1.2", "translation control", bad == 0))
    return task_result(L, V)


def window_task(name, cfg, hone, tl, xs, mut, node, label, extra=None):
    t0 = now_ms()
    acc = run_states(cfg, xs, hone, tl, mut)
    ms = now_ms() - t0
    s = line_acc("%s %s" % (node, label), acc, hone, tl)
    if mut:
        s += " k_read_mismatches=%d" % acc["kbad"]
    s += " ms=%d" % ms
    ok = sum(acc["bad"].values()) == 0 and acc["refused"] == 0 and acc["kbad"] == 0
    return task_result([s], [(node, label, ok)], {"acc": acc})


def t_w_dense():
    return window_task("w_dense", CFG1, HONE, TL, xs_dense(), True, "N7.1.2", "(b) dense window [-65000,65000)")


def t_w_kslice():
    xs = xs_kslice()
    return window_task("w_kslice", CFG1, HONE, TL, xs, True, "N7.1.2", "(c) K-slices g0 in {0,12345,30029}, K in [-15014,15014]")


def t_w_lift():
    L, V = [], []
    accs = None
    for nm, c in LIFT_CENTERS:
        r = range(c - 3000, c + 3000) if not QUICK else range(c - 150, c + 150)
        acc = run_states(CFG1, r, HONE, TL, True)
        L.append(line_acc("N7.1.2 (e) lift window %s [%d,%d)" % (nm, r.start, r.stop), acc, HONE, TL) + " k_read_mismatches=%d" % acc["kbad"])
        V.append(("N7.1.2", "lift window %s" % nm, sum(acc["bad"].values()) == 0 and acc["refused"] == 0 and acc["kbad"] == 0))
        accs = acc if accs is None else merge_acc(accs, acc)
    return task_result(L, V, {"acc": accs})


def t_w_samp_mut():
    xs = samples(700003, 0, Q(40000, 400), 200)
    r = window_task("w_samp_mut", CFG1, HONE, TL, xs, True, "N7.1.2", "(f) LCG samples seed 700003, 40000 with mutants, bit length 1..200")
    return r


def t_w_samp_pos(part):
    n = Q(100000, 400)
    xs = samples(700003, Q(40000, 400) + part * n, n, 200)
    return window_task("w_samp_pos%d" % part, CFG1, HONE, TL, xs, False, "N7.1.2", "(f) LCG samples seed 700003 positions %d..%d positive-only" % (Q(40000, 400) + part * n, Q(40000, 400) + (part + 1) * n))


def t_w_gslice():
    ks = (0, -1, 15014, -15014, 15015, -15015, 30030, 30031)
    gr = range(M) if not QUICK else range(0, M, 150)
    xs = (g + M * K for K in ks for g in gr)
    return window_task("w_gslice", CFG1, HONE, TL, xs, False, "N7.1.2", "(d) g-slices every g in [0,M) at K in %s" % (list(ks),))


def t_w_anchor():
    """K-slices over every K in [0, 60061) at three g values for the targets read by 30031 (C1) and by 60061 (C2)."""
    tl1 = [t for t in TL if t["cov"] == A_ADJ]
    hi = 60061 if not QUICK else 200
    xs = [g0 + M * K for g0 in (0, 12345, M - 1) for K in range(hi)]
    r1 = window_task("w_anchor1", CFG1, [], tl1, xs, True, "N7.1.2", "(c') anchor K-slices K in [0,60061) x g0 in {0,12345,30029}, targets read by 30031 %s" % [t["b"] for t in tl1])
    r2 = window_task("w_anchor2", CFG2, [], TL2, xs, True, "N7.1.5", "(c') anchor K-slices in C2, targets read by 60061 %s" % NEW2)
    share = "share of the 30031-period P_1=%d: K classes %d of %d (%s) at 3 g values of %d" % (P1, min(hi, 30031), 30031, pct(min(hi, 30031), 30031), M)
    return task_result(r1["lines"] + r2["lines"] + ["N7.1.2 " + share], r1["verdicts"] + r2["verdicts"], {"acc1": r1["data"]["acc"], "acc2": r2["data"]["acc"]})


def t_share():
    """N7.1.2: exact share of the 30031 period P_1 = M * 30031 covered by windows (b) to (f) and the anchor K-slices (classes x mod P_1 = (x mod M, x mod 30031))."""
    L, V = [], []
    A0 = M + 1
    seen = set()
    cnt = {}
    def add(name, it):
        n = 0
        for x in it:
            seen.add(x % P1)
            n += 1
        cnt[name] = n
    add("(b) dense", xs_dense())
    add("(c) K-slices", xs_kslice())
    hi = 60061 if not QUICK else 200
    add("(c') anchor K-slices", (g0 + M * K for g0 in (0, 12345, M - 1) for K in range(hi)))
    ks = (0, -1, 15014, -15014, 15015, -15015, 30030, 30031)
    gr = range(M) if not QUICK else range(0, M, 150)
    add("(d) g-slices", (g + M * K for K in ks for g in gr))
    for nm, c in LIFT_CENTERS:
        add("(e) " + nm, range(c - 3000, c + 3000) if not QUICK else range(c - 150, c + 150))
    add("(f) samples seed 700003", samples(700003, 0, Q(240000, 800), 200))
    kc = {}
    gc = set()
    for x in seen:
        gc.add(x % M)
        kc[x % A0] = 1
    tot = sum(cnt.values())
    L.append("N7.1.2 share of the 30031 period P_1 = M*30031 = %d (classes (x mod M, x mod 30031)) covered by windows (b) to (f) and the anchor K-slices, for the targets read by 30031: states generated %d, distinct classes %d = %s of P_1 ; distinct g classes %d of %d ; distinct winding classes mod 30031 %d of %d. NOT a full period; reported as such. Per window: %s" % (
        P1, tot, len(seen), pct(len(seen), P1), len(gc), M, len(kc), A0, ", ".join("%s %d" % kv for kv in cnt.items())))
    V.append(("N7.1.2", "share of the 30031 period printed", len(seen) > 0 and len(seen) <= P1))
    # the same for the 60061 reading of C2 (period M * 60061), windows of N7.1.5
    Pc2 = M * 60061
    seen2 = set()
    cnt2 = {}
    def add2(name, it):
        n = 0
        for x in it:
            seen2.add(x % Pc2)
            n += 1
        cnt2[name] = n
    add2("dense", xs_dense())
    add2("K-slices", xs_kslice())
    add2("anchor K-slices", (g0 + M * K for g0 in (0, 12345, M - 1) for K in range(hi)))
    add2("g-slices", (g + M * K for K in ks for g in gr))
    for nm, c in LIFT_CENTERS:
        add2("lift " + nm, range(c - 3000, c + 3000) if not QUICK else range(c - 150, c + 150))
    add2("samples seed 700003 (first 40000)", samples(700003, 0, Q(40000, 400), 200))
    L.append("N7.1.5 share of the 60061 period M*60061 = %d (classes (x mod M, x mod 60061)) covered by the C2 windows (dense, K-slices, anchor K-slices, g-slices, six lift windows, 40000 samples): states generated %d, distinct classes %d = %s of the period. NOT a full period; reported as such. Per window: %s" % (
        Pc2, sum(cnt2.values()), len(seen2), pct(len(seen2), Pc2), ", ".join("%s %d" % kv for kv in cnt2.items())))
    V.append(("N7.1.5", "share of the 60061 period printed", 0 < len(seen2) <= Pc2))
    return task_result(L, V)


def t_w_c2():
    L, V = [], []
    acc = None
    base = C.State.ingest(CFG2, 12345, "N7", 0)
    other = C.State.ingest(CFG2, 54321, "foreign", 0)
    sp = base.but(sis={**base.sis, 60061: other.sis[60061]})
    try:
        sp.admit()
        o8 = "ADMITTED (unexpected)"
    except C.ContractViolation as e:
        o8 = "refused: %s" % e
    sh = base.but(sis={**base.sis, 60061: C.Reading(60061, base.sis[60061].val + 1, base.source, base.event)})
    try:
        sh.admit()
        t03 = "ADMITTED (unexpected)"
    except C.ContractViolation as e:
        t03 = "refused: %s" % e
    L.append("N7.1.5 O8 foreign splice of the 60061 reading (state 54321 from source 'foreign' spliced into the state 12345): %s" % o8)
    L.append("N7.1.5 off-by-one shift of the 60061 reading (same source; d = gcd(M, 60061) = %d): %s" % (gcd(M, 60061), t03))
    V.append(("N7.1.5", "60061 reading: foreign splice refused at O8, +1 shift refused at T03f", "(O8)" in o8 and "(T03f)" in t03))
    ks8 = (0, -1, 15014, -15014, 15015, -15015, 30030, 30031)
    gr8 = range(M) if not QUICK else range(0, M, 150)
    wins = [("dense [-65000,65000)", xs_dense()), ("K-slices", xs_kslice()),
            ("g-slices every g in [0,M) at K in %s" % (list(ks8),), (g + M * K for K in ks8 for g in gr8))]
    for nm, c in LIFT_CENTERS:
        wins.append(("lift " + nm, range(c - 3000, c + 3000) if not QUICK else range(c - 150, c + 150)))
    wins.append(("samples seed 700003 40000", samples(700003, 0, Q(40000, 400), 200)))
    for nm, xs in wins:
        a_ = run_states(CFG2, xs, [], TL2, True)
        L.append(line_acc("N7.1.5 C2 window %s" % nm, a_, [], TL2) + " k_read_mismatches=%d" % a_["kbad"])
        V.append(("N7.1.5", "C2 window %s" % nm, sum(a_["bad"].values()) == 0 and a_["refused"] == 0 and a_["kbad"] == 0))
        acc = a_ if acc is None else merge_acc(acc, a_)
    return task_result(L, V, {"acc": acc})


# ---- N7.1.4 ----------------------------------------------------------------------------------------------------------
def t_unreadable():
    L, V = [], []
    # (a) refusal count
    st = C.State.ingest(CFG1, 12345, "N7", 0)
    st2 = C.State.ingest(CFG1, 10 ** 30 + 7, "N7", 0)
    refused = 0
    wrong_msg = 0
    for b in T426:
        if CFG1.readable(b):
            continue
        for s_ in (st, st2):
            try:
                s_.transduce(b)
                wrong_msg += 1
            except C.ContractViolation as e:
                if "gate 3 readability" in str(e):
                    refused += 1
                else:
                    wrong_msg += 1
    nref = len(REFUSED1)
    L.append("N7.1.4 (a) transduce on the %d targets without a single covering reading, on 2 states: refusals naming 'gate 3 readability' = %d of %d, other outcomes = %d ; T426 - single-readable = %d - %d = %d" % (
        nref, refused, 2 * nref, wrong_msg, len(T426), len(READ1), len(T426) - len(READ1)))
    V.append(("N7.1.4", "(a) refusals", refused == 2 * nref and wrong_msg == 0 and nref == len(T426) - len(READ1)))
    # (b) collision witnesses
    R_cfg = CFG1.R
    unread_cfg = [b for b in T426 if R_cfg % (b // gcd(M, b)) != 0]
    unread_sched = [b for b in T426 if R_SCHED % (b // gcd(M, b)) != 0]
    joint_only = [b for b in REFUSED1 if R_cfg % (b // gcd(M, b)) == 0]
    L.append("N7.1.4 (b) unreadable targets of the 426: h_b does not divide R_sched (9636): %d ; h_b does not divide cfg.R(C1) (%d): %d ; refused by the contract (no single reading): %d ; joint-only (refused but h | cfg.R): %d %s" % (
        len(unread_sched), R_cfg, len(unread_cfg), nref, len(joint_only), joint_only))
    eq_all = True
    for X in (0, 12345, -98765):
        s0 = C.State.ingest(CFG1, X, "N7", 0)
        s1 = C.State.ingest(CFG1, X + M * R_cfg, "N7", 0)
        same = (s0.g.val == s1.g.val and all(s0.lanes[p].val == s1.lanes[p].val for p in s0.lanes) and all(s0.sis[a].val == s1.sis[a].val for a in s0.sis)
                and s0.adj.val == s1.adj.val and s0.low.val == s1.low.val)
        eq_all = eq_all and same
        L.append("N7.1.4 (b) config-level pair (X, X + M*cfg.R) with X=%d, X+M*cfg.R=%d: shell, 6 lanes, 5 sisters, 30031 and 30029 readings all equal=%s ; lifted star readings present in the shifted state: %d (they belong to the lifted pair, not to the configuration)" % (
            X, X + M * R_cfg, same, len(s1.star)))
    s0 = C.State.ingest(CFG1, 0, "N7", 0)
    s1 = C.State.ingest(CFG1, M * R_SCHED, "N7", 0)
    same_sched = (s0.g.val == s1.g.val and all(s0.lanes[p].val == s1.lanes[p].val for p in s0.lanes) and all(s0.sis[a].val == s1.sis[a].val for a in s0.sis))
    L.append("N7.1.4 (b) schedule-level pair (0, L_sched=%d): shell, lanes and the five schedule sisters equal=%s ; 30031 reading differs=%s ; 30029 reading differs=%s" % (
        M * R_SCHED, same_sched, s0.adj.val != s1.adj.val, s0.low.val != s1.low.val))
    diff_cfg = sum(1 for b in unread_cfg if (M * R_cfg) % b != 0)
    diff_sch = sum(1 for b in unread_sched if (M * R_SCHED) % b != 0)
    L.append("N7.1.4 (b) targets with a different X mod b between the pair: config-level %d of %d ; schedule-level %d of %d" % (diff_cfg, len(unread_cfg), diff_sch, len(unread_sched)))
    V.append(("N7.1.4", "(b) witnesses", eq_all and same_sched and diff_cfg == len(unread_cfg) and diff_sch == len(unread_sched)))
    L.append("N7.1.4 (b) one witness per unreadable target (schedule level, X=0 vs X'=%d; config level X'=%d): b h flags | X mod b | X' mod b (sched) | X' mod b (cfg)" % (M * R_SCHED, M * R_cfg))
    for b in unread_sched:
        h = b // gcd(M, b)
        L.append("W b=%d h=%d unreadable_cfgR=%d refused=%d | 0 | %d | %d" % (b, h, int(b in unread_cfg), int(b in REFUSED1), (M * R_SCHED) % b, (M * R_cfg) % b))
    # (c) joint-only: no collision exists
    ok_c = all((M * R_cfg) % b == 0 for b in joint_only) and all(not CFG1.readable(b) for b in joint_only)
    L.append("N7.1.4 (c) joint-only targets %s: (M*cfg.R) %% b = %s (all 0 means no collision exists); the contract still refuses them" % (joint_only, [(M * R_cfg) % b for b in joint_only]))
    V.append(("N7.1.4", "(c) joint-only no collision", ok_c))
    return task_result(L, V)


def t_joint_bf():
    """N7.1.4 (d): brute-force joint determination for the joint-only targets with a small joint period."""
    L, V = [], []
    cases = [((260, 819), (36, 180, 252, 396)), ((260, 242), (484,))]
    for sis, tg in cases:
        Lp = M * lcm(*[a // gcd(M, a) for a in sis])
        if QUICK:
            Lp = min(Lp, 5000)
        for b in tg:
            joint = {}
            conflict_joint = 0
            for x in range(Lp):
                key = (x % M,) + tuple(x % a for a in sis)
                v = x % b
                if joint.setdefault(key, v) != v:
                    conflict_joint += 1
            singles = []
            for a in sis:
                d1 = {}
                cf = 0
                for x in range(Lp):
                    key = (x % M, x % a)
                    v = x % b
                    if d1.setdefault(key, v) != v:
                        cf += 1
                singles.append((a, cf))
            ok = conflict_joint == 0 and all(cf > 0 for _, cf in singles) if not QUICK else True
            L.append("N7.1.4 (d) b=%d (h=%d): readings (x mod M, x mod %s) over x in [0,%d): keys=%d conflicts=%d ; single sister conflicts %s" % (
                b, b // gcd(M, b), " , x mod ".join(str(a) for a in sis), Lp, len(joint), conflict_joint, singles))
            V.append(("N7.1.4", "(d) joint determination b=%d" % b, ok))
    return task_result(L, V)


def t_repair():
    """N7.1.4 (e): every refused target is repaired by the sister the contract names; the repair is exact; controls run per configuration."""
    L, V = [], []
    need = {}
    for b in REFUSED1:
        need.setdefault(C.sister_for(b), []).append(b)
    g = LCG(700004)
    nctl = nok = nexact = ntarget = 0
    bad_t = []
    first = []
    for s, bs in sorted(need.items()):
        cfgr = C.Config(SCHED + (s,))
        rep = C.run_controls(cfgr)
        nctl += 1
        names = [k[:4] for k in rep]
        xs = list(range(-1500, 1500)) + [g.sample(120) for _ in range(3000)]
        if QUICK:
            xs = xs[:400]
        mism = {b: 0 for b in bs}
        for x in xs:
            st = C.State.ingest(cfgr, x, "N7", 0)
            for b in bs:
                if st.transduce(b) != x % b:
                    mism[b] += 1
        for b in bs:
            ntarget += 1
            ok_b = cfgr.readable(b) and mism[b] == 0
            nok += ok_b
            if not ok_b:
                bad_t.append(b)
        if len(first) < 12:
            first.append("sister %d repairs %s (covering %s)" % (s, bs, [cfgr.covering(b) for b in bs]))
    L.append("N7.1.4 (e) repair control: refused targets %d, distinct repair sisters sister_for(b) %d (max %d); run_controls passed %d of %d configurations; targets readable after the repair and exact over 6000 states each (dense [-1500,1500) + 3000 LCG states, seed 700004, bit length 1..120): %d of %d" % (
        len(REFUSED1), len(need), max(need), nctl, len(need), nok, ntarget))
    L.append("N7.1.4 (e) first repairs: " + " | ".join(first))
    L.append("N7.1.4 (e) failures: %s" % bad_t)
    V.append(("N7.1.4", "(e) repair of every refused target", nok == ntarget == len(REFUSED1) and nctl == len(need)))
    return task_result(L, V)


def t_repair_full():
    L, V = [], []
    plan = [(36, 1), (72, 1), (484, 1), (236, 10)]
    for s, stride in plan:
        cfgr = C.Config(SCHED + (s,))
        a = s // gcd(M, s)
        Lp = M * a
        bs = [b for b in REFUSED1 if C.sister_for(b) == s]
        for b in bs:
            assert Lp % b == 0, (s, b)
        lo = -(Lp // 2)
        rng = range(lo, lo + Lp, stride)
        if QUICK:
            rng = range(-300, 300)
        tl = [tinfo(cfgr, b) for b in bs]
        acc = run_states(cfgr, rng, [], tl, False)
        L.append("N7.1.4 (e) repair sister %d targets %s: period L=M*%d=%d, range=[%d,%d) stride %d, states=%d (%s of the period) mismatches=%d" % (
            s, bs, a, Lp, lo, lo + Lp, stride, acc["n"], pct(acc["n"], Lp), sum(acc["bad"].values())))
        V.append(("N7.1.4", "(e) full period repair %d" % s, sum(acc["bad"].values()) == 0 and acc["refused"] == 0))
    return task_result(L, V)


def t_bypass():
    """N7.1.3 control: the missing readability gate lets a wrong value through (expected to be ADMITTED), counted against its closed form."""
    L, V = [], []
    readings = list(SCHED) + [A_ADJ, A_LOW]
    plan = []
    for b in REFUSED1:
        h = b // gcd(M, b)
        best = max(readings, key=lambda A: (gcd(h, A // gcd(M, A)), -readings.index(A)))
        a = best // gcd(M, best)
        plan.append((b, h, best, a))
    g = LCG(700011)
    xs = [12345 + M * K for K in range(-15014, 15015)] if not QUICK else [12345 + M * K for K in range(-40, 40)]
    xs += [g.sample(200) for _ in range(Q(20000, 200))]
    wrong = {b: 0 for b, _, _, _ in plan}
    pred = {b: 0 for b, _, _, _ in plan}
    dis = {b: 0 for b, _, _, _ in plan}
    used = sorted({best for _, _, best, _ in plan})
    for x in xs:
        st = C.State.ingest(CFG1, x, "N7", 0)
        K = x // M
        gv = st.g.val
        qd = {A: st.K_overlap(A)[0] for A in used}
        for b, h, best, a in plan:
            o = x % b
            v = (gv % b + (M % b) * (qd[best] % b)) % b
            w = v != o
            p_ = (M * a * (K // a)) % b != 0
            wrong[b] += w
            pred[b] += p_
            dis[b] += w != p_
    zero = [b for b in wrong if wrong[b] == 0]
    L.append("N7.1.4/N7.1.3 gate-bypass control (K read from the best single reading, readability gate skipped): refused targets %d, states=%d (K-slice g0=12345 K in [-15014,15014] + 20000 LCG samples seed 700011) ; targets with a non-zero wrong count %d of %d ; targets never wrong %s ; predicted-vs-observed state differences %d ; total wrong evaluations %d (min per target %d, max %d)" % (
        len(plan), len(xs), len(plan) - len(zero), len(plan), zero, sum(dis.values()), sum(wrong.values()), min(wrong.values()), max(wrong.values())))
    L.append("N7.1.3 bypass readings used: %s" % {A: sum(1 for p in plan if p[2] == A) for A in used})
    V.append(("N7.1.3", "bypass wrong on a counted set, equals closed form", not zero and sum(dis.values()) == 0))
    return task_result(L, V)


# ---- N7.2 ------------------------------------------------------------------------------------------------------------
def tower_lists(n):
    P = [M]
    A = [M + 1]
    for t in range(1, n):
        P.append(P[-1] * A[-1])
        A.append(P[-1] + 1)
    return P, A


def t_tower():
    L, V = [], []
    P, A = tower_lists(7)
    ok_a = True
    for t in range(7):
        ct = P[t] // M
        row = (P[t] % M == 0 and A[t] == ct * M + 1 and gcd(P[t], A[t]) == 1 and (t == 0 or P[t] == P[t - 1] * A[t - 1]))
        if t <= 5:
            ok_a = ok_a and row
        L.append("N7.2.1 (a) rung t=%d: digits(P_t)=%d digits(A_t)=%d bits(A_t)=%d c_t=P_t/M integral=%s A_t = c_t*M+1 and gcd(P_t,A_t)=1 and P_t = P_(t-1)*A_(t-1): %s" % (
            t, len(str(P[t])), len(str(A[t])), A[t].bit_length(), P[t] % M == 0, row))
    L.append("N7.2.1 (a) doc: 5 digits at A_0 = 30,031 to 144 digits at A_5. observed A_0 %d digits, A_5 %d digits" % (len(str(A[0])), len(str(A[5]))))
    V.append(("N7.2.1", "(a) digits and relations", ok_a and len(str(A[0])) == 5 and len(str(A[5])) == 144))
    L.append("N7.2.1 first lift thresholds (contract, signed): |K_0| = 15015, i.e. x >= %d or x <= %d ; P_1 = M(M+1) = %d ; second lift (rung 1 window): x >= %d or x <= %d" % (
        15015 * M, -(15014 * M + 1), P[1], HALF1 * P[1], -((HALF1 - 1) * P[1] + 1)))
    # (b) K reads per rung
    xsd = list(xs_dense())
    bad = {t: 0 for t in range(6)}
    n = 0
    for x in xsd:
        st = C.State.ingest(CFG1, x, "N7", 0)
        K = x // M
        for t in range(6):
            r = C.Reading(A[t], x, "N7", 0)
            if st.K_star(r, P[t] // M, 1) != K % A[t]:
                bad[t] += 1
        n += 1
    L.append("N7.2.1 (b) K_star(Reading(A_t), c_t, +1) == (x // M) %% A_t on the dense window [-65000,65000): states=%d mismatches per rung %s" % (n, bad))
    gen = LCG(700005)
    bad2 = {t: 0 for t in range(6)}
    n2 = 0
    for t in range(6):
        for _ in range(Q(2000, 50)):
            x = gen.sample(200)
            st = C.State.ingest(CFG1, x, "N7", 0)
            if st.K_star(C.Reading(A[t], x, "N7", 0), P[t] // M, 1) != (x // M) % A[t]:
                bad2[t] += 1
            n2 += 1
        for j in range(-3, 4):
            for e in (-1, 0, 1):
                x = j * M * A[t] + e
                st = C.State.ingest(CFG1, x, "N7", 0)
                if st.K_star(C.Reading(A[t], x, "N7", 0), P[t] // M, 1) != (x // M) % A[t]:
                    bad2[t] += 1
                n2 += 1
    L.append("N7.2.1 (b) LCG samples (seed 700005, 2000 per rung, bit length 1..200) and edges j*M*A_t+{-1,0,1}, j in -3..3: states=%d mismatches per rung %s" % (n2, bad2))
    V.append(("N7.2.1", "(b) K reads", sum(bad.values()) == 0 and sum(bad2.values()) == 0))
    # (c) rung binding
    ok_c = True
    for t in range(6):
        Pt = P[t]
        pts = [("top inside", (Pt // 2) * Pt - 1, t), ("first lifted (top)", (Pt // 2) * Pt, t + 1),
               ("bottom inside", (-(Pt // 2) + 1) * Pt, t), ("first lifted (bottom)", (-(Pt // 2) + 1) * Pt - 1, t + 1)]
        for nm, x, rung in pts:
            st = C.State.ingest(CFG1, x, "N7", 0)
            G, Ad = st.pair()
            exp_mod = (P[rung], A[rung]) if rung > 0 else (M, M + 1)
            star_ok = True
            if st.star:
                star_ok = all(r.val == x % r.mod for r in st.star) and [r.mod for r in st.star] == [P[rung], A[rung], P[rung] - 1]
            row = ((G.mod, Ad.mod) == exp_mod and star_ok and st.boundary_X() == x and (len(st.star) == 3) == (rung > 0))
            ok_c = ok_c and row
            L.append("N7.2.1 (c) t=%d %-22s digits(x)=%d pair moduli digits=(%d,%d) expected rung %d: %s star readings equal oracle=%s boundary_X()==x: %s" % (
                t, nm, len(str(abs(x))), len(str(G.mod)), len(str(Ad.mod)), rung, "match" if (G.mod, Ad.mod) == exp_mod else "MISMATCH", star_ok, st.boundary_X() == x))
    V.append(("N7.2.1", "(c) rung binding", ok_c))
    # (d) held star readings of ingested states equal the oracle for t = 1..5: LCG states inside each rung window
    gd = LCG(700005 + 13)
    dbad = {}
    dn = {}
    for t in range(1, 6):
        lo_mag = (P[t - 1] // 2) * P[t - 1]                  # first |x| outside rung t-1
        hi_mag = (P[t] // 2 - 1) * P[t]                      # last |x| inside rung t, both signs
        nb = 0
        cnt = 0
        for _ in range(Q(200, 10)):
            mag = lo_mag + gd.bits(P[t].bit_length() + 64) % (hi_mag - lo_mag)
            x = -mag if gd.below(2) else mag
            st = C.State.ingest(CFG1, x, "N7", 0)
            G, Ad = st.pair()
            ok_ = ((G.mod, Ad.mod) == (P[t], A[t]) and len(st.star) == 3 and all(r.val == x % r.mod for r in st.star)
                   and [r.mod for r in st.star] == [P[t], A[t], P[t] - 1] and st.boundary_X() == x
                   and st.K_star(C.Reading(A[t], x, "N7", 0), P[t] // M, 1) == (x // M) % A[t])
            nb += not ok_
            cnt += 1
        dbad[t] = nb
        dn[t] = cnt
    L.append("N7.2.1 (d) held star readings (P_t, P_t + 1, P_t - 1) of ingested states inside rung t equal the oracle, pair moduli (P_t, A_t), boundary_X()==x, K_star exact: LCG states per rung %s (seed 700005 + 13 stream), mismatches per rung %s" % (dn, dbad))
    V.append(("N7.2.1", "(d) held star readings equal the oracle for t = 1..5", sum(dbad.values()) == 0 and all(v > 0 for v in dn.values())))
    # mutants (per rung)
    refused_e = refused_c = att_e = att_c = 0
    dis_e, dis_c, dis_w, dis_sh, n_m = {}, {}, {}, {}, {}
    gen = LCG(700005 + 7)
    for t in range(6):
        dis_e[t] = dis_c[t] = dis_w[t] = dis_sh[t] = n_m[t] = 0
        for _ in range(Q(40, 8)):
            x = gen.sample(200)
            st = C.State.ingest(CFG1, x, "N7", 0)
            r = C.Reading(A[t], x, "N7", 0)
            K = (x // M) % A[t]
            att_e += 1
            try:
                st.K_star(r, P[t] // M, -1)
            except C.ContractViolation as e:
                refused_e += "gate 5" in str(e)
            if t >= 1:
                att_c += 1
                try:
                    st.K_star(r, 1, 1)
                except C.ContractViolation as e:
                    refused_c += "gate 5" in str(e)
            n_m[t] += 1
            dis_e[t] += ((-(P[t] // M) * (st.g.val - r.val)) % A[t]) != K                  # MUTANT: e = -1, gate bypassed
            if t >= 1:
                dis_c[t] += ((1 * (st.g.val - r.val)) % A[t]) != K                           # MUTANT: c = 1, gate bypassed
            wr = C.Reading(A[(t + 1) % 6], x, "N7", 0)
            dis_w[t] += ((P[t] // M) * (st.g.val - wr.val)) % A[t] != K                      # MUTANT: the anchor reading of another rung
            tp = 1 if t != 1 else 2
            dis_sh[t] += ((P[t] // M) * ((x % P[tp]) - r.val)) % A[t] != K                   # MUTANT: the shell reading x mod P_t' of another rung
    L.append("N7.2.1 mutants: sign flip e=-1 refused with 'gate 5': %d of %d attempts (t = 0..5) ; c replaced by 1 refused with 'gate 5': %d of %d (t = 1..5) ; gate bypassed, disagreements with the oracle per rung t=0..5: e=-1 %s of %s, c=1 (t>=1) %s, anchor of another rung %s, shell of another rung %s" % (
        refused_e, att_e, refused_c, att_c, list(dis_e.values()), list(n_m.values()), [dis_c[t] for t in range(1, 6)], list(dis_w.values()), list(dis_sh.values())))
    V.append(("N7.2.1", "mutants refused at gate 5 and disagree with the oracle at every required rung",
              refused_e == att_e and refused_c == att_c and all(dis_e[t] > 0 for t in range(6)) and all(dis_c[t] > 0 for t in range(1, 6))
              and all(dis_w[t] > 0 for t in range(6)) and all(dis_sh[t] > 0 for t in range(6))))
    # drop-star control
    agree = disagree = 0
    split_ok = True
    gen = LCG(700005 + 11)
    pts = []
    for K0 in list(range(15010, 15021)) + [-k for k in range(15010, 15021)]:
        for g0 in (0, 7, M - 1):
            pts.append(K0 * M + g0)
    pts += [gen.sample(60) for _ in range(Q(3000, 100))]
    nl = 0
    for x in pts:
        st = C.State.ingest(CFG1, x, "N7", 0)
        K0 = x // M
        lifted = len(st.star) == 3
        nl += lifted
        d = st.but(star=())
        same = d.boundary_X() == x
        agree += same
        disagree += not same
        if lifted:
            split_ok = split_ok and (same == (abs(K0) <= 15015))
        else:
            split_ok = split_ok and same and abs(K0) <= 15014
    L.append("N7.2.1 drop-star control (State.but(star=()) then boundary_X()): states=%d lifted=%d ; agree=%d disagree=%d ; exact split 'agree iff |K_0| <= 15015' holds for every state: %s" % (len(pts), nl, agree, disagree, split_ok))
    V.append(("N7.2.1", "drop-star split", split_ok and disagree > 0))
    return task_result(L, V)


def t_epoch():
    L, V = [], []
    A0 = M + 1
    P1_ = M * A0
    A1 = P1_ + 1
    half = (A1 - 1) // 2
    sg = lambda c, n: c if 2 * c < n else c - n
    num1 = lambda K: (K % A1) - (K % A0)
    num2 = lambda K: sg(K % A1, A1) - (K % A0)
    num3 = lambda K: sg(K % A1, A1) - sg(K % A0, A0)
    L.append("N7.2.2 constants: A_0=%d A_1=%d P_1=%d = M*A_0 ; A_1 = A_0*M + 1 = %s ; (A_1-1)/2 = %d = 15015*A_0 = %s ; gcd(A_0, A_1) = %d" % (A0, A1, P1_, A1 == A0 * M + 1, half, half == 15015 * A0, gcd(A0, A1)))
    # ---- N7.2.2: V1 on K0 >= 0
    def pos_points():
        for K in range(Q(300000, 2000)):
            yield K
        for j in range(Q(M + 1, 50)):
            for e in (-1, 0, 1):
                K = j * A0 + e
                if 0 <= K < A1:
                    yield K
        g = LCG(700006)
        for _ in range(Q(100000, 500)):
            yield g.next() % A1
        for K in (A1 - 3, A1 - 2, A1 - 1):
            yield K
    n = bad = 0
    mut_div = mut_sign = mut_zero = 0
    for K in pos_points():
        n += 1
        nu = num1(K)
        x = K * M + K % 7919
        orc = x // P1_
        repo = ((x % P1_) - (x % A1)) % A1
        ok = nu % A0 == 0 and nu // A0 == K // A0 == orc == repo
        if not ok:
            bad += 1
        mut_div += (nu // A1) != K // A0
        mut_sign += ((K % A0 - K % A1) // A0) != K // A0
        mut_zero += 0 != K // A0
    L.append("N7.2.2 V1 as printed, K_0 in [0, A_1): points=%d ; numerator divisible by A_0, quotient == K_0 // A_0 == X // P_1 == (X mod P_1 - X mod A_1) mod A_1 : failures=%d" % (n, bad))
    L.append("N7.2.2 mutants (must disagree): divisor A_1 instead of A_0 disagrees on %d, sign swapped on %d, E = 0 on %d of %d points" % (mut_div, mut_sign, mut_zero, n))
    outside = [A1, A1 + 1, 2 * A1, 2 * A1 + 5, A1 * A0, A1 * A0 + 3]
    pred_ok = 0
    for K in outside:
        nu = num1(K)
        pred = (K // A1) % A0 == 0
        obs = nu % A0 == 0
        pred_ok += pred == obs
        L.append("N7.2.2 outside point K_0=%d: m = K_0 // A_1 = %d ; predicted integral=%s observed integral=%s ; quotient==K_0//A_0: %s" % (K, K // A1, pred, obs, obs and nu // A0 == K // A0))
    V.append(("N7.2.2", "V1 on K0 in [0,A1)", bad == 0 and mut_div > 0 and mut_sign > 0 and mut_zero > 0 and pred_ok == len(outside)))
    # ---- N7.2.3: V1 negative
    g = LCG(700006 + 3)
    neg = list(range(-Q(100000, 500), 0)) + [-1 - g.next() % (A1 - 1) for _ in range(Q(100000, 500))] + [-half]
    integral = sum(1 for K in neg if num1(K) % A0 == 0)
    ex = neg[0], neg[Q(100000, 500) // 2], neg[-1]
    L.append("N7.2.3 V1 as printed on negative K_0 (dense [-100000,0), 100000 LCG points in (-A_1,0) seed 700009, and -(A_1-1)/2): points=%d ; integral quotients=%d (predicted 0) ; examples K_0=%s numerators mod A_0 = %s" % (len(neg), integral, list(ex), [num1(K) % A0 for K in ex]))
    v3_int = sum(1 for K in neg if num3(K) % A0 == 0)
    v3_near = sum(1 for K in neg if num3(K) % A0 == 0 and num3(K) // A0 == (K + (A0 - 1) // 2) // A0)
    L.append("N7.2.3 recorded (not gated): V3 (both residues signed) on the same points: integral=%d, equals nearest-integer quotient floor((K_0+15015)/A_0)=%d" % (v3_int, v3_near))
    V.append(("N7.2.3", "V1 as printed holds on signed K_0 (prediction: it does not)", integral == len(neg)))
    # ---- N7.2.4: V2
    def v2_points():
        for K in range(-Q(300000, 1000), Q(300000, 1000)):
            yield K
        for j in range(-Q(M, 50), Q(M, 50) + 1):
            for e in (-1, 0, 1):
                yield j * A0 + e
        for e in range(-2, 3):
            yield half + e
            yield -half + e
        g2 = LCG(700007)
        for _ in range(Q(100000, 500)):
            yield g2.next() % (8 * A1) - 4 * A1
    n = bad_in = bad_out = n_in = n_out = pred_mis = integ_in = 0
    mut_euclid = mut_mod0 = 0
    for K in v2_points():
        n += 1
        nu = num2(K)
        integral_ = nu % A0 == 0
        correct = integral_ and nu // A0 == K // A0
        inside = abs(K) <= half
        m_ = (K - sg(K % A1, A1)) // A1
        pred_int = m_ % A0 == 0
        if inside:
            n_in += 1
            x = K * M + K % 7919
            if not (correct and nu // A0 == x // P1_):
                bad_in += 1
        else:
            n_out += 1
            if correct:
                bad_out += 1
        if integral_ != pred_int or (correct != inside):
            pred_mis += 1
        mut_euclid += not (num1(K) % A0 == 0 and num1(K) // A0 == K // A0)
        mut_mod0 += ((sg(K % A0, A0) - K % A0) // A0) != K // A0
    L.append("N7.2.4 V2 (outer class signed, inner Euclidean): points=%d inside |K_0|<=450915465: %d, failures inside=%d ; outside: %d, points that are still correct outside=%d ; predicted-vs-observed (integral iff A_0 | m', correct iff inside) differences=%d" % (n, n_in, bad_in, n_out, bad_out, pred_mis))
    for K in (half, half + 1, -half, -half - 1):
        nu = num2(K)
        L.append("N7.2.4 sharp edge K_0=%d: V2 numerator mod A_0 = %d, integral=%s, quotient=%s, K_0 // A_0 = %d" % (K, nu % A0, nu % A0 == 0, (nu // A0) if nu % A0 == 0 else "non-integral", K // A0))
    L.append("N7.2.4 mutants (must disagree): outer class Euclidean (V1) fails on %d of %d points ; outer class modulo A_0 instead of A_1 disagrees on %d of %d points" % (mut_euclid, n, mut_mod0, n))
    # contract cross-check (CRAM). Gate part: lifted states (pair (P_1, A_1)) with 15015 <= |K_0| <= 450915465, i.e. the lifted states inside V2's own window.
    # FRICTION (declared): the prereg sentence says "|x| below the second lift", which reaches |K_0| up to 450915465*30031 (about 1.35 * 10^13) and so beyond V2's
    # window |K_0| <= 450915465 fixed by the same node's sharp-edge clause; the two sentences cannot both hold beyond the window. The gate part therefore uses
    # the V2 window; a recorded extra part (not gated against V2) covers the rest of rung 1 and checks only the contract's own K_signed() against X // P_1.
    g3 = LCG(700008)
    nin = badin = nout = badout_v2 = badout_contract = 0
    for i in range(Q(60000, 400)):
        sgn = -1 if g3.below(2) else 1
        K0 = sgn * (15015 + g3.next() % (half - 15015 + 1))
        x = K0 * M + g3.next() % M
        st = C.State.ingest(CFG1, x, "N7", 0)
        nu = num2(K0)
        lifted_ok = len(st.star) == 3 and st.pair()[0].mod == P1_ and x // M == K0
        nin += 1
        badin += not (lifted_ok and nu % A0 == 0 and st.K_signed() == x // P1_ == nu // A0)
    top = (HALF1 - 1) * A0                               # K_0 bound that keeps both signs inside rung 1: |x| < 450915464 * P_1
    for i in range(Q(20000, 200)):
        sgn = -1 if g3.below(2) else 1
        K0 = sgn * (half + 1 + g3.next() % (top - 1 - half))
        x = K0 * M + g3.next() % M
        st = C.State.ingest(CFG1, x, "N7", 0)
        nu = num2(K0)
        lifted_ok = len(st.star) == 3 and st.pair()[0].mod == P1_ and x // M == K0
        nout += 1
        badout_contract += not (lifted_ok and st.K_signed() == x // P1_ == K0 // A0)
        badout_v2 += (nu % A0 == 0 and nu // A0 == K0 // A0)
    n0 = bad0 = 0
    for _ in range(Q(20000, 200)):
        x = g3.next() % (30029 * M) - 15014 * M
        st = C.State.ingest(CFG1, x, "N7", 0)
        nu = num2(x // M)
        okk = len(st.star) == 0 and nu % A0 == 0 and nu // A0 == (0 if x >= 0 else -1) == x // P1_
        n0 += 1
        bad0 += not okk
    L.append("N7.2.4 contract cross-check (CRAM, seed 700008), gate part: %d lifted states with 15015 <= |K_0| <= 450915465 (pair (P_1, A_1), x below the second lift): State.K_signed() == X // P_1 == V2(K_0) failures=%d ; %d rung-0 states: rung-1 winding is 0 for x>=0 and -1 for x<0 and equals V2 and X // P_1, failures=%d" % (
        nin, badin, n0, bad0))
    L.append("N7.2.4 extra, recorded and not gated against V2 (FRICTION: the prereg sentence reads 'below the second lift', V2's window is smaller): %d lifted states with 450915465 < |K_0| < 450915464*30031 (rest of rung 1, both signs): contract State.K_signed() != X // P_1 failures=%d (contract exact in the whole rung-1 window) ; V2 still equals K_0 // A_0 on %d of them (expected 0: V2 lost its window)" % (nout, badout_contract, badout_v2))
    badl = badin + badout_contract
    bad0 = bad0 + badout_v2
    V.append(("N7.2.4", "V2 inside window, sharp edge, contract cross-check", bad_in == 0 and bad_out == 0 and pred_mis == 0 and badl == 0 and bad0 == 0 and mut_euclid > 0 and mut_mod0 > 0))
    return task_result(L, V)


def gtrans(P, r, A, s, b):
    d = gcd(P, A)
    a = A // d
    h = b // gcd(P, b)
    if h == 1:
        return r % b
    if a % h:
        return None
    q = (((s - r) // d) * pow(P // d, -1, a)) % a
    return ((r % b) + (P % b) * (q % b)) % b


def t_hot():
    L, V = [], []
    def pick(r36, o, mod):
        return [c for c in (r36, r36 + 36) if (c - o) % mod == 0]
    def lift(r36, o584):
        c = pick(r36, o584, 8)
        assert len(c) == 1
        return c[0], o584 % 73
    def bread(r, a):
        return r + 72 * ((r - a) % 73)
    # (a) exhaustive 5256
    bad = brd = 0
    for x in range(5256):
        r72, a73 = lift(x % 36, x % 584)
        bad += (r72, a73) != (x % 72, x % 73)
        brd += bread(r72, a73) != x
    L.append("N7.2.5 (a) hot lift over all 5256 states x in [0,5256): (r_72, a_73) from (r_36, x mod 584) vs (x mod 72, x mod 73) failures=%d ; boundary read x = r_72 + 72*((r_72 - a_73) mod 73) failures=%d" % (bad, brd))
    ok_a = bad == 0 and brd == 0
    # (b) signed full period
    Lp = lcm(1332, 584)
    lo = -(Lp // 2)
    bad_b = 0
    m4 = m_al = m292 = m73 = 0
    for x in range(lo, lo + Lp):
        r36, o = x % 36, x % 584
        r72, a73 = lift(r36, o)
        bad_b += (r72, a73) != (x % 72, x % 73)
        t72 = x % 72
        c4 = pick(r36, o, 4)[0]
        m4 += c4 != t72
        m_al += r36 != t72
        c292 = pick(r36, x % 292, 4)[0]
        m292 += c292 != t72
        m73 += r36 != t72
    L.append("N7.2.5 (b) full signed period lcm(1332, 584) = %d, window [%d,%d): rule failures=%d ; mutants wrong: match mod 4 %d, always r_36 %d, observation mod 292 only %d, observation mod 73 only %d (predicted exactly %d each)" % (Lp, lo, lo + Lp, bad_b, m4, m_al, m292, m73, Lp // 2))
    # same for [0,5256)
    mm = [0, 0, 0, 0]
    for x in range(5256):
        t72 = x % 72
        r36, o = x % 36, x % 584
        mm[0] += pick(r36, o, 4)[0] != t72
        mm[1] += r36 != t72
        mm[2] += pick(r36, x % 292, 4)[0] != t72
        mm[3] += r36 != t72
    L.append("N7.2.5 (b') mutants over x in [0,5256): wrong counts %s (predicted exactly 2628 each)" % mm)
    ok_b = bad_b == 0 and m4 == m_al == m292 == m73 == Lp // 2 and mm == [2628] * 4
    # (c) mid-flight lift
    flight_bad = 0
    steps_total = 0
    for x0 in (0, 1000, 1300, 1331):
        r36, a37 = x0 % 36, x0 % 37
        lifted = False
        r72 = a73 = None
        for i in range(5256 - x0):
            x = x0 + i
            if not lifted:
                xb = r36 + 36 * ((r36 - a37) % 37)
                if xb != x:
                    flight_bad += 1
                if x == 1331:                      # the next step would leave [0, 1332): lift with an authentic observation of the same source
                    r72, a73 = lift(r36, x % 584)
                    lifted = True
                    if bread(r72, a73) != x:
                        flight_bad += 1
                    r72, a73 = (r72 + 1) % 72, (a73 + 1) % 73      # the lifted tray takes this step
                else:
                    r36, a37 = (r36 + 1) % 36, (a37 + 1) % 37
            else:
                if bread(r72, a73) != x:
                    flight_bad += 1
                r72, a73 = (r72 + 1) % 72, (a73 + 1) % 73
            steps_total += 1
        # after the loop the lifted tray moved past the last x; nothing stored
    L.append("N7.2.5 (c) mid-flight lift: start states {0,1000,1300,1331}, steps=%d, lift at x=1331 with an authentic mod-584 observation, boundary read compared with the oracle x at every step: failures=%d" % (steps_total, flight_bad))
    # (d) gtrans on the local frames, and agreement with State.transduce at shell M
    bad_d = 0
    n_d = 0
    for x in range(-666 - Q(5000, 0), 666 + Q(5000, 0)):
        n_d += 1
        bad_d += gtrans(36, x % 36, 37, x % 37, 74) != x % 74
    n_d2 = 0
    for x in range(-2628 - Q(5000, 0), 2628 + Q(5000, 0)):
        n_d2 += 1
        bad_d += gtrans(72, x % 72, 73, x % 73, 584) != x % 584
    refused3 = sum(1 for x in range(-500, 500) if gtrans(144, x % 144, 143, x % 143, 1001) is None and gtrans(144, x % 144, 77, x % 77, 1001) is None)
    L.append("N7.2.5 (d) gtrans shell 36 + sister 37 -> target 74 over %d states and shell 72 + sister 73 -> target 584 over %d states (full periods 1332 and 5256 plus margins): failures=%d ; shell 144 with ONE of the sisters 143 or 77 -> target 1001 refused (h=1001 does not divide 143 or 77): %d of 1000 states" % (n_d, n_d2, bad_d, refused3))
    ok_d = bad_d == 0 and refused3 == 1000
    # mutants: foreign observation, sign flip
    def lift_gated(tag36, r36, tag584, o584):
        """The lift as the source states it: both observations must carry the same source tag."""
        if tag36 != tag584:
            raise C.ContractViolation("hot lift: SameSource tag differs (%r vs %r)" % (tag36, tag584))
        return lift(r36, o584)
    refused_src = 0
    for x in range(5256):
        try:
            lift_gated("src-A", x % 36, "src-B", x % 584)
        except C.ContractViolation:
            refused_src += 1
    same_ok = sum(1 for x in range(5256) if lift_gated("src-A", x % 36, "src-A", x % 584) == (x % 72, x % 73))
    foreign_none = foreign_wrong = 0
    for x in range(5256):
        c_ = pick(x % 36, (x + 1) % 584, 8)                  # observation of another source (x + 1): may match neither candidate or the wrong one
        if len(c_) != 1:
            foreign_none += 1
            foreign_wrong += 1
        elif (c_[0], ((x + 1) % 584) % 73) != (x % 72, x % 73):
            foreign_wrong += 1
    foreign4_wrong = 0
    for x in range(5256):
        c4 = pick(x % 36, (x + 4) % 584, 8)                  # observation of x + 4: agrees with x mod 4, differs mod 8, so exactly one candidate matches
        foreign4_wrong += (len(c4) != 1) or (c4[0], ((x + 4) % 584) % 73) != (x % 72, x % 73)
    flip_ref = flip_wrong = flip_n = 0
    for x in range(-20000, 20000):
        flip_n += 1
        flip_ref += gtrans(72, x % 72, 71, x % 71, 584) is None
        q = (((x % 71) - (x % 72)) * pow(72, -1, 71)) % 71        # MUTANT: gate bypassed, K read from the (72, 71) pair
        flip_wrong += ((x % 72) % 584 + (72 % 584) * q) % 584 != x % 584
    L.append("N7.2.5 mutants: observation from another source refused by the SameSource tag %d of 5256 attempts (same-source control admitted and exact on %d of 5256) ; with the tag ignored: observation of x+1 gives wrong or unmatched lifts %d of 5256 (of which no candidate matches: %d), observation of x+4 (same mod 4, different mod 8) gives wrong lifts %d of 5256 ; sign-flipped frame (72, 71) for target 584 over x in [-20000,20000): refused by the gate %d of %d, gate bypassed wrong on %d of %d" % (
        refused_src, same_ok, foreign_wrong, foreign_none, foreign4_wrong, flip_ref, flip_n, flip_wrong, flip_n))
    # gtrans agrees with State.transduce at shell M (already N7.0 (i)); recompute quickly here
    stx = C.State.ingest(CFG1, 123456789, "N7", 0)
    agree_M = all(gtrans(M, stx.g.val, 584, stx.sis[584].val, b) == stx.transduce(b) for b in (8, 24, 292, 2920, 37960))
    L.append("N7.2.5 (e) gtrans with shell M and sister 584 equals State.transduce for targets 8, 24, 292, 2920, 37960 at x=123456789: %s" % agree_M)
    ok_m = foreign_wrong > 0 and foreign4_wrong > 0 and flip_ref == flip_n and flip_wrong > 0 and refused_src == 5256 and same_ok == 5256 and agree_M
    V.append(("N7.2.5", "hot lift (a)-(e) and mutants", ok_a and ok_b and flight_bad == 0 and ok_d and ok_m))
    return task_result(L, V)


def t_star():
    L, V = [], []
    rows = [(36, 74, 37, 35, 1260, 2), (72, 584, 73, 71, 5112, 440)]
    ok = True
    for sh, tg, up, dn, wit, diff in rows:
        agree = wit % sh == 0 and wit % dn == 0
        d = wit % tg
        ok = ok and agree and d == diff and lcm(sh, up) % tg == 0
        L.append("N7.2.6 shell %d target %d: observations (%d,%d) lcm %d divisible by target: %s ; flipped (%d,%d): 0 and %d agree mod %d and %d (%s), differ by %d mod %d (table says %d)" % (
            sh, tg, sh, up, lcm(sh, up), lcm(sh, up) % tg == 0, sh, dn, wit, sh, dn, agree, d, tg, diff))
    wit3 = lcm(144, 145, 77)
    d3 = wit3 % 1001
    ok = ok and wit3 == 1607760 and d3 == 154 and lcm(144, 143, 77) % 1001 == 0
    L.append("N7.2.6 shell 144 target 1001: observations (144,143,77) lcm %d divisible by 1001: %s ; flipped (144,145,77) lcm %d (table 1,607,760): differ by %d mod 1001 (table says 154)" % (lcm(144, 143, 77), lcm(144, 143, 77) % 1001 == 0, wit3, d3))
    loc = pool = poolM = 0
    for s in [(a, b, c) for a in (1, -1) for b in (1, -1) for c in (1, -1)]:
        o1, o2, o3 = (36, 36 + s[0]), (72, 72 + s[1]), (144, 144 + s[2], 77)
        l_ = (lcm(*o1) % 74 == 0, lcm(*o2) % 584 == 0, lcm(*o3) % 1001 == 0)
        allo = lcm(36, 36 + s[0], 72, 72 + s[1], 144, 144 + s[2], 77)
        p_ = (allo % 74 == 0, allo % 584 == 0, allo % 1001 == 0)
        pm = lcm(allo, M)
        pM = (pm % 74 == 0, pm % 584 == 0, pm % 1001 == 0)
        loc += all(l_)
        pool += all(p_)
        poolM += all(pM)
        L.append("N7.2.6 signs %s local (74,584,1001) readable=%s pooled=%s pooled with M=%s" % (["+" if v > 0 else "-" for v in s], l_, p_, pM))
    L.append("N7.2.6 sign choices that supply all three targets: local %d, pooled %d, pooled with the primary %d (predicted 1, 1, 2)" % (loc, pool, poolM))
    ok = ok and loc == 1 and pool == 1 and poolM == 2
    V.append(("N7.2.6", "table numbers and sign uniqueness", ok))
    return task_result(L, V)


def t_clock():
    L, V = [], []
    A0 = M + 1
    names = set()
    def K0u(st):
        return (st.g.val - st.adj.val) % A0
    def window(label, x0, n, v, expect_lifts):
        st = C.State.ingest(CFG1, x0, "N7", 0)
        names.update(vars(st).keys())
        ticks0 = pred0 = bad0 = ticksA = predA = badA = badX = badR = 0
        lifts = []
        mut = 0
        wraps = 0
        for i in range(n):
            x_after = x0 + v * (i + 1)
            gb = st.g.val
            Kb = K0u(st)
            Gb, Ab = st.pair()
            Kab = st.K_signed()
            st = st.step_add(v, i + 1)
            Ga, Aa = st.pair()
            dK0 = (K0u(st) - Kb) % A0
            pred_dk = (1 if gb == M - 1 else 0) if v == 1 else ((A0 - 1) if gb == 0 else 0)
            tick = dK0 != 0
            ticks0 += tick
            pred0 += pred_dk != 0
            bad0 += dK0 != pred_dk
            wraps += (gb == M - 1) if v == 1 else (gb == 0)
            # a tick wrongly predicted one step early (r = M-2) for the mutant check
            mpred = (gb == M - 2) if v == 1 else (gb == 1)
            mut += mpred != tick
            if Ga.mod != Gb.mod:
                lifts.append((i, x0 + v * i, len(str(Ga.mod))))
                badR += st.K_signed() != x_after // Ga.mod
            else:
                dKa = (st.K_signed() - Kab) % Aa.mod
                pa = (1 if Gb.val == Gb.mod - 1 else 0) if v == 1 else ((Aa.mod - 1) if Gb.val == 0 else 0)
                ticksA += dKa != 0
                predA += pa != 0
                badA += dKa != pa
            if st.boundary_X() != x_after:
                badX += 1
            for r in list(st.lanes.values()) + [st.g, st.adj, st.low] + list(st.sis.values()) + list(st.star):
                if r.val != x_after % r.mod:
                    badR += 1
                    break
        names.update(vars(st).keys())
        exp = [e for e in expect_lifts]
        got = [l[1] for l in lifts]
        okl = got == exp
        L.append("N7.2.7 %s: x0=%d steps=%d dir=%+d wraps crossed=%d ; rung-0 winding K0 ticks observed=%d predicted=%d, exceptions=%d ; active-pair ticks observed=%d predicted=%d exceptions=%d ; lift steps from x=%s (expected %s) equal=%s ; boundary_X mismatches=%d ; held-reading or post-lift mismatches=%d ; mutant tick at r=M-2 mismatches=%d (expected %d)" % (
            label, x0, n, v, wraps, ticks0, pred0, bad0, ticksA, predA, badA, got, exp, okl, badX, badR, mut, 2 * wraps))
        ok = bad0 == 0 and badA == 0 and badX == 0 and badR == 0 and okl and ticks0 == pred0 == wraps and mut == 2 * wraps
        V.append(("N7.2.7", label, ok))
    nn = Q(2 * M + 10, 400)
    window("U1", M - 3, nn, 1, [])
    window("U2", -M - 3, nn, 1, [])
    window("U3", 7 * M + 12345, nn, 1, [])
    window("U4 first contract lift", 15014 * M - 3, nn if not QUICK else 2 * M + 10, 1, [15015 * M - 1])
    window("U5 first rung-1 wrap at M(M+1)", P1 - M - 3, nn, 1, [])
    window("U6 negative rung-1 wrap", -P1 - M - 3, nn, 1, [])
    window("U7 second lift (top edge of rung 1)", HALF1 * P1 - 200, 400, 1, [HALF1 * P1 - 1])
    window("D1 negative first lift, stepping down", -15014 * M + M + 3, nn if not QUICK else 2 * M + 10, -1, [-15014 * M])
    window("D2 negative second lift, stepping down", -(HALF1 - 1) * P1 + 200, 400, -1, [-(HALF1 - 1) * P1])
    forbidden = [n for n in sorted(names) if n in ("K", "k", "q", "E", "epoch", "counter") or n.lower().startswith(("k_", "epoch", "count", "carry", "tick", "roll"))]
    L.append("N7.2.7 structural control: fields held by State across every window = %s ; stored K / epoch / counter / carry / tick / roll fields = %s" % (sorted(names), forbidden))
    class KCached(C.State):
        pass
    probe = KCached(CFG1, {}, None, {}, None, None, "x", 0)
    probe.K_cache = 5
    flagged = [n for n in vars(probe) if n.lower().startswith(("k_", "epoch", "count", "carry", "tick", "roll"))]
    L.append("N7.2.7 mutant: a State subclass that stores a K cache is flagged by the same check: %s" % flagged)
    V.append(("N7.2.7", "no stored K, mutant flagged", not forbidden and flagged == ["K_cache"]))
    # one-tray step mutant (T08b), in rung 0 and lifted
    ref = att = 0
    for x in (12345, 15014 * M + 5, -(15014 * M + 5), 10 ** 25):
        base = C.State.ingest(CFG1, x, "N7", 0)
        moved = base.step_add(1, 0)
        for a in SCHED:
            att += 1
            try:
                moved.but(sis={**moved.sis, a: base.sis[a]}).admit()
            except C.ContractViolation as e:
                ref += "(T05)" in str(e)
    L.append("N7.2.7 mutant: single-tray step (one sister not moved by the Update Law) refused at admit with gate (T05): %d of %d (states in rung 0, lifted, and past rung 3)" % (ref, att))
    V.append(("N7.2.7", "single-tray step refused", ref == att))
    L.append("N7.2.7 source ledger count T29 = 58,830 ticks: ledger is not in the repository; printed beside the observed tick counts above, not reproduced")
    return task_result(L, V)


def gitgrep_all(repo, patterns):
    """One read-only `git grep -o` pass at the pinned commit; returns {pattern: sorted files}."""
    cmd = ["git", "-C", repo, "grep", "-I", "-o", "-F"]
    for pt in patterns:
        cmd += ["-e", pt]
    cmd.append(COMMIT)
    p = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    out = {pt: set() for pt in patterns}
    for l in p.stdout.splitlines():
        parts = l.split(":", 2)
        if len(parts) == 3 and parts[2] in out:
            out[parts[2]].add(parts[1])
    return {k: sorted(v) for k, v in out.items()}


def t_greps():
    L, V = [], []
    names = ["RETAIN_K", "invert_transduction", "PROJECTIVE_BLIND", "FHEWorker"] + ["E-X%d" % i for i in range(1, 8)] + [
        "exact_divide_state", "E-DIV-", "T-ODC", "T-X-", "nnp_arrow_scale", "project_with_lift", "check_continuum_lift_fpd"]
    ups = [UPLOADS + "/2b252e83-5th_operator_dec_30.txt", UPLOADS + "/d55a71ce-5th_2.txt"]
    ra = gitgrep_all(REPLAY, names)
    rb = gitgrep_all(REPO, names)
    L.append("N7.3.1 git grep -F -o at commit %s (read only, one pass per tree): file counts in the replay clone / the repository object store / the two upload texts (occurrences)" % COMMIT)
    absent = []
    for nm in names:
        a, b = ra[nm], rb[nm]
        u = 0
        for f in ups:
            u += open(f, encoding="utf-8", errors="replace").read().count(nm)
        L.append("G name=%s replay_files=%d repo_files=%d uploads_occurrences=%d %s" % (nm, len(a), len(b), u, ("files=%s" % a[:6]) if a else "BLOCKED(not in this repo)"))
        if not a and not b:
            absent.append(nm)
    L.append("N7.3.1 absent from the repository (BLOCKED(not in this repo)): %s" % absent)
    L.append("N7.3.1 the ledger test ids T01..T49 (T06, T06i, T07s, T03a-e, T29, T-X-*, T-ODC, T31) are statements of the source; searched as names above where they are code names")
    V.append(("N7.3.1", "name table printed for both trees", True))
    return task_result(L, V)


def clone_state():
    import hashlib
    a = subprocess.run(["git", "-C", REPLAY, "status", "--porcelain=v1"], capture_output=True, text=True, errors="replace").stdout
    b = subprocess.run(["git", "-C", REPLAY, "diff", "--no-ext-diff"], capture_output=True, text=True, errors="replace").stdout
    return hashlib.sha256((a + "\0" + b).encode("utf-8", "replace")).hexdigest(), len(a.splitlines())


def t_replay():
    L, V = [], []
    ok_all = True
    h0, n0 = clone_state()
    for script in ("tools/check_continuum_lift_fpd.py", "tools/check_winding_engine.py", "tools/check_generalized_k_target_transport.py"):
        t0 = now_ms()
        p = subprocess.run([sys.executable, "-B", "-I", script], cwd=REPLAY, capture_output=True, text=True, errors="replace", timeout=900)
        ms = now_ms() - t0
        lines = [l for l in (p.stdout + p.stderr).splitlines() if l.strip()]
        key = [l for l in lines if any(w in l for w in ("PASS", "queries", "cases", "controls", "T03f", "readable", "status", "contract", "target"))]
        L.append("N7.3.2 %s rc=%d ms=%d output lines=%d" % (script, p.returncode, ms, len(lines)))
        for l in (key[:14] if key else lines[-6:]):
            L.append("    | " + l.strip()[:230])
        ok_all = ok_all and p.returncode == 0
    h1, n1 = clone_state()
    L.append("N7.3.2 the replay clone is untouched by these runs: git status/diff digest before %s after %s equal=%s (%d status lines before and after; the modified evidence files listed there predate this test)" % (h0[:16], h1[:16], h0 == h1, n0))
    V.append(("N7.3.2", "repo checkers rc 0 and clone untouched", ok_all and h0 == h1))
    return task_result(L, V)


def t_analogues():
    L, V = [], []
    ok1 = ok2 = ok3 = False
    fl = 12 / 4         # float value exists only inside this refusal test (a NEGATIVE control); never used in arithmetic
    try:
        C.State.ingest(CFG1, fl, "N7", 0)
    except C.ContractViolation as e:
        ok1 = "gate 2" in str(e)
        L.append("N7.3.4 (1) float injection (E-X6 analogue): State.ingest(<float>) refused: %s" % e)
    cnt = 0
    st = C.State.ingest(CFG1, 12345, "N7", 0)
    for b in REFUSED1[:20]:
        try:
            st.transduce(b)
        except C.ContractViolation as e:
            cnt += "gate 3 readability" in str(e)
    ok2 = cnt == 20
    L.append("N7.3.4 (2) aliasing capacity (E-X2 analogue): the 20 smallest refused targets %s refused with 'gate 3 readability': %d of 20" % (REFUSED1[:20], cnt))
    t05 = t03 = att = 0
    for cfg, tag in ((CFG1, "C1"), (CFG2, "C2")):
        base = C.State.ingest(cfg, 12345, "N7", 0)
        for a in cfg.sisters:
            att += 1
            bad_ = base.but(sis={**base.sis, a: C.Reading(a, base.sis[a].val + 1, base.source, base.event)})
            try:
                bad_.admit()
            except C.ContractViolation as e:
                if gcd(M, a) > 1:
                    t05 += "(T05)" in str(e)
                else:
                    t03 += "(T03f)" in str(e)
    ok3 = t05 + t03 == att
    L.append("N7.3.4 (3) phase-lock failure (E-X4 analogue): a sister shifted by +1 refused: %d of %d (T05 for d>1: %d, T03f for d=1: %d)" % (t05 + t03, att, t05, t03))
    L.append("N7.3.4 E-X1 (missing K) has no contract analogue: every transduction reads K; omission exists only as the mutant of N7.1.3. Mapping labelled HYPOTHESIS; E-X1..E-X6 stay BLOCKED in N7.3.1")
    V.append(("N7.3.4", "analogues refused", ok1 and ok2 and ok3))
    return task_result(L, V)


def build_chain():
    need = {292: 30, 146: 31, 73: 39}
    ex = set(SCHED) | {A_ADJ, A_LOW}
    blocks = {292: [], 146: [], 73: []}
    for b in range(2, 3000001):
        if b in ex:
            continue
        h = b // gcd(M, b)
        if h in blocks and len(blocks[h]) < need[h]:
            blocks[h].append(b)
    return blocks


def t_chain():
    L, V = [], []
    blocks = build_chain()
    chain = blocks[292] + blocks[146] + blocks[73]
    hs = {b: b // gcd(M, b) for b in chain}
    L.append("N7.3.3 chain of %d distinct targets (blocks h=292: %d, h=146: %d, h=73: %d): %s" % (len(chain), len(blocks[292]), len(blocks[146]), len(blocks[73]), chain))
    assert len(chain) == 100 and len(set(chain)) == 100
    # permutation inside blocks (LCG shuffle)
    gsh = LCG(700010)
    perm = []
    for h in (292, 146, 73):
        blk = list(blocks[h])
        for i in range(len(blk) - 1, 0, -1):
            j = gsh.below(i + 1)
            blk[i], blk[j] = blk[j], blk[i]
        perm += blk
    def run_chain(st, order, parents=None, corrupt=None, cdelta=1):
        """Hop 1 reads K from the original sister 584; hop i reads K only from the shell reading and the parent's derived reading."""
        g = st.g.val
        sis_m = dict(st.sis)
        stc = st.but(sis=sis_m)
        vals = {}
        for i, b in enumerate(order):
            via = 584 if i == 0 else (order[i - 1] if parents is None else order[parents[i]])
            q, a = stc.K_overlap(via)
            h = b // gcd(M, b)
            if a % h:
                raise C.ContractViolation("chain gate: h_b=%d does not divide the parent's reduced modulus %d" % (h, a))
            t = ((g % b) + (M % b) * (q % b)) % b
            if corrupt is not None and i == corrupt:
                t = (t + cdelta) % b
            sis_m[b] = C.Reading(b, t, st.source, st.event)
            vals[b] = t
        return vals, stc
    # states
    dense = list(range(-Q(5000, 100), Q(5000, 100)))
    lifts = []
    for nm, c in LIFT_CENTERS:
        lifts += list(range(c - Q(50, 5), c + Q(50, 5)))
    smp = samples(700009, 0, Q(1400, 40), 200)
    states = dense + lifts + smp
    gpar = LCG(700010 + 1)
    def admit_gate(stc):
        """None when admitted; otherwise the contract gate that refused: 'T05', 'T03f', 'O8' or 'other'."""
        try:
            stc.admit()
            return None
        except C.ContractViolation as e:
            m = str(e)
            return "T05" if "(T05)" in m else ("T03f" if "(T03f)" in m else ("O8" if "(O8)" in m else "other"))
    bad_base = bad_direct = bad_alt = bad_perm = n = n_alt = admit_ok = admit_n = 0
    for idx, x in enumerate(states):
        st = C.State.ingest(CFG1, x, "N7", 0)
        vals, stc = run_chain(st, chain)
        n += 1
        for b in chain:
            if vals[b] != x % b:
                bad_base += 1
            if st.transduce(b) != vals[b]:
                bad_direct += 1
        parents = [None] + [gpar.below(i) for i in range(1, 100)]      # any earlier hop; every earlier h is a multiple of h_i by construction
        v2, _ = run_chain(st, chain, parents)
        n_alt += 1
        bad_alt += sum(v2[b] != vals[b] for b in chain)
        v3, _ = run_chain(st, perm)
        bad_perm += sum(v3[b] != x % b for b in perm)
        if idx % 4 == 0:
            admit_n += 1
            admit_ok += admit_gate(stc) is None
    L.append("N7.3.3 chain over %d signed states (dense [-5000,5000) %d, lift windows %d, LCG samples seed 700009 %d): hop values != oracle %d ; != direct read from the original sisters %d" % (n, len(dense), len(lifts), len(smp), bad_base, bad_direct))
    L.append("N7.3.3 on all %d states: random-parent reads (any earlier hop, seed 700011 stream) differ from the chain %d ; targets permuted inside the h-blocks (seed 700010) differ from the oracle %d ; on every 4th state the State with all 100 derived views + the schedule is admitted by State.admit(): %d of %d" % (n_alt, bad_alt, bad_perm, admit_ok, admit_n))
    # admit with the first j views
    res = {}
    sub = lifts[:Q(600, 60)]
    for j in (1, 10, 50, 100):
        okj = 0
        for x in sub:
            st = C.State.ingest(CFG1, x, "N7", 0)
            vals, stc = run_chain(st, chain[:j])
            okj += admit_gate(stc) is None
        res[j] = okj
    L.append("N7.3.3 admit() with the first j derived views on %d lift-window states: %s" % (len(sub), {j: "%d/%d" % (v, len(sub)) for j, v in res.items()}))
    # mutants as preregistered: +1 at hop j in {1, 50, 99}
    def mutant_run(j, dlt):
        refd = {"T05": 0, "T03f": 0, "O8": 0, "other": 0}
        wrong = tot = 0
        for x in sub:
            st = C.State.ingest(CFG1, x, "N7", 0)
            vals, stc = run_chain(st, chain, corrupt=j - 1, cdelta=dlt)
            tot += 1
            g_ = admit_gate(stc)
            if g_ is not None:
                refd[g_] += 1
            wrong += any(vals[b] != x % b for b in chain[j:])
        return refd, wrong, tot
    mres = {}
    for j in (1, 50, 99):
        mres[j] = mutant_run(j, 1)
    L.append("N7.3.3 mutants as preregistered, derived view corrupted by +1 at hop j (b_j, d_j = gcd(M, b_j)): " + " ; ".join(
        "j=%d b=%d d=%d: refused by admit %d/%d (T05 %d, T03f %d, other %d), states with a wrong downstream hop %d/%d" % (
            j, chain[j - 1], gcd(M, chain[j - 1]), sum(r[0].values()), r[2], r[0]["T05"], r[0]["T03f"], r[0]["O8"] + r[0]["other"], r[1], r[2]) for j, r in mres.items()))
    # additional controls, NOT in the prereg wording (recorded as extras): the lock-preserving corruption +d, and +1 at the coprime hop b = 73 (d = 1)
    extra = {}
    for label, j, dlt in (("+d at hop 1", 1, gcd(M, chain[0])), ("+d at hop 50", 50, gcd(M, chain[49])), ("+d at hop 99", 99, gcd(M, chain[98])),
                          ("+1 at the coprime hop b=73 (d=1)", chain.index(73) + 1, 1)):
        r = mutant_run(j, dlt)
        extra[label] = (r, dlt, chain[j - 1])
    L.append("N7.3.3 extras (not preregistered, recorded): " + " ; ".join(
        "%s (delta %d, b=%d): refused %d/%d (T05 %d, T03f %d, other %d), downstream wrong %d/%d" % (
            lab, dl, bb, sum(r[0].values()), r[2], r[0]["T05"], r[0]["T03f"], r[0]["O8"] + r[0]["other"], r[1], r[2]) for lab, (r, dl, bb) in extra.items()))
    L.append("N7.3.3 reading (derived, checked by the counts above): K_overlap divides (s - g) by d = gcd(M, b) with floor division, so a +1 shift of a derived view with d > 1 stays inside the lock slack and never changes the K read from it: it is caught by the T05 lock and does not propagate; a lock-preserving +d shift, or +1 at a coprime view, changes K, propagates, and is caught by admit")
    # wrong-parent gate
    refp = wrongp = 0
    tgt = blocks[292][0]
    par = blocks[73][0]
    for x in sub:
        st = C.State.ingest(CFG1, x, "N7", 0)
        v73, stc = run_chain(st, [par])
        q, a = stc.K_overlap(par)
        if a % (tgt // gcd(M, tgt)):
            refp += 1                                                   # the divisibility gate refuses this parent
        t = ((st.g.val % tgt) + (M % tgt) * (q % tgt)) % tgt           # MUTANT: divisibility gate bypassed
        wrongp += t != x % tgt
    L.append("N7.3.3 mutant: target %d (h=292) read from the derived view of %d (h=73): refused by the divisibility gate %d of %d ; gate bypassed, wrong on %d of %d" % (tgt, par, refp, len(sub), wrongp, len(sub)))
    ok_pos = (bad_base == bad_direct == bad_alt == bad_perm == 0 and admit_ok == admit_n and all(v == len(sub) for v in res.values()))
    ok_ref = all(sum(r[0].values()) == r[2] and r[0]["O8"] + r[0]["other"] == 0 for r in mres.values()) and all(sum(r[0].values()) == r[2] for r, _, _ in extra.values())
    ok_prop = all(r[1] > 0 for r in mres.values())
    ok_par = refp == len(sub) and wrongp > 0
    V.append(("N7.3.3", "100-hop chain positive checks (oracle, direct, alt parents, permuted, admit with j views)", ok_pos))
    V.append(("N7.3.3m", "preregistered +1 mutants refused by admit (T05 or T03f) in every tested state", ok_ref))
    V.append(("N7.3.3m", "preregistered +1 mutants propagate wrong downstream values on a counted set", ok_prop))
    V.append(("N7.3.3m", "wrong-parent mutant refused by the divisibility gate and wrong when bypassed", ok_par))
    return task_result(L, V)


# ------------------------------------------------------------------------------------------------ mutant post-processing
def post_mutants(res):
    L, V = [], []
    accs = []
    for nm in ("w_dense", "w_kslice", "w_lift", "w_samp_mut", "w_anchor1_"):
        r = res.get(nm)
        if r and "acc" in r["data"]:
            accs.append((nm, r["data"]["acc"]))
    r = res.get("w_anchor")
    if r:
        accs.append(("w_anchor(30031)", r["data"]["acc1"]))
    if not accs:
        return L, V
    tot = None
    for nm, a in accs:
        tot = a if tot is None else merge_acc(tot, a)
    L.append("N7.1.3 mutant windows merged: " + ", ".join("%s states=%d" % (nm, a["n"]) for nm, a in accs) + " ; total states %d" % tot["n"])
    L.append("N7.1.3 mutant table over the single-readable targets with h_b > 1 (%d targets): b h | omitted-K wrong / predicted / state-differences | under-resolved K by p: wrong / predicted / differences" % len(TL))
    zero = []
    dis = 0
    for t in TL:
        b = t["b"]
        row = "M b=%d h=%d | om %d/%d/%d |" % (b, t["h"], tot["om_w"][b], tot["om_p"][b], tot["om_d"][b])
        if tot["om_w"][b] == 0:
            zero.append((b, "omitted"))
        if tot["om_w"][b] != tot["om_p"][b]:
            dis += 1
        dis += tot["om_d"][b]
        for p in t["pr"]:
            k = (b, p)
            row += " p=%d: %d/%d/%d" % (p, tot["un_w"][k], tot["un_p"][k], tot["un_d"][k])
            if tot["un_w"][k] == 0:
                zero.append((b, "under p=%d" % p))
            if tot["un_w"][k] != tot["un_p"][k]:
                dis += 1
            dis += tot["un_d"][k]
        L.append(row)
    nmut = len(TL) + sum(len(t["pr"]) for t in TL)
    L.append("N7.1.3 summary: mutants (omitted-K per target + under-resolved per (target, prime)) = %d ; mutants that never disagree = %d %s ; predicted-vs-observed count or state differences = %d ; total omitted-K wrong evaluations %d, under-resolved wrong evaluations %d" % (
        nmut, len(zero), zero[:10], dis, sum(tot["om_w"].values()), sum(tot["un_w"].values())))
    V.append(("N7.1.3", "mutants disagree and equal closed forms", not zero and dis == 0 and len(TL) > 0))
    # C2 mutants
    c2 = []
    for nm in ("w_c2",):
        r = res.get(nm)
        if r:
            c2.append(r["data"]["acc"])
    r = res.get("w_anchor")
    if r:
        c2.append(r["data"]["acc2"])
    if c2:
        tot2 = c2[0]
        for a in c2[1:]:
            tot2 = merge_acc(tot2, a)
        zero2 = [b for b in tot2["om_w"] if tot2["om_w"][b] == 0] + [k for k in tot2["un_w"] if tot2["un_w"][k] == 0]
        dis2 = sum(tot2["om_d"].values()) + sum(tot2["un_d"].values()) + sum(1 for b in tot2["om_w"] if tot2["om_w"][b] != tot2["om_p"][b]) + sum(1 for k in tot2["un_w"] if tot2["un_w"][k] != tot2["un_p"][k])
        L.append("N7.1.5 C2 targets %s: merged states %d ; omitted-K wrong %s predicted %s ; mutants that never disagree %s ; predicted-vs-observed differences %d ; mismatches of the positive transduction %d" % (
            NEW2, tot2["n"], dict(tot2["om_w"]), dict(tot2["om_p"]), zero2, dis2, sum(tot2["bad"].values())))
        V.append(("N7.1.5", "C2 mutants disagree and equal closed forms", not zero2 and dis2 == 0 and sum(tot2["bad"].values()) == 0))
    # C2 refusal in C1 and readability facts
    ref1 = sum(1 for b in NEW2 if not CFG1.readable(b))
    cov2 = [CFG2.covering(b) for b in NEW2]
    L.append("N7.1.5 targets readable in C2 but not in C1: %d %s ; refused in C1: %d ; covering reading in C2: %s ; period of the 60061 reading M*60061 = %d" % (len(NEW2), NEW2, ref1, sorted(set(cov2)), M * 60061))
    V.append(("N7.1.5", "C1 refuses and C2 reads via 60061", ref1 == len(NEW2) and set(cov2) == {60061} and all(60061 % (b // gcd(M, b)) == 0 for b in NEW2) and 34 in NEW2 and 60061 in NEW2))
    return L, V


# ------------------------------------------------------------------------------------------------ scheduling
TASKS = [
    # name, function, args, estimated cost (seconds), section order
    ("oracle", t_oracle, (), 3),
    ("fibre", t_fibre, (), 10),
    ("classify", t_classify, (), 2),
    ("guards", t_guards, (), 3),
    ("sw260", t_sweep, (260, ""), 10),
    ("sw819", t_sweep, (819, ""), 4),
    ("sw242", t_sweep, (242, ""), 14),
    ("sw365", t_sweep, (365, ""), 55),
    ("sw584a", t_sweep, (584, "a"), 130),
    ("sw584b", t_sweep, (584, "b"), 130),
    ("xlate", t_xlate, (), 15),
    ("w_dense", t_w_dense, (), 45),
    ("w_kslice", t_w_kslice, (), 32),
    ("w_lift", t_w_lift, (), 14),
    ("w_samp_mut", t_w_samp_mut, (), 20),
    ("w_samp_pos1", t_w_samp_pos, (0,), 20),
    ("w_samp_pos2", t_w_samp_pos, (1,), 20),
    ("w_gslice", t_w_gslice, (), 35),
    ("w_anchor", t_w_anchor, (), 14),
    ("share", t_share, (), 14),
    ("w_c2", t_w_c2, (), 75),
    ("bypass", t_bypass, (), 25),
    ("unreadable", t_unreadable, (), 3),
    ("joint_bf", t_joint_bf, (), 12),
    ("repair", t_repair, (), 75),
    ("repair_full", t_repair_full, (), 50),
    ("tower", t_tower, (), 15),
    ("epoch", t_epoch, (), 25),
    ("hot", t_hot, (), 8),
    ("star", t_star, (), 1),
    ("clock", t_clock, (), 25),
    ("greps", t_greps, (), 6),
    ("replay", t_replay, (), 6),
    ("analogues", t_analogues, (), 2),
    ("chain", t_chain, (), 110),
]
ORDER = ["oracle", "fibre", "classify", "sw260", "sw819", "sw242", "sw365", "sw584a", "sw584b", "xlate", "w_dense", "w_kslice", "w_gslice", "w_lift",
         "w_samp_mut", "w_samp_pos1", "w_samp_pos2", "w_anchor", "share", "POST_MUT", "bypass", "unreadable", "joint_bf", "repair", "repair_full", "w_c2", "guards",
         "tower", "epoch", "hot", "star", "clock", "greps", "replay", "chain", "analogues"]


def run_bin(names, q):
    out = {}
    for nm in names:
        spec = next(t for t in TASKS if t[0] == nm)
        t0 = now_ms()
        prog("start %s" % nm)
        try:
            out[nm] = spec[1](*spec[2])
        except BaseException as e:      # a failing task is reported, never silent
            import traceback
            out[nm] = task_result(["TASK ERROR %s: %r" % (nm, e)] + traceback.format_exc().splitlines()[-6:], [("ERROR", nm, False)])
        out[nm]["ms"] = now_ms() - t0
        prog("done %s ms=%d" % (nm, out[nm]["ms"]))
    if q is not None:
        q.put(out)
    return out


def main():
    sel = [t for t in TASKS if (not ONLY or t[0] in ONLY)]
    bins = [[], []]
    load = [0, 0]
    for t in sorted(sel, key=lambda t: -t[3]):
        i = 0 if load[0] <= load[1] else 1
        bins[i].append(t[0])
        load[i] += t[3]
    print("scheduling: process A %s (est %ds) ; process B %s (est %ds)" % (bins[0], load[0], bins[1], load[1]))
    t_start = now_ms()
    ctx = mp.get_context("fork")
    q = ctx.Queue()
    w = ctx.Process(target=run_bin, args=(bins[1], q))
    w.start()
    res = run_bin(bins[0], None)
    try:
        other = q.get(timeout=3000)
    except Exception as e:
        w.terminate()
        sys.exit("N7 INCOMPLETE: worker returned no result (%r); no node verdict is reported" % (e,))
    w.join(timeout=60)
    res.update(other)
    lost = [t[0] for t in sel if t[0] not in res]
    if lost or w.exitcode != 0:
        sys.exit("N7 INCOMPLETE: missing tasks %s, worker exit code %r; no node verdict is reported" % (lost, w.exitcode))
    verdicts = []
    for key in ORDER:
        if key == "POST_MUT":
            try:
                L, V = post_mutants(res)
            except Exception as e:
                L, V = ["POST_MUT ERROR %r" % (e,)], [("ERROR", "post_mutants", False)]
            print("---- N7.1.3 / N7.1.5 mutant report (merged windows) ----")
            for l in L:
                print(l)
            verdicts += V
            continue
        r = res.get(key)
        if not r:
            continue
        print("---- task %s (ms=%d) ----" % (key, r["ms"]))
        for l in r["lines"]:
            print(l)
        verdicts += r["verdicts"]
    sw = [k for k in ORDER if k.startswith("sw") and k in res]
    tot_states = sum(res[k]["data"].get("n", 0) for k in sw)
    print("N7.1.2 (a) total states over the full periods of the five schedule sisters (tasks %s): %d ; claimed total 60060 + 90090 + 330330 + 2192190 + 8768760 = %d ; share %s" % (
        sw, tot_states, 60060 + 90090 + 330330 + 2192190 + 8768760, pct(tot_states, 60060 + 90090 + 330330 + 2192190 + 8768760)))
    print("---- gate verdicts by node (a node is PASS only if every contribution is True; N7.2.3 is expected to be FAIL: the printed identity, see prereg) ----")
    nodes = []
    for n, lab, ok in verdicts:
        if n not in nodes:
            nodes.append(n)
    for n in sorted(nodes):
        parts = [(lab, ok) for nn, lab, ok in verdicts if nn == n]
        bad = [lab for lab, ok in parts if not ok]
        print("NODE %s %s contributions=%d failing=%s" % (n, "PASS" if not bad else "FAIL", len(parts), bad[:12]))
    print("total wall ms=%d" % (now_ms() - t_start))
    print("N7 SCRIPT COMPLETED")
    fails = sum(1 for n in nodes if any(not ok for nn, lab, ok in verdicts if nn == n))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
