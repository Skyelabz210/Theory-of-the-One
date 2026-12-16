#!/usr/bin/env bash
set -euo pipefail
[[ $# == 2 ]] || { echo 'usage: replay.sh CURRENT_THEORY HISTORICAL_THEORY' >&2; exit 2; }
current="$(cd -- "$1" && pwd)"
historical="$(cd -- "$2" && pwd)"
packet="$(cd -- "$(dirname -- "$0")" && pwd)"
python="$(printenv PYTHON || true)"
if [[ -z "$python" ]]; then python=python3; fi
lean --version | grep -F 'version 4.27.0-rc1,' | grep -F 'commit 2fcce7258eeb6e324366bc25f9058293b04b7547,'
[[ "$(git -C "$current" rev-parse HEAD)" == 188aeb79622fe67f977327293eb6d133df54e72c ]]
[[ "$(git -C "$historical" rev-parse HEAD)" == 0e31e6e9a0acaeff006f8d625533dc5931967dbc ]]
git -C "$current" diff --quiet HEAD --
git -C "$historical" diff --quiet HEAD --
(cd "$current" && sha256sum -c "$packet/input-4267.sha256")
(cd "$historical" && tail -n +2 "$packet/input-1617.txt" | sha256sum -c -)
"$python" -c 'from importlib.metadata import version; assert version("python-flint") == "0.8.0" and version("mpmath") == "1.3.0"'
export PYTHONDONTWRITEBYTECODE=1 MATHLIB_NO_CACHE_ON_UPDATE=1
tmp="$(mktemp -d)"
trap 'rm -rf -- "$tmp"' EXIT
mkdir "$tmp/order34-smaller-prefix"
ln -s "$historical" "$tmp/order34-source-home"
unzip -q "$packet/CRAM-Order34-Smaller-Prefix.zip" -d "$tmp/order34-smaller-prefix"
"$python" "$tmp/order34-smaller-prefix/replay.py" > "$tmp/replayed-1617.json"
cmp "$packet/prior-1617.json" "$tmp/replayed-1617.json"
echo 'Historical D=1617 replay matched the archived receipt.'
cd "$current/adapters/MockThetaAnalytic"
"$python" enclose_shadow_period.py > "$tmp/finite-4267.txt"
"$python" check_order34_tail.py > "$tmp/replayed-4267.json"
cmp "$packet/finite-4267.txt" "$tmp/finite-4267.txt"
cmp "$packet/replayed-4267.json" "$tmp/replayed-4267.json"
echo 'Published D=4267 finite and translated Arb outputs matched.'
base="$(printenv ORDER34_BASE_LEAN_PATH || true)"
if [[ -z "$base" ]]; then
  unset LEAN_PATH
  lake --wfail build +ShadowPeriod +FOREvenRoot
  base="$(lake env printenv LEAN_PATH)"
fi
tail_path="$(printenv ORDER34_TAIL_LEAN_PATH || true)"
if [[ -z "$tail_path" ]]; then
  mkdir -p "$tmp/lean/checks"
  tail_path="$tmp/lean"
  export LEAN_PATH="$tail_path:$base"
  for name in Order34PhaseBlockCheck Order34Prefix Order34SharpPrefix Order34Kernel; do
    lean -DwarningAsError=true -o "$tail_path/checks/$name.olean" "checks/$name.lean" > "$tmp/$name.log" 2>&1 || {
      cat "$tmp/$name.log" >&2
      exit 1
    }
    cmp "$packet/$name.log" "$tmp/$name.log"
  done
  echo 'Four published tail modules rebuilt and their reports matched.'
fi
export LEAN_PATH="$tail_path:$base"
for name in NamedAudit CrankDerivative; do
  lean -DwarningAsError=true "$packet/$name.lean" > "$tmp/$name.log" 2>&1 || {
    cat "$tmp/$name.log" >&2
    exit 1
  }
  cmp "$packet/$name.log" "$tmp/$name.log"
done
echo 'Named transport, cutoff, and C05 axioms matched.'
