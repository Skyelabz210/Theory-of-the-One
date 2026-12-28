"""Ramanujan's mock theta functions run through the CRAM kernel as the v2 skill describes.
Exact integers only. Each coefficient a(n) is its own written state: ingested once on the intact
Safe Basis with phase-locked sisters (12, 10, 22, 34, 14, 26), carried 60061 = 2M+1, extension 17, 19,
and a tower whose rung count follows from |a(n)|. Reads go through admit(), transduce() and the
order-34 star read; nothing is totalled on the number line.
Usage: python3 mock_run.py N
"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "kernel"))
sys.path.insert(1, os.path.dirname(HERE))
import cram_contract_v3_2_signed as KS
from cram_contract_v3_2_signed import M, A_ADJ, ContractViolation
import mock
from qseries import shift, one

N = int(sys.argv[1]) if len(sys.argv) > 1 else 1500
SISTERS, CARRIED, EXT = (12, 10, 22, 34, 14, 26), (60061,), (17, 19)
_cfg_cache = {}
def cfg_for(X):
    t, P = 0, M * A_ADJ
    while 2 * abs(X) >= P:
        t += 1; P = M
        for _ in range(t):
            P = P * (P + 1)
    if t not in _cfg_cache:
        _cfg_cache[t] = KS.Config(sisters=SISTERS, carried=CARRIED, extension=EXT, tower_rungs=t, signed=True)
    return _cfg_cache[t]

FUNCS = [("f (3rd)", mock.f3), ("phi (3rd)", mock.phi3), ("psi (3rd)", mock.psi3), ("chi (3rd)", mock.chi3),
         ("omega (Watson)", mock.omega3), ("nu (Watson)", mock.nu3),
         ("f0", mock.f0), ("phi0", mock.phi0), ("psi0", mock.psi0), ("chi0", mock.chi0), ("F0", mock.F0),
         ("f1", mock.f1), ("phi1", mock.phi1), ("psi1", mock.psi1), ("chi1", mock.chi1), ("F1", mock.F1),
         ("7th (i)", mock.F7_0), ("7th (ii)", mock.F7_1), ("7th (iii)", mock.F7_2)]
TARGETS = (2, 3, 4, 5, 7, 11, 13, 17, 34, 68)
PACKET_L = (6, 10, 12, 22, 34, 30, 66)
out = []
def say(s):
    out.append(s); print(s, flush=True)

# ---- Part 1: the skill's integer reciprocal recurrence, as an independent build of f and F0
def recip(D, N):
    a = [0] * (N + 1); a[0] = 1
    for k in range(1, N + 1):
        a[k] = -sum(D[j] * a[k - j] for j in range(1, min(k, len(D) - 1) + 1))
    return a
def polymul(A, B, N):
    C = [0] * min(len(A) + len(B) - 1, N + 1)
    for i, x in enumerate(A):
        if x and i <= N:
            for j, y in enumerate(B):
                if i + j > N: break
                C[i + j] += x * y
    return C
def by_recurrence(N, expo, factor):
    S = [0] * (N + 1); n = 0; D = [1]
    while expo(n) <= N:
        if n > 0:
            D = polymul(D, factor(n), N)
        a = recip(D, N - expo(n))
        for i, c in enumerate(a):
            S[i + expo(n)] += c
        n += 1
    return S
NR = min(N, 600)
f_rec = by_recurrence(NR, lambda n: n * n, lambda n: polymul([1] + [0] * (n - 1) + [1], [1] + [0] * (n - 1) + [1], NR))
F0_rec = by_recurrence(NR, lambda n: 2 * n * n, lambda n: [1] + [0] * (2 * n - 2) + [-1])
say(f"== Part 1: integer reciprocal recurrence a_0 = 1, a_k = -sum [q^j]D a_(k-j)")
say(f"f (3rd) by recurrence == Eulerian build, q^0..q^{NR}: {f_rec == mock.f3(NR)}")
say(f"F0 by recurrence == Eulerian build, q^0..q^{NR}: {F0_rec == mock.F0(NR)}")

# ---- Part 2: every coefficient through the machine
say(f"\n== Part 2: each coefficient ingested as its own source, depth q^0..q^{N}")
reads = {}
for name, fn in FUNCS:
    a = fn(N)
    agree = {b: 0 for b in TARGETS}; star34 = 0; sis34 = 0; bx = 0; rungs = {}
    rd = {b: [] for b in TARGETS}
    for n, x in enumerate(a):
        cfg = cfg_for(x)
        rungs[len(cfg.tower)] = rungs.get(len(cfg.tower), 0) + 1
        st = KS.State.ingest(cfg, x, name, n)          # admit() runs inside ingest
        for b in TARGETS:
            v = st.transduce(b); rd[b].append(v)
            agree[b] += (v == x % b)
        s, r = st.car[60061].val, st.g.val
        q17 = ((-2 * (s - r)) % 60061) % 17
        star34 += ((r + 8 * q17) % 34 == x % 34)
        k17, _ = st.K_overlap(34)                     # K mod 17 from the 34 sister
        sis34 += ((r + 8 * k17) % 34 == x % 34)
        bx += (st.boundary_X() == x)
    reads[name] = rd
    big = max(abs(x) for x in a)
    say(f"{name:15s} admitted {len(a)}/{len(a)}; transduce == a(n) mod b for b in {TARGETS}: "
        f"{'all' if all(v == len(a) for v in agree.values()) else agree}; order-34 star read {star34}/{len(a)}, "
        f"34-sister read {sis34}/{len(a)}; boundary_X {bx}/{len(a)}; largest |a(n)| has {len(str(big))} digits; tower rungs used {dict(sorted(rungs.items()))}")

# ---- Part 3: degree-residue packets c_d by d mod L, read values only
say(f"\n== Part 3: degree-residue packets. For each L and target b, the classes d mod L on which every read a(n) mod b "
    f"(n = d mod L, n >= L) is one constant value; listed when the function is not constant mod b on every n")
packets = {}
for name, _ in FUNCS:
    rd = reads[name]; packets[name] = {}
    for b in (2, 3, 4, 5, 7, 11, 13, 17):
        allc = {v for n, v in enumerate(rd[b]) if n >= 1}
        if len(allc) == 1:
            continue
        for L in PACKET_L:
            const = []
            for d in range(L):
                vals = {rd[b][n] for n in range(d, N + 1, L) if n >= L}
                if len(vals) == 1:
                    const.append((d, vals.pop()))
            if const:
                packets[name][f"L={L}, mod {b}"] = const
    for k, v in packets[name].items():
        say(f"{name:15s} {k}: classes (d, value) {v}")

# refinement: does a constant class at L already hold on the coarser L' (22->11, 34->17, 30->5, 66->11)
say("\n== Part 3b: refinements 22->11, 34->17, 30->5, 66->11: constant classes at L that are already constant on d mod L'")
for name, _ in FUNCS:
    rd = reads[name]; line = []
    for (L, Lp) in ((22, 11), (34, 17), (30, 5), (66, 11)):
        for b in (2, 3, 4, 5, 7, 11, 13, 17):
            key = f"L={L}, mod {b}"
            if key not in packets[name]:
                continue
            tot = len(packets[name][key]); inherited = 0
            for d, val in packets[name][key]:
                coarse = {rd[b][n] for n in range(d % Lp, N + 1, Lp) if n >= L}
                inherited += (len(coarse) == 1)
            line.append(f"{L}->{Lp} mod {b}: {inherited}/{tot} inherited")
    if line:
        say(f"{name:15s} " + "; ".join(line))

# ---- Part 4: order-34 and order-10 phase packets (the counts the record's endpoint asks for: N34 >= 17, N10 >= 5)
say("\n== Part 4: order-34 and order-10 phase packets, phase = a(n) mod L read through the machine")
for name, _ in FUNCS:
    rd = reads[name]
    p34 = [0] * 34; p10 = [0] * 10
    for n in range(N + 1):
        p34[rd[34][n]] += 1
    # order-10 phase is a(n) mod 10, read with h = 1 (10 divides M)
    for n in range(N + 1):
        p10[(5 * rd[2][n] + 6 * rd[5][n]) % 10] += 1
    say(f"{name:15s} a(n) mod 34 counts {p34}; a(n) mod 10 counts {p10}; occupied phases 34: {sum(1 for c in p34 if c)}, 10: {sum(1 for c in p10 if c)}")

# ---- Part 5: the 5n+4 seam 11,959 -> 11,960 through step_add
say("\n== Part 5: the seam 11,959 -> 11,960 (one homogeneous step on every tray)")
cfg0 = cfg_for(0)
s0 = KS.State.ingest(cfg0, 11959, "seam", 0)
s1 = s0.step_add(1, 1)
for lab, s in (("11,959", s0), ("11,960", s1)):
    sv, r = s.car[60061].val, s.g.val
    q17 = ((-2 * (sv - r)) % 60061) % 17
    say(f"{lab}: K_star = {s.K_star(s.adj, 1, 1)}, sheet11 = {s.sheet11()}, lanes = {[s.lanes[p].val for p in (2, 3, 5, 7, 11, 13)]}, "
        f"q17 = {q17}, phase34 = {(r + 8 * q17) % 34}, mod 5 = {s.transduce(5)}, mod 23 readable = {cfg0.readable(23)}")
seams = []
for X in range(0, 2 * M * 3 + 5, 1):
    if X % 5 == 4:
        a_ = KS.State.ingest(cfg0, X, "seam", 0); b_ = a_.step_add(1, 1)
        seams.append((b_.sheet11() - a_.sheet11()) % 11)
from collections import Counter
say(f"sheet11 delta over every 5n+4 -> 5n+5 step for X < 6M: {dict(Counter(seams))}")
open(os.path.join(HERE, f"mock_run_N{N}.txt"), "w").write("\n".join(out) + "\n")
json.dump(packets, open(os.path.join(HERE, f"packets_N{N}.json"), "w"), indent=1)
