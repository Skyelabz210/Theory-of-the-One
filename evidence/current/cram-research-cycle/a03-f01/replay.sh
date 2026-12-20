#!/usr/bin/env bash
set -euo pipefail
packet="$(cd -- "$(dirname -- "$0")" && pwd)"
[[ $# == 1 ]] || { echo 'usage: replay.sh PINNED_THEORY_CHECKOUT' >&2; exit 2; }
checkout="$(cd -- "$1" && pwd)"
pin=188aeb79622fe67f977327293eb6d133df54e72c
[[ "$(git -C "$checkout" rev-parse HEAD)" == "$pin" ]]
git -C "$checkout" diff --quiet HEAD --
lean --version | grep -F 'version 4.27.0-rc1,' | grep -F 'commit 2fcce7258eeb6e324366bc25f9058293b04b7547,'
python3 -I - "$checkout/adapters/MockThetaAnalytic/lake-manifest.json" <<'PY'
import json
import sys
from pathlib import Path
mathlib = next(row for row in json.loads(Path(sys.argv[1]).read_bytes())["packages"]
               if row["name"] == "mathlib")
assert mathlib["rev"] == "3bdc7047b97538f795b725dc0713c28c0f53ed10"
PY
(cd "$checkout" && sha256sum -c "$packet/source-sha256.txt")
scratch="$(mktemp -d)"
trap 'rm -rf -- "$scratch"' EXIT
for name in CuspAudit FiberAudit; do
  if [[ -n "$(printenv LEAN_PATH || true)" ]]; then
    lean -DwarningAsError=true "$packet/$name.lean" > "$scratch/$name.log" 2>&1 || {
      cat "$scratch/$name.log" >&2
      exit 1
    }
  else
    (cd "$checkout/adapters/MockThetaAnalytic" &&
      lake env lean -DwarningAsError=true "$packet/$name.lean") > "$scratch/$name.log" 2>&1 || {
      cat "$scratch/$name.log" >&2
      exit 1
    }
  fi
  cmp "$packet/$name.log" "$scratch/$name.log"
  printf '%s matches the bundled warning-as-error audit.\n' "$name.log"
done
python3 -I "$packet/exact_controls.py" > "$scratch/exact-controls.log"
cmp "$packet/exact-controls.log" "$scratch/exact-controls.log"
cat "$scratch/exact-controls.log"
