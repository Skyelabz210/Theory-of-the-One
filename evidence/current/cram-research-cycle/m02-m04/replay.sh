#!/usr/bin/env bash
set -euo pipefail

packet=$(cd "$(dirname "$0")" && pwd)
base=$(cd "$1" && pwd)
toolchain=$(cd "$2" && pwd)
receipts=$(mkdir -p "$3" && cd "$3" && pwd)
export PATH="$toolchain:$PATH"
revision=188aeb79622fe67f977327293eb6d133df54e72c
git -C "$base" cat-file -e "$revision^{commit}"
"$toolchain/lean" --version | tee "$receipts/lean-version.log"
rg -q '4\.27\.0-rc1.*2fcce7258eeb6e324366bc25f9058293b04b7547' "$receipts/lean-version.log"

scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
git clone --quiet --shared --no-checkout "$base" "$scratch/theory"
git -C "$scratch/theory" checkout --quiet --detach "$revision"
core="$scratch/theory/formal/universal"
(
  cd "$core"
  "$toolchain/lake" build +MockThetaPhi +MockThetaPsi +MockThetaChi \
    +MockThetaFifthZero +MockThetaFifthOne +MockThetaSeventh +IntegerSpecialization
) > "$receipts/core-build.log" 2>&1
mkdir "$scratch/compiled"
(
  cd "$packet"
  export LEAN_PATH="$scratch/compiled:$core/.lake/build/lib/lean"
  for file in OriginalCoefficientAudit RootPacketAudit; do
    "$toolchain/lean" -DwarningAsError=true -o "$scratch/compiled/$file.olean" "$file.lean" |
      tee "$receipts/$file.log"
  done
  "$toolchain/lean" -DwarningAsError=true SignedCoefficientAudit.lean |
    tee "$receipts/SignedCoefficientAudit.log"
  "$toolchain/lean" -DwarningAsError=true --run RunCoefficients.lean > "$receipts/coefficients.csv"
  "$toolchain/lean" -DwarningAsError=true --run RunPackets.lean > "$receipts/packets.csv"
)
python3 -I "$packet/check_packets.py" "$receipts/coefficients.csv" "$receipts/packets.csv" |
  tee "$receipts/exact-controls.log"
if rg -n 'warning:|error:|sorryAx' "$receipts/"*.log; then
  exit 1
fi
