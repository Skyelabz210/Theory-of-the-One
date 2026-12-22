#!/usr/bin/env python3
"""GROUP B: CRAM runs for the audit of the pasted compendium, under the CRAM instance contract
(corrected 22 Dec 2026).  Group A (pure arithmetic outside any tray) is tools/check_compendium_claims.py.

Everything here loads values into the S6 tray (and sisters, carried registers, extension lanes) through the
owner's uploaded kernel `cram_contract_v3_1.py`, so it is a CRAM run and the contract governs it:
  * the kernel is NOT part of this repository: it is loaded by path after its sha256 is verified and is never copied;
  * the harness passes the kernel's own static gate (no float literal, no float(), no Fermat inverse) on its own source;
  * the four mandatory controls (T05, T08b, O8, T03f) are run first and are MESSAGE-CHECKED: the label of the gate
    that fired is recorded, so a control rejected by an earlier gate is visible as such;
  * the setup is printed before any run, and the K reads / transductions that ran are listed at the end;
  * the kernel's own run_controls() is replayed as well.
No scalar K, epoch or rollover counter is kept here; K is read at the declared read and compared with an integer
oracle (the floor quotient), which is an oracle-fidelity check of the kernel, not a re-test of K-Elimination.

Usage:
  python3 -I tools/check_compendium_cram_runs.py --kernel PATH --kernel-sha256 HEX [--receipt PATH]
"""
import argparse
import hashlib
import importlib.util
import json
import os
import sys
from math import gcd, lcm

sys.dont_write_bytecode = True

RESULTS = []
RUNS = {"k_reads": [], "transductions": [], "ingests": 0}
KN = None  # the loaded kernel module


def rec(node, claim, matches, stated, computed, note=""):
    RESULTS.append({"id": node, "claim": claim, "matches": bool(matches), "stated": stated,
                    "computed": computed, "note": note})
    print(f"[{'MATCH ' if matches else 'DIFFER'}] {node}  {claim}")
    print(f"         stated  : {stated}")
    print(f"         computed: {computed}")
    if note:
        print(f"         note    : {note}")


