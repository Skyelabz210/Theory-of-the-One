import sys
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as cp
from math import gcd
C = cp.load_contract()
M = C.M; S6 = C.S6
cfg = C.Config((260,365,584,819,242,1332))
st = C.State.ingest(cfg, 12345, "ex", 0)
print("genuine admitted:", st.admit())
# F1 fault builder
def E(p):
    q = M // p
    return q * pow(q, -1, p)
for p in S6:
    e = E(p); assert e % p == 1 and all(e % q == 0 for q in S6 if q != p)
def f1(st, p, f):
    g2 = (st.g.val + f * E(p)) % M
    lanes = dict(st.lanes); lanes[p] = C.Reading(p, g2, st.source, st.event)
    return st.but(g=C.Reading(M, g2, st.source, st.event), lanes=lanes)
def fail_sis(st):
    return [a for a, s in st.sis.items() if (s.val - st.g.val) % gcd(M, s.mod)]
for p in S6:
    for f in range(1, p):
        s2 = f1(st, p, f)
        try:
            s2.admit(); msg = "ADMITTED"
        except C.ContractViolation as v:
            msg = str(v)
        if f == 1: print(p, f, fail_sis(s2), msg)
# F2: register-only fault
for p in S6:
    lanes = dict(st.lanes); lanes[p] = C.Reading(p, st.lanes[p].val + 1, st.source, st.event)
    try: st.but(lanes=lanes).admit(); msg="ADMITTED"
    except C.ContractViolation as v: msg=str(v)
    print("F2", p, msg)
# KeyError when lane dropped
try:
    lanes = {p: r for p, r in st.lanes.items() if p != 11}
    st.but(lanes=lanes).admit()
except Exception as e:
    print("lane 11 absent ->", type(e).__name__, e)
try:
    C.Config((260,365,584,819,1332))
except C.ContractViolation as v:
    print("no 242 ->", v)
try:
    C.Config((365,584,242,1332,260))   # drop 819
except C.ContractViolation as v:
    print("no 819 ->", v)
print("sheet11 of 12345:", st.sheet11(), (12345 % M)//2730, 6*((12345 % 11) - (12345 % 2730)) % 11)
