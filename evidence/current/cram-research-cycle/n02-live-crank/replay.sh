#!/usr/bin/env bash
set -euo pipefail
[[ $# == 5 ]] || { echo "usage: bash replay.sh LOCAL_THEORY LEAN_BIN PREPARED_ANALYTIC_TREE ARB_PYTHON NEW_OUTPUT" >&2; exit 2; }
here="$(cd "$(dirname "$0")" && pwd)"
repo="$(realpath "$1")"
bin="$(realpath "$2")"
cache="$(realpath "$3")"
python="$(realpath -s "$4")"
out="$(realpath -m "$5")"
mkdir "$out"
pin=17995a3354fd6997ba53be1766095a36af53b360
git -c advice.detachedHead=false clone --shared --quiet --no-checkout "$repo" "$out/theory"
git -C "$out/theory" -c advice.detachedHead=false checkout --quiet --detach "$pin"
git -C "$out/theory" apply --check "$here/consumer.patch"
git -C "$out/theory" apply "$here/consumer.patch"
git -C "$out/theory" diff --check
export PATH="$bin:$PATH" PYTHONDONTWRITEBYTECODE=1 MATHLIB_NO_CACHE_ON_UPDATE=1
"$python" -IB "$here/build.py" --repo "$out/theory" --cache-tree "$cache" --bin "$bin" --out "$out/build" >"$out/build.log" 2>&1 || { tail -40 "$out/build.log"; exit 1; }
export LEAN_PATH="$(cat "$out/build/lean-path.txt")"
"$python" -IB "$here/live.py" "$out/theory" >"$out/live.json"
"$python" -EBs "$out/theory/adapters/MockThetaAnalytic/check_order34_native.py" >"$out/legacy.json"
"$python" -IB "$here/compare.py" "$out" | tee "$out/result.txt"
