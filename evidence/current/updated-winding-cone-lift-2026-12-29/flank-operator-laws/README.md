# Flank operator laws: the package as received, and its rerun

Received on 29 December 2026 (20:09, US Central) from another session: Claude, working by the route of the researcher's lens-harvest skill, on two notes from other agents. The two notes are the ones that section 32.4 of [the running report](../REPORT.md) ran; they are not in this repository. Section 33 of the running report says what this session did with the package.

## What is here

| File | What it is | Whose |
|---|---|---|
| `REPORT.md` | The package's own report: both notes checked, corrected and formalized, with a table of 18 corrections, the readings kept as readings, 13 open nodes and proposed lines for the lens | the other session |
| `verify_patches.py`, `verify_patches_output.txt`, `verify_patches_output_rerun.txt` | 26 preregistered claims, each with a short proof, run at two seeds | the other session |
| `extra_checks.py`, `extra_checks_output.txt` | 8 more claims (X1 to X8) | the other session |
| `next_phase_stress_tests_corrected.py` and its output | The first note's stress tests with its two small errors corrected | the other session |
| `as_given_output.txt` | Both notes' scripts run as given | the other session |
| `LEDGER.jsonl`, `ledger_check.txt` | 16 lead cards and 13 open nodes, checked by the skill's `ledger.py` | the other session |
| `compile_output.txt` | `lean FlankSpacetime.lean`: the axioms of each of the 38 theorems | the other session |
| `check_proofs_receipt.json` | The receipt of `formal/universal/check_proofs.py` on a copy with the module added | the other session |
| `check_proofs_receipt_this_run.json` | The same check run on this branch, on a machine where Lean 4.27.0-rc1 was installed for it: PASS, 619 theorem declarations in 43 modules | this session |
| `rerun_verify_patches_new_seed.txt`, `rerun_extra_checks_new_seed.txt` | The two check scripts at new seeds (2914022842 and 1941504190): KILL 0 | this session |

The Lean file itself is in the proof folder: [`formal/universal/FlankSpacetime.lean`](../../../../formal/universal/FlankSpacetime.lean), sha256 `215bf79b12d3594f4a613a86469615d06d11ba51315bf1126010780a0b4a98b1`, the hash both receipts give.

Every file from the other session is byte for byte as received; only the upload prefix was taken off each name.

## What this session checked

- Each script, run as received with `python3 -I` from an empty folder at the package's seeds, prints the attached output line for line. The comparison sets the timing lines aside. The package's output hashes cover those lines, so the hashes themselves cannot be reproduced by any rerun. Log: [`../logs/log_flank_package_rerun.txt`](../logs/log_flank_package_rerun.txt).
- `python3 check_proofs.py --lean lean` in `formal/universal` exits 0 in 64 s with status PASS. Theorem names and axioms are the same as in the attached receipt for every file. One file hash differs, `UniversalKElimination.lean`: this branch adds `import FlankSpacetime` there, as it has for the three modules before it. `lake build` completes (46 jobs). `tools/verify_winding_engine.sh`, which also builds the Mathlib target, was not run.
- The package's node FX-1 (the exact potential on the 30,030 sites of the Safe Basis torus) and the nodes that waited on it are run in cell 57 of this record: [`../logs/log_safe_basis_torus_potential.txt`](../logs/log_safe_basis_torus_potential.txt).

## Reproduce

```sh
python3 -I verify_patches.py --seed 3081855710
python3 -I extra_checks.py --seed 2652757557 --as-given ../scripts_received/stress_tests_as_received.py
python3 -I next_phase_stress_tests_corrected.py
cd ../../../../formal/universal && python3 check_proofs.py --lean lean
```