def load_kernel(path, want_sha):
    with open(path, "rb") as fh:
        data = fh.read()
    got = hashlib.sha256(data).hexdigest()
    if got != want_sha:
        print(f"STOP (contract): kernel sha256 {got} differs from the expected {want_sha}")
        raise SystemExit(2)
    spec = importlib.util.spec_from_file_location("cram_contract_kernel", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["cram_contract_kernel"] = mod
    spec.loader.exec_module(mod)
    return mod, got


def ingest(cfg, x, source, event):
    RUNS["ingests"] += 1
    return KN.State.ingest(cfg, x, source, event)


def label_of(msg):
    i = msg.find("(")
    j = msg.find(")", i)
    return msg[i + 1:j] if 0 <= i < j else msg.split(":")[0]


def lcg_values(count, modulus, seed=1):
    """Deterministic 64-bit LCG stream reduced mod `modulus` (fixed seed, integers only)."""
    state, out = seed, []
    for _ in range(count):
        state = (6364136223846793005 * state + 1442695040888963407) % (1 << 64)
        out.append(state % modulus)
    return out


def describe_setup(name, cfg, source_note):
    print(f"SETUP {name}")
    print(f"  primary tray S6 = {list(KN.S6)}, M = {KN.M} (immutable; internal split 2730 x 11 only)")
    print("  sisters (A, d = gcd(M,A), S6 lanes guarded, reduced a = A/d):")
    for a in cfg.sisters:
        d = gcd(KN.M, a)
        print(f"    A={a:>6}  d={d:>4}  lanes={[p for p in KN.S6 if d % p == 0]}  a={a // d}")
    print(f"  declared carried registers (coprime to M): {list(cfg.carried)}")
    print(f"  extension lanes riding on S6: {list(cfg.extension)}")
    print(f"  adjacent anchor built into the kernel: A_ADJ = {KN.A_ADJ}")
    print(f"  tower rungs (P_t, A_t): {list(cfg.tower)}")
    print(f"  coverage: guarded = {cfg.guarded}; hooks 2 and 11 guarded = {2 in cfg.guarded and 11 in cfg.guarded}")
    print(f"  R = lcm(a/d over sisters, carried, A_ADJ, tower) = {cfg.R}")
    print(f"  starting offset and source: {source_note}")


# ---------------------------------------------------------------------------------------------- controls
def make_state(cfg, base, **over):
    """A State built from `base` with some readings replaced (same source/event tag unless overridden)."""
    tag_src, tag_ev = over.pop("tag", (base.source, base.event))
    return KN.State(cfg, over.get("lanes", base.lanes), over.get("g", base.g), over.get("sis", base.sis),
                    over.get("car", base.car), over.get("adj", base.adj),
                    over.get("tower_readings", base.tower_readings), tag_src, tag_ev)


def state_without_admit(cfg, x, source, event):
    """Readings of the integer x loaded as written, WITHOUT running admit() (to read what admit() refuses)."""
    return KN.State(cfg, {p: KN.Reading(p, x, source, event) for p in KN.S6 + cfg.extension},
                    KN.Reading(KN.M, x, source, event), {a: KN.Reading(a, x, source, event) for a in cfg.sisters},
                    {a: KN.Reading(a, x, source, event) for a in cfg.carried}, KN.Reading(KN.A_ADJ, x, source, event),
                    {a_t: KN.Reading(a_t, x, source, event) for _, a_t in cfg.tower}, source, event)


def attempt(state):
    try:
        state.admit()
        return {"admitted": True, "message": None, "label": None}
    except KN.ContractViolation as exc:
        return {"admitted": False, "message": str(exc), "label": label_of(str(exc))}


def run_message_checked_controls(cfg, cfg34):
    out = {}
    base = ingest(cfg, 12345, "ctl", 0)
    a = next(s for s in cfg.sisters if gcd(KN.M, s) > 1)
    d = gcd(KN.M, a)
    bump = lambda rd, by: KN.Reading(rd.mod, rd.val + by, rd.source, rd.event)

    # T05: incompatible pair (sister value moved by 1, so s != r mod d)
    out["T05"] = attempt(make_state(cfg, base, sis={**base.sis, a: bump(base.sis[a], 1)}))
    # T08b (kernel's own variant): every tray stepped by +1 except the overlapping sister a
    moved = base.step_add(1, 1)
    lone = make_state(cfg, moved, sis={**moved.sis, a: KN.Reading(a, base.sis[a].val, "ctl", 1)})
    out["T08b_overlapping_sister_left_behind"] = attempt(lone)
    # T08b variant that the sister lock cannot see: the carried tray 23 (coprime, d = 1) is left behind
    c0 = cfg.carried[0]
    lone_c = make_state(cfg, moved, car={**moved.car, c0: KN.Reading(c0, base.car[c0].val, "ctl", 1)})
    out["T08b_coprime_tray_left_behind"] = attempt(lone_c)
    # T08b variant: the S6 shell and lanes step, every sister/carried/adjacent reading stays (re-tagged)
    still = lambda rd: KN.Reading(rd.mod, rd.val, "ctl", 1)
    out["T08b_S6_stepped_alone"] = attempt(make_state(
        cfg, moved, sis={k: still(v) for k, v in base.sis.items()}, car={k: still(v) for k, v in base.car.items()},
        adj=still(base.adj), tower_readings={k: still(v) for k, v in base.tower_readings.items()}))
    # T05 pairwise branch: sister a moved by d keeps the lock with the shell but breaks the lock with another sister
    out["T05_pairwise"] = attempt(make_state(cfg, base, sis={**base.sis, a: bump(base.sis[a], d)}))
    # O8 (kernel's variant): the adjacent reading spliced from another source (also another integer)
    other = ingest(cfg, 54321, "foreign", 0)
    out["O8_foreign_adjacent"] = attempt(make_state(cfg, base, adj=other.adj))
    # O8 isolated: a carried reading of the SAME integer (arithmetically perfect) tagged with a foreign source
    spliced = make_state(cfg, base, car={**base.car, c0: KN.Reading(c0, 12345, "foreign", 0)})
    same_tag = make_state(cfg, base, car={**base.car, c0: KN.Reading(c0, 12345, "ctl", 0)})
    out["O8_isolated_foreign_tag"] = attempt(spliced)
    out["O8_isolated_same_tag_control"] = attempt(same_tag)
    # O8 on a d = 1 sister (A = 60061 = 2M+1): same integer, foreign source tag
    base34 = ingest(cfg34, 12345, "ctl", 0)
    spliced34 = make_state(cfg34, base34, sis={**base34.sis, 60061: KN.Reading(60061, 12345, "foreign", 0)})
    out["O8_isolated_d1_sister_60061"] = attempt(spliced34)
    out["O8_isolated_d1_sister_same_tag_control"] = attempt(make_state(
        cfg34, base34, sis={**base34.sis, 60061: KN.Reading(60061, 12345, "ctl", 0)}))
    return out


def run_t03f_matrix(cfg):
    """Off-by-one (+1) mutants on every kind of reading: which gate catches which, over x = 0, 97, ..., < 200000."""
    xs = list(range(0, 200000, 97))
    targets = [("carried 23", lambda st: {"car": {**st.car, 23: KN.Reading(23, st.car[23].val + 1, "ctl", 0)}}),
               ("carried 37", lambda st: {"car": {**st.car, 37: KN.Reading(37, st.car[37].val + 1, "ctl", 0)}}),
               ("adjacent 30031", lambda st: {"adj": KN.Reading(KN.A_ADJ, st.adj.val + 1, "ctl", 0)}),
               ("sister 260 (d=130)", lambda st: {"sis": {**st.sis, 260: KN.Reading(260, st.sis[260].val + 1, "ctl", 0)}}),
               ("sister 819 (d=273)", lambda st: {"sis": {**st.sis, 819: KN.Reading(819, st.sis[819].val + 1, "ctl", 0)}}),
               ("extension lane 17", lambda st: {"lanes": {**st.lanes, 17: KN.Reading(17, st.lanes[17].val + 1, "ctl", 0)}}),
               ("S6 lane 7", lambda st: {"lanes": {**st.lanes, 7: KN.Reading(7, st.lanes[7].val + 1, "ctl", 0)}}),
               ("shell g (mod 30030)", lambda st: {"g": KN.Reading(KN.M, st.g.val + 1, "ctl", 0)})]
    table = {}
    for name, mut in targets:
        counts = {}
        for x in xs:
            st = ingest(cfg, x, "ctl", 0)
            res = attempt(make_state(cfg, st, **mut(st)))
            key = "ADMITTED" if res["admitted"] else res["label"]
            counts[key] = counts.get(key, 0) + 1
        table[name] = counts
    return len(xs), table


# ---------------------------------------------------------------------------------------------- tests
def k_axis_states():
    """All x in [0, 60060] plus a stride over the whole K window of the adjacent anchor (K <= 30030)."""
    xs = list(range(0, 60061))
    for kk in range(0, 30031, 11):
        for r in (0, 1, 2729, 2730, 12345, KN.M - 1):
            xs.append(KN.M * kk + r)
    xs.append(KN.M * 30030 + KN.M - 1)
    return xs


def test_k_reads(cfg):
    stars = [(30031, 1, 1), (30029, 1, -1), (60061, 2, 1), (60059, 2, -1)]
    bad_star, bad_ov, n_star, n_ov, first_bad = 0, 0, 0, 0, []
    xs = k_axis_states()
    for i, x in enumerate(xs):
        st = ingest(cfg, x, "audit/B05", i)
        k_true = x // KN.M
        for A, c, e in stars:
            got = st.K_star(KN.Reading(A, x, st.source, st.event), c, e)
            n_star += 1
            if got != k_true % A:
                bad_star += 1
                first_bad.append(("star", A, x, got, k_true % A))
        for a_mod in list(cfg.sisters) + list(cfg.carried) + [KN.A_ADJ]:
            q, a_red = st.K_overlap(a_mod)
            n_ov += 1
            if q != k_true % a_red:
                bad_ov += 1
                first_bad.append(("overlap", a_mod, x, q, k_true % a_red))
    RUNS["k_reads"].append(f"K_star (A=30031 c=1 e=+1; 30029 c=1 e=-1; 60061 c=2 e=+1; 60059 c=2 e=-1): {n_star} reads")
    RUNS["k_reads"].append(f"K_overlap (sisters {list(cfg.sisters)}, carried {list(cfg.carried)}, A_ADJ): {n_ov} reads")
    rec("B05", "K reads against the integer oracle floor(X/M) mod a: star anchors A = cM + e (c=1,2; e=+-1) and "
        "overlapping/coprime sisters, X in [0,60060] plus a stride over the whole K window K <= 30030",
        bad_star == 0 and bad_ov == 0, "K = e*c*(r-s) mod A  and  K mod a = ((s-r)/d)*m^-1 mod a",
        {"states": len(xs), "star_reads": n_star, "star_mismatches": bad_star, "overlap_reads": n_ov,
         "overlap_mismatches": bad_ov, "first_mismatches": first_bad[:3]},
        "oracle-fidelity of the kernel's reads; K-Elimination itself is applied, not re-tested")


def test_transduction_examples(cfg34):
    rows = {}
    ok = True
    for x, b in ((30031, 242), (30031, 34), (0, 34), (30030, 34), (30031, 170), (30030, 340)):
        st = ingest(cfg34, x, "audit/B06", x)
        got = st.transduce(b)
        RUNS["transductions"].append(f"transduce({b}) at X={x}")
        rows[f"b={b} X={x}"] = (got, x % b)
        ok = ok and got == x % b
    rec("B06", "Fifth Operator transduction examples: b=242 at X=30031 (h=11, sister 242); b=34 with sister A=60061 "
        "(h=17) at X=0, 30030, 30031; b=170, 340 at the same anchors", ok, "output_b = ((r mod b) + (M mod b)(q mod b)) mod b = X mod b",
        {"result": "all equal X mod b", "rows": {k: {"transduce": v[0], "X mod b": v[1]} for k, v in rows.items()}})


def test_readability(cfg7):
    guide_r = lcm(*[a // gcd(KN.M, a) for a in cfg7.sisters])
    xs = lcg_values(60, KN.M * KN.A_ADJ, seed=7) + [0, 1, KN.M - 1, KN.M, KN.M * KN.A_ADJ - 1]
    states = [ingest(cfg7, x, "audit/B07", i) for i, x in enumerate(xs)]
    mism, readable_k, readable_g, only_kernel, details = 0, 0, 0, [], {}
    for b in range(2, 1001):
        h = b // gcd(KN.M, b)
        rk, rg = cfg7.readable(b), (guide_r % h == 0)
        readable_k += rk
        readable_g += rg
        if rk and not rg:
            only_kernel.append(b)
        ok_all, raised = True, 0
        for st, x in zip(states, xs):
            try:
                v = st.transduce(b)
                if v != x % b:
                    ok_all = False
            except KN.ContractViolation as exc:
                raised += 1
                if "gate 3 readability" not in str(exc):
                    ok_all = False
        if rk and not (ok_all and raised == 0):
            mism += 1
            details[b] = ("readable but transduction failed", raised)
        if (not rk) and raised != len(xs):
            mism += 1
            details[b] = ("unreadable but transduction succeeded", len(xs) - raised)
    RUNS["transductions"].append(f"transduce(b) for every b in [2,1000] at {len(xs)} states each (sisters 260,365,584,819,242)")
    rec("B07", "readability: b readable iff h_b = b/gcd(M,b) divides R (sisters {260,365,584,819,242}); b in [2,1000]; "
        "kernel R vs the guide's R for the same schedule", mism == 0 and guide_r == 9636,
        "guide T07: R = 9,636 and b readable iff h_b | R",
        {"kernel_R": cfg7.R, "guide_R_(without the adjacent anchor)": guide_r, "b_checked": 999,
         "readable_by_kernel_R": readable_k, "readable_by_guide_R": readable_g, "states_per_b": len(xs),
         "readable_flag_vs_transduction_mismatches": mism,
         "b_readable_only_because_of_the_adjacent_anchor_30031(first 8)": only_kernel[:8], "detail": details},
        "the kernel folds the adjacent anchor 30031 into R (and into transduce); the guide's 9,636 is the lcm of the "
        "five sisters alone.  Both criteria agree with what transduce() does")


def test_sheet():
    cfg = KN.Config(sisters=(260, 365, 584, 819, 242, 11960, 36, 530), carried=(23, 37), extension=(17, 19))
    right, wrong_form_right, n = 0, 0, 0
    for x in range(KN.M):
        st = ingest(cfg, x, "audit/B08", x)
        k_true = x // KN.SHEET_SHELL
        right += st.sheet11() == k_true
        k_wrong = (6 * (st.g.val % KN.SHEET_SHELL - st.lanes[11].val)) % 11
        wrong_form_right += k_wrong == k_true
        n += 1
    RUNS["k_reads"].append("sheet11() (2730 x 11 foliation) at every state of [0,30030)")
    rec("B08", "2730 x 11 sheet foliation k = 6(s - r0) mod 11 over all 30,030 states; the (r0 - s) sign form is right on 2,730",
        right == KN.M and wrong_form_right == 2730, "k correct on 30,030/30,030; sign-flipped form right on 2,730, wrong on 27,300",
        {"states": n, "sheet11_correct": right, "sign_flipped_right": wrong_form_right,
         "sign_flipped_wrong": n - wrong_form_right})


def test_order34(cfg34):
    bad_formula, bad_kernel, bad10, n = 0, 0, 0, 0
    for kk in range(0, 30031):
        for r in (0, 12345, KN.M - 1):
            x = KN.M * kk + r
            st = ingest(cfg34, x, "audit/B09", n)
            n += 1
            s = st.sis[60061].val
            q17 = ((-2 * (s - st.g.val)) % 60061) % 17
            if (st.g.val + 8 * q17) % 34 != x % 34:
                bad_formula += 1
            if st.transduce(34) != x % 34:
                bad_kernel += 1
            if st.transduce(10) != x % 10:
                bad10 += 1
    RUNS["transductions"].append(f"transduce(34), transduce(10) at {n} states (K = 0..30030)")
    rec("B09", "order-34 chain: sister A=60061=2M+1=17*3533; q17 = ((-2(s-r)) mod A) mod 17, phase34 = (r + 8*q17) mod 34 "
        "against X mod 34, and the kernel's transduce(34), over the whole K window K <= 30030 (non-negative)",
        bad_formula == 0 and bad_kernel == 0 and bad10 == 0, "phase34 = X mod 34 (and the order-10 read h=1)",
        {"result": "no mismatch", "states": n, "formula_mismatches": bad_formula, "transduce34_mismatches": bad_kernel,
         "transduce10_mismatches": bad10},
        "K mod 17 is carried by K mod A for every integer X (17 | A); the harness window is non-negative, see B11 "
        "for the signed domain")


def test_s8_window(cfg):
    n, bad = 0, 0
    for x in list(range(0, 9699690, 193)) + [9699689, 0]:
        st = ingest(cfg, x, "audit/B10", n)
        n += 1
        if st.boundary_X() != x:
            bad += 1
    RUNS["k_reads"].append(f"boundary_X (declared I/O boundary) at {n} states of [0, 9,699,690)")
    rec("B10", "S8 = S6 + {17,19} (product 9,699,690): every integer of [0, 9,699,690) is admitted and read back exactly at the "
        "declared boundary (stride 193 plus both ends)", bad == 0, "boundary_X returns X on every admitted state",
        {"result": "no mismatch", "states": n, "boundary_X_mismatches": bad}, "strided sample, not the full 9,699,690 states")


def test_windows_and_signed(cfg0, cfg7, cfgT1, cfgT2, cfg34_ref):
    # window edge of the non-tower configuration and the signed domain
    rows = {}
    for name, cfg, xs in (("Dresden config (extension 17,19)", cfg0, [-30030, -5, -1, 0, 901830929, 901830930, 901830931]),
                          ("T07 sisters only (no extension)", cfg7, [-30030, -5, -1, 0, 901830929, 901830930, 901830931]),
                          ("tower_rungs=1", cfgT1, [-5, 0, 901830929, 901830930]),
                          ("tower_rungs=2", cfgT2, [-5, 0, 901830930, 901830931, 8 * 10 ** 17])):
        res = {}
        for x in xs:
            try:
                st = ingest(cfg, x, "audit/B11", x)
                res[x] = f"admitted, boundary_X = {st.boundary_X()}" + ("" if st.boundary_X() == x else "  (NOT equal to X)")
            except KN.ContractViolation as exc:
                res[x] = f"REJECTED {exc}"
        rows[name] = res
    neg_admitted = all(not str(rows[n][x]).startswith("REJECTED") for n in rows for x in rows[n] if x < 0)
    # the reads on the same authentic negative readings, bypassing admit(), against the floor-quotient oracle
    bad_neg, n_neg = 0, 0
    for i, x in enumerate(list(range(-70000, 0, 61)) + [-1, -30029, -30030, -30031, -901830929, -901830930]):
        st = state_without_admit(cfg34_ref[0], x, "audit/B11-signed", i)
        k_true = x // KN.M
        n_neg += 1
        if st.K_star(st.adj, 1, 1) != k_true % KN.A_ADJ:
            bad_neg += 1
        for a_mod in list(cfg34_ref[0].sisters) + list(cfg34_ref[0].carried):
            q, a_red = st.K_overlap(a_mod)
            if q != k_true % a_red:
                bad_neg += 1
        for b in (23, 34, 37, 170, 242, 260):
            if cfg34_ref[0].readable(b) and st.transduce(b) != x % b:
                bad_neg += 1
    RUNS["k_reads"].append(f"K_star/K_overlap/transduce on {n_neg} authentic NEGATIVE readings (admit() bypassed)")
    rows["reads on authentic negative readings (admit bypassed)"] = {"states": n_neg, "mismatches_vs_floor_oracle": bad_neg,
                                                                       "admit_refuses_every_negative_integer_tried": not neg_admitted}
    rec("B11", "signed domain and window of admit(): authentic integers below 0 and at/above M*A_ADJ = 901,830,930",
        bad_neg == 0, "contract 3: b readable for all signed sources; contract 4: beyond M*A bind the next tower rung",
        rows, "OBSERVED: admit() refuses authentic negative integers (label shown per row) in every configuration tried, "
        "while the K reads and transductions on the same readings are exact against the floor-quotient oracle "
        "(last row).  The refusal is fail-closed.  It records that the v3.1 admission covers the non-negative window "
        "[0, M*A_ADJ), or [0, P_T*A_T) with tower rungs.  Test node T-SIGNED: admit a declared signed window using the "
        "centred K and compare detection over the same mutant matrix")
    return rows


def test_tower(cfg0, cfgT1, cfgT2):
    p1 = KN.M * KN.A_ADJ
    p2 = p1 * (p1 + 1)
    shape_ok = (cfgT1.tower == ((KN.M, KN.A_ADJ),) and cfgT2.tower == ((KN.M, KN.A_ADJ), (p1, p1 + 1))
                and cfgT1.window_limit == p1 and cfgT2.window_limit == p2)
    # genuine states, inside and beyond the first window
    xs = lcg_values(300, p2, seed=11) + [0, 1, p1 - 1, p1, p1 + 1, 2 * p1, p2 - 1]
    bad, n = 0, 0
    for x in xs:
        st = ingest(cfgT2, x, "audit/B12", n)
        n += 1
        if st.boundary_X() != x:
            bad += 1
        for b in (23, 37, 242, 260, 530):
            if cfgT2.readable(b) and st.transduce(b) != x % b:
                bad += 1
    RUNS["k_reads"].append(f"tower: boundary_X at {n} states of [0, {p2}) with tower_rungs=2")
    beyond_t1 = []
    for x in (p1 - 1, p1, p1 + 12345):
        try:
            ingest(cfgT1, x, "audit/B12", x)
            beyond_t1.append((x, "admitted"))
        except KN.ContractViolation as exc:
            beyond_t1.append((x, str(exc)))
    rec("B12", "tower path exercised (never reached by the kernel's own replay, which uses tower_rungs=0): rungs "
        "(P_t, A_t) = (30030, 30031), (901830930, 901830931); authentic states in [0, P_2) with tower_rungs=2 are admitted "
        "and read back; tower_rungs=1 refuses X >= P_1", shape_ok and bad == 0 and beyond_t1[0][1] == "admitted"
        and beyond_t1[1][1] != "admitted", "A_t = P_t + 1, P_{t+1} = P_t * A_t; window P_T*A_T",
        {"result": "authentic states admitted inside the window", "rung_shape_ok": shape_ok, "states": n,
         "mismatches": bad, "tower_rungs=1 beyond window": beyond_t1})
    # mutants on every reading of the tower config
    mut_xs = lcg_values(400, p1, seed=3) + lcg_values(200, p2, seed=5)
    mm = {}
    base_ev = 0
    def tweak(st, which):
        if which == "rung 30031":
            return {"tower_readings": {**st.tower_readings, 30031: KN.Reading(30031, st.tower_readings[30031].val + 1, st.source, st.event)}}
        if which == "rung 901830931":
            return {"tower_readings": {**st.tower_readings, 901830931: KN.Reading(901830931, st.tower_readings[901830931].val + 1, st.source, st.event)}}
        if which == "adjacent 30031":
            return {"adj": KN.Reading(KN.A_ADJ, st.adj.val + 1, st.source, st.event)}
        if which == "carried 23":
            return {"car": {**st.car, 23: KN.Reading(23, st.car[23].val + 1, st.source, st.event)}}
        if which == "sister 819":
            return {"sis": {**st.sis, 819: KN.Reading(819, st.sis[819].val + 1, st.source, st.event)}}
        if which == "extension lane 19":
            return {"lanes": {**st.lanes, 19: KN.Reading(19, st.lanes[19].val + 1, st.source, st.event)}}
        raise KeyError(which)
    for which in ("rung 30031", "rung 901830931", "adjacent 30031", "carried 23", "sister 819", "extension lane 19"):
        counts = {}
        for x in mut_xs:
            st = ingest(cfgT2, x, "audit/B13m", base_ev)
            res = attempt(make_state(cfgT2, st, **tweak(st, which)))
            key = "ADMITTED" if res["admitted"] else res["label"]
            counts[key] = counts.get(key, 0) + 1
        mm[which] = counts
    rec("B13", "tower_rungs=2: +1 mutants on each reading and the gate that fires (600 authentic states each)",
        all("ADMITTED" not in v for v in mm.values()), "every off-by-one mutant refused", mm,
        "structural observation, named once: with tower_rungs>0 admit() rebuilds the number-line value by an ascending "
        "chain cur_r += cur_p*k_t (State._tower_value) on every admission.  It is the digit-by-digit shape the rules "
        "say to avoid, and the AST gate cannot see it (it matches names only).  Test node T-TOWER: replace it by "
        "per-rung defect checks and compare detection over this mutant family")


def test_dresden_integers(cfg0):
    rows = {}
    for x in (11958, 11959, 11960):
        st = ingest(cfg0, x, "dresden/compendium-integers", x)
        rows[x] = {"lanes_2_3_5_7_11_13": [st.lanes[p].val for p in KN.S6],
                   "carried_23": st.car[23].val, "transduce_260": st.transduce(260), "transduce_23": st.transduce(23),
                   "X_mod_260": x % 260, "X_mod_23": x % 23}
        RUNS["transductions"].append(f"transduce(260), transduce(23) at X={x}")
    ok = (rows[11960]["lanes_2_3_5_7_11_13"][0] == 0 and rows[11960]["lanes_2_3_5_7_11_13"][2] == 0
          and rows[11960]["lanes_2_3_5_7_11_13"][5] == 0 and rows[11960]["carried_23"] == 0
          and rows[11960]["transduce_260"] == 0 and rows[11959]["transduce_260"] == 259
          and rows[11959]["carried_23"] == 22
          and all(rows[x]["transduce_260"] == rows[x]["X_mod_260"] and rows[x]["transduce_23"] == rows[x]["X_mod_23"]
                  for x in rows))
    rec("B14", "Dresden delta 11,959 -> 11,960 through the tray: lanes 2, 5, 13 and the carried rail 23 and sister 260 all close at 11,960",
        ok, "11,960 = 46*260 = 2^3*5*13*23: lanes 2, 5, 13 read 0, carried 23 reads 0, transduce(260) goes 259 -> 0",
        {"result": "as stated", "rows": rows},
        "only the compendium's written integers 11,958, 11,959, 11,960 are used; the 69-station table was not supplied, "
        "so station-level claims (148 shift, K_36 isolation, F74) were not run")


def test_hygiene(cfg0):
    st = ingest(cfg0, 12345, "audit/B04", 0)
    names = sorted(vars(st))
    banned = {"k", "K", "epoch", "rollover", "counter", "winding", "x", "X"}
    stored = [n for n in names if n in banned]
    rec("B04", "no stored K / epoch / rollover counter / scalar X in State", not stored,
        "K is derived at the read, never carried", {"State attributes": names, "banned names present": stored})


# ---------------------------------------------------------------------------------------------- main
def main():
    global KN
    ap = argparse.ArgumentParser()
    ap.add_argument("--kernel", required=True)
    ap.add_argument("--kernel-sha256", required=True)
    ap.add_argument("--receipt")
    args = ap.parse_args()

    KN, kernel_sha = load_kernel(args.kernel, args.kernel_sha256)
    with open(__file__, "r", encoding="utf-8") as fh:
        own_src = fh.read()
    KN.check_static_compliance(own_src)
    own_sha = hashlib.sha256(own_src.encode("utf-8")).hexdigest()
    print("kernel sha256 verified:", kernel_sha)
    print("harness static gate (kernel's own check_static_compliance on this file): PASS")
    print("harness source sha256:", own_sha)
    print("python:", sys.version.split()[0])
    print()

    dresden = dict(sisters=(260, 365, 584, 819, 242, 11960, 36, 530), carried=(23, 37), extension=(17, 19))
    cfg0 = KN.Config(**dresden)
    cfg7 = KN.Config(sisters=(260, 365, 584, 819, 242))
    cfg34 = KN.Config(sisters=dresden["sisters"] + (60061,), carried=(23, 37), extension=(17, 19))
    cfgT1 = KN.Config(**dresden, tower_rungs=1)
    cfgT2 = KN.Config(**dresden, tower_rungs=2)

    note = ("no data file was supplied; the Dresden station table is absent.  Each state is an integer window written "
            "by this harness (fixed seeds) or an integer written in the compendium, ingested at its own value "
            "(no lane started at 0 by choice), under source/event tags unique to each node")
    describe_setup("Dresden-style configuration (the owner's own v3.1 example)", cfg0, note)
    print()
    describe_setup("coupled schedule of guide T07 (sisters only)", cfg7, "as above")
    print()
    describe_setup("Dresden configuration plus the order-34 sister A = 60061", cfg34, "as above")
    print()

    # --- mandatory pre-run controls (message-checked); STOP if any gate cannot be met
    print("MANDATORY PRE-RUN CONTROLS (message-checked, Dresden-style configuration)")
    ctl = run_message_checked_controls(cfg0, cfg34)
    for k, v in ctl.items():
        print(f"  {k:<36} {'ADMITTED' if v['admitted'] else 'REJECTED':<9} {v['message']}")
    must_reject = ["T05", "T08b_overlapping_sister_left_behind", "T08b_coprime_tray_left_behind", "T08b_S6_stepped_alone",
                   "T05_pairwise", "O8_foreign_adjacent", "O8_isolated_foreign_tag", "O8_isolated_d1_sister_60061"]
    must_admit = ["O8_isolated_same_tag_control", "O8_isolated_d1_sister_same_tag_control"]
    if any(ctl[k]["admitted"] for k in must_reject) or not all(ctl[k]["admitted"] for k in must_admit):
        print("STOP (contract): a mandatory control did not behave; no run is reported")
        raise SystemExit(3)
    n_t03f, matrix = run_t03f_matrix(cfg0)
    print(f"  T03f / off-by-one matrix: +1 on each reading, {n_t03f} authentic states each:")
    for name, counts in matrix.items():
        print(f"    {name:<22} {counts}")
    if matrix["carried 23"] != {"T03f": n_t03f}:
        print("STOP (contract): T03f control did not reject every carried mutant with the T03f gate")
        raise SystemExit(3)
    kernel_report = KN.run_controls(cfg0)
    print("  kernel run_controls(cfg):", kernel_report)
    print()

    labels = {k: v["label"] for k, v in ctl.items()}
    rec("B01", "four mandatory controls, message-checked: which gate fired for each control",
        labels["T05"] == "T05" and labels["T05_pairwise"] == "T05" and labels["O8_foreign_adjacent"] == "O8"
        and labels["O8_isolated_foreign_tag"] == "O8" and labels["O8_isolated_d1_sister_60061"] == "O8"
        and labels["T08b_coprime_tray_left_behind"] == "T03f"
        and labels["T08b_overlapping_sister_left_behind"] == "T05" and labels["T08b_S6_stepped_alone"] == "T05",
        {"T05": "gate 4 (T05)", "T08b": "lock check (contract text)", "O8": "gate 4 (O8)", "T03f": "gate 4 (T03f)"},
        {"T05": labels["T05"], "T08b_kernel_variant": labels["T08b_overlapping_sister_left_behind"],
         "T08b_coprime_tray": labels["T08b_coprime_tray_left_behind"], "T08b_S6_alone": labels["T08b_S6_stepped_alone"],
         "T05_pairwise": labels["T05_pairwise"], "O8_foreign_adjacent": labels["O8_foreign_adjacent"],
         "O8_isolated": labels["O8_isolated_foreign_tag"], "O8_isolated_d1_sister": labels["O8_isolated_d1_sister_60061"],
         "T03f_carried_23": "T03f",
         "kernel_run_controls": kernel_report},
        "T05, O8 and T03f fire their own labelled gates.  The kernel's T08b variant is rejected by the sister-lock gate, "
        "which carries the T05 label (the contract text for T08b is 'lock check must fail').  A coprime tray left behind "
        "is invisible to every lock and is caught by T03f, so a T08b mutant with its own label would need either a "
        "separate message or that coprime variant.  O8 isolated (arithmetically perfect reading, foreign tag) is refused "
        "by O8 alone and is admitted with the right tag")
    rec("B02", "off-by-one (+1) matrix: every +1 mutant is refused, and the gate that refuses each kind (2,062 authentic states each)",
        all("ADMITTED" not in c for c in matrix.values()), "every off-by-one mutant refused", matrix,
        "adjacent-anchor and extension-lane mutants are caught by the T09 extension gate (when extension lanes are "
        "declared) before T03f can look; sisters and lanes by the T05 lock; carried registers only by T03f")

    expected_report = {'distinct_primary_tuples': 30030, 'T05_incompatible_pair': 'REJECTED',
                       'T08b_single_tray_step': 'REJECTED', 'O8_foreign_coprime_splice': 'REJECTED',
                       'T03f_off_by_one_defect': '2062/2062 REJECTED', 'oracle_tested_targets': [23, 37, 260, 11960],
                       'oracle_skipped_unreadable': [89, 178]}
    rec("B03", "kernel run_controls() replay equals the report of the first replay of the uploaded kernel",
        kernel_report == expected_report, expected_report, kernel_report)

    test_hygiene(cfg0)
    test_k_reads(cfg34)
    test_transduction_examples(cfg34)
    test_readability(cfg7)
    test_sheet()
    test_order34(cfg34)
    test_s8_window(cfg0)
    test_windows_and_signed(cfg0, cfg7, cfgT1, cfgT2, [cfg34])
    test_tower(cfg0, cfgT1, cfgT2)
    test_dresden_integers(cfg0)

    print()
    print("RUN SUMMARY")
    print("  K reads that ran:")
    for s in RUNS["k_reads"]:
        print("   -", s)
    print("  transductions that ran:")
    for s in RUNS["transductions"][:12]:
        print("   -", s)
    print(f"  states ingested: {RUNS['ingests']}")
    n_match = sum(1 for r in RESULTS if r["matches"])
    print(f"SUMMARY: {len(RESULTS)} nodes, {n_match} match, {len(RESULTS) - n_match} differ")
    if args.receipt:
        os.makedirs(os.path.dirname(os.path.abspath(args.receipt)), exist_ok=True)
        doc = {"script": "tools/check_compendium_cram_runs.py", "source_sha256": own_sha, "kernel_sha256": kernel_sha,
               "python": sys.version.split()[0],
               "command": "python3 -I tools/check_compendium_cram_runs.py --kernel <path> --kernel-sha256 <hex> --receipt <path>",
               "controls": ctl, "t03f_matrix": {"states_each": n_t03f, "table": matrix}, "kernel_run_controls": kernel_report,
               "k_reads": RUNS["k_reads"], "transductions_sample": RUNS["transductions"][:12],
               "ingests": RUNS["ingests"], "nodes": len(RESULTS), "matching": n_match, "results": RESULTS}
        with open(args.receipt, "w", encoding="utf-8") as fh:
            json.dump(doc, fh, indent=1, default=str)
            fh.write("\n")
        print("receipt written:", args.receipt)


if __name__ == "__main__":
    main()
