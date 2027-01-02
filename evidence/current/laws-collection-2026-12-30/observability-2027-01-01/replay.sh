#!/bin/sh
# Run on Linux with C++17, Python 3.10+, numpy, sympy, scipy, Node, assertions on.
# No files in the checkout are overwritten.
set -eu
cd "$(dirname "$0")"
src=$PWD
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
cp -R studies "$tmp/"
cd "$tmp"
for script in phase_order carry_observer beat; do
    python3 -I "$src/science/$script.py" > "$script.log"
    cmp "$script.json" "$src/science/$script.json"
    echo "reproduced $script"
done
cd studies
compile_run(){
    "${CXX:-c++}" -O3 -std=c++17 -march=native "$1.cpp" -o "$1"
    "./$1" > "$1.log"
}
(cd machine; sh run.sh > run.log; node verify_ui.cjs >> run.log; cmp results.json "$src/studies/machine/results.json")
(cd prime_torus; compile_run census; python3 stats.py >stats.log; cmp statistics.json "$src/studies/prime_torus/statistics.json")
(cd atom_layers_next; for name in extend replicate controls higher shuffles; do compile_run "$name"; done
 python3 analyze.py >analyze.log; for file in insights.json census.json; do cmp "$file" "$src/studies/atom_layers_next/$file"; done)
(cd composite_extension; compile_run composite_depth; cmp composite_depth.json "$src/studies/composite_extension/composite_depth.json"; compile_run replicate_bitmap; compile_run exact_lags)
(cd audit; python3 registration.py > reg.new; python3 prime_check.py > primes.new
 python3 -I -c 'import json
for a,b in [("registration.json","reg.new"),("primes.json","primes.new")]:
    assert json.load(open(a))==json.load(open(b))')
(cd video_audit; rm CRAM_Ring_Readout_Results.json; python3 CRAM_Ring_Readout_Audit.py > run.log; cmp CRAM_Ring_Readout_Results.json "$src/studies/video_audit/CRAM_Ring_Readout_Results.json")
python3 -I - "$src" <<'PY'
import hashlib, json, subprocess, sys
from pathlib import Path
root=Path(sys.argv[1])
for row in json.loads((root/'science/replay.json').read_text()):
    f=Path(row['source'])
    assert hashlib.sha256(f.read_bytes()).hexdigest()==row['sha256']
    out=f.parent/row['result']
    out.unlink(missing_ok=True)
    with open(str(f)+'.log','w') as log:
        subprocess.run([sys.executable,f.name],check=True,cwd=f.parent,stdout=log)
    assert out.read_bytes()==(root/'studies'/out).read_bytes(),out
    print('reproduced',out)
PY
echo 'Replay passed'
