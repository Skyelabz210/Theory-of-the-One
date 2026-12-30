import sys, os, time
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
loader = SourceFileLoader("n5run", "/tmp/claude-0/s/331309591101/scratchpad/tests/N5/run.py")
R = module_from_spec(spec_from_loader("n5run", loader)); sys.modules["n5run"] = R; loader.exec_module(R)
import io, contextlib
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    C, cfgA, cfgB, cfgC, cfgD = R.do_preflights()
for nm in sys.argv[1:]:
    t = time.monotonic()
    fn = getattr(R, "node_" + nm)
    args = {"5_1c": (), "5_1a": (C, cfgA, cfgB), "5_1b": (C,), "5_1d": (C,), "5_1e": (), "5_5a": (), "5_5b": (), "5_5c": (C, cfgD), "5_6a": (C, cfgC), "5_6b": (C, cfgC), "5_6c": (C, cfgA), "5_6d": (C,), "5_2": (C, cfgA, cfgB), "5_3": (C, cfgA), "5_4": (C, cfgA)}.get(nm, ())
    fn(*args)
    print("TIME", nm, round(time.monotonic() - t, 2), "s")
