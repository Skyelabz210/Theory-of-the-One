#!/usr/bin/env bash
set -euo pipefail

packet=$(cd "$(dirname "$0")" && pwd)
base=$(cd "$1" && pwd)
toolchain=$(cd "$2" && pwd)
receipts=$(mkdir -p "$3" && cd "$3" && pwd)
export PATH="$toolchain:$PATH"

revision=188aeb79622fe67f977327293eb6d133df54e72c
mathlib_revision=3bdc7047b97538f795b725dc0713c28c0f53ed10
adapter="$base/adapters/MockThetaAnalytic"
test "$(git -C "$base" rev-parse HEAD)" = "$revision"
git -C "$base" diff --quiet "$revision" -- formal/universal adapters/MockThetaAnalytic
test "$(git -C "$adapter/.lake/packages/mathlib" rev-parse HEAD)" = "$mathlib_revision"
git -C "$adapter/.lake/packages/mathlib" diff --quiet HEAD
"$toolchain/lean" --version | tee "$receipts/lean-version.log"
rg -q '4\.27\.0-rc1.*2fcce7258eeb6e324366bc25f9058293b04b7547' "$receipts/lean-version.log"

scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
git clone --quiet --shared --no-checkout "$base" "$scratch/theory"
git -C "$scratch/theory" checkout --quiet --detach "$revision"
core="$scratch/theory/formal/universal"
(cd "$core" && "$toolchain/lake" build +QuantumRadial) > "$receipts/core-build.log" 2>&1
(
  cd "$packet"
  LEAN_PATH="$core/.lake/build/lib/lean" "$toolchain/lean" -DwarningAsError=true CrankRankAudit.lean
) | tee "$receipts/CrankRankAudit.log"

cache_path=$(cd "$adapter" && "$toolchain/lake" env printenv LEAN_PATH)
mkdir "$scratch/rebuilt"
(
  export LEAN_PATH="$scratch/rebuilt:$cache_path"
  cd "$adapter"
  "$toolchain/lean" -DwarningAsError=true -o "$scratch/rebuilt/FranklinRows.olean" FranklinRows.lean
  "$toolchain/lean" -DwarningAsError=true -o "$scratch/rebuilt/ShadowPentagonal.olean" ShadowPentagonal.lean
) > "$receipts/analytic-dependencies.log" 2>&1
(
  cd "$packet"
  LEAN_PATH="$scratch/rebuilt:$cache_path" "$toolchain/lean" -DwarningAsError=true PentagonalBridge.lean
) | tee "$receipts/PentagonalBridge.log"
python3 -I "$packet/check_exact.py" | tee "$receipts/exact-controls.log"

if rg -n 'warning:|error:|sorryAx' "$receipts/"*.log; then
  exit 1
fi
