import sys, time
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as cp
cfgs = [
  ("A5+ext(17,19)", (260,365,584,819,242), (17,19)),
  ("blocks(38,51,65,77)+ext(17,19)", (38,51,65,77), (17,19)),
  ("A5+60061+ext(17)", (260,365,584,819,242,60061), (17,)),
]
for lab, sis, ext in cfgs:
    t=time.monotonic_ns()
    try:
        C, cfg = cp.preflight(lab, sisters=sis, extension=ext)
        print("OK", lab, (time.monotonic_ns()-t)//10**6, "ms", "R=", cfg.R)
    except BaseException as e:
        print("FAIL", lab, type(e).__name__, e, (time.monotonic_ns()-t)//10**6, "ms")
