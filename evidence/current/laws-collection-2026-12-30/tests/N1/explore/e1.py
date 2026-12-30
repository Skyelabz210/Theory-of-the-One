import sys, time
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as cp
t=time.time()
C, cfg = cp.preflight("explore six-sister schedule", sisters=(260,365,584,819,242,1332))
print("ms", int((time.time()-t)*1000))
t=time.time()
C2, cfg2 = cp.preflight("explore six-sister + coprime sisters 23,37,73 + ext 17,19", sisters=(260,365,584,819,242,1332,23,37,73), extension=(17,19))
print("ms", int((time.time()-t)*1000))
