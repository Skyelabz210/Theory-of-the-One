"""Check the live adapter against its historical receipt and locked Git inputs."""

import json
from pathlib import Path
import runpy
import subprocess
import tomllib

verifier = runpy.run_path("verify_analytic.py")
prior = json.loads(Path("verification.json").read_bytes())
roots = tomllib.loads(Path("lakefile.toml").read_text())["lean_lib"][0]["roots"]
changes = {}
for label, current in (("source_sha256", verifier["package_sources"]()),
                       ("core_source_sha256", verifier["core_sources"](roots))):
    expected = prior[label]
    missing = sorted(expected.keys() - current.keys())
    added = sorted(current.keys() - expected.keys())
    changed = sorted(k for k in current.keys() & expected.keys() if current[k] != expected[k])
    print(f"{label}: {len(expected)} recorded, {len(current)} present, "
          f"{len(expected) - len(missing) - len(changed)} exact matches")
    for status, files in (("missing", missing), ("added", added), ("changed", changed)):
        for name in files:
            print(f"  {status}: {name} recorded={expected.get(name)} actual={current.get(name)}")
    for name in ("MockCompletion.lean", "ShadowInfinite.lean", "ShadowSectors.lean",
                 "MockHolomorphic.lean", "lake-manifest.json", "lean-toolchain"):
        if name in current:
            print(f"  {name} {current[name]}")
    changes[label] = missing, added, changed

assert changes["core_source_sha256"] == ([], [], [])
assert changes["source_sha256"] == (
    [], ["ResidueCharacters.lean", "ResidueParameters.lean", "ResidueReadout.lean",
         "ResidueTopology.lean", "SafeBasisCRT.lean"], ["lakefile.toml"]
)

manifest = json.loads(Path("lake-manifest.json").read_bytes())
git_pins = {p["name"]: p["rev"] for p in manifest["packages"] if p["type"] == "git"}
assert git_pins == prior["locked_git_revisions"]
assert git_pins["mathlib"] == "3bdc7047b97538f795b725dc0713c28c0f53ed10"
for name, revision in sorted(git_pins.items()):
    path = Path(".lake/packages") / name
    actual = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=path, text=True).strip()
    assert actual == revision, (name, actual, revision)
    assert not subprocess.check_output(["git", "status", "--porcelain"], cwd=path).strip(), name
    print(f"{name}: clean at {revision}")
