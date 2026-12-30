# venv
"""EXPLORATION ONLY (unregistered, not evidence): does the contract read 484 when the document's own coupled sisters 4 and 121 are declared?"""
import sys
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
sys.dont_write_bytecode = True
import cram_preflight as cp
from math import gcd
C, cfg = cp.preflight("CFG-D = CFG-A + (4, 121) (exploration)", sisters=(260, 365, 584, 819, 242, 4, 121), reads=("State.transduce(484)",))
M = 30030
red = [a // gcd(M, a) for a in cfg.sisters]
print("reduced moduli", red, "readable(484):", cfg.readable(484), "covering:", cfg.covering(484), "sister_for(484):", C.sister_for(484))
st = C.State.ingest(cfg, 12345, "e10", 0)
try:
    st.transduce(484)
    print("transduce(484) returned (unexpected)")
except Exception as e:
    print(type(e).__name__, str(e))
# pooled rule: 22 divides lcm of reduced moduli
from math import lcm
print("pooled lcm of reduced moduli:", lcm(*red), "22 divides it:", lcm(*red) % 22 == 0)
