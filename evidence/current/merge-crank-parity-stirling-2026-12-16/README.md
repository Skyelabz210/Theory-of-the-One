# Proof gate on current main after the crank-parity and Stirling merge — 17 December 2026

This is a new receipt. It does not replace
[`../profinite-mock-theta/execution.json`](../profinite-mock-theta/execution.json),
which stays as the frozen record for pull request #9 at source commit
`02f0e8a805e0b82e6ed33cf17a3fb11edc7d6317` (406 theorems, before Stirling was
registered).

## What was run

| Item | Value |
|---|---|
| Source commit | `f95e06d274f009d1348a733fbe7f969966c1d8b4`, the tip of `main` after pull requests #11, #6, #5 and #8 were merged. The same run was first made on `002ccf722175d000e31eea33c64fcf064476d22a`, the merge in #11, and gave byte-identical output. |
| Command | `python3 check_proofs.py --lean lean`, run in `formal/universal` |
| Toolchain | Lean 4.27.0-rc1, commit `2fcce7258eeb6e324366bc25f9058293b04b7547` |
| Toolchain archive | official `lean-4.27.0-rc1-linux.tar.zst`, SHA-256 `0de337b3420f5bc5260bbf396beb8431fe18cb447534b1831966550b253a8832` |
| `lean` executable SHA-256 | `8fadc3ed92cc9decb94c96ee9c0876e91e03a3a5e69138f32114f02789e2766c`, identical to the value in the earlier receipt |
| `lake` executable SHA-256 | `6ee60352946250468cf340ec68fcbe6c11c0db7b25d9fb4ae38ecab8e6178b48`, identical to the earlier receipt |
| Python | 3.11.18 |

## Result

`PASS`: 34 modules and 457 theorem declarations, each audited for axioms in a
fresh temporary build. The gate rejects `sorry`, `admit`, `unsafe`, custom
axioms and any compiler warning. Only `propext`, `Classical.choice` and
`Quot.sound` appear.

For comparison, `main` at `0210260`, before #11, gave 30 modules and 433 theorems under the
same command. The merge adds the four crank-parity modules and their 24
theorems, and Stirling keeps its 51.

[`verification.json`](verification.json) and [`verification.log`](verification.log)
are the gate's own output, copied unchanged. [`SHA256SUMS`](SHA256SUMS) lists
their hashes.

## Four modules the gate does not list

`formal/universal/lakefile.toml` registers `HM02Coefficients`,
`PrimeObservableCenter`, `PrimeObservableInvisibility` and `PrimeObservableTie`, which arrived with
pull requests #5 and #8. `check_proofs.py` does not list them, so the strict gate above
has never audited them. They were checked separately at `f95e06d` in a scratch copy with a
local edit to the gate's module list. Nothing from that edit is committed here.

| Module | Theorems | Result |
|---|---|---|
| `PrimeObservableCenter` | 4 | passes the same strict audit when listed |
| `PrimeObservableInvisibility` | 2 | passes the same strict audit when listed |
| `PrimeObservableTie` | 2 | passes the same strict audit when listed |
| `HM02Coefficients` | 25 | cannot pass the gate as written, see below |

With the three prime-observable modules listed, the gate passes with 37 modules and 465
theorems and uses only `propext`, `Classical.choice` and `Quot.sound`.

`HM02Coefficients.lean` writes its axiom queries with short theorem names, and three of its
25 theorems have none. Lean prints the full names, so the gate's name match cannot succeed
on this file whatever the proofs say. Lean's own output for the file is clean: 25 axiom
reports with only the three standard axioms, no errors, no warnings and no `sorry`.
Listing it in the gate needs the three missing queries and full names in its query lines.
That is a separate change to a proof file and is not made here.

## What this does not cover

The earlier receipt also records a Mathlib-backed `lake build`, the crank-parity
checker and several smoke suites. None of those were rerun here. The Mathlib
build needs cache hosts outside the network available to this run. Treat those
parts of the earlier receipt as scoped to `02f0e8a` until they are rerun on the
merged tree.
