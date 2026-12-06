#!/usr/bin/env bash
set -euo pipefail
[[ $# == 4 ]] || { echo "usage: replay.sh THEORY LEAN_BIN PYTHON OUTPUT" >&2; exit 2; }
theory="$(cd "$1" && pwd)"
lean_bin="$(cd "$2" && pwd)"
python="$(realpath -s "$3")"
mkdir -p "$4"
out="$(cd "$4" && pwd)"
packet="$(cd "$(dirname "$0")" && pwd)"
export PATH="$lean_bin:$PATH" PYTHONDONTWRITEBYTECODE=1 MATHLIB_NO_CACHE_ON_UPDATE=1

[[ "$(git -C "$theory" rev-parse HEAD)" == dc435e21b1fd216b8c17e4accb2ec6f9c8d075c6 ]]
git -C "$theory" diff --quiet HEAD --
(cd "$theory" && sha256sum -c "$packet/inputs.sha256") > "$out/inputs.log"
lean --version | tee "$out/lean-version.log"
grep -F 'version 4.27.0-rc1,' "$out/lean-version.log" |
  grep -F 'commit 2fcce7258eeb6e324366bc25f9058293b04b7547,' >/dev/null
"$python" -c 'from importlib.metadata import version; assert version("python-flint") == "0.8.0" and version("mpmath") == "1.3.0"'

cd "$theory/adapters/MockThetaAnalytic"
dep_path="${ORDER34_BASE_LEAN_PATH:-}"
if [[ -z "$dep_path" ]]; then
  unset LEAN_PATH
  lake --wfail build +ShadowPeriod +WindingEngine +MockThetaPhi +MockThetaPsi +MockThetaChi \
    +MockThetaFifthZero +MockThetaFifthOne +MockThetaSeventh +IntegerSpecialization > "$out/build.log" 2>&1
  dep_path="$(lake env printenv LEAN_PATH)"
fi
mkdir -p "$out/lib/checks"
export LEAN_PATH="$out/lib:$dep_path"
a05="$theory/evidence/current/cram-research-cycle/a05"
compile() {
  local spec="$1" input="$2" output="$3"
  lean -DwarningAsError=true -o "$out/lib/$output.olean" "$input" \
    > "$out/$spec.log" 2>&1 || { cat "$out/$spec.log" >&2; return 1; }
}
for name in ShadowReadings ShadowReconstruction ShadowPeriod; do
  compile "$name" "$name.lean" "$name"
done
(
  cd "$a05"
  for name in OriginalCoefficientAudit SignedCoefficientAudit ShadowPacketAudit; do
    compile "$name" "$name.lean" "$name"
  done
)
compile SafeBasisCRT SafeBasisCRT.lean SafeBasisCRT
for name in Order34PhaseBlockCheck Order34Prefix Order34SharpPrefix Order34Kernel Order34Readout Order34Native; do
  compile "$name" "checks/$name.lean" "checks/$name"
done
lean --root="$packet" -DwarningAsError=true "$packet/N02Finite.lean" > "$out/N02Finite.log" 2>&1 ||
  { cat "$out/N02Finite.log" >&2; exit 1; }
"$python" check_order34_tail.py > "$out/direct-4267.json"
cmp "$out/direct-4267.json" "$theory/evidence/current/cram-research-cycle/a04/replayed-4267.json"
"$python" "$packet/replay.py" "$theory" > "$out/replay.json"
echo 'Packet-derived period, direct finite enclosure, three signed centers and radius passed.'
