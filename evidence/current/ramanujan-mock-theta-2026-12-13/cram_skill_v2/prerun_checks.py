"""Skill v2 against the v3.2 kernel: formula checks and the skill's six pre-run checks.
Exact integers only. Usage: python3 prerun_checks.py /path/to/cram_harness/v3_1
"""
import sys, ast
from math import gcd, lcm

sys.path.insert(0, sys.argv[1])
sys.path.insert(1, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'kernel'))
import cram_contract_v3_2 as K
from cram_contract_v3_2 import (S6, M, A_ADJ, B5, B8, Config, State, Reading, ContractViolation,
                                run_controls, heal_b8, dispatch_lane, HeterogeneousDispatcher,
                                check_static_compliance)

out = []
def say(s):
    out.append(s); print(s)

# Mock theta configuration used for the whole run (no 36/37; sisters chosen from the packet moduli L)
CFG_FULL = Config(sisters=(12, 10, 22, 34, 14, 26), carried=(60061,), extension=(17, 19))
CFG_NOCAR = Config(sisters=(12, 10, 22, 34, 14, 26), carried=(), extension=(17, 19))
CFG_KERNEL = Config(sisters=(260, 365, 584, 819, 242, 11960, 36, 530), carried=(23, 37), extension=(17, 19))

say("== Part A: skill formulas against kernel code")
# A1 constants
assert M == 30030 and A_ADJ == 30031 and K.SHEET_SHELL * K.SHEET_ANCHOR == M
say("S6, M = 30,030, A_ADJ = 30,031, split 2,730 x 11: match")
# A2 tower
c = Config(sisters=(12, 10, 22, 34, 14, 26), tower_rungs=3)
P = M; ok = True
for p_t, a_t in c.tower:
    ok &= (p_t == P and a_t == P + 1); P = P * (P + 1)
say(f"tower P_0 = M, A_t = P_t + 1, P_t+1 = P_t A_t: {'match' if ok else 'DIFFER'}; window after 3 rungs has {len(str(c.window_limit))} digits")
# A3 gate 2 exists
try:
    Reading(7, 3, "s", 0).__init__(7, 1.5, "s", 0); g2 = "NOT FIRED"
except ContractViolation as e:
    g2 = str(e)
say(f"G2 exists in the kernel (skill section 2 omits it): {g2}")
# A4 hook check reachability: coverage == S6 implies 2 and 11 guarded
say("G3 hook check (2 and 11): unreachable once full coverage passes (coverage set == S6 already contains 2 and 11)")
# A5 T03f formula vs exact X mod a, exhaustive over the adjacent window on a stride
bad = 0; n = 0
for X in range(0, M * A_ADJ, 104729):
    g, rA = X % M, X % A_ADJ
    kap = (g - rA) % M
    for a in (60061, 23, 37, 89, 12, 34):
        n += 1
        if (rA + A_ADJ * (kap % a)) % a != X % a:
            bad += 1
