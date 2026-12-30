# exploration only: API smoke on single X values (not the registered run)
import sys
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as cp
from math import gcd
C = cp.load_contract()
M = C.M
cfg = C.Config((260, 365, 584, 819, 242, 121))
X = 12345
base = C.State.ingest(cfg, X, "n2", 0)
E = {}
for p in C.S6:
    q = M // p
    E[p] = next(k * q for k in range(p) if (k * q) % p == 1)
def faulty(X, p, delta, subset):
    rp = (X + delta * E[p]) % M
    g = C.Reading(M, rp, "n2", 0)
    lanes = {q: C.Reading(q, rp, "n2", 0) for q in C.S6}
    sis = {a: base.sis[a] for a in subset}
    return base.but(g=g, lanes=lanes, sis=sis)
def cls(st):
    try:
        st.admit()
        return "ADMITTED"
    except C.ContractViolation as e:
        return str(e)
for subset in [(242,), (121,), (260,365,584,819,242,121), (260,365,584,819,121), (260,365,584,819,242), (260,365,584,819)]:
    print("subset", subset)
    for p in C.S6:
        print("   lane", p, cls(faulty(X, p, 1, subset)))
# mutated sister readings
for a, deltas in ((121, (1, 11, 22, 121-1)), (242, (1, 2, 22, 121, 220))):
    for dl in deltas:
        st = base.but(sis={**base.sis, a: C.Reading(a, base.sis[a].val + dl, "n2", 0)})
        print("mut", a, dl, cls(st))
# coverage probes
for s in [(260,365,584,819), (121,), (242,), (260,365,584,819,121), (260,365,584,819,242), (260,365,584,819,11), (260,365,584,242)]:
    try:
        c = C.Config(s); print("Config", s, "ACCEPTED guarded", c.guarded)
    except C.ContractViolation as e:
        print("Config", s, "REFUSED:", e)
# worked call
st = C.State.ingest(C.Config((260,365,584,819,121)), 30031, "n2", 0)
print("worked: g", st.g.val, "s121", st.sis[121].val, "K_overlap", st.K_overlap(121), "transduce242", st.transduce(242))
c11 = C.Config((260,365,584,819,11))
st = C.State.ingest(c11, 30031, "n2", 0)
print("readable 121/242 under 11:", c11.readable(121), c11.readable(242), "sister_for(242)", C.sister_for(242))
try:
    st.transduce(242)
except C.ContractViolation as e:
    print("transduce(242) under 11:", e)
