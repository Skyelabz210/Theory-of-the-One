#!/usr/bin/env python3
"""Checks of the CRAM instance contract in AGENTS.md. Exact integers only, Python standard library.

Usage, from the repository root:  python3 -I tools/check_instance_contract.py
The source integer x is used only as the independent expected value.
"""
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path
import sys

sys.dont_write_bytecode = True
PATH = Path(__file__).resolve().parents[1] / "AGENTS.md"
loader = SourceFileLoader("instance_contract", str(PATH))
C = module_from_spec(spec_from_loader("instance_contract", loader))
loader.exec_module(C)

M, S = C.M, (260, 365, 584, 819, 242)
WIDE = 2 * M * (M + 1)                               # past the first star pair on both sides


def need(ok, text):
    if not ok:
        raise SystemExit("FAIL " + text)


def refused(state):
    try:
        state.admit()
    except C.ContractViolation:
        return True
    return False


# 1. All four controls run on every configuration.
SETUPS = ((C.S6, ()), ((M,), ()), (S, ()), (S + (23,), ()), (S, (17, 19)), (S + (23, 34, 184), (17, 19)))
for sisters, extension in SETUPS:
    report = C.run_controls(C.Config(sisters, extension))
    ran = [name for name in ("T05", "T08b", "O8", "T03f") if any(key.startswith(name) for key in report)]
    need(len(ran) == 4, f"controls on {sisters} {extension}: only {ran} ran")
print(f"PASS 1  all four controls run on {len(SETUPS)} of {len(SETUPS)} configurations, with and without a coprime sister")

# 2. A coprime sister is guarded by the defect check. 3. So is an extension lane.
cfg = C.Config(S + (23,), (17, 19))
points = range(0, 200000, 97)
hit = {23: 0, 17: 0, 19: 0}
for x in points:
    st = C.State.ingest(cfg, x, "s", 0)
    need(st.transduce(23) == x % 23, f"transduce(23) at {x}")
    hit[23] += refused(st.but(sis={**st.sis, 23: C._plus(st.sis[23])}))
    for p in (17, 19):
        hit[p] += refused(st.but(lanes={**st.lanes, p: C._plus(st.lanes[p])}))
need(all(n == len(points) for n in hit.values()), f"off-by-one readings admitted: {hit}")
print(f"PASS 2  off-by-one on sister 23 refused {hit[23]} of {len(points)}")
print(f"PASS 3  off-by-one on lane 17 refused {hit[17]} of {len(points)}, on lane 19 {hit[19]} of {len(points)}")

# A wrong star reading is refused on every configuration, before and after the lift.
tried = 0
for sisters, extension in SETUPS:
    cfg = C.Config(sisters, extension)
    for x in (0, 12345, -1, M * M, -M * M, 10 ** 12, -10 ** 40, 10 ** 90):
        st = C.State.ingest(cfg, x, "s", 0)
        for n in (1, 2, -1, 12345):
            bad = [st.but(adj=C._plus(st.adj, n)), st.but(low=C._plus(st.low, n))]
            bad += [st.but(star=st.star[:i] + (C._plus(st.star[i], n),) + st.star[i + 1:]) for i in range(len(st.star))]
            need(all(refused(b) for b in bad), f"wrong star reading admitted: {sisters} {x} {n}")
            tried += len(bad)
print(f"PASS 3b wrong star readings refused {tried} of {tried}, on every configuration, before and after the lift")

# 4. Signed reads across the lift, and far past it, by ingest and by steps.
cfg = C.Config(S + (184,))
count = 0
for x in range(-WIDE, WIDE, 9973):
    st = C.State.ingest(cfg, x, "s", 0)
    need(st.boundary_X() == x and st.transduce(11960) == x % 11960, f"signed read at {x}")
    count += 1
edges = [sign * (P * (P // 2 + k) + e) for P in (M, M * (M + 1)) for k in range(-3, 4) for e in (-1, 0, 1) for sign in (1, -1)]
far = [sign * 10 ** n + e for n in range(0, 200, 7) for sign in (1, -1) for e in (-1, 0, 1)]
for x in edges + far:
    need(C.State.ingest(cfg, x, "s", 0).boundary_X() == x, f"signed read at {x}")
x, st = 12345, C.State.ingest(cfg, 12345, "s", 0)
for event, v in enumerate((M, -M * M, 7, -10 ** 30, 10 ** 30, 10 ** 90, -3 * 10 ** 90, 1), 1):
    x, st = x + v, st.step_add(v, event)
    need(st.boundary_X() == x and st.transduce(11960) == x % 11960, f"stepped read at {x}")
print(f"PASS 4  signed read exact on {count} sources from {-WIDE} to {WIDE}, {len(edges)} at the lift edges, "
      f"{len(far)} out to 10^196, and 8 of 8 steps")

# 5. Readable means it reads. Anything else names the one sister that reads it.
read = named = 0
xs = (-WIDE + 1, -30031, -1, 0, 1, 30030, 901830929, WIDE - 1)
plain = C.Config(S)
for b in [*range(1, 1001), 11960]:
    if plain.readable(b):
        use, read = plain, read + 1
    else:
        try:
            C.State.ingest(plain, 1, "s", 0).transduce(b)
            need(False, f"target {b} neither readable nor refused")
        except C.ContractViolation as v:
            need(str(C.sister_for(b)) in str(v), f"target {b} refused without naming its sister")
        use, named = C.Config(S + (C.sister_for(b),)), named + 1
        need(use.readable(b), f"named sister does not cover {b}")
    need(all(C.State.ingest(use, x, "s", 0).transduce(b) == x % b for x in xs), f"transduction to {b}")
need(C.sister_for(11960) == 184, "sister for 11960")
print(f"PASS 5  {read} targets readable and exact; the other {named} each exact through the one sister named (11960: 184)")
