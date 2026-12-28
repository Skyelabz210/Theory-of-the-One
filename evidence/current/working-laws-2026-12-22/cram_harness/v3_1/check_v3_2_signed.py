"""Checks for cram_contract_v3_2_signed.py against v3.2. Exact integers only. Run from this folder."""
import cram_contract_v3_2 as V
import cram_contract_v3_2_signed as S

SIS, CAR, EXT = (12, 10, 22, 34, 14, 26), (60061,), (17, 19)

# 1. signed=False: same admit/refuse and same fired gates as v3.2 on honest and mutated sources
same = n = 0
for x in range(0, 30030 * 30031, 7919 * 113):
    for mut in (0, 1):
        n += 1
        res = []
        for K in (V, S):
            cfg = K.Config(sisters=SIS, carried=CAR, extension=EXT)
            st = K.State.ingest(cfg, x, "c", 0)
            if mut:
                st = K.State(cfg, st.lanes, st.g, st.sis, {60061: K.Reading(60061, st.car[60061].val + 1, "c", 0)},
                             st.adj, st.tower_readings, "c", 0)
            res.append(sorted({t for t, _ in st.violations()}))
        same += (res[0] == res[1])
print(f"1. signed=False fires the same gates as v3.2: {same}/{n}")

# 2. v3.2 refuses honest signed sources; signed=True admits them and reads them exactly
try:
    V.State.ingest(V.Config(sisters=SIS, carried=CAR, extension=EXT), -1, "c", 0); r = "admitted"
except V.ContractViolation as e:
    r = "refused: " + str(e)
print(f"2a. v3.2 ingest of X = -1: {r}")
def rungs_for(X):
    t, P = 0, S.M * S.A_ADJ
    while 2 * abs(X) >= P:
        t += 1; P = S.M
        for _ in range(t):
            P = P * (P + 1)
    return t
ok = n = 0
for X in list(range(-5000, 5000, 3)) + [-(10 ** 100) - 7, 10 ** 100 + 33, -30030 * 60061 * 5 - 1]:
    cfg = S.Config(sisters=SIS, carried=CAR, extension=EXT, tower_rungs=rungs_for(X), signed=True)
    st = S.State.ingest(cfg, X, "c", 0)
    n += 1
    ok += (st.boundary_X() == X and all(st.transduce(b) == X % b for b in (2, 4, 17, 34, 68, 60061)))
print(f"2b. signed=True admits and reads exactly (boundary_X, mod 2, 4, 17, 34, 68, 60061): {ok}/{n}")
cfg = S.Config(sisters=SIS, carried=CAR, extension=EXT, signed=True)
st = S.State.ingest(cfg, -12345, "c", 0)
bad = S.State(cfg, st.lanes, st.g, st.sis, {60061: S.Reading(60061, st.car[60061].val + 1, "c", 0)}, st.adj, st.tower_readings, "c", 0)
print(f"2c. signed=True still refuses a mutated carried rail: {sorted({t for t, _ in bad.violations()})}")

# 3. static gate probes
probes = {"x = 1.5": None, "y = pow(a, p - 2, p)": None, "x = 1 / 2": None, "def garner(r):\n    return r": None,
          "y = lib.garner(r)": None, "X += step": None, "self.K = 0": None, "x = 7 // 2": None}
for code in probes:
    out = []
    for K in (V, S):
        try:
            K.check_static_compliance(code); out.append("admitted")
        except K.ContractViolation:
            out.append("rejected")
    probes[code] = out
for code, (a, b) in probes.items():
    print(f"3. {code!r:32s} v3.2 {a:9s} patched {b}")
for f in ("cram_contract_v3_2.py", "cram_contract_v3_2_signed.py", "check_v3_2_signed.py"):
    S.check_static_compliance(open(f).read())
print("3. patched gate passes v3.2, the patched kernel and this check file")

# 4. review fixes (PR 20): aliased imports, tower rungs in transduction, boundary fails closed
for code in ("from helper import garner as g", "import mixed_radix as mr"):
    try:
        S.check_static_compliance(code); r = "admitted"
    except S.ContractViolation:
        r = "rejected"
    print(f"4a. {code!r:34s} patched {r}")
cfg = S.Config(sisters=SIS, carried=CAR, extension=EXT, tower_rungs=2, signed=True)
a2 = cfg.tower[1][1]
ok = n = 0
for X in list(range(-4000, 4000, 7)) + [10 ** 17 + 12345, -(10 ** 17) - 99]:
    st = S.State.ingest(cfg, X, "c", 0); n += 1
    ok += (st.transduce(a2) == X % a2)
try:
    V.State.ingest(V.Config(sisters=SIS, carried=CAR, extension=EXT, tower_rungs=2), 5, "c", 0).transduce(a2); r = "reads it"
except V.ContractViolation:
    r = "refuses it"
print(f"4b. tower rung {a2} is readable in Config.R; v3.2 {r}; patched transduce == X mod a2: {ok}/{n}")
st = S.State.ingest(S.Config(sisters=SIS, carried=CAR, extension=EXT, signed=True), -12345, "c", 0)
st.adj = S.Reading(S.A_ADJ, st.adj.val + 1, "c", 0)
try:
    st.boundary_X(); r = "returned a value"
except S.ContractViolation as e:
    r = "refused (" + str(e).split(":")[0] + ")"
print(f"4c. signed boundary_X on a state changed after ingest: {r}")
