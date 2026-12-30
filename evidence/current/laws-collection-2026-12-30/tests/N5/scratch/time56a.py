import sys, time
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
loader = SourceFileLoader("n5run", "/tmp/claude-0/s/331309591101/scratchpad/tests/N5/run.py")
R = module_from_spec(spec_from_loader("n5run", loader)); sys.modules["n5run"] = R; loader.exec_module(R)
t = time.monotonic()
r = R._w56a((450000000, 451000000))
print("one chunk 1M:", round(time.monotonic() - t, 3), "s", r)
t = time.monotonic()
o = R.sweep_oracle(450900000, 450900300)
print("oracle 300:", round(time.monotonic() - t, 3), "s")
print(R._w56a((450900000, 450900300)) == o)
t = time.monotonic()
print([R.flip_nonzero_expected(a) for a in R.SWEEP_VIEWS], round(time.monotonic() - t, 3), "s")
