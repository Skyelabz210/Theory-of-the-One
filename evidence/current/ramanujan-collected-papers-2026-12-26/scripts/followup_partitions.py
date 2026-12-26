"""Follow-ups on p(n), run residue-native on every tray (integer never formed), N = 12000.
(a) His conjecture P25 for delta = 7^b: p(lambda + k delta) = 0 mod delta fails from 7^3. Measured: the 7-power that
    does hold, read through CRAM targets 49 and 343 (sisters 1078 and 7546).
(b) The scan found 125 | p(125n+74) and 125 | p(125n+124) beside his 125 | p(125n+99). Read here to n = 12000.
Declared public bound: p(n) <= 14^(isqrt(n)+1) (from p(n) < exp(pi*sqrt(2n/3)), e^2.566 < 14)."""
import sys, os, json, time
from math import isqrt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cram_contract as C
from cram_match import SISTERS
from lanewise_native import partitions, rung_for, state_from_trays
ROOT = sys.argv[1]; N = 12001
cfg = C.Config(SISTERS); M = C.M
P = rung_for(14 ** (isqrt(N) + 1))
mods = [M, C.A_ADJ, C.A_LOW] + list(cfg.sisters) + [P, P + 1, P - 1]
t0 = time.time(); T = {m: partitions(N, m) for m in mods}; exact = partitions(N, 0)
def read(n, b):
    st = state_from_trays(cfg, T, n, "p", P); v = st.transduce(b)
    assert v == exact[n] % b; return v
out = dict(N=N - 1, trays=len(mods), star_rung_digits=len(str(P)))
# (a) 7^3: lambda = 243 (24*243 = 5833 = 1 + 17*343)
idx = list(range(243, N, 343))
out["7^3 class n=243 mod 343: reads mod 343 == 0"] = sum(read(n, 343) == 0 for n in idx)
out["7^3 class n=243 mod 343: reads mod 49 == 0"] = sum(read(n, 49) == 0 for n in idx)
out["7^3 class n=243 mod 343: terms"] = len(idx)
# 7^4: 24*lambda = 1 mod 2401 -> lambda = 2301; does 343 hold? (target 343 via sister 7546)
idx4 = list(range(2301, N, 2401))
out["7^4 class n=2301 mod 2401: reads mod 343 == 0 / terms"] = [sum(read(n, 343) == 0 for n in idx4), len(idx4)]
# (b) mod 125 classes
for c in (74, 99, 124, 24, 49):
    ii = list(range(c, N, 125))
    out[f"125 | p(125n+{c})"] = [sum(read(n, 125) == 0 for n in ii), len(ii)]
out["seconds"] = int(time.time() - t0)
json.dump(out, open(os.path.join(ROOT, "outputs", "followup_partitions.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
