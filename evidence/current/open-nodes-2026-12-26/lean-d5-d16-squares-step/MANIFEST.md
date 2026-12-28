# leanProofs: MANIFEST

Every deliverable under `results/leanProofs/`. kind = source | data | log | report. Sizes in bytes; each file is under 2 MB.

| path | kind | bytes | what it is |
|---|---|---|---|
| `MANIFEST.md` | report | 3640 | This list of every deliverable. |
| `REPORT.md` | report | 30269 | Statements in plain words, exact build output and axioms for D12, D16, D5, package audit, patch test, test nodes, what is not proved, Claude's choices with undo. |
| `SquaresStep_axiom_queries.diff` | source | 932 | Informational diff: the 4 #print axioms lines the patch adds to the unchanged SquaresStep.lean. Do not apply it as well as add_to_repo.patch. |
| `add_to_repo.patch` | source | 58465 | diff -u against the repo's formal/universal (repo untouched): lakefile roots, UniversalKElimination imports, check_proofs MODULES, README rows; adds SquaresStep (with 4 added #print axioms lines), ShellExhaustion, LaneLock. Apply from the repo root with patch -p1. |
| `checks/PentEncodingCheck.lean` | source | 722 | Scratch evaluation (not registered in the package): Op (pentTerms 16) one against mulProduct 1 1 16 (-1) one at addresses 0 to 16. |
| `formal_universal/LaneLock.lean` | source | 39330 | D5: power map of a prime lane, lock of report 6.1 (phi, psi, pentagonal series, every truncation), split of report 6.2 (Euler product, tau k = 24); 55 theorems; imports FifthOrderSeries, Stirling. |
| `formal_universal/ShellExhaustion.lean` | source | 8872 | D16: d^(r+36) = d^r on lane 37 for every d and r >= 1 by decide over 37 residues; fails at r = 0, d = 0; extras for lanes 2 to 37; 16 theorems, no imports. |
| `formal_universal/SquaresStep.lean` | source | 6229 | D12 input, UNCHANGED (sha256 4449037301f503415d04a46f0a619009c904f754ae1df47eae6a668a76447fde): the squares-table step; 12 theorems, 8 axiom queries. |
| `logs/D12_build_SquaresStep.log` | log | 13561 | First D12 build of SquaresStep in the copy; replayed cached traces, so not an independent compile. |
| `logs/D12_build_SquaresStep_fresh.log` | log | 13568 | D12 authoritative: rm -rf .lake then lake build SquaresStep; returncode 0, 7 jobs, 8 axiom lines. |
| `logs/D16_D5_lake_build_full_output.log` | log | 34797 | Full output of nice -n 10 lake build ShellExhaustion LaneLock (13 jobs). |
| `logs/D16_build_ShellExhaustion.log` | log | 2073 | lake build output block of ShellExhaustion: Built line and its 16 axiom lines. |
| `logs/D5_D12_D16_full_package_audit.log` | log | 51253 | First package audit attempt: FAILED at the policy check of the unchanged SquaresStep.lean (12 theorems, 8 queries); the 38 modules before it compiled. |
| `logs/D5_build_LaneLock.log` | log | 6083 | lake build output block of LaneLock: Built line, its 55 axiom lines, Build completed. |
| `logs/package_audit_check_proofs.log` | log | 59797 | Second package audit (SquaresStep with 12 queries): check_proofs.py --lean lean, returncode 0, status PASS, 581 theorem declarations. |
| `logs/package_audit_verification.json` | data | 111317 | The audit receipt written by check_proofs.py: per-file theorem counts, sha256 and axioms of all 581 theorems. |
| `logs/patch_apply_and_full_lake_build.log` | log | 77283 | patch -p1 dry run and real run on a fresh copy of the repo tree, per-file sha256 match with the audited copy, then full lake build: returncode 0, 45 jobs. |
| `logs/pent_encoding_eval_check.log` | log | 314 | Evaluation output of PentEncodingCheck.lean: the 17 coefficient pairs and two true lines. |

Total files: 18. Scratch copy of the package (not a deliverable): `agents/leanProofs/universal_copy/`; patch test tree: `agents/leanProofs/patch_test/`.
