import sys, os, time
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
loader = SourceFileLoader("n5run", "/tmp/claude-0/s/331309591101/scratchpad/tests/N5/run.py")
R = module_from_spec(spec_from_loader("n5run", loader)); sys.modules["n5run"] = R; loader.exec_module(R)
t = time.monotonic()
C, cfgA, cfgB, cfgC, cfgD = R.do_preflights()
print("preflights s", round(time.monotonic() - t, 2))
for nm in sys.argv[1:]:
    t = time.monotonic()
    fn = getattr(R, "node_" + nm)
    args = {"5_3": (C, cfgA), "5_4": (C, cfgA), "5_2": (C, cfgA, cfgB)}[nm]
    fn(*args)
    print("TIME", nm, round(time.monotonic() - t, 2), "s")
