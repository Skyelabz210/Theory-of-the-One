"""N8 run.py: Phase 8 -- signed / boundary / wrap-around positions, the order-34 boundary triple, rung-wrap edges, and the B8 single- and
double-fault counts. Registered prereg: tests/N8/prereg.md (unchanged).

Kind: CRAM run. S6, the star pair (M, M+1) with its witness M-1, sisters and extension lanes are loaded through the unchanged reference module
(repository AGENTS.md via tests/cram_preflight.py); PART 0 preflights six configurations (setup print + the four controls T05, T08b, O8, T03f)
before any data. Parts that are pure integer arithmetic over residues are labelled "offline exact-integer batch tool inside the CRAM run".

Exactness: Python integers and Fractions only. No float, no logarithm, no random module (the one pseudo-random sample is the integer LCG of the
prereg), no Garner / mixed radix / DynCRT, no Fermat inverse (inverses are pow(a, -1, m), extended Euclid), no stored K, no X += step, no lane-wrap
carry. The prereg names numpy integer arrays as its vector tool; numpy is not installed in this container (installing it needs the owner's yes),
so every vector sweep is written with exact Python integer lists, the C-level map / operator functions and the array module. Same windows, same
gates. The primary tray is read through ADDRESS TABLES built by enumeration (x -> its tuple, and for each lane p and shift d the table of the
address whose lane p is shifted by d), no CRT formula. Byte keys: the lanes of a word are packed as the bytes of an integer key (int.from_bytes);
a fault rewrites one byte of the key. One process.

Development switch (never set in the registered run): N8_QUICK=1 shrinks the heavy windows.
"""
import sys, os, time, traceback, itertools, operator
from array import array
from fractions import Fraction
from collections import Counter, defaultdict
from math import gcd, prod
sys.dont_write_bytecode = True
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as CP

S = "/tmp/claude-0/s/331309591101/scratchpad"
QUICK = os.environ.get("N8_QUICK") == "1"
T0 = time.monotonic_ns()
M = 30030
S6 = (2, 3, 5, 7, 11, 13)
L8 = S6 + (17, 19)
C8 = prod(L8)
A5 = (260, 365, 584, 819, 242)
EQ, AND, ADD = operator.eq, operator.and_, operator.add
RESULTS = {}
ORDER = []


def fmt(n):
    return format(n, ",")


def secs():
    return (time.monotonic_ns() - T0) // 10 ** 9


def signed(c, n):
    """signed member of a class mod n (own copy of the contract's rule)"""
    return c if 2 * c < n else c - n


