"""Checks for the 27 December 2026 fixes in kernel/cram_contract_v3_2_signed.py. Exact integers only.
Run from this folder: python3 check_step_lift.py"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "kernel"))
import cram_contract_v3_2 as V
import cram_contract_v3_2_signed as S

SIS, CAR, EXT, B = (12, 10, 22, 34, 14, 26), (60061,), (17, 19), (2, 4, 17, 34, 68, 60061)
out = []


def values(st):
    trays = [st.lanes, st.sis, st.car]
    return [st.g.val, st.adj.val] + [{m: r.val for m, r in t.items()} for t in trays]


def exact(st, x):
    """The stepped state reads x, and every tray equals a fresh reading of x."""
    fresh = S.State.ingest(st.cfg, x, "c", 1)
    return (st.boundary_X() == x and values(st) == values(fresh) and all(st.transduce(b) == x % b for b in B)
            and {m: r.val for m, r in st.tower_readings.items()} == {m: r.val for m, r in fresh.tower_readings.items()})


# 1. steps that pass the top rung, from both ends, near and far
ok = n = 0
for rungs in range(4):
    for signed in (False, True):
        cfg = S.Config(SIS, CAR, EXT, rungs, signed)
        W = cfg.window_limit
        starts = [(W // 2 - 1, 1), (W // 2 - 1, W), (-(W // 2), -1), (-(W // 2), -W * W), (5, W ** 3)] if signed \
            else [(W - 1, 1), (W - 1, W), (5, W ** 3)]
        for x, v in starts:
            n += 1
            ok += exact(S.State.ingest(cfg, x, "c", 0).step_add(v, 1), x + v)
out.append(f"1. steps past the top rung read exactly on every tray: {ok}/{n}")

# 2. a run of 400 steps that crosses several rungs, forward and back
st, x, ok = S.State.ingest(S.Config(SIS, CAR, EXT, 0, True), -7, "c", 0), -7, 0
for i in range(400):
    v = 10 ** (i // 10) + i if i < 200 else -(10 ** ((399 - i) // 10) + 399 - i)
    st, x = st.step_add(v, i + 1), x + v
    ok += st.boundary_X() == x and st.transduce(34) == x % 34
out.append(f"2. 400 steps forward and back, exact after each: {ok}/400; back at the start: {x == -7}; rungs held: {len(st.cfg.tower)}")

# 3. inside the window the step is the v3.2 step; a changed state is refused, at the boundary too
same = n = 0
for x in range(0, 30030 * 30031 - 50, 7919 * 113):
    n += 1
    a = V.State.ingest(V.Config(SIS, CAR, EXT), x, "c", 0).step_add(37, 1)
    b = S.State.ingest(S.Config(SIS, CAR, EXT), x, "c", 0).step_add(37, 1)
    same += values(a) == values(b) and b.cfg.tower == ()
out.append(f"3a. steps inside the window equal v3.2: {same}/{n}")
cfg = S.Config(SIS, CAR, EXT, 2, True)
st = S.State.ingest(cfg, cfg.window_limit // 2 - 1, "c", 0)
st.car = {60061: S.Reading(60061, st.car[60061].val + 1, "c", 0)}
try:
    st.step_add(1, 1)
    r = "admitted"
except S.ContractViolation as e:
    r = "refused (" + str(e).split(":")[0] + ")"
out.append(f"3b. a changed carried rail at the top rung: {r}")

# 4. generators for sisters, carried rails and extension lanes
a = S.Config((s for s in SIS), (c for c in CAR), (p for p in EXT))
out.append(f"4. generator moduli kept: {(a.sisters, a.carried, a.extension) == (SIS, CAR, EXT)}")

# 5. a target held only by a tower rung
a2 = cfg.tower[1][1]
xs = list(range(-4000, 4000, 7)) + [10 ** 17 + 12345, -(10 ** 17) - 99]
ok = sum(S.State.ingest(cfg, x, "c", 0).transduce(a2) == x % a2 for x in xs)
out.append(f"5. transduce({a2}) == X mod {a2}: {ok}/{len(xs)}")

# 6. static gate on the kernel and this file
for f in (os.path.join(HERE, "kernel", "cram_contract_v3_2_signed.py"), os.path.abspath(__file__)):
    S.check_static_compliance(open(f, encoding="utf-8").read())
out.append("6. static gate passes on the kernel and this file")
print("\n".join(out))
