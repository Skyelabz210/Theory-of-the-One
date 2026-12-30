import sys, io, contextlib
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as cp
A5=(260,365,584,819,242)
cfgs={"B":A5+(1332,),"C":A5+(484,),"T1":(6,35,143),"T2":(10,21,143),"N36":A5+(36,),"N144":A5+(144,),"N17":A5+(17,),"N71":A5+(71,),"A+60061":A5+(60061,)}
for k,s in cfgs.items():
    buf=io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            C,cfg=cp.preflight(k, sisters=s)
        print(k, "OK R=",cfg.R, "guarded", cfg.guarded, "| ctl:", [l.split()[-1] for l in buf.getvalue().splitlines() if "control/check" in l])
    except BaseException as e:
        print(k, "FAIL", type(e).__name__, e)
