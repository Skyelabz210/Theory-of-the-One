"""Checks for the step lift and the generator fix in cram_contract_v3_2_signed.py and cram_contract_v3_4.py.
Exact integers only. Run from this folder: python3 -B check_step_lift.py"""
import cram_contract_v3_2 as V2
import cram_contract_v3_2_signed as S
import cram_contract_v3_3 as V3
import cram_contract_v3_4 as F

SIS, CAR, EXT, B = (12, 10, 22, 34, 14, 26), (60061,), (17, 19), (2, 4, 17, 34, 68, 60061)
SRC = {S: "cram_contract_v3_2_signed.py", F: "cram_contract_v3_4.py"}


def values(st):
    trays = [st.lanes, st.sis, st.car, st.tower_readings]
    return [st.g.val, st.adj.val] + [{m: r.val for m, r in t.items()} for t in trays]


def exact(K, st, x):
    """The stepped state reads x, and every tray equals a fresh reading of x."""
    return (st.boundary_X() == x and values(st) == values(K.State.ingest(st.cfg, x, "c", 1))
            and all(st.transduce(b) == x % b for b in B))


def edges(K, cfg):
    """The lowest and highest source the top rung reads: [-W/2, W/2) in v3_2_signed, [-W, W) in v3_4, [0, W) unsigned."""
    w = cfg.window_limit
    return (0, w - 1) if not cfg.signed else (-(w // 2), w // 2 - 1) if K is S else (-w, w - 1)


def step(K, st, v):
    try:
        st.step_add(v, 1)
        return "taken"
    except K.ContractViolation as e:
        return "refused (" + str(e).split(":")[0] + ")"


for K, OLD in ((S, V2), (F, V3)):
    print(SRC[K])
    ok = n = 0
    for rungs in range(4):
        for signed in (False, True):
            cfg = K.Config(SIS, CAR, EXT, rungs, signed)
            lo, hi = edges(K, cfg)
            w = cfg.window_limit
            for x, v in [(hi, 1), (hi, w), (5, w ** 3)] + ([(lo, -1), (lo, -w * w)] if signed else []):
                n += 1
                ok += exact(K, K.State.ingest(cfg, x, "c", 0).step_add(v, 1), x + v)
    print(f"  1. steps past the top rung, both ends, near and far, exact on every tray: {ok}/{n}")

    st, x, ok = K.State.ingest(K.Config(SIS, CAR, EXT, 0, True), -7, "c", 0), -7, 0
    for i in range(400):
        v = 10 ** (i // 10) + i if i < 200 else -(10 ** ((399 - i) // 10) + 399 - i)
        st, x = st.step_add(v, i + 1), x + v
        ok += st.boundary_X() == x and st.transduce(34) == x % 34
    print(f"  2. 400 steps forward and back, exact after each: {ok}/400; back at the start: {x == -7}; rungs held: {len(st.cfg.tower)}")

    same = n = 0
    for signed in (False,) if K is S else (False, True):
        lo, hi = edges(K, K.Config(SIS, CAR, EXT, 0, signed))
        kw = {} if K is S else {"signed": signed}
        for x in range(lo, hi - 40, 7919 * 113):
            n += 1
            a = OLD.State.ingest(OLD.Config(SIS, CAR, EXT, **kw), x, "c", 0).step_add(37, 1)
            b = K.State.ingest(K.Config(SIS, CAR, EXT, signed=signed), x, "c", 0).step_add(37, 1)
            same += values(a) == values(b) and a.ledger.entries == b.ledger.entries
    print(f"  3. steps that stay on the rung equal {OLD.__name__}, ledger included: {same}/{n}")

    cfg = K.Config(SIS, CAR, EXT, 2, True)
    lo, hi = edges(K, cfg)
    st = K.State.ingest(cfg, hi, "c", 0)
    st.car = {60061: K.Reading(60061, st.car[60061].val + 1, "c", 0)}
    print(f"  4a. a changed carried rail at the top rung: {step(K, st, 1)}")
    print(f"  4b. unsigned source stepped below 0: {step(K, K.State.ingest(K.Config(SIS, CAR, EXT, signed=False), 0, 'c', 0), -1)}")

    a = K.Config((s for s in SIS), (c for c in CAR), (p for p in EXT))
    print(f"  5. generator moduli kept: {(a.sisters, a.carried, a.extension) == (SIS, CAR, EXT)}")

    a2 = cfg.tower[1][1]
    xs = list(range(-4000, 4000, 7)) + [10 ** 17 + 12345, -(10 ** 17) - 99]
    ok = sum(K.State.ingest(cfg, x, "c", 0).transduce(a2) == x % a2 for x in xs)
    print(f"  6. transduce({a2}) == X mod {a2}: {ok}/{len(xs)}")
    for f in (SRC[K], "check_step_lift.py", "make_v3_4.py"):
        S.check_static_compliance(open(f, encoding="utf-8").read())
    print("  7. static gate passes on the kernel, this file and make_v3_4.py")

st = V3.State.ingest(V3.Config(SIS, CAR, EXT), 30030 * 30031 - 1, "c", 0)
print(f"cram_contract_v3_3, the same step from the top of rung 0, signed: {step(V3, st, 1)}")

# sisters that cannot tell the sign of the source: the step is v3_3's, transduction stays exact, boundary_X refuses in words
W = 30030 * 30031
p = W + 1
print(f"v3_4 where no sister tells the sign on the rung reached (p = {p})")
for car, note in (((), "none tells it on rung 0"), ((p,), f"only {p} tells it, and it stops telling after the lift")):
    st = F.State.ingest(F.Config((210, 143), car), W - 1, "c", 0).step_add(1, 1)
    good = all(st.transduce(b) == W % b for b in (2, 6, 30030, 30031) + car)
    try:
        r = f"returned {st.boundary_X()}"
    except F.ContractViolation as e:
        r = "refused (" + str(e)[:31] + ")"
    print(f"  {note}: transduction exact: {good}; boundary_X {r}")
