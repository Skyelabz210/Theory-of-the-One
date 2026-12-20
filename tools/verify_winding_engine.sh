#!/bin/sh
# Run with the Lean toolchain and Mathlib cache pinned by the two Lake packages.
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
(cd "$root/formal/universal" && python3 check_proofs.py --lean lean)
(
  cd "$root/adapters/MockThetaAnalytic"
  lake --wfail build PrimaryResidueTower +WindingEngine
  for module in SafeBasisCRT ResidueTopology ResidueCharacters ResidueParameters ResidueReadout \
      SisterSchedule ScheduleTower ScheduleCharacters SafeBasisPhase PrimaryResidue; do
    lake env lean -DwarningAsError=true "checks/${module}Audit.lean"
  done
)
python3 -I "$root/tools/check_winding_engine.py"
python3 -I "$root/tools/check_sister_schedule.py"
