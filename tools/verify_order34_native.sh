#!/bin/sh
# Run in a checkout with the order-34 prerequisite and this increment applied.
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$root/adapters/MockThetaAnalytic"
out=$(mktemp -d)
echo "Order-34 replay outputs: $out"
mkdir -p "$out/lib/checks"
python_bin=${PYTHON:-python3}
lean --version | tee "$out/lean-version.txt"
grep -F '4.27.0-rc1' "$out/lean-version.txt" >/dev/null
"$python_bin" -c 'from importlib.metadata import version; assert version("python-flint") == "0.8.0" and version("mpmath") == "1.3.0"'
if [ -z "${ORDER34_BASE_LEAN_PATH:-}" ]; then
  lake --wfail build +ShadowPeriod +WindingEngine
  dep_path=$(lake env printenv LEAN_PATH)
else
  # A previously checked base closure for this revision can be mounted read-only.
  dep_path=$ORDER34_BASE_LEAN_PATH
fi
export LEAN_PATH="$out/lib:$dep_path"
export PYTHONDONTWRITEBYTECODE=1
lean -DwarningAsError=true -o "$out/lib/SafeBasisCRT.olean" SafeBasisCRT.lean
for module in Order34PhaseBlockCheck Order34Prefix Order34SharpPrefix Order34Kernel Order34Readout Order34Native; do
  lean -DwarningAsError=true -o "$out/lib/checks/$module.olean" "checks/$module.lean" > "$out/$module.log"
done
lean -DwarningAsError=true checks/Order34Query.lean
lean -DwarningAsError=true checks/Order34NativeAudit.lean > "$out/audit.txt"
"$python_bin" - "$out/audit.txt" <<'PY'
from pathlib import Path
import re
import sys

source = Path("checks/Order34NativeAudit.lean").read_text()
expected = set(re.findall(r"^#print axioms (\S+)$", source, re.MULTILINE))
text = Path(sys.argv[1]).read_text()
rows = re.findall(r"(?m)^'([^'\n]+)' (?:does not depend on any axioms|depends on axioms:\s*\[([^\]]*)\])", text)
allowed = {"propext", "Classical.choice", "Quot.sound"}
if not expected or {name for name, _ in rows} != expected:
    raise ValueError("incomplete named axiom audit")
for theorem, axioms in rows:
    unexpected = {name.strip() for name in axioms.split(",") if name.strip()} - allowed
    if unexpected:
        raise ValueError((theorem, unexpected))
print(f"Checked axiom dependencies for {len(expected)} named declarations.")
PY
"$python_bin" -I "$root/tools/check_winding_engine.py" > "$out/winding.txt"
"$python_bin" enclose_shadow_period.py > "$out/finite.txt"
for degree in 4267 1617 145; do
  suffix=""
  if [ "$degree" != 4267 ]; then suffix="-$degree"; fi
  "$python_bin" check_order34_tail.py --degree "$degree" > "$out/oracle$suffix.json"
  "$python_bin" check_order34_native.py --degree "$degree" > "$out/native$suffix.json"
  "$python_bin" - "$out" "$suffix" <<'PY'
from pathlib import Path
from fractions import Fraction
import json, sys
p = Path(sys.argv[1])
old, new = (json.loads((p/name).read_text()) for name in (f"oracle{sys.argv[2]}.json", f"native{sys.argv[2]}.json"))
for key in ("radius", "degree", "inclusive_readings", "center_denominator"):
    if old[key] != new[key]:
        raise ValueError(key)
if Fraction(new["radius"]) >= 1 or len(new["sources"]) != 3:
    raise ValueError("signed fixtures or tolerance")
if new["truncation"] != old["budget"]["truncation"] or any(
    new["each_rounding"] != old["budget"][k] for k in
    ("finite_evaluation", "order10_contribution", "final_phase_and_rounding")
):
    raise ValueError("budget allocation")
if old["retained_modes"] != new["modes"]:
    raise ValueError("retained mode count")
for a,b in zip(old["sources"],new["sources"],strict=True):
    for key in ("source", "exponent10", "exponent34", "center_numerators"):
        if a[key] != b[key]:
            raise ValueError((key,a,b))
print("Three signed centers, both exponents, and the four budget terms match the independent replay.")
PY
done