say(f"T03f: X mod a == (r_A + A_ADJ*(kappa mod a)) mod a, kappa = (g - r_A) mod M: {n - bad}/{n}")
# A6 general star K
bad = 0; n = 0
for (cc, e) in ((1, 1), (2, 1), (1, -1), (3, -1), (5, 1)):
    A = cc * M + e
    for X in range(0, M * A, (M * A) // 997 + 1):
        n += 1
        if (e * cc * (X % M - X % A)) % A != X // M:
            bad += 1
say(f"general star K = (e*c*(g - A_reading)) mod A equals floor(X/M) for A = cM +- 1: {n - bad}/{n}")
# A7 sheet11 / PhaseLock22 algebra
assert pow(2730, -1, 11) == 6
bad = sum(1 for X in range(M) if (6 * (X % 11 - X % 2730)) % 11 != (X % M) // 2730)
say(f"sheet11 k = 6(s_11 - r_0) mod 11 equals the sheet floor(g/2730): {M - bad}/{M}")
bad = 0
for b2 in range(2):
    for j in range(11):
        S = (b2 + 2 * j) % 22
        if (6 * ((S % 11) - b2)) % 11 != j:
            bad += 1
say(f"PhaseLock22 j_11 = 6((S mod 11) - b_2) mod 11: {22 - bad}/22 (formula holds; no PhaseLock22 in the v3.2 kernel)")
pairs = sum(1 for a in range(77) for b in range(143) if a % 11 == b % 11)
say(f"77/143 pullback: {77 * 143} pairs, {pairs} agree on lane 11")
qr = sorted({(x * x) % 11 for x in range(11)})
say(f"SD-11 squares mod 11: {qr}")
# A8 Q is not a bijection
for p in B5:
    img = {(x * x) % p for x in range(p)}
    say(f"op Q on lane {p}: image size {len(img)} of {p} (skill lists Q among bijective ops; it is 2-to-1 on units)")
# A9 order-34 skill formula vs kernel
try:
    State.ingest(CFG_FULL, -1, "o34", 0); a9r = "admitted"
except ContractViolation as e:
    a9r = "REFUSED: " + str(e)
say(f"v3.2 ingest of the signed source X = -1 (no tower): {a9r}")
import cram_contract_v3_2_signed as KS
def cfg_signed(rungs):
    return KS.Config(sisters=(12, 10, 22, 34, 14, 26), carried=(60061,), extension=(17, 19), tower_rungs=rungs, signed=True)
def rungs_for(X):
    t, P = 0, M * A_ADJ
    while 2 * abs(X) >= P:
        t += 1; P = M
        for _ in range(t):
            P = P * (P + 1)
    return t
bad = 0; n = 0
for X in list(range(-3000, 3000)) + [M * 60061 * t + r for t in (-2, 1, 7) for r in (0, 1, 33, 29999)] + [-(10 ** 100) - 7, 10 ** 100 + 33]:
    st = KS.State.ingest(cfg_signed(rungs_for(X)), X, "o34", 0)
    s_, r = st.car[60061].val, st.g.val
    q17 = ((-2 * (s_ - r)) % 60061) % 17
    ph = (r + 8 * q17) % 34
    n += 1
    if not (ph == X % 34 == st.transduce(34) and st.boundary_X() == X):
        bad += 1
say(f"order 34 (signed-window copy, rungs chosen from |X|): skill phase (r + 8 q_17) mod 34 == transduce(34) == X mod 34, and boundary_X == X: {n - bad}/{n} (signed X, X past M*60061, |X| ~ 10^100)")
# A10 tropical wall algebra
bad = 0
for Kk in range(-500, 500):
    for b in (0, 1):
        D = -2 * Kk - b
        if D % 2 != b or (-(D + b) * 6) % 11 != Kk % 11:
            bad += 1
say(f"tropical wall D = -2K - b, b = D mod 2, K mod 11 = -(D+b)*6 mod 11: {2000 - bad}/2000")

say("\n== Part B: the six pre-run checks")
# (1) static gate
src = open(sys.argv[1] + "/cram_contract_v3_2.py").read()
check_static_compliance(src)
holes = {}
for name, code in (("float literal", "x = 1.5"), ("Fermat pow(a, p - 2, p)", "y = pow(a, p - 2, p)"),
                   ("true division 1/2", "x = 1 / 2"), ("def garner()", "def garner(r):\n    return r"),
                   ("attribute lib.garner", "y = lib.garner(r)"), ("X += step", "X += step"),
                   ("stored K counter", "self.K = 0"), ("prime-power lane", "S = (4, 3, 5, 7, 11, 13)"),
                   ("Fermat with literal exponent", "y = pow(a, 9, 11)")):
    try:
        check_static_compliance(code); holes[name] = "admitted"
    except ContractViolation:
        holes[name] = "rejected"
say(f"(1) static gate on the kernel: PASS. Probes: {holes}")
# (2) controls on full and carried=() configs
for nm, cfg in (("full", CFG_FULL), ("carried=()", CFG_NOCAR), ("kernel Dresden config", CFG_KERNEL)):
    rep = run_controls(cfg, oracle_targets=(4, 17, 34, 68, 12, 60061, 23))
    say(f"(2) run_controls {nm}: {rep}")
# (3) step_add vs single-tray mutant
st = State.ingest(CFG_FULL, 98765, "c3", 0)
st2 = st.step_add(11, 1)
mut = State(CFG_FULL, st2.lanes, st2.g, {**st2.sis, 34: st.sis[34]}, st2.car, st2.adj, st2.tower_readings, "c3", 1)
say(f"(3) step_add admitted; single-tray mutant fires {sorted({t for t, _ in mut.violations()})}")
# (4) sheet11 and K_star against exact X, no stored K
bad = 0; n = 0
for k in range(0, A_ADJ - 1):
    for g in ((k * 7919) % M, (k * 104729 + 17) % M):
        X = g + M * k; n += 1
        s = State.ingest(CFG_FULL, X, "c4", 0)
        if s.K_star(s.adj, 1, 1) != k or s.sheet11() != g // 2730 or s.boundary_X() != X:
            bad += 1
say(f"(4) K_star == floor(X/M), sheet11 == floor(g/2730), boundary_X == X over every K in [0, 30030): {n - bad}/{n}")
# (5) transduce
bad = 0; n = 0; refused = []
for X in list(range(0, 100000, 37)) + list(range(-50000, 0, 37)):
    s = State.ingest(CFG_FULL, X, "c5", 0) if X >= 0 else KS.State.ingest(cfg_signed(0), X, "c5", 0)
    for b in (2, 4, 6, 10, 12, 17, 22, 34, 68, 60061, 3533, 30031, 30030 * 17):
        if CFG_FULL.readable(b):  # same sisters in both kernels
            n += 1
            if s.transduce(b) != X % b:
                bad += 1
for b in (8, 9, 25, 49, 23):
    s = State.ingest(CFG_FULL, 5, "c5", 0)
    try:
        s.transduce(b); refused.append((b, "READ (not refused)"))
    except ContractViolation as e:
        refused.append((b, "refused: " + str(e)[:40]))
inc = State(CFG_FULL, s.lanes, s.g, {**s.sis, 12: Reading(12, s.sis[12].val + 2, "c5", 0)}, s.car, s.adj, s.tower_readings, "c5", 0)
say(f"(5) transduce == X mod b on readable targets (X >= 0 on v3.2, X < 0 on the signed copy): {n - bad}/{n}; unreadable: {refused}; inconsistent sister fires {sorted({t for t, _ in inc.violations()})}")
# (6) dispatcher, healer, tower boundary
d = HeterogeneousDispatcher("ASMDX", lanes=B5)
a, b = State.ingest(CFG_FULL, 4444, "c6", 0), State.ingest(CFG_FULL, 0, "c6", 0)
res = d.apply(a, b)
say(f"(6a) dispatcher ASMDX over B5: lane 11 runs D by 0 -> {res[11]!r}; lane 2 parked -> {res[2]!r}")
cnt = 0
for x in (0, 177, 1034, 11959, 29999):
    sx = State.ingest(CFG_FULL, x, "c6", 0)
    for p in B8:
        for delta in range(1, p):
            cor = {kk: v.val for kk, v in sx.lanes.items()}; cor[p] = (cor[p] + delta) % p
            stt, r, fix = heal_b8(cor, mode="correct")
            cnt += (stt == "CORRECTED" and r == x and fix == (p, delta))
say(f"(6b) heal_b8 single faults corrected: {cnt}/345")
big = [M * A_ADJ, M * A_ADJ + 12345, 10 ** 30 + 7, -(10 ** 25)]
cfg_t = Config(sisters=(12, 10, 22, 34, 14, 26), carried=(60061,), extension=(17, 19), tower_rungs=3)
res6 = []
for X in big:
    try:
        s0 = State.ingest(CFG_FULL, X, "c6", 0); r0 = (X == s0.boundary_X())
    except ContractViolation as e:
        r0 = "refused " + str(e)[:30]
    try:
        st_ = State.ingest(cfg_t, X, "c6", 0); r1 = (st_.boundary_X() == X, st_.transduce(34) == X % 34)
    except ContractViolation as e:
        r1 = "refused " + str(e)[:30]
    sg = KS.State.ingest(cfg_signed(rungs_for(X)), X, "c6", 0)
    res6.append((X if abs(X) < 10**12 else f"~10^{len(str(abs(X)))-1}", r0, r1, (sg.boundary_X() == X, sg.transduce(34) == X % 34)))
say(f"(6c) [X, v3.2 no tower boundary, v3.2 3 rungs (boundary, read 34), signed copy rungs from |X| (boundary, read 34)]: {res6}")
open(sys.argv[2] if len(sys.argv) > 2 else "prerun_checks_out.txt", "w").write("\n".join(out) + "\n")
