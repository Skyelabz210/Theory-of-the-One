#!/usr/bin/env bash
set -euo pipefail
packet="$(cd -- "$(dirname -- "$0")" && pwd)"
[[ $# == 1 || $# == 2 ]] || { echo "usage: $0 THEORY_CHECKOUT [--full]" >&2; exit 2; }
theory="$(cd -- "$1" && pwd)"
full=""
if [[ $# == 2 ]]; then
  [[ "$2" == --full ]] || { echo "expected --full" >&2; exit 2; }
  full="$2"
fi
expected=188aeb79622fe67f977327293eb6d133df54e72c
[[ "$(git -C "$theory" rev-parse HEAD)" == "$expected" ]]
git -C "$theory" diff --quiet HEAD --
cd "$theory/adapters/MockThetaAnalytic"
unset LEAN_PATH
export MATHLIB_NO_CACHE_ON_UPDATE=1
lean --version | grep -F 'version 4.27.0-rc1,' | grep -F 'commit 2fcce7258eeb6e324366bc25f9058293b04b7547,'
lake --version | grep -F 'Lean version 4.27.0-rc1'
echo "Theory source $expected"
python3 -I "$packet/check_pins.py"
if [[ -n "$full" ]]; then
  python3 -I verify_analytic.py
else
  lake --rehash --wfail build +MockCompletion
fi
for name in NamedAudit PeriodOne CrankFiniteAudit; do
  lake env lean -DwarningAsError=true "$packet/$name.lean"
done
python3 -I "$packet/exact_checks.py"
git -C "$theory" diff --quiet HEAD --
