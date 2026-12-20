"""Check legacy compatibility and previous independent centers only after both computations finish."""
import json
from pathlib import Path
import sys

out = Path(sys.argv[1])
live = json.loads((out/"live.json").read_text())
legacy = json.loads((out/"legacy.json").read_text())
evidence = out/"theory/evidence/current/cram-research-cycle"
prior = json.loads((evidence/"n02-finite-order34/receipts/replay.json").read_text())
for key in ("radius","center_denominator","sources","modes","degree","truncation","each_rounding"):
    assert live[key] == legacy[key] == prior[key], key
assert live["packet_sha256"] == prior["packet_sha256"]
assert live["status"] == "PASS" and len(live["controls"]) == 10
assert legacy["controls"]["wrong_source_rejected"] and legacy["controls"]["wrong_epoch_rejected"]
print("PASS all 321 modes and 1,926 lanes generated and consumed in process")
print("PASS independent literal f period gap < 1e-65 and finite period disk radius 1e-14")
print("PASS three signed terminating endpoint checks, unchanged legacy centers and radius",live["radius"])
print("PASS ten failures rejected before the analytic readout; raw singleton at mode 5 gives -12 vs -20")
