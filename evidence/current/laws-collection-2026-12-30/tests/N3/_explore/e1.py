import sys, time
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as cp
t=time.monotonic_ns()
C, cfg = cp.preflight("explore five sisters", reads=("transduce",))
print("ms", (time.monotonic_ns()-t)//10**6)
print("cfg.R", cfg.R, "M", C.M)
from math import gcd, lcm
sis=(260,365,584,819,242)
red=[a//gcd(C.M,a) for a in sis]
print("reduced", red, "R5", lcm(*red), "L", C.M*lcm(*red))
print("cfg.R / R5 =", cfg.R // lcm(*red), cfg.R % lcm(*red), 30031*30029)
for b in (77,143,242,484,260,365):
    print(b, "h", b//gcd(C.M,b), "readable", cfg.readable(b), "covering", cfg.covering(b), "sister_for", C.sister_for(b))
