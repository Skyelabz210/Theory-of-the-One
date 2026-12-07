#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
compiler=${LEAN:-lean}
compiler=$(command -v "$compiler")
version=$("$compiler" --version)
echo "$version"
[[ "$version" == *"4.27.0-rc1"* && "$version" == *"2fcce7258eeb6e324366bc25f9058293b04b7547"* ]]
echo "main fde33876dc4745feb50ba7da43c93b8765ea84a1; read-only draft 7337cc14c8fb9235368307b8ca891f20225e2090"
for f in prerequisites/*; do
  expected=$(awk -v key="$f" '$2 == key {print $1}' pinned-blobs.txt)
  [[ -n "$expected" && "$(git hash-object "$f")" == "$expected" ]]
done
python3 -I -c 'import sys; assert __debug__'
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
export LEAN_PATH="$work"
for name in PartitionCrank11 ResidueSeries CoupledAnchors ExactObservation ProfiniteObservations CoefficientObservations MockTheta IntegerSpecialization CrankShadow11 FifthOrderSeries MockThetaSeventh CrankCharacter11 QuantumRadial; do
  echo "build prerequisites/$name.lean"
  "$compiler" -DwarningAsError=true -o "$work/$name.olean" "prerequisites/$name.lean"
done
for name in CrankParitySectors CrankParitySummation CrankParityProduct; do
  echo "build $name.lean"
  "$compiler" -DwarningAsError=true -o "$work/$name.olean" "$name.lean"
done
echo "Named theorem types and transitive axioms"
"$compiler" -DwarningAsError=true Audit.lean > "$work/audit.log"
cat "$work/audit.log"
python3 -I - "$work/audit.log" <<'PY'
import pathlib, re, sys
source = pathlib.Path("Audit.lean").read_text()
target = set(re.findall(r"^#print axioms (\S+)", source, re.M))
output = pathlib.Path(sys.argv[1]).read_text()
axioms = re.findall(r"'([^']+)' depends on axioms: \[([^\]]*)\]", output)
free = re.findall(r"'([^']+)' does not depend on any axioms", output)
assert {name for name, _ in axioms} | set(free) == target
allowed = {"propext","Classical.choice","Quot.sound"}
for name, raw in axioms:
    observed = {s.strip() for s in raw.split(",")}
    assert observed <= allowed, (name, observed - allowed)
print(f"PASS {len(target)} named transitive axiom reports")
PY
python3 -I check_crank.py
echo "PASS fresh build, named audit and exact replay"