class Node:
    def __init__(self, nid, title):
        self.nid, self.title, self.fails = nid, title, []
        self.t = time.monotonic_ns()
        ORDER.append(nid)
        print("\n=== %s %s ===" % (nid, title), flush=True)

    def expect(self, cond, text):
        print(("  ok    " if cond else "  FAIL  ") + text, flush=True)
        if not cond:
            self.fails.append(text)
        return cond

    def note(self, text):
        print("  note  " + text, flush=True)

    def finish(self, observed, status=None):
        st = status or ("PASS" if not self.fails else "FAIL")
        RESULTS[self.nid] = (st, observed)
        print("  RESULT %s %s | %s" % (self.nid, st, observed), flush=True)
        if self.fails:
            print("  first failing instance: %s" % self.fails[0], flush=True)
        print("  (node %s: %d s ; run time so far %d s)" % (self.nid, (time.monotonic_ns() - self.t) // 10 ** 9, secs()), flush=True)
        return st


def run_node(fn):
    try:
        fn()
    except BaseException as e:
        nid = fn.__name__.replace("node_", "N8.").replace("_", "")
        nid = {"N8.1a": "N8.1a"}.get(nid, nid)
        print("  CRASH in %s: %r" % (fn.__name__, e), flush=True)
        for l in traceback.format_exc().splitlines()[-8:]:
            print("    " + l, flush=True)
        last = ORDER[-1] if ORDER else None
        if last is not None and last not in RESULTS:
            RESULTS[last] = ("FAIL", "crashed: %r" % (e,))
        else:
            RESULTS[fn.__name__] = ("FAIL", "crashed: %r" % (e,))
            ORDER.append(fn.__name__)


# ============================================================================================ PART 0: preflight
print("N8 run: Phase 8 (signed / boundary / wrap-around positions, order-34 boundary triple, rung-wrap edges, B8 single- and double-fault counts).")
print("Kind: CRAM run. Contract: repository AGENTS.md through cram_preflight (loaded unchanged). Offline parts are labelled as such.")
print("Inputs: the upload texts 2b252e83 (5th_operator_dec_30), 8471fae9 (Off_by_one), fcbbc6f5 (Briefing_document) and d55a71ce (5th_2) are")
for f in ("2b252e83-5th_operator_dec_30.txt", "8471fae9-Off_by_one.txt", "fcbbc6f5-Briefing_document.txt", "d55a71ce-5th_2.txt"):
    p = S + "/uploads_txt/" + f
    print("  %s: %s" % (f, "present" if os.path.exists(p) else "BLOCKED(input missing in this container): cited by line only; no gate reads it"))
print("numpy: not used (not installed; installing needs the owner's yes). Vector sweeps are exact Python integer lists / map / array.")
print("\n##### PART 0: CRAM setup, six configurations preflighted (setup print + controls T05, T08b, O8, T03f) before any data #####", flush=True)
CFG = {}
C = None
for lab, sis, ext, reads in (
        ("C_B8", A5, (17, 19), ["star reads K_star on adj and low", "K_signed", "boundary_X", "Model R admission (T03f on lanes 17, 19)"]),
        ("C_60061", A5 + (60061,), (), ["K_overlap(60061)", "transduce(34)", "transduce(10)", "transduce(7066)", "transduce(4)", "boundary_X"]),
        ("C_ext17", A5, (17,), ["K_overlap(17)", "transduce(34)", "transduce(10)", "boundary_X"]),
        ("C_sis34", A5 + (34,), (), ["K_overlap(34)", "transduce(34)", "transduce(10)"]),
        ("C_none", A5, (), ["transduce(34) must be refused (gate 3 readability)"]),
        ("C_blocks", (38, 51, 65, 77), (17, 19), ["coverage and readability only"])):
    C, cfg = CP.preflight(lab, sisters=sis, extension=ext, reads=reads)
    CFG[lab] = cfg
CV = C.ContractViolation
R = C.Reading
print("PART 0 done: six configurations preflighted, all controls passed (%d s)" % secs(), flush=True)


def gate_of(msg):
    for g in ("(O8)", "(T05)", "(T03f)", "gate 3", "gate 5", "gate 2", "gate 1"):
        if g in msg:
            return g.strip("()")
    return "other"


# ============================================================================================ address tables (enumeration)
print("\n##### address tables: the 30,030 addresses of S6 by enumeration (x -> its tuple), shift tables PERM[p][d] #####", flush=True)
W = {p: [x % p for x in range(M)] for p in L8}          # lane readings of the codeword of x (x is the written state)
IDX = list(range(M))
ADDR6 = {}
for x in range(M):
    ADDR6[(W[2][x], W[3][x], W[5][x], W[7][x], W[11][x], W[13][x])] = x
assert len(ADDR6) == M
PERM = {}
for i, p in enumerate(S6):
    PERM[p] = {0: IDX}
    for d in range(1, p):
        tab = [0] * M
        for x in range(M):
            t = [W[2][x], W[3][x], W[5][x], W[7][x], W[11][x], W[13][x]]
            t[i] = (t[i] + d) % p
            tab[x] = ADDR6[tuple(t)]
        PERM[p][d] = tab
print("  ADDR6: %s distinct addresses; shift tables: %d (lane p, shift d) tables of %s entries (%d s)" % (fmt(len(ADDR6)), sum(len(v) - 1 for v in PERM.values()), fmt(M), secs()), flush=True)
SHIFT = {q: {d: [(u + d) % q for u in range(q)] for d in range(q)} for q in (17, 19, 23)}


def fault_word(faults):
    """received word of every codeword x in [0, M) with the given single-lane faults [(p, delta)]: (S6 address, lane 17, lane 19) lists"""
    aw, w17, w19 = IDX, W[17], W[19]
    for p, d in faults:
        if p in S6:
            aw = list(map(PERM[p][d].__getitem__, aw))
        elif p == 17:
            w17 = list(map(SHIFT[17][d].__getitem__, w17))
        else:
            w19 = list(map(SHIFT[19][d].__getitem__, w19))
    return aw, w17, w19


A17, A19 = W[17], W[19]


def hyps_of(lanes):
    return [(None, 0)] + [(p, d) for p in lanes for d in range(1, p)]


HT = {}   # per hypothesis (q, e), q in S6: tables a -> (corrected address) mod 17, mod 19


def htab(q, e):
    k = (q, e)
    if k not in HT:
        pa = PERM[q][(-e) % q]
        HT[k] = (pa, list(map(A17.__getitem__, pa)), list(map(A19.__getitem__, pa)))
    return HT[k]


def h1_passes(aw, w17, w19, lanes=L8, check=(17, 19), hyps=None):
    """H1: every hypothesis evaluated on every word. Returns {index: [hypothesis numbers that pass]} (hypothesis numbering = list order)."""
    if hyps is None:
        hyps = hyps_of(lanes)
    n = len(aw)
    rng = range(n)
    out = defaultdict(list)
    a17 = list(map(A17.__getitem__, aw)) if 17 in check else None
    a19 = list(map(A19.__getitem__, aw)) if 19 in check else None
    for hi, (q, e) in enumerate(hyps):
        if q is None or q in (17, 19, 23):
            c17 = (list(map(EQ, a17, w17 if q != 17 else map(SHIFT[17][(-e) % 17].__getitem__, w17)))) if 17 in check else None
            c19 = (list(map(EQ, a19, w19 if q != 19 else map(SHIFT[19][(-e) % 19].__getitem__, w19)))) if 19 in check else None
        else:
            pa, t17, t19 = htab(q, e)
            c17 = list(map(EQ, map(t17.__getitem__, aw), w17)) if 17 in check else None
            c19 = list(map(EQ, map(t19.__getitem__, aw), w19)) if 19 in check else None
        if c17 is not None and c19 is not None:
            ok = map(AND, c17, c19)
        elif c17 is not None:
            ok = c17
        elif c19 is not None:
            ok = c19
        else:
            ok = itertools.repeat(True, n)
        for j in itertools.compress(rng, ok):
            out[j].append(hi)
    return out


def hyp_output(h, a):
    """corrected S6 address of hypothesis h applied to received address a"""
    q, e = h
    if q is None or q in (17, 19, 23):
        return a
    return PERM[q][(-e) % q][a]


def key8(x_lanes):
    return int.from_bytes(bytes(x_lanes), "little")


K8 = [key8([W[p][x] for p in L8]) for x in range(M)]
BYTEPOS = {p: 8 * i for i, p in enumerate(L8)}


def fault_key_delta(p, d):
    """per codeword x: the integer to add to its key so that byte (lane p) holds (x mod p + d) mod p (a byte rewrite of the key)"""
    sh = BYTEPOS[p]
    Wp = W[p]
    return [((((u + d) % p) - u) << sh) for u in Wp]


# ============================================================================================ N8.1
def node_1abc():
    print("\n##### N8.1a-c: offline exact-integer batch tool inside the CRAM run (generic star pairs M in {6, 36, 210}) #####")
    rows = []
    for Mm in (6, 36, 210):
        for e in (+1, -1):
            A = Mm + e
            Wn = range(-2 * Mm * A, 2 * Mm * A)
            n = len(Wn)
            mis_a2 = mis_a3 = 0
            rec = 0
            jh = Counter()
            bad_b2 = 0
            uns = []
            ag_mut = 0
            mut_two_ways = 0
            inv = pow(Mm, -1, A)
            for X in Wn:
                g, s, K = X % Mm, X % A, X // Mm
                Kr = (e * (g - s)) % A
                if Kr != K % A:
                    mis_a2 += 1
                if ((s - g) * inv) % A != Kr:
                    mis_a3 += 1
                Ks = signed(Kr, A)
                Xh = g + Mm * Ks
                if Xh == X:
                    rec += 1
                else:
                    if (Xh - X) % (Mm * A) != 0:
                        bad_b2 += 1
                    jh[(K - Ks) // A] += 1
                if g + Mm * Kr == X:
                    uns.append(X)
                Km = ((-e) * (g - s)) % A
                if Km == K % A:
                    ag_mut += 1
                # the same mutant read the other way: the other orientation's formula on this pair
                Kother = (((-e) * (g - s)) % A)
                if Kother != Km:
                    mut_two_ways += 1
            rows.append(dict(M=Mm, e=e, A=A, n=n, mis_a2=mis_a2, mis_a3=mis_a3, inv=inv, rec=rec, jh=dict(jh), bad_b2=bad_b2,
                             uns_n=len(uns), uns_ok=(uns == list(range(0, Mm * A))), ag_mut=ag_mut, two=mut_two_ways))
    # N8.1a
    n = Node("N8.1a", "(offline batch inside the CRAM run) star-pair identity on the signed windows [-2MA, 2MA) (T01x)")
    sizes = [r["n"] for r in rows]
    tot = sum(sizes)
    for r in rows:
        print("  M=%d A=%d (e=%+d): window %s integers, K_read != floor(X/M) mod A: %d ; inverse-formula mismatches: %d ; pow(M,-1,A) = %d, (-e) mod A = %d"
              % (r["M"], r["A"], r["e"], fmt(r["n"]), r["mis_a2"], r["mis_a3"], r["inv"], (-r["e"]) % r["A"]))
    n.expect(sizes == [168, 120, 5328, 5040, 177240, 175560] and tot == 363456, "a1 window sizes %s, total %s (source T01x states 363,456)" % ([fmt(s) for s in sizes], fmt(tot)))
    n.expect(all(r["mis_a2"] == 0 for r in rows), "a2 K_read = e*(g - s) mod A equals floor(X/M) mod A on every X of all six windows (%d mismatches)" % sum(r["mis_a2"] for r in rows))
    n.expect(all(r["mis_a3"] == 0 and r["inv"] == (-r["e"]) % r["A"] for r in rows),
             "a3 K = (s - g) * pow(M, -1, A) mod A agrees with K_read on every X, and pow(M, -1, A) = (-e) mod A for the six pairs")
    n.finish("6 windows, %s checks (stated T01x 363,456); K_read = floor(X/M) mod A with 0 mismatches; extended-Euclid inverse = -e by inspection on all six pairs" % fmt(tot))
    # N8.1b
    n = Node("N8.1b", "(offline batch) signed boundary read X_hat = g + M*K_s, corrected scope (central period)")
    recs = [r["rec"] for r in rows]
    for r in rows:
        Mm, A = r["M"], r["A"]
        cf = {-2: Mm * (A + 1) // 2, -1: Mm * A, 1: Mm * A, 2: Mm * (A - 1) // 2}
        print("  M=%d A=%d: recovered %s (M*A = %s); others by j (X_hat - X = -j*M*A): %s ; closed form %s ; not congruent mod MA: %d ; unsigned read recovers %s (= [0, MA): %s)"
              % (Mm, A, fmt(r["rec"]), fmt(Mm * A), dict(sorted(r["jh"].items())), cf, r["bad_b2"], fmt(r["uns_n"]), r["uns_ok"]))
        r["cf_ok"] = (r["jh"] == cf)
    n.expect(recs == [42, 30, 1332, 1260, 44310, 43890] and sum(recs) == 90864, "b1 X_hat = X on exactly M*A integers per window: %s, total %s" % (recs, fmt(sum(recs))))
    n.expect(all(r["cf_ok"] and r["bad_b2"] == 0 for r in rows), "b2 every other X has X_hat != X, X_hat = X (mod M*A), counts by j = M(A+1)/2, MA, MA, M(A-1)/2 for j = -2, -1, 1, 2")
    fr = Fraction(sum(recs), tot)
    n.note("b3 literal whole-window fraction recovered = %s/%s = %s (the literal 'whole window' reading is not observed; next test: the lift, N8.1d / N8.3)" % (fmt(sum(recs)), fmt(tot), fr))
    n.expect(fr == Fraction(1, 4), "b3 the fraction is 1/4 exactly (printed as a Fraction)")
    n.expect(all(r["uns_n"] == r["M"] * r["A"] and r["uns_ok"] for r in rows), "b4 MUTANT unsigned read recovers exactly [0, M*A) in each window and fails on the other 3MA (%s fails in all)" % fmt(tot - sum(r["uns_n"] for r in rows)))
    n.finish("signed read recovers X on exactly M*A of the 4MA integers of each window: %s of %s (= 1/4); others alias by -j*M*A, j counts equal the closed form; unsigned mutant recovers exactly [0, MA)" % (fmt(sum(recs)), fmt(tot)))
    # N8.1c
    n = Node("N8.1c", "(offline batch) sign-swapped (wrong orientation) mutants")
    ag = [r["ag_mut"] for r in rows]
    for r in rows:
        print("  M=%d A=%d: mutant K' = (-e)(g - s) mod A agrees on %s (4M = %s), disagrees on %s (4M(A-1) = %s)" % (r["M"], r["A"], fmt(r["ag_mut"]), fmt(4 * r["M"]), fmt(r["n"] - r["ag_mut"]), fmt(4 * r["M"] * (r["A"] - 1))))
    n.expect(all(r["mis_a2"] == 0 for r in rows), "c1 the correct formula has 0 disagreements (N8.1a)")
    n.expect(all(r["ag_mut"] == 4 * r["M"] for r in rows) and sum(ag) == 2016 and tot - sum(ag) == 361440, "c2 mutant agrees on 4M per window: total %s agree, %s disagree of %s" % (fmt(sum(ag)), fmt(tot - sum(ag)), fmt(tot)))
    n.expect(all(r["n"] - r["ag_mut"] > 0 for r in rows), "c3 the mutant disagrees on at least one X in every window (the control can fail)")
    n.expect(all(r["two"] == 0 for r in rows), "c4 the other orientation's formula on this pair is the same mutant (0 differences), counted once")
    n.finish("mutant agrees on %s and disagrees on %s of %s (4M and 4M(A-1) per window); correct formula 0 disagreements" % (fmt(sum(ag)), fmt(tot - sum(ag)), fmt(tot)))


def lcg_sample(count, seed=20261230, lo=-10 ** 12, hi=10 ** 12):
    st = seed
    out = []
    span = hi - lo + 1
    for _ in range(count):
        st = (6364136223846793005 * st + 1442695040888963407) % (1 << 64)
        out.append(((st >> 16) % span) + lo)
    return out


def node_1d():
    n = Node("N8.1d", "(CRAM run through the contract) M = 30,030, signed |X| <= 10^12, both orientations (T01)")
    cfg = CFG["C_B8"]
    cnt = 2000 if QUICK else 200000
    samp = lcg_sample(cnt)
    bl = []
    for k in (-2, -1, 0, 1, 2):
        for d in (-1, 0, 1):
            bl.append(k * M + d)
    for A in (M + 1, M - 1):
        for k in (-2, -1, 1, 2):
            for d in (-1, 0, 1):
                bl.append(k * M * A + d)
    for A in (M + 1, M - 1):
        h = (A - 1) // 2
        bl += [-h * M - 1, -h * M, h * M + M - 1, h * M + M]
    bl += [10 ** 12, -10 ** 12, 10 ** 12 - 1, -(10 ** 12 - 1)]
    bl = sorted(set(bl))
    print("  sample: %s LCG values (seed 20261230, state' = (6364136223846793005*state + 1442695040888963407) mod 2^64, value = ((state >> 16) mod (2*10^12 + 1)) - 10^12, first value after one step), range [%s, %s]; boundary list n_b = %d (deduplicated)" % (fmt(cnt), fmt(min(samp)), fmt(max(samp)), len(bl)))
    xs = samp + bl
    viol = d1 = d2 = d3 = d4 = 0
    rung = Counter()
    mut = {+1: [0, 0], -1: [0, 0]}       # [mutant disagreements, independent count of K mod A != 0]
    nolift = {+1: [0, 0], -1: [0, 0]}
    for X in xs:
        try:
            st = C.State.ingest(cfg, X, "n8", 0)
        except CV:
            viol += 1
            continue
        K = X // M
        ka = st.K_star(st.adj, 1, +1)
        kl = st.K_star(st.low, 1, -1)
        if ka != K % (M + 1) or kl != K % (M - 1):
            d1 += 1
        if st.boundary_X() != X:
            d2 += 1
        P = st.pair()[0].mod
        t = 0
        q = M
        while q != P:
            q *= q + 1
            t += 1
        rung[t] += 1
        if st.K_signed() != X // P:
            d3 += 1
        ref = 0
        for (rd, e) in ((st.adj, -1), (st.low, +1)):
            try:
                st.K_star(rd, 1, e)
            except CV:
                ref += 1
        if ref != 2:
            d4 += 1
        for e, kv, A in ((+1, ka, M + 1), (-1, kl, M - 1)):
            if ((-kv) % A) != K % A:
                mut[e][0] += 1
            if K % A != 0:
                mut[e][1] += 1
            xh0 = st.g.val + M * signed(kv, A)
            if xh0 != X:
                nolift[e][0] += 1
            if not (-(A - 1) // 2 <= K <= (A - 1) // 2):
                nolift[e][1] += 1
    nx = len(xs)
    print("  X tested: %s (%s sample + %d boundary), checks in both orientations: %s (the source's T01 states 400,052; printed beside, not claimed)" % (fmt(nx), fmt(cnt), len(bl), fmt(2 * nx)))
    print("  active-rung histogram (rung t: P_t, P_0 = M): %s" % dict(sorted(rung.items())))
    n.expect(viol == 0 and d1 == 0, "d1 every X admitted (%d refused) and K_star(adj, 1, +1) = floor(X/M) mod 30,031, K_star(low, 1, -1) = floor(X/M) mod 30,029 (%d mismatches)" % (viol, d1))
    n.expect(d2 == 0, "d2 boundary_X() = X on every X (%d mismatches)" % d2)
    n.expect(d3 == 0, "d3 K_signed() = floor(X/P) for the active rung P (%d mismatches)" % d3)
    n.expect(d4 == 0, "d4 the contract refuses the wrong orientation (K_star(adj, 1, -1) and K_star(low, 1, +1) raise) on every X (%d not refused)" % d4)
    for e in (+1, -1):
        print("  orientation e=%+d: sign-swapped mutant disagrees on %s ; independent count of X with floor(X/M) mod A != 0: %s ; no-lift mutant disagrees on %s ; independent count |K| > (A-1)/2: %s"
              % (e, fmt(mut[e][0]), fmt(mut[e][1]), fmt(nolift[e][0]), fmt(nolift[e][1])))
    n.expect(all(mut[e][0] == mut[e][1] and mut[e][0] > 0 for e in (1, -1)), "d5 sign-swapped mutant disagreements equal the independent classification in both orientations (> 0)")
    n.expect(all(nolift[e][0] == nolift[e][1] and nolift[e][0] > 0 for e in (1, -1)), "d6 no-lift mutant disagreements equal the independent count of |K| > (A-1)/2 in both orientations (> 0)")
    n.note("d7 checks %s beside the source's T01 400,052 (= 2 x 200,026; the ledger's sample is not given, FRICTION F1)" % fmt(2 * nx))
    n.finish("%s X (%s LCG + %d boundary), %s checks; 0 refused, K_star = floor(X/M) mod A both orientations, boundary_X = X, K_signed = floor(X/P), rungs %s; wrong orientation refused on all; sign-swapped mutant %s / %s and no-lift mutant %s / %s disagreements equal their independent counts"
             % (fmt(nx), fmt(cnt), len(bl), fmt(2 * nx), dict(sorted(rung.items())), fmt(mut[1][0]), fmt(mut[-1][0]), fmt(nolift[1][0]), fmt(nolift[-1][0])))


# ============================================================================================ N8.2
def q17_of(st, cfg_name):
    a_mod = {"C_60061": 60061, "C_ext17": 17, "C_sis34": 34}[cfg_name]
    q, a = st.K_overlap(a_mod)
    return q % 17


def node_2a():
    n = Node("N8.2a", "(CRAM run) the order-34 boundary triple and its definition (T37)")
    print("  definition (quoted from adapters/MockThetaAnalytic/checks/Order34Readout.lean and check_order34_native.py line 129): q17 = K mod 17 with K = floor(X/30030); phase34 = X mod 34 = (r mod 34 + 8*q17) mod 34; phase10 = X mod 10")
    trip = []
    ok_def = True
    for X in (-1, 0, 30030):
        q17 = (X // M) % 17
        p34 = X % 34
        p34b = ((X % M) % 34 + (M % 34) * q17) % 34
        p10 = X % 10
        trip.append((q17, p34, p10))
        ok_def &= (p34 == p34b)
        print("  X = %d: q17 = %d, phase34 = %d (targetLaneProjection form %d), phase10 = %d" % (X, q17, p34, p34b, p10))
    n.expect([(a, b) for a, b, c in trip] == [(16, 33), (0, 0), (1, 8)] and [c for a, b, c in trip] == [9, 0, 0] and ok_def,
             "a1 (q17, phase34) = (16, 33), (0, 0), (1, 8) and phase10 = 9, 0, 0 for X = -1, 0, 30,030")
    allok = True
    for cn in ("C_60061", "C_ext17", "C_sis34"):
        cfg = CFG[cn]
        got = []
        for X in (-1, 0, 30030):
            st = C.State.ingest(cfg, X, "n8", 0)
            got.append((q17_of(st, cn), st.transduce(34), st.transduce(10)))
        print("  %s: readable(34) = %s, covering(34) = %s, contract triple %s" % (cn, cfg.readable(34), cfg.covering(34), got))
        allok &= (got == trip)
    n.expect(allok, "a2 the same triple through the contract in C_60061, C_ext17, C_sis34 (q17 from K_overlap reduced mod 17, transduce(34), transduce(10))")
    n.expect(M % 34 == 8 and 34 // gcd(M, 34) == 17 and 60061 % 17 == 0 and 60061 % 34 == 17,
             "a3 M mod 34 = %d, h_34 = %d, 60,061 mod 17 = %d, 60,061 mod 34 = %d (K mod 34 is not fixed by (primary, 60,061); K mod 17 is)" % (M % 34, 34 // gcd(M, 34), 60061 % 17, 60061 % 34))
    p = S + "/tests/replay/R14.out"
    if os.path.exists(p):
        t = open(p, encoding="utf-8", errors="replace").read()
        n.note("a4 cross-reference (MENTIONED, no gate): R14.out (check_quantum_transport34 replay) contains x = -1/34: %s, first_vanishing_factor 17: %s, cx_plus_d 5/17: %s"
               % ('"-1/34"' in t, '"first_vanishing_factor": 17' in t, '"5/17"' in t))
    else:
        n.note("a4 R14.out not present (cross-reference only)")
    n.finish("definition gives (16, 33), (0, 0), (1, 8), phase10 9, 0, 0; identical through C_60061, C_ext17, C_sis34; M mod 34 = 8, h_34 = 17")


def node_2b():
    n = Node("N8.2b", "(CRAM run) native read = oracle on a full signed period [-255,255, 255,255), three declared configurations")
    lo, hi = (-2550, 2550) if QUICK else (-255255, 255255)
    win = range(lo, hi)
    print("  window [%s, %s): %s integers per configuration" % (fmt(lo), fmt(hi), fmt(len(win))))
    allok = True
    for cn in ("C_60061", "C_ext17", "C_sis34"):
        cfg = CFG[cn]
        rd = cfg.readable(34)
        refused = bad34 = badq = bad10 = 0
        pairs = set()
        for X in win:
            try:
                st = C.State.ingest(cfg, X, "n8", 0)
            except CV:
                refused += 1
                continue
            q = q17_of(st, cn)
            if st.transduce(34) != X % 34:
                bad34 += 1
            if q != (X // M) % 17:
                badq += 1
            if st.transduce(10) != X % 10:
                bad10 += 1
            pairs.add((st.g.val, q))
        print("  %s: readable(34) %s ; refused %d ; transduce(34) != X mod 34: %d ; q17 != floor(X/M) mod 17: %d ; transduce(10) != X mod 10: %d ; distinct (X mod M, q17): %s"
              % (cn, rd, refused, bad34, badq, bad10, fmt(len(pairs))))
        allok &= rd and refused == 0 and bad34 == badq == bad10 == 0 and len(pairs) == len(win)
        print("  (%d s)" % secs(), flush=True)
    n.expect(allok, "b1 b2 b3 readable(34) in all three; transduce(34) = X mod 34, q17 = floor(X/M) mod 17, transduce(10) = X mod 10 on every X; %s distinct (X mod M, q17); every state admitted" % fmt(len(win)))
    bad_k = bad_r = 0
    mut_neg = mut_9 = 0
    for X in win:
        r, u = X % M, X % 17
        k = (15 * (u - r)) % 17
        if k != (X // M) % 17:
            bad_k += 1
        if (r + 8 * k) % 34 != X % 34:
            bad_r += 1
        if (r + 8 * ((-k) % 17)) % 34 != X % 34:
            mut_neg += 1
        if (r + 9 * k) % 34 != X % 34:
            mut_9 += 1
    n.expect(bad_k == 0 and bad_r == 0 and (8 * 15) % 17 == 1 and M % 34 == 8,
             "b4 repository reader k = 15(u - r) mod 17 = floor(X/M) mod 17 (%d mismatches) and (r + 8k) mod 34 = X mod 34 (%d) on all X; 8*15 mod 17 = %d, 30,030 mod 34 = %d" % (bad_k, bad_r, (8 * 15) % 17, M % 34))
    exp = 16 * (len(win) // 17) if not QUICK else None
    n.expect((mut_neg == mut_9 == 480480) if not QUICK else (mut_neg > 0 and mut_9 > 0), "b5 MUTANTS k -> -k and 8 -> 9 disagree with X mod 34 on %s and %s of %s (expected 480,480 each)" % (fmt(mut_neg), fmt(mut_9), fmt(len(win))))
    n.finish("3 configurations x %s X (one full period): transduce(34), q17 and transduce(10) exact, %s distinct (X mod M, q17); reader k = 15(u - r) mod 17 exact; mutants -k and 9 disagree on %s and %s"
             % (fmt(len(win)), fmt(len(win)), fmt(mut_neg), fmt(mut_9)))


def node_2c():
    n = Node("N8.2c", "(CRAM run) what a missing guard lets through, and the collision witnesses")
    cfg = CFG["C_none"]
    xs = [-255255 + 509 * i for i in range(1003)]
    ref = 0
    msg = None
    for X in xs:
        st = C.State.ingest(cfg, X, "n8", 0)
        try:
            st.transduce(34)
        except CV as v:
            if "gate 3 readability" in str(v):
                ref += 1
                msg = str(v)
    print("  C_none: readable(34) = %s ; refusal message: %s" % (cfg.readable(34), msg))
    n.expect(not cfg.readable(34) and ref == 1003 and msg is not None and "declare a sister at 17" in msg, "c1 transduce(34) refused at gate 3 readability on %d of 1,003 stride X, message names 'declare a sister at 17'" % ref)
    win = range(-255255, 255255)
    ung = wrong9 = negq = 0
    for X in win:
        r = X % M
        q = (X // M) % 17
        x34 = X % 34
        if r % 34 != x34:
            ung += 1
        if (r % 34 + 9 * q) % 34 != x34:
            wrong9 += 1
        if (r % 34 + 8 * ((-q) % 17)) % 34 != x34:
            negq += 1
    n.expect(ung == 480480, "c2 the unguarded read g mod 34 disagrees with X mod 34 on %s of 510,510 (16 x 30,030 = 480,480)" % fmt(ung))
    n.expect(wrong9 == 480480 and negq == 480480, "c3 MUTANTS multiplier 9 and sign-swapped q17 disagree on %s and %s of 510,510 (both > 0)" % (fmt(wrong9), fmt(negq)))
    a, b = 0, M * 60061
    n.expect((a % M, a % 60061) == (b % M, b % 60061) == (0, 0) and a % 34 == b % 34 == 0 and ((a // M) % 34, (b // M) % 34) == (0, 17),
             "c4 X = 0 and X = M*60,061 read (0, 0) on (30,030, 60,061), phase34 %d and %d, K mod 34 = %d versus %d" % (a % 34, b % 34, (a // M) % 34, (b // M) % 34))
    b = M * (M + 1)
    n.expect((b % M, b % (M + 1)) == (0, 0) and b % 34 == 4, "c5 X = 0 and X = M(M+1) read (0, 0) on (30,030, 30,031), phase34 0 versus %d" % (b % 34))
    s1 = C.State.ingest(CFG["C_ext17"], 1, "n8", 0)
    s2 = C.State.ingest(CFG["C_ext17"], 30031, "n8", 0)
    c6 = (s1.g.val, s2.g.val) == (1, 1) and (s1.transduce(34), s2.transduce(34)) == (1, 9) and (q17_of(s1, "C_ext17"), q17_of(s2, "C_ext17")) == (0, 1) \
        and (1 % 34, 30031 % 34) == (1, 9) and ((1 // M) % 17, (30031 // M) % 17) == (0, 1)
    n.expect(c6, "c6 X = 1 and X = 30,031: primary 1 and 1, phase34 %d versus %d, q17 %d versus %d (oracle and C_ext17)" % (s1.transduce(34), s2.transduce(34), q17_of(s1, "C_ext17"), q17_of(s2, "C_ext17")))
    cfg = CFG["C_60061"]
    s0 = C.State.ingest(cfg, 0, "n8", 0)
    sf = C.State.ingest(cfg, 30030, "n8-foreign", 1)
    sis = dict(s0.sis)
    sis[60061] = sf.sis[60061]
    sp = s0.but(sis=sis)
    try:
        sp.admit()
        g7 = "admitted"
    except CV as v:
        g7 = gate_of(str(v))
    ph = sp.transduce(34)
    n.expect(g7 == "O8" and ph == 8 and s0.transduce(34) == 0, "c7 C_60061: X = 0 with its 60,061 reading from X = 30,030 is refused at %s; the arithmetic without admission gives phase34 = %d (authentic 0)" % (g7, ph))
    n.finish("C_none refuses target 34 at gate 3 on 1,003 of 1,003 ('declare a sister at 17'); unguarded g mod 34 wrong on 480,480 of 510,510; mutants 480,480 each; witnesses (0, M*60061), (0, M(M+1)), (1, 30031) as stated; the splice is refused at O8 and would read 8 instead of 0")


def tray_rung(st):
    P = st.pair()[0].mod
    t, q = 0, M
    while q != P:
        q *= q + 1
        t += 1
    return t


def node_2d():
    n = Node("N8.2d", "(CRAM run) far sources to 10^150, the repository script's ten sources, the ordered tray")
    srcs = sorted(set([i * 10 ** 146 for i in range(10001)] + [-i * 10 ** 146 for i in range(10001)]))
    print("  sources: %s distinct signed X = +-i*10^146, i = 0..10,000 (max 10^150)" % fmt(len(srcs)))
    tot_ok = True
    for cn in ("C_60061", "C_ext17"):
        cfg = CFG[cn]
        bad = 0
        mr = 0
        for X in srcs:
            st = C.State.ingest(cfg, X, "n8", 0)
            if st.transduce(34) != X % 34 or q17_of(st, cn) != (X // M) % 17 or st.boundary_X() != X:
                bad += 1
            mr = max(mr, tray_rung(st))
        print("  %s: mismatches %d ; highest bound rung %d" % (cn, bad, mr))
        tot_ok &= bad == 0
    n.expect(tot_ok, "d1 transduce(34) = X mod 34, q17 = floor(X/M) mod 17, boundary_X = X on all 20,001 sources in C_60061 and C_ext17, all admitted")
    cfg = CFG["C_60061"]
    tray = [34, 7066, 4, 34, 10]
    ten = [-1, 0, 30030, M * (M + 1), M * 60061, -M * 60061, 1, M + 1, -10 ** 100 - 1, 10 ** 100 + 1]
    ok2 = True
    vals = {}
    for X in ten:
        st = C.State.ingest(cfg, X, "n8", 0)
        v = [st.transduce(b) for b in tray]
        vals[X] = v
        ok2 &= v == [X % b for b in tray]
        print("  X = %s: tray %s, X mod b %s" % (X if abs(X) < 10 ** 20 else ("%s10^100 %s 1" % ("-" if X < 0 else "", "-" if X < 0 else "+")), v, [X % b for b in tray]))
    print("  covering(7066) = %s, covering(4) = %s" % (cfg.covering(7066), cfg.covering(4)))
    n.expect(ok2 and cfg.covering(7066) == 60061 and cfg.covering(4) == 260, "d2 the ten sources give the ordered tray [34, 7066, 4, 34, 10] = [X mod b]; 7066 read from 60,061, 4 from sister 260")
    a, b = vals[0], vals[M * 60061]
    diff = [i for i in range(5) if a[i] != b[i]]
    n.expect(diff == [2] and (a[2], b[2]) == (0, 2) and vals[M * (M + 1)][0] == 4, "d3 X = 0 vs X = M*60,061 differ only at the third target (%d vs %d); X = M(M+1) first target %d" % (a[2], b[2], vals[M * (M + 1)][0]))
    n.finish("20,001 signed sources to 10^150 exact in C_60061 and C_ext17; ten script sources give the tray [X mod b]; 0 vs M*60061 differ only at target 4 (0 vs 2)")


# ============================================================================================ N8.3
def tower(n):
    P = M
    As, Ps = [], [M]
    for t in range(n):
        A = P + 1
        As.append(A)
        P = P * A
        Ps.append(P)
    return As, Ps


def node_3a():
    n = Node("N8.3a", "(offline batch inside the CRAM run) rung-wrap and capacity-alias edges, document formulation (D) (T03b)")
    As, Ps = tower(7)
    cs = [Ps[t] // M for t in range(7)]
    dig = [len(str(A)) for A in As[:6]]
    n.expect(dig == [5, 9, 18, 36, 72, 144], "a1 digits of A_0..A_5: %s" % dig)

    def readD(X, t):
        r, s = X % M, X % As[t]
        return (cs[t] * (r - s)) % As[t]
    a2 = a3 = a5 = a6 = a7 = a8 = 0
    for t in range(5):
        for j in (1, 2, 3):
            X = j * M * As[t]
            Kt = readD(X, t)
            Xh = X % M + M * Kt
            K1 = readD(X, t + 1)
            Xh1 = X % M + M * K1
            Kmd = ((X % M) - (X % As[t + 1])) % As[t + 1]
            Ksw = (cs[t + 1] * ((X % As[t + 1]) - (X % M))) % As[t + 1]
            Xn = -X
            Kn_t = readD(Xn, t)
            Kn1 = signed(readD(Xn, t + 1), As[t + 1])
            gated = t <= 2
            line = "  t=%d j=%d: (r, s_t) = (%d, %d), K_read_t = %d, true K = j*A_t, X_hat_t = %d ; rung t+1 K_read = j*A_t: %s, X_hat = X: %s ; mirror: rung t reads %d, rung t+1 signed = -j*A_t: %s, X_hat = X: %s ; mutants: no-c %s, sign-swap %s%s" % (
                t, j, X % M, X % As[t], Kt, Xh, K1 == j * As[t], Xh1 == X, Kn_t, Kn1 == -j * As[t], Xn % M + M * Kn1 == Xn, Kmd != j * As[t], Ksw != j * As[t], "" if gated else "  (recorded, t >= 3)")
            print(line if len(line) < 600 else line[:600])
            if gated:
                a2 += (X % M, X % As[t], Kt, Xh) == (0, 0, 0, 0) and X // M == j * As[t]
                a3 += (K1 == j * As[t] and Xh1 == X)
                a5 += (Kn_t == 0 and Kn1 == -j * As[t] and Xn % M + M * Kn1 == Xn)
                a6 += Xh != X
                a7 += Kmd != j * As[t]
                a8 += Ksw != j * As[t]
    a4 = 0
    for t in range(3):
        X = M * As[t] - 1
        K = readD(X, t)
        e1 = (K == As[t] - 1 == X // M and X % M + M * K == X)
        X2 = M * As[t]
        e2 = (readD(X2, t) == 0 and X2 % M + M * 0 != X2)
        a4 += e1 and e2
        print("  edge t=%d: X = M*A_t - 1 read exactly (K = A_t - 1): %s ; X = M*A_t is the first wrap: %s" % (t, e1, e2))
    n.expect(a2 == 9, "a2 rung t wraps to 0 at X = j*M*A_t (t = 0, 1, 2; j = 1, 2, 3): %d of 9" % a2)
    n.expect(a3 == 9, "a3 rung t+1 resolves K = j*A_t and X_hat = X: %d of 9" % a3)
    n.expect(a4 == 3, "a4 edge below read exactly and first wrap at M*A_t: %d of 3" % a4)
    n.expect(a5 == 9, "a5 signed mirror: rung t reads 0, rung t+1 signed read -j*A_t, X_hat = X: %d of 9" % a5)
    n.expect(a6 == 9 and a7 == 9 and a8 == 9, "a6 a7 a8 MUTANTS (rung t alone, c_{t+1} dropped, sign swapped) wrong in %d, %d, %d of 9" % (a6, a7, a8))
    n.finish("A_0..A_5 have 5, 9, 18, 36, 72, 144 digits; rung t wraps to 0 at j*M*A_t in 9 of 9 and rung t+1 reads K = j*A_t in 9 of 9; mirror 9 of 9; three mutants fail 9 of 9 each")


def node_3b():
    n = Node("N8.3b", "(CRAM run through the contract) the contract's lifted pair, formulation (C)")
    cfg = CFG["C_B8"]
    As, Ps = tower(6)
    b1 = 0
    for t in range(3):
        for j in (1, 2, 3):
            for X in (j * M * As[t], -j * M * As[t]):
                st = C.State.ingest(cfg, X, "n8", 0)
                P = st.pair()[0].mod
                tt = tray_rung(st)
                exp_t = next(u for u in range(7) if -Ps[u] // 2 < X // Ps[u] < Ps[u] // 2)
                ok = (tt == exp_t and st.K_signed() == X // P and st.boundary_X() == X)
                b1 += ok
                print("  X = %s%d*M*A_%d: bound rung %d (smallest with |floor(X/P)| < P/2: %d), K_signed = floor(X/P): %s, boundary_X = X: %s" % ("-" if X < 0 else "", j, t, tt, exp_t, st.K_signed() == X // P, st.boundary_X() == X))
    n.expect(b1 == 18, "b1 the 18 points (9 and their negatives) admitted, smallest rung bound, K_signed = floor(X/P), boundary_X = X: %d of 18" % b1)
    b2 = 0
    for t in range(3):
        for j in (1, 2, 3):
            X = j * Ps[t] * As[t]
            G, A = R(Ps[t], X, "n8", 0), R(Ps[t] + 1, X, "n8", 0)
            K = signed((G.val - A.val) % A.mod, A.mod)
            wrap = (K == 0 and G.val + G.mod * K == 0 != X)
            st = C.State.ingest(cfg, X, "n8", 0)
            tt = tray_rung(st)
            ok = wrap and tt > t and st.K_signed() == j and st.boundary_X() == X
            b2 += ok
            print("  X = %d*P_%d*A_%d: hand-made pair (P_t, P_t + 1) reads K = %d (wrap %s); contract binds rung %d, K_signed = %d, boundary_X = X: %s" % (j, t, t, K, wrap, tt, st.K_signed(), st.boundary_X() == X))
    n.expect(b2 == 9, "b2 formulation (C) alias X = j*P_{t+1}: the rung-t pair wraps and the contract binds a higher rung and reads K = j, X exactly: %d of 9" % b2)
    print("  b3 capacities (recorded): t, document M*A_t (digits), contract P_t*A_t (digits), and whether the rung-t lifted pair wraps at X = j*M*A_t:")
    for t in range(5):
        wr = []
        for j in (1, 2, 3):
            X = j * M * As[t]
            K = signed(((X % Ps[t]) - (X % (Ps[t] + 1))) % (Ps[t] + 1), Ps[t] + 1)
            wr.append((X % Ps[t]) + Ps[t] * K != X)
        print("    t=%d: M*A_t %d digits, P_t*A_t %d digits, rung-t lifted pair wraps at j*M*A_t for j = 1, 2, 3: %s" % (t, len(str(M * As[t])), len(str(Ps[t] * As[t])), wr))
    b4 = 0
    gates = []
    for j in (1, 2, 3):
        X = j * M * As[0]
        st = C.State.ingest(cfg, X, "n8", 0)
        k = st.K_star(st.adj, 1, +1)
        silent = st.g.val + M * k
        b4 += (k == 0 and silent == 0 != X)
        try:
            st.but(star=()).admit()
            gates.append("admitted")
        except CV as v:
            gates.append(gate_of(str(v)))
    n.expect(b4 == 3, "b4 NEGATIVE CONTROL at X = j*M*A_0: rung-0 K_star = 0 and the silent read g + M*0 = 0 != X for %d of 3" % b4)
    n.note("b4 recorded: admission of the ingested state with its star dropped, j = 1, 2, 3: %s" % gates)
    n.finish("18 of 18 bound at the smallest rung with K_signed = floor(X/P) and boundary_X = X; alias j*P_{t+1} 9 of 9 recovered by a higher rung; rung-0 silent read wrong 3 of 3; star-dropped states: %s" % gates)


# ============================================================================================ N8.4
SING = [(p, d) for p in L8 for d in range(1, p)]
DOUB = [((p, dp), (q, dq)) for p, q in itertools.combinations(L8, 2) for dp in range(1, p) for dq in range(1, q)]
H1OUT = {}   # (p, d) -> list of H1 output addresses (None if not healed) per x


def class_outcome(passes, aw, hyps, xs_true=None):
    """counts CORRECT / WRONG / AMBIGUOUS / EMPTY / CLEAN for one batch; returns counts and outputs list"""
    n = len(aw)
    out = [None] * n
    cnt = Counter()
    for j in range(n):
        hs = passes.get(j)
        if not hs:
            cnt["EMPTY"] += 1
        elif len(hs) > 1:
            cnt["AMBIGUOUS"] += 1
        else:
            h = hyps[hs[0]]
            a = hyp_output(h, aw[j])
            out[j] = a
            truth = j if xs_true is None else xs_true[j]
            if h[0] is None:
                cnt["CLEAN"] += 1
            if a == truth:
                cnt["CORRECT"] += 1
            else:
                cnt["WRONG"] += 1
    return cnt, out


def node_4a():
    n = Node("N8.4a", "(offline batch inside the CRAM run) B8 setup, counts and the code distance")
    pairs = [(2, 19), (3, 17), (5, 13), (7, 11)]
    n.expect(C8 == 30030 * 17 * 19 == 9699690 == 38 * 51 * 65 * 77 and [a * b for a, b in pairs] == [38, 51, 65, 77], "a1 C8 = 30,030*17*19 = %s = 38*51*65*77 with lane pairs (2,19), (3,17), (5,13), (7,11)" % fmt(C8))
    c1 = sum(p - 1 for p in L8)
    c2 = len(DOUB)
    n.expect((c1, c1 + 1, c1 * M, c2, c2 * M, (c1 + c2) * M) == (69, 70, 2072070, 1940, 58258200, 60330270),
             "a2 classes %d, ball %d, single words %s, double classes %s, double words %s, all %s (source: 69, 70, 2,072,070, 1,940, 58,258,200, 60,330,270)" % (c1, c1 + 1, fmt(c1 * M), fmt(c2), fmt(c2 * M), fmt((c1 + c2) * M)))
    cw = set(K8)
    sk = set()
    tot = 0
    for p, d in SING:
        ks = list(map(ADD, K8, fault_key_delta(p, d)))
        sk.update(ks)
        tot += len(ks)
    disj = cw.isdisjoint(sk)
    n.expect(len(cw) == M and len(sk) == tot == 2072070 and disj, "a3 %s distinct codewords; %s single-fault words, %s distinct; none is a codeword: %s (radius-1 balls disjoint, d >= 3)" % (fmt(len(cw)), fmt(tot), fmt(len(sk)), disj))
    hist = Counter(sum(1 for p in L8 if D % p == 0) for D in range(1, M))
    n.expect(max(hist) == 5, "a4 agree-set histogram over D in [1, 30,029] (lanes of L8 dividing D -> count): %s ; max 5, d_min = 8 - 5 = %d" % (dict(sorted(hist.items())), 8 - max(hist)))
    mm = 0
    for i in range(31):
        X = 997 * i
        wx = [X % p for p in L8]
        for Y in range(M):
            ham = sum(1 for k, p in enumerate(L8) if W[p][Y] != wx[k])
            if ham != 8 - sum(1 for p in L8 if (Y - X) % p == 0):
                mm += 1
    n.expect(mm == 0, "a4 agree-set formula = direct lane comparison for 31 X = 997*i against all 30,030 Y: %d mismatches" % mm)
    N3 = sum(M - D for D in range(1, M) if sum(1 for p in L8 if D % p == 0) == 5)
    n.note("recorded: unordered codeword pairs at Hamming distance exactly 3: N3 = %s" % fmt(N3))
    globals()["N3"] = N3
    globals()["SKEYSET"] = sk
    n.finish("C8 = 9,699,690 = 38*51*65*77; counts 69 / 70 / 2,072,070 / 1,940 / 58,258,200 / 60,330,270; 30,030 distinct codewords, 2,072,070 distinct single-fault words, none a codeword; max agree 5 so d_min = 3; N3 = %s" % fmt(N3))


def node_4b():
    n = Node("N8.4b", "(offline batch inside the CRAM run) H1, the lanewise-hypothesis healer, on every single-fault word")
    hyps = hyps_of(L8)
    tot = Counter()
    per_ok = 0
    inj_ok = 0
    orc_bad = 0
    # ball-inversion oracle: key -> parent codeword
    par = {}
    for p, d in SING:
        for x, k in enumerate(map(ADD, K8, fault_key_delta(p, d))):
            par[k] = x
    cwset = set(K8)
    hpos = {h: i for i, h in enumerate(hyps)}
    for p, d in SING:
        aw, w17, w19 = fault_word([(p, d)])
        ps = h1_passes(aw, w17, w19)
        cnt, out = class_outcome(ps, aw, hyps)
        tot.update(cnt)
        per_ok += cnt["CORRECT"] == M
        inj_ok += sum(1 for j in range(M) if ps.get(j) == [hpos[(p, d)]])
        keys = list(map(ADD, K8, fault_key_delta(p, d)))
        for j in range(M):
            k = keys[j]
            ora = par.get(k) if k not in cwset else None
            if ora != out[j]:
                orc_bad += 1
        H1OUT[(p, d)] = out
    print("  H1 over 69 classes x 30,030 words, 70 hypotheses each (%s hypothesis evaluations): %s (%d s)" % (fmt(69 * M * 70), dict(tot), secs()))
    n.expect(tot["CORRECT"] == 2072070 and tot["WRONG"] == tot["AMBIGUOUS"] == tot["EMPTY"] == 0, "b1 CORRECT %s, WRONG %d, AMBIGUOUS %d, EMPTY %d" % (fmt(tot["CORRECT"]), tot["WRONG"], tot["AMBIGUOUS"], tot["EMPTY"]))
    n.expect(per_ok == 69, "b2 each of the 69 classes heals 30,030 of 30,030: %d classes" % per_ok)
    n.expect(inj_ok == 2072070, "b3 the passing hypothesis is exactly the injected (p, delta) on %s of 2,072,070 words" % fmt(inj_ok))
    n.expect(orc_bad == 0, "b4 H1's output equals the ball-inversion oracle's unique codeword on every word (%d differences)" % orc_bad)
    hh = [(None, 0)] + [(q, e) for q in L8 for e in range(1, (q - 1) // 2 + 1)]
    emp = 0
    for p, d in SING:
        aw, w17, w19 = fault_word([(p, d)])
        ps = h1_passes(aw, w17, w19, hyps=hh)
        emp += M - len(ps)
    n.expect(emp > 0, "b5 MUTANT H1 with halved delta sets (only delta <= (p-1)/2): EMPTY words %s (> 0)" % fmt(emp))
    n.finish("H1 heals 2,072,070 of 2,072,070 single-fault words, 0 wrong / 0 ambiguous / 0 empty, every class 30,030 of 30,030, the injected hypothesis passes alone, equal to the ball-inversion oracle; halved-delta mutant leaves %s EMPTY" % fmt(emp))


BLOCKS = ((2, 19), (3, 17), (5, 13), (7, 11))
BM = [a * b for a, b in BLOCKS]
RB = []
for (a_, b_) in BLOCKS:
    RB.append({(y % a_, y % b_): y for y in range(a_ * b_)})
LOO = []
for k_ in range(4):
    oth = [j for j in range(4) if j != k_]
    mods = [BM[j] for j in oth]
    p3 = mods[0] * mods[1] * mods[2]
    LOO.append((oth, {(y % mods[0], y % mods[1], y % mods[2]): y for y in range(p3)}, p3))


def h2_batch(lanes, filt=True, both=False):
    """H2 on words given by their lane lists {p: list}. Returns per word (number of distinct accepted candidates, candidate, localised lane)
    and, with both=True, the same without the filter."""
    n = len(lanes[2])
    yres = [list(map(RB[k].__getitem__, zip(lanes[BLOCKS[k][0]], lanes[BLOCKS[k][1]]))) for k in range(4)]
    cands = []
    for k in range(4):
        oth, T, p3 = LOO[k]
        cands.append(list(map(T.__getitem__, zip(yres[oth[0]], yres[oth[1]], yres[oth[2]]))))
    res, resnf = [], []
    for j in range(n):
        acc = {}
        accnf = set()
        for k in range(4):
            xb = cands[k][j]
            if xb >= M:
                continue
            accnf.add(xb)
            a_, b_ = BLOCKS[k]
            dl = [l for l in (a_, b_) if xb % l != lanes[l][j]]
            if len(dl) <= 1:
                acc.setdefault(xb, dl)
        if len(acc) == 1:
            xb, dl = next(iter(acc.items()))
            res.append((1, xb, dl[0] if dl else None))
        else:
            res.append((min(len(acc), 2), None, None))
        if both:
            resnf.append((min(len(accnf), 2), (next(iter(accnf)) if len(accnf) == 1 else None)))
    return res, resnf


def lanes_of_word(aw, w17, w19):
    d = {p: list(map(W[p].__getitem__, aw)) for p in S6}
    d[17], d[19] = w17, w19
    return d


def node_4c():
    n = Node("N8.4c", "(offline batch inside the CRAM run) H2, the 4-block healer, and H1 = H2")
    lp = [LOO[k][2] for k in range(4)]
    n.expect(lp == [255255, 190190, 149226, 125970] and min(lp) == 125970 > M, "c1 leave-one-out products %s, minimum %s > 30,030 (source '>= 125,970 > 30,030')" % ([fmt(v) for v in lp], fmt(min(lp))))
    tot = Counter()
    nf = Counter()
    eq_h1 = 0
    loc_ok = 0
    for p, d in SING:
        aw, w17, w19 = fault_word([(p, d)])
        res, resnf = h2_batch(lanes_of_word(aw, w17, w19), both=True)
        h1o = H1OUT.get((p, d))
        for j, (c, xb, dl) in enumerate(res):
            if c == 0:
                tot["EMPTY"] += 1
            elif c == 2:
                tot["AMBIGUOUS"] += 1
            elif xb == j:
                tot["CORRECT"] += 1
            else:
                tot["WRONG"] += 1
            if h1o is not None and c == 1 and h1o[j] == xb:
                eq_h1 += 1
            if c == 1 and dl == p:
                loc_ok += 1
        for c, xb in resnf:
            nf["AMBIGUOUS" if c == 2 else ("EMPTY" if c == 0 else "ONE")] += 1
    res, _ = h2_batch({p: W[p] for p in L8})
    psc = h1_passes(IDX, W[17], W[19])
    h1clean = [j if psc.get(j) == [0] else None for j in range(M)]
    clean_ok = sum(1 for j, (c, xb, dl) in enumerate(res) if c == 1 and xb == j and dl is None and h1clean[j] == xb)
    print("  H2 singles: %s ; clean words: one candidate = own address, no lane localised: %s of 30,030 ; no-filter MUTANT: %s (%d s)" % (dict(tot), fmt(clean_ok), dict(nf), secs()))
    n.expect(tot["CORRECT"] == 2072070 and tot["WRONG"] == tot["AMBIGUOUS"] == tot["EMPTY"] == 0, "c2 H2 CORRECT %s, WRONG %d, AMBIGUOUS %d, EMPTY %d" % (fmt(tot["CORRECT"]), tot["WRONG"], tot["AMBIGUOUS"], tot["EMPTY"]))
    n.expect(eq_h1 + clean_ok == 2102100, "c3 H2's output equals H1's on %s of 2,102,100 words (2,072,070 singles + 30,030 clean)" % fmt(eq_h1 + clean_ok))
    n.expect(loc_ok == 2072070, "c4 the lane H2 localises equals the injected lane on %s of 2,072,070 single-fault words" % fmt(loc_ok))
    n.expect(nf["AMBIGUOUS"] > 0, "c5 MUTANT H2 without the 'at most one differing lane' filter: AMBIGUOUS %s (> 0; the filter is necessary)" % fmt(nf["AMBIGUOUS"]))
    cfg = CFG["C_blocks"]
    ds = [(b, gcd(M, b), b // gcd(M, b)) for b in (38, 51, 65, 77)]
    print("  C_blocks: guarded lanes %s ; (block, d, a) = %s ; readable(19) %s, readable(17) %s (preflight with the four controls passed in PART 0)" % (cfg.guarded, ds, cfg.readable(19), cfg.readable(17)))
    n.expect(cfg.guarded == list(S6) and [x[1] for x in ds] == [2, 3, 65, 77] and [x[2] for x in ds] == [19, 17, 1, 1] and cfg.readable(19) and cfg.readable(17),
             "c6 the block schedule as a contract configuration: coverage passes, d = 2, 3, 65, 77, reduced moduli 19, 17, 1, 1, readable(19) and readable(17) (recorded; contract-native healer is DAG node N8.D4)")
    n.finish("leave-one-out products 255,255 / 190,190 / 149,226 / 125,970; H2 heals 2,072,070 of 2,072,070 (0 wrong / ambiguous / empty), equals H1 on 2,102,100 of 2,102,100, localises the injected lane on all; without the filter %s AMBIGUOUS" % fmt(nf["AMBIGUOUS"]))


def node_4d():
    n = Node("N8.4d", "(offline batch inside the CRAM run) T10u, no false corrections on uncorrupted words")
    hyps = hyps_of(L8)
    ps = h1_passes(IDX, W[17], W[19])
    clean = sum(1 for j in range(M) if ps.get(j) == [0])
    fc = sum(1 for j in range(M) if ps.get(j) and ps[j] != [0])
    res, _ = h2_batch({p: W[p] for p in L8})
    h2c = sum(1 for j, (c, xb, dl) in enumerate(res) if c == 1 and xb == j)
    n.expect(clean == M and fc == 0 and h2c == M, "d1 H1 CLEAN on %s of 30,030 clean words (no-fault hypothesis alone), %d false corrections; H2 CLEAN with its own address on %s" % (fmt(clean), fc, fmt(h2c)))
    ps2 = h1_passes(IDX, W[17], W[19], hyps=hyps[1:])
    emp = M - len(ps2)
    n.expect(emp == M, "d2 MUTANT H1 without the no-fault hypothesis: EMPTY on %s of 30,030 clean words" % fmt(emp))
    cfg = CFG["C_B8"]
    adm = 0
    for x in range(M):
        try:
            C.State.ingest(cfg, x, "n8", 0)
            adm += 1
        except CV:
            pass
    n.expect(adm == M, "d3 the 30,030 clean words ingested through the contract (Model S, C_B8): %s admitted" % fmt(adm))
    n.finish("0 false corrections: H1 CLEAN on 30,030 of 30,030, H2 CLEAN on 30,030; without the no-fault hypothesis EMPTY on 30,030 of 30,030; contract admits 30,030 of 30,030")


def node_4e():
    n = Node("N8.4e", "(offline batch inside the CRAM run) T10m, lane 19 dropped (NEGATIVE CONTROL: what lane 19 guards)")
    L7 = S6 + (17,)
    hyps = hyps_of(L7)
    W7k = [int.from_bytes(bytes([W[p][x] for p in L7]), "little") for x in range(M)]
    pos7 = {p: 8 * i for i, p in enumerate(L7)}
    ballc = Counter()
    for p in L7:
        for d in range(1, p):
            sh = pos7[p]
            for x in range(M):
                u = W[p][x]
                ballc[W7k[x] + ((((u + d) % p) - u) << sh)] += 1
    cw7 = set(W7k)
    per = {}
    tot7 = Counter()
    tot8 = Counter()
    e3bad = 0
    passed_through = 0
    wrong_first = Counter()
    empty_first = 0
    for p, d in SING:
        aw, w17, w19 = fault_word([(p, d)])
        ps = h1_passes(aw, w17, w19, lanes=L7, check=(17,), hyps=hyps)
        cnt, out = class_outcome(ps, aw, hyps)
        if p == 19:
            passed_through += cnt["CLEAN"]
            tot8.update(cnt)
            continue
        tot7.update(cnt)
        tot8.update(cnt)
        na = cnt["AMBIGUOUS"] + cnt["EMPTY"]
        per[p] = per.get(p, 0) + na
        sh = pos7[p]
        for x in range(M):
            u = W[p][x]
            k = W7k[x] + ((((u + d) % p) - u) << sh)
            uniq = (ballc[k] + (1 if k in cw7 else 0)) == 1
            healed = len(ps.get(x, ())) == 1
            if uniq != healed:
                e3bad += 1
            hs = ps.get(x)
            if not hs:
                empty_first += 1
            else:
                h = hyps[min(hs)]
                if hyp_output(h, aw[x]) != x:
                    wrong_first[p] += 1
    na7 = tot7["AMBIGUOUS"] + tot7["EMPTY"]
    na8 = tot8["AMBIGUOUS"] + tot8["EMPTY"]
    print("  P7 (51 classes of the seven lanes, %s words): %s ; P8 (all 69 classes, %s words): %s, lane-19 faults passed through unseen: %s" % (fmt(51 * M), dict(tot7), fmt(69 * M), dict(tot8), fmt(passed_through)))
    n.expect(na7 == 1513050 and tot7["CORRECT"] == 18480, "e1 P7: AMBIGUOUS-or-EMPTY %s (source 1,513,050), healed uniquely and correctly %s (= 1,531,530 - 1,513,050 = 18,480)" % (fmt(na7), fmt(tot7["CORRECT"])))
    n.expect(na8 == 1513050 and passed_through == 540540, "e2 P8: AMBIGUOUS-or-EMPTY %s, lane-19 faults passed through %s (540,540), healed %s" % (fmt(na8), fmt(passed_through), fmt(tot8["CORRECT"] - passed_through)))
    n.expect(e3bad == 0, "e3 the ball-inversion oracle on seven lanes labels a word unique iff H1' heals it, on every word of P7 (%d differences)" % e3bad)
    n.note("e4 breakdown by lane (ambiguous or empty): %s ; S6 lanes %s of 1,051,050, lane 17 %s of 480,480 ; WRONG %s, EMPTY %s, AMBIGUOUS %s"
           % (per, fmt(sum(per[p] for p in S6)), fmt(per[17]), fmt(tot7["WRONG"]), fmt(tot7["EMPTY"]), fmt(tot7["AMBIGUOUS"])))
    b7 = (2, 51, 65, 77)
    pr = prod(b7)
    lo = [pr // b for b in b7]
    n.expect(lo == [255255, 10010, 7854, 6630] and min(lo) < M, "e5 blocks without lane 19 (2, 51, 65, 77): leave-one-out products %s, minimum %s < 30,030 (the condition '>= 125,970 > 30,030' does not hold without lane 19)" % ([fmt(v) for v in lo], fmt(min(lo))))
    nw = sum(wrong_first.values())
    n.expect(nw > 0, "e6 MUTANT 'first passing hypothesis wins' decoder on the seven lanes returns WRONG on %s words (> 0), by lane %s, EMPTY %s" % (fmt(nw), dict(wrong_first), fmt(empty_first)))
    print("  recorded, negative controls (what each lane guards), by the ball-inversion oracle (ambiguous or empty / population, single faults of the remaining seven lanes):")
    for q in (17,) + S6:
        Lq = tuple(p for p in L8 if p != q)
        pq = {p: 8 * i for i, p in enumerate(Lq)}
        kq = [int.from_bytes(bytes([W[p][x] for p in Lq]), "little") for x in range(M)]
        cws = set(kq)
        bc = Counter()
        for p in Lq:
            for d in range(1, p):
                sh = pq[p]
                Wp = W[p]
                bc.update(kq[x] + ((((Wp[x] + d) % p) - Wp[x]) << sh) for x in range(M))
        pop = 0
        nu = 0
        for p in Lq:
            for d in range(1, p):
                sh = pq[p]
                Wp = W[p]
                for x in range(M):
                    k = kq[x] + ((((Wp[x] + d) % p) - Wp[x]) << sh)
                    pop += 1
                    if bc[k] + (1 if k in cws else 0) != 1:
                        nu += 1
        print("    lane %d dropped: %s / %s" % (q, fmt(nu), fmt(pop)))
    n.finish("lane 19 dropped: %s of 1,531,530 single-fault words ambiguous or empty (source 1,513,050), 18,480 healed; with all 69 classes again %s (540,540 lane-19 faults unseen); oracle = H1' on every word; first-pass mutant WRONG on %s"
             % (fmt(na7), fmt(na8), fmt(nw)))


def admitR(cfg, a, l17, l19, src="n8", ev=0):
    """Model R: a contract State built from the received word (S6 lanes as received = the lanes of address a, lanes 17 and 19 as received),
    g = Reading(M, a), sisters and the readings at M + 1 and M - 1 derived from a, same source and event; returns None (admitted) or the gate"""
    lanes = {p: R(p, a, src, ev) for p in S6}
    lanes[17] = R(17, l17, src, ev)
    lanes[19] = R(19, l19, src, ev)
    st = C.State(cfg, lanes, R(M, a, src, ev), {s: R(s, a, src, ev) for s in cfg.sisters}, R(M + 1, a, src, ev), R(M - 1, a, src, ev), src, ev)
    try:
        st.admit()
        return None
    except CV as v:
        return gate_of(str(v))


def node_4f():
    n = Node("N8.4f", "(offline batch inside the CRAM run, plus CRAM-run contract routing) T10d detect-only")
    cnt = {"s_both": 0, "s_17": 0, "s_19": 0, "d_both": 0, "d_17": 0, "d_19": 0}
    cls_all = 0
    mut_i_s = mut_i_d = mut_i_dw = 0
    mut_ii_s = mut_ii_d = mut_ii_dw = mut_ii_sw = 0
    for kind, classes in (("s", [[c] for c in SING]), ("d", [list(c) for c in DOUB])):
        for faults in classes:
            aw, w17, w19 = fault_word(faults)
            e17 = list(map(EQ, map(A17.__getitem__, aw), w17))
            e19 = list(map(EQ, map(A19.__getitem__, aw), w19))
            both = sum(map(AND, e17, e19))
            n17, n19 = sum(e17), sum(e19)
            fl = M - both
            cnt[kind + "_both"] += fl
            cnt[kind + "_17"] += M - n17
            cnt[kind + "_19"] += M - n19
            cls_all += fl == M
            lanes = {f[0] for f in faults}
            if 19 not in lanes:                     # (i) seven-lane code {2..17}: the word restricted to the seven lanes, check 17 only
                if kind == "s":
                    mut_i_s += M - n17
                else:
                    mut_i_d += n17
                    mut_i_dw += M
            if 17 not in lanes:                     # (ii) seven-lane code {2..13, 19}: check 19 only
                if kind == "s":
                    mut_ii_s += M - n19
                    mut_ii_sw += M
                else:
                    mut_ii_d += n19
                    mut_ii_dw += M
    tot = cnt["s_both"] + cnt["d_both"]
    print("  NF over 69 single and 1,940 double classes x 30,030: flagged singles %s, doubles %s, total %s of 60,330,270 ; classes flagging 30,030 of 30,030: %d of 2,009 (%d s)" % (fmt(cnt["s_both"]), fmt(cnt["d_both"]), fmt(tot), cls_all, secs()))
    n.expect(tot == 60330270 and cnt["s_both"] == 2072070 and cnt["d_both"] == 58258200 and cls_all == 2009, "f1 NF flags 60,330,270 of 60,330,270 (singles 2,072,070, doubles 58,258,200), every one of the 2,009 classes 30,030 of 30,030")
    cl = sum(map(AND, map(EQ, map(A17.__getitem__, IDX), W[17]), map(EQ, map(A19.__getitem__, IDX), W[19])))
    n.expect(cl == M, "f2 NF admits all 30,030 clean words (%s)" % fmt(cl))
    cfg = CFG["C_B8"]
    agree = 0
    routed = 0
    refused_s = 0
    gates_s = Counter()
    for p, d in SING:
        aw, w17, w19 = fault_word([(p, d)])
        for j in range(M):
            g = admitR(cfg, aw[j], w17[j], w19[j])
            nfv = (A17[aw[j]] == w17[j] and A19[aw[j]] == w19[j])
            routed += 1
            agree += (g is None) == nfv
            if g is not None:
                refused_s += 1
                gates_s[g] += 1
    print("  contract Model R on the 2,072,070 single-fault words: refused %s, gates %s (%d s)" % (fmt(refused_s), dict(gates_s), secs()), flush=True)
    adm_clean = sum(1 for x in range(M) if admitR(cfg, x, W[17][x], W[19][x]) is None)
    routed += M
    agree += adm_clean
    xs = [97 * i for i in range(310)]
    refused_d = 0
    gates_d = Counter()
    nd = 0
    for faults in DOUB:
        aw, w17, w19 = fault_word(list(faults))
        for x in xs:
            g = admitR(cfg, aw[x], w17[x], w19[x])
            nfv = (A17[aw[x]] == w17[x] and A19[aw[x]] == w19[x])
            routed += 1
            nd += 1
            agree += (g is None) == nfv
            if g is not None:
                refused_d += 1
                gates_d[g] += 1
    print("  contract Model R: clean admitted %s of 30,030 ; stride doubles (X = 97*i, i = 0..309, 1,940 classes): %s words, refused %s, gates %s (%d s)" % (fmt(adm_clean), fmt(nd), fmt(refused_d), dict(gates_d), secs()))
    n.expect(refused_s == 2072070 and refused_d == nd == 601400 and adm_clean == M, "f3 the contract refuses 2,072,070 of 2,072,070 singles and %s of 601,400 stride doubles, admits %s of 30,030 clean words (refusal gate: %s)" % (fmt(refused_d), fmt(adm_clean), sorted(set(gates_s) | set(gates_d))))
    n.expect(agree == routed, "f4 the list NF and the contract NF agree on %s of %s routed words" % (fmt(agree), fmt(routed)))
    print("  f5 mutants (populations and counts):")
    print("    (i) seven-lane code {2..17}: singles %s, flagged %s ; doubles %s, missed %s" % (fmt(51 * M), fmt(mut_i_s), fmt(mut_i_dw), fmt(mut_i_d)))
    print("    (ii) seven-lane code {2..13, 19}: singles %s, flagged %s ; doubles %s, missed %s" % (fmt(mut_ii_sw), fmt(mut_ii_s), fmt(mut_ii_dw), fmt(mut_ii_d)))
    s6c1 = [[(p, d)] for p in S6 for d in range(1, p)]
    s6c2 = [[(p, dp), (q, dq)] for p, q in itertools.combinations(S6, 2) for dp in range(1, p) for dq in range(1, q)]
    s6s = sum(1 for c in s6c1 for a in fault_word(c)[0] if not (0 <= a < M))      # six-lane code: a word is a codeword iff its address lies in [0, M)
    s6d = sum(1 for c in s6c2 for a in fault_word(c)[0] if not (0 <= a < M))
    n.note("(iii) populations: %d single classes (%s words), %d double classes (%s words)" % (len(s6c1), fmt(len(s6c1) * M), len(s6c2), fmt(len(s6c2) * M)))
    print("    (iii) S6 alone: no check lane, every six-lane word is a codeword: flagged %d of 1,051,050 singles and %d of 13,873,860 doubles" % (s6s, s6d))
    m17 = (2072070 - cnt["s_17"], 58258200 - cnt["d_17"])
    m19 = (2072070 - cnt["s_19"], 58258200 - cnt["d_19"])
    print("    (iv) full B8 population with one check lane: 17 only misses %s singles and %s doubles ; 19 only misses %s singles and %s doubles" % (fmt(m17[0]), fmt(m17[1]), fmt(m19[0]), fmt(m19[1])))
    n.expect(mut_i_s == 51 * M and mut_i_dw == 30690660 and mut_i_d > 0 and mut_ii_s == mut_ii_sw and mut_ii_d > 0 and s6s == 0 and s6d == 0 and min(m17 + m19) > 0 and (sum(m17) > 0),
             "f5 mutants fail as required: (i) and (ii) flag every single (d = 2) and miss %s / %s doubles; (iii) S6 alone flags 0; (iv) one check lane misses %s (17) and %s (19)" % (fmt(mut_i_d), fmt(mut_ii_d), fmt(sum(m17)), fmt(sum(m19))))
    gs = Counter()
    for x in xs:
        st = C.State.ingest(cfg, x, "n8", 0)
        for p, d in SING:
            lanes = dict(st.lanes)
            lanes[p] = R(p, x + d, "n8", 0)
            try:
                st.but(lanes=lanes).admit()
                gs[(p, "admitted")] += 1
            except CV as v:
                gs[(p, gate_of(str(v)))] += 1
    print("  recorded: contract Model S (ingest, then one lane reading replaced) on X = 97*i, 69 classes: %s" % dict(sorted(gs.items())))
    n.finish("NF flags 60,330,270 of 60,330,270 (2,009 classes all 30,030 of 30,030); contract refuses 2,072,070 singles and 601,400 stride doubles at T03f, admits 30,030 clean, agreement %s of %s; seven-lane mutants miss %s and %s doubles; one check lane misses %s / %s"
             % (fmt(agree), fmt(routed), fmt(mut_i_d), fmt(mut_ii_d), fmt(sum(m17)), fmt(sum(m19))))


def ybatch(lo, hi):
    ys = range(lo, hi)
    return [y % M for y in ys], [y % 17 for y in ys], [y % 19 for y in ys]


def node_4g():
    n = Node("N8.4g", "(offline batch inside the CRAM run) the alias barrier C8/19 = 510,510 and the rejection window")
    bars = {p: C8 // p for p in L8}
    n.expect(C8 // 19 == 510510 == 2 * 3 * 5 * 7 * 11 * 13 * 17 and min(bars.values()) == 510510, "g1 C8/19 = %s = 2*3*5*7*11*13*17 = min over p of C8/p" % fmt(C8 // 19))
    aw, w17, w19 = ybatch(30030, 510510)
    ps = h1_passes(aw, w17, w19)
    n.expect(len(ps) == 0, "g2 H1's 70 hypotheses all fail on every Y in [30,030, 510,510): %s of 480,480 rejected" % fmt(480480 - len(ps)))
    aw, w17, w19 = ybatch(510510, 540540)
    ps = h1_passes(aw, w17, w19)
    hyps = hyps_of(L8)
    first = ps.get(0)
    cand = hyp_output(hyps[first[0]], aw[0]) if first and len(first) == 1 else None
    n.expect(len(ps) == 30030 and first is not None and hyps[first[0]][0] == 19 and cand == 0, "g3 the first Y >= 30,030 with a passing hypothesis is 510,510 (candidate X = %s via lane %s); %s of the 30,030 Y in [510,510, 540,540) pass" % (cand, hyps[first[0]][0] if first else None, fmt(len(ps))))
    g4 = True
    for p in L8:
        lo, hi = 30030, bars[p]
        hp = [(p, e) for e in range(1, p)]
        hitn = 0
        step = 1000000
        for c0 in range(lo, hi, step):
            a_, b_, c_ = ybatch(c0, min(hi, c0 + step))
            hitn += len(h1_passes(a_, b_, c_, hyps=hp))
        a_, b_, c_ = ybatch(hi, hi + 1)
        at = len(h1_passes(a_, b_, c_, hyps=hp))
        print("  lane %d: Y in [30,030, %s): %d Y with a passing lane-%d hypothesis ; Y = %s: %s" % (p, fmt(hi), hitn, p, fmt(hi), "single-fault word on lane %d of a legitimate word" % p if at else "not"))
        g4 &= hitn == 0 and at == 1
    n.expect(g4, "g4 per lane p, on Y in [30,030, C8/p) no word is a single-fault word on lane p of a legitimate word, and Y = C8/p is (barriers %s)" % {p: fmt(v) for p, v in bars.items()})
    tot = 0
    for c0 in range(30030, 1100000, 500000):
        a_, b_, c_ = ybatch(c0, min(1100000, c0 + 500000))
        tot += len(h1_passes(a_, b_, c_))
    n.note("g5 recorded: Y in [30,030, 1,100,000) within Hamming distance 1 of a legitimate word: %s of %s" % (fmt(tot), fmt(1100000 - 30030)))
    aw, w17, w19 = ybatch(30030, 510510)
    ps7 = h1_passes(aw, w17, w19, lanes=S6 + (17,), check=(17,))
    n.expect(len(ps7) > 0, "g6 MUTANT rejection test with check lane 19 dropped accepts or heals %s Y below 510,510 (> 0)" % fmt(len(ps7)))
    n.finish("barrier C8/19 = 510,510; 480,480 of 480,480 Y in [30,030, 510,510) rejected; first alias 510,510 (X = 0 via lane 19), all 30,030 of [510,510, 540,540) alias; per-lane barriers exact; %s Y of [30,030, 1,100,000) within distance 1; lane-19-dropped mutant lets %s through" % (fmt(tot), fmt(len(ps7))))


def node_4h():
    n = Node("N8.4h", "(CRAM run) H1 through the contract on a deterministic subset")
    cfg = CFG["C_B8"]
    hyps = hyps_of(L8)
    xs = [211 * i for i in range(143)]
    h1 = 0
    adm_total = 0
    h2 = 0
    mut_healed = 0

    def corrected(h, a, l17, l19):
        q, e = h
        if q is None:
            return a, l17, l19
        if q == 17:
            return a, (l17 - e) % 17, l19
        if q == 19:
            return a, l17, (l19 - e) % 19
        return PERM[q][(-e) % q][a], l17, l19
    nxt = {L8[i]: L8[(i + 1) % 8] for i in range(8)}
    for p, d in SING:
        aw, w17, w19 = fault_word([(p, d)])
        for x in xs:
            a, l17, l19 = aw[x], w17[x], w19[x]
            pas = []
            mpas = []
            for hi, h in enumerate(hyps):
                ca, c17, c19 = corrected(h, a, l17, l19)
                g = admitR(cfg, ca, c17, c19)
                adm_total += 1
                nfv = (A17[ca] == c17 and A19[ca] == c19)
                h1 += (g is None) == nfv
                if g is None:
                    pas.append(h)
                if h[0] is not None:
                    hm = (nxt[h[0]], h[1] % nxt[h[0]])
                    ca, c17, c19 = corrected(hm, a, l17, l19) if hm[1] else (a, l17, l19)
                else:
                    ca, c17, c19 = a, l17, l19
                if admitR(cfg, ca, c17, c19) is None:
                    mpas.append(ca)
            h2 += pas == [(p, d)]
            mut_healed += len(mpas) == 1 and mpas[0] == x
    cl = 0
    for x in xs:
        pas = [h for h in hyps if admitR(cfg, *corrected(h, x, W[17][x], W[19][x])) is None]
        cl += pas == [(None, 0)]
    nw = 69 * len(xs)
    print("  %s words x 70 hypotheses = %s contract admissions (plus %s for the mutant and %s for the clean words) (%d s)" % (fmt(nw), fmt(adm_total), fmt(adm_total), fmt(70 * len(xs)), secs()))
    n.expect(h1 == adm_total == 690690, "h1 contract admission (Model R) = list NF on %s of 690,690 (word, hypothesis) pairs" % fmt(h1))
    n.expect(h2 == nw == 9867, "h2 the passing set is exactly the injected (p, delta) on %s of 9,867 words: H1 through the contract heals 9,867 of 9,867" % fmt(h2))
    n.expect(cl == 143, "h3 on the clean words X = 211*i the no-fault hypothesis alone passes: %d of 143" % cl)
    n.expect(mut_healed < nw, "h4 MUTANT healer that applies (p, delta) to the next lane heals %s of 9,867 (fewer than all)" % fmt(mut_healed))
    n.finish("690,690 contract admissions equal the list NF; H1 through the contract heals 9,867 of 9,867 with exactly the injected hypothesis; clean 143 of 143; next-lane mutant heals %s" % fmt(mut_healed))


def node_4i():
    n = Node("N8.4i", "(offline batch inside the CRAM run) double-fault limits (recorded; internal consistency gated)")
    sk = globals().get("SKEYSET")
    if sk is None:
        sk = set()
        for p, d in SING:
            sk.update(map(ADD, K8, fault_key_delta(p, d)))
    mis = 0
    FK = {(p, d): fault_key_delta(p, d) for p, d in SING}
    for (p, dp), (q, dq) in DOUB:
        keys = map(ADD, map(ADD, K8, FK[(p, dp)]), FK[(q, dq)])
        mis += sum(map(sk.__contains__, keys))
    N3 = globals()["N3"]
    n.expect(mis == 6 * N3, "i1 double-fault words within distance 1 of a codeword other than the injected one: %s ; 3 * 2 * N3 = %s (N3 = %s)" % (fmt(mis), fmt(6 * N3), fmt(N3)))
    rest = 58258200 - mis
    n.note("i2 recorded: miscorrected by a single-error healer %s (%s of 58,258,200); detected-uncorrectable %s" % (fmt(mis), Fraction(mis, 58258200), fmt(rest)))
    n.finish("%s of 58,258,200 double-fault words lie within distance 1 of another codeword (= 6 x N3, N3 = %s); %s are detected-uncorrectable" % (fmt(mis), fmt(N3), fmt(rest)))


# ============================================================================================ N8.5
def node_5a():
    n = Node("N8.5a", "(offline batch inside the CRAM run) the pixel pair 9,970 and 40,000")
    a, b = 9970, 40000
    wa = [a % p for p in L8]
    wb = [b % p for p in L8]
    dif = [p for p in L8 if a % p != b % p]
    n.expect(b - a == M and dif == [17, 19], "a1 40,000 - 9,970 = %s; the B8 words differ exactly on lanes %s (Hamming distance %d)" % (fmt(b - a), dif, len(dif)))
    d17, d19 = (a % 17 - b % 17) % 17, (a % 19 - b % 19) % 19
    print("  word(40,000) lanes 17, 19 = (%d, %d) ; word(9,970) = (%d, %d) ; (delta17, delta19) = (%d, %d) - (%d, %d) mod (17, 19) = (%d, %d)" % (b % 17, b % 19, a % 17, a % 19, a % 17, a % 19, b % 17, b % 19, d17, d19))
    turned = [(b % p + (d17 if p == 17 else d19 if p == 19 else 0)) % p for p in L8] == wa
    n.expect((d17, d19) == (9, 9) and turned, "a2 the double fault on lanes (17, 19) with deltas (9, 9) turns word(40,000) into word(9,970)")
    n.expect((b % 23, a % 23) == (3, 11), "a3 with lane 23 the words also differ (40,000 mod 23 = %d, 9,970 mod 23 = %d): distance 3" % (b % 23, a % 23))
    n.finish("40,000 - 9,970 = 30,030; the words differ only on lanes 17 and 19 (deltas 9, 9); lane 23 separates them (3 vs 11)")


def agree_hist(lanes, Rn):
    return Counter(sum(1 for p in lanes if D % p == 0) for D in range(1, Rn))


def node_5b():
    n = Node("N8.5b", "(offline batch inside the CRAM run) the 16-bit domain, B8 versus B8 u {23}")
    N16 = 65536
    L9 = L8 + (23,)
    h8 = agree_hist(L8, N16)
    h9 = agree_hist(L9, N16)
    d8, d9 = 8 - max(h8), 9 - max(h9)
    n.expect(d8 == 2 and d9 == 3, "b1 minimum Hamming distance on [0, 65,536): B8 = %d (agree histogram %s), B8 u {23} = %d (%s)" % (d8, dict(sorted(h8.items())), d9, dict(sorted(h9.items()))))
    Ds = [D for D in range(1, N16) if sum(1 for p in L8 if D % p == 0) == 6]
    pairs2 = sum(N16 - D for D in Ds)
    globals()["PAIRS2"] = pairs2
    n.note("b2 recorded: D with six-lane agreement for B8: %s ; unordered pairs at distance 2: %s ; (9,970, 40,000) is the D = 30,030 member: %s" % (Ds, fmt(pairs2), 30030 in Ds))
    mm = 0
    xsb = list(range(0, N16, 1009))
    cols8 = {p: [y % p for y in range(N16)] for p in L9}
    for lanes in (L8, L9):
        for X in xsb:
            ham = [0] * N16
            for p in lanes:
                r = X % p
                ham = list(map(ADD, ham, map(operator.ne, cols8[p], itertools.repeat(r))))
            for Y in range(N16):
                if Y == X:
                    continue
                D = abs(Y - X)
                if ham[Y] != len(lanes) - sum(1 for p in lanes if D % p == 0):
                    mm += 1
    n.expect(mm == 0, "b1 brute force on X = 1009*i (%d values) against all Y, both codes: D-formula mismatches %d" % (len(xsb), mm))
    n.expect(max(h9) <= 6, "b3 nine lanes: agree-set sizes at most %d, so the distance is >= 3" % max(h9))
    m6 = min(prod(c) for c in itertools.combinations(L8, 6))
    m7_9 = min(prod(c) for c in itertools.combinations(L9, 7))
    n.expect(m6 == 30030 and not (m6 > N16 - 1) and m7_9 == 510510 and m7_9 > N16 - 1, "b4 'n-2 subset' reading: B8 min 6-lane product %s (not > 65,535: fails, and failing D exist), B8 u {23} min 7-lane product %s (> 65,535: holds)" % (fmt(m6), fmt(m7_9)))
    w8 = min(prod(c) for c in itertools.combinations(L8, 7))
    n.expect(w8 == m7_9 == 510510, "b5 literal reading (DAG N8.D3): worst-case 7-lane product B8 %s and B8 u {23} %s are EQUAL; lane 23 does not raise it (the literal word 'raise' is not observed)" % (fmt(w8), fmt(m7_9)))
    sep = next(p for p in range(2, 100) if all(p % q for q in range(2, p)) and 30030 % p and p not in L8)
    n.note("recorded: the smallest prime that separates D = 30,030 (first prime outside S6 u {17, 19}): %d" % sep)
    n.finish("16-bit minimum distance B8 = 2, B8 u {23} = 3; %d differences with six-lane agreement, %s pairs at distance 2; min 6-lane product of B8 30,030 <= 65,535, min 7-lane product of B8 u {23} 510,510 > 65,535; worst-case 7-lane product 510,510 before and after lane 23" % (len(Ds), fmt(pairs2)))


def node_5c():
    n = Node("N8.5c", "(offline batch inside the CRAM run) exact 16-bit double-fault miscorrection / undetected counts")
    N16 = 65536
    N7 = 510510
    L7 = (2, 3, 5, 7, 11, 13, 17)
    t0 = secs()
    cols = {p: [y % p for y in range(N7)] for p in L7}
    A7 = {}
    for y in range(N7):
        A7[(cols[2][y], cols[3][y], cols[5][y], cols[7][y], cols[11][y], cols[13][y], cols[17][y])] = y
    P7 = {}
    for i, p in enumerate(L7):
        P7[p] = {}
        for d in range(1, p):
            tab = array("l", [0]) * N7
            for y in range(N7):
                t = [cols[2][y], cols[3][y], cols[5][y], cols[7][y], cols[11][y], cols[13][y], cols[17][y]]
                t[i] = (t[i] + d) % p
                tab[y] = A7[tuple(t)]
            P7[p][d] = tab
    del A7
    INR = [y < N16 for y in range(N7)]
    MOD19 = [y % 19 for y in range(N7)]
    MOD23 = [y % 23 for y in range(N7)]
    print("  seven-lane address tables over 510,510 entries and %d shift tables built (%d s)" % (sum(len(v) for v in P7.values()), secs() - t0), flush=True)
    X16 = list(range(N16))
    R19 = [x % 19 for x in X16]
    R23 = [x % 23 for x in X16]

    def undetected(faults, lanes):
        """number of the 65,536 words with these faults that are codewords of the code 'lanes' on [0, 65,536)"""
        a = X16
        w19, w23 = R19, R23
        for p, d in faults:
            if p in P7:
                a = list(map(P7[p][d].__getitem__, a))
            elif p == 19:
                w19 = list(map(SHIFT[19][d].__getitem__, w19))
            else:
                w23 = list(map(SHIFT[23][d].__getitem__, w23))
        ok = map(AND, map(INR.__getitem__, a), map(EQ, map(MOD19.__getitem__, a), w19))
        if 23 in lanes:
            ok = map(AND, ok, map(EQ, map(MOD23.__getitem__, a), w23))
        return sum(ok)

    def undetected_mut(faults):
        a = X16
        for p, d in faults:
            if p in P7:
                a = list(map(P7[p][d].__getitem__, a))
        return sum(map(INR.__getitem__, a))
    res = {}
    for name, lanes in (("B8", L8), ("B8u23", L8 + (23,))):
        s1 = sum(undetected([(p, d)], lanes) for p in lanes for d in range(1, p))
        dcl = [((p, dp), (q, dq)) for p, q in itertools.combinations(lanes, 2) for dp in range(1, p) for dq in range(1, q)]
        s2 = 0
        for c in dcl:
            s2 += undetected(list(c), lanes)
        res[name] = (s1, s2, len(dcl))
        print("  %s: %d single classes, undetected single-fault words %s ; %s double classes (%s words), undetected double-fault words %s (%d s)" % (name, sum(p - 1 for p in lanes), fmt(s1), fmt(len(dcl)), fmt(len(dcl) * N16), fmt(s2), secs()), flush=True)
    pairs2 = globals().get("PAIRS2")
    if pairs2 is None:
        pairs2 = sum(N16 - D for D in range(1, N16) if sum(1 for p in L8 if D % p == 0) == 6)
    pair_ok = undetected([(17, 9), (19, 9)], L8)
    w40 = [(40000 % p + (9 if p in (17, 19) else 0)) % p for p in L8] == [9970 % p for p in L8]
    s1, s2, nc = res["B8"]
    n.expect(s1 == 0 and s2 == 2 * pairs2 and s2 > 0 and nc == 1940 and w40, "c1 B8: undetected single-fault words %d ; undetected double-fault words %s = 2 x %s pairs at distance 2 (> 0); the (17, 19) deltas (9, 9) fault of word(40,000) is word(9,970)" % (s1, fmt(s2), fmt(pairs2)))
    s1b, s2b, ncb = res["B8u23"]
    n.expect(s1b == 0 and s2b == 0 and ncb == 3458, "c2 B8 u {23}: 0 undetected single-fault words (%d) and 0 undetected double-fault words (%d) over %s classes" % (s1b, s2b, fmt(ncb)))
    out = {}
    for name, lanes in (("B8", L8), ("B8u23", L8 + (23,))):
        base = [int.from_bytes(bytes([x % p for p in lanes]), "little") for x in X16]
        pos = {p: 8 * i for i, p in enumerate(lanes)}
        cntk = Counter(base)
        sing_keys = []
        for p in lanes:
            sh = pos[p]
            for d in range(1, p):
                ks = [base[x] + ((((x % p) + d) % p - (x % p)) << sh) for x in X16]
                cntk.update(ks)
                sing_keys.append(ks)
        nkeys = N16 * (1 + sum(p - 1 for p in lanes))
        multi_words = sum(1 for k, v in cntk.items() if v > 1)
        amb = sum(1 for ks in sing_keys for k in ks if cntk[k] > 1)
        one = sum(1 for ks in sing_keys for k in ks if cntk[k] == 1)
        out[name] = (nkeys, len(cntk), multi_words, amb, one)
        print("  %s ball keys: %s keys, %s distinct, words in two or more balls %s ; single-fault words within distance 1 of two codewords %s, of exactly one %s" % (name, fmt(nkeys), fmt(len(cntk)), fmt(multi_words), fmt(amb), fmt(one)))
        del cntk, sing_keys
    nk, nd, mw, amb, one = out["B8u23"]
    n.expect(nk == 6029312 and nd == nk and mw == 0, "c3 B8 u {23}: %s ball keys, all distinct: every one of the 65,536 x 91 single-fault words is within distance 1 of exactly one codeword" % fmt(nk))
    nk8, nd8, mw8, amb8, one8 = out["B8"]
    n.expect(nk8 == 4587520 and mw8 == 2 * pairs2, "c3 B8: %s keys, %s distinct; words lying in two balls %s = 2 x pairs at distance 2 (%s)" % (fmt(nk8), fmt(nd8), fmt(mw8), fmt(2 * pairs2)))
    mut = sum(undetected_mut([(p, dp), (q, dq)]) for p, q in itertools.combinations(L8, 2) for dp in range(1, p) for dq in range(1, q))
    n.expect(mut > 0, "c4 MUTANT membership test with the lane-19 (and 23) agreement dropped admits %s double-fault words as codewords (> 0)" % fmt(mut))
    n.note("recorded: B8 single-fault words within distance 1 of two codewords on [0, 65,536): %s ; within distance 1 of exactly one: %s" % (fmt(amb8), fmt(one8)))
    n.finish("B8 on 16 bits: 0 undetected singles, %s undetected doubles = 2 x %s distance-2 pairs, %s words in two balls; B8 u {23}: 0 and 0 over 3,458 classes, 6,029,312 ball keys all distinct; dropped-agreement mutant admits %s" % (fmt(s2), fmt(pairs2), fmt(mw8), fmt(mut)))


NODES = [node_1abc, node_1d, node_2a, node_2b, node_2c, node_2d, node_3a, node_3b, node_4a, node_4b, node_4c, node_4d, node_4e, node_4f, node_4g, node_4h, node_4i, node_5a, node_5b, node_5c]
ONLY = [s for s in os.environ.get("N8_ONLY", "").split(",") if s]
for fn in NODES:
    if ONLY and fn.__name__ not in ONLY:
        continue
    run_node(fn)

print("\n##### SUMMARY (one line per node) #####")
cnt = Counter()
for nid in ORDER:
    st, obs = RESULTS.get(nid, ("FAIL", "no result recorded"))
    cnt[st.split("(")[0]] += 1
    print("NODE %s %s | %s" % (nid, st, obs))
print("TOTAL nodes %d: PASS %d, FAIL %d, BLOCKED %d, NOT_RUN %d ; run time %d s" % (len(ORDER), cnt["PASS"], cnt["FAIL"], cnt["BLOCKED"], cnt["NOT_RUN"], secs()))
sys.exit(1 if cnt["FAIL"] else 0)
