import sys
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as cp
from math import gcd, lcm
C = cp.load_contract(); M = C.M
base=(260,365,584,819,242)
cfg=C.Config(base)
def hb(b): return b//gcd(M,b)
# chain candidates
avail={292:[],146:[],73:[]}
excl=set(base)|{30031,30029}
for b in range(2,400000):
    h=hb(b)
    if h in avail and b not in excl and cfg.readable(b) and cfg.covering(b) in (584,365):
        avail[h].append(b)
for h in avail: print(h,len(avail[h]),avail[h][:4])
# one chain run
chain = avail[292][:30]+avail[146][:31]+avail[73][:39]
print(len(chain), len(set(chain)))
x = 123456789012345
st0 = C.State.ingest(cfg, x, "N7", 0)
st = st0
prev=None
ok=True
for i,b in enumerate(chain):
    h=hb(b)
    if prev is None:
        a_mod = cfg.covering(b)
    else:
        a_mod = prev
    q,a = st.K_overlap(a_mod)
    assert a % h == 0, (b,h,a_mod,a)
    t = ((st.g.val % b) + (M % b)*(q % b)) % b
    if t != x % b: ok=False; print("bad", i, b)
    chk = st0.but(sis={b: C.Reading(b, t, st0.source, st0.event)})
    chk.admit()
    st = st.but(sis={**st.sis, b: C.Reading(b, t, st0.source, st0.event)})
    prev=b
print("chain ok", ok)
st.admit(); print("full admit ok", len(st.sis))
# corrupted view
bad = st0.but(sis={chain[0]: C.Reading(chain[0], (x % chain[0])+1, st0.source, st0.event)})
try:
    bad.admit(); print("corrupt admitted?!")
except Exception as e: print("corrupt refused:", e)
