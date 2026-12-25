# formal

Lean 4 sources that need no Mathlib. The Mathlib-based modules are in [`adapters/MockThetaAnalytic`](../adapters/MockThetaAnalytic/README.md).

| Folder | Contents |
|---|---|
| [`universal/`](universal/README.md) | The standalone package `UniversalKElimination`, pinned to `leanprover/lean4:v4.27.0-rc1`. It holds exact observation, the universal lift, coupled anchors, star lift, the winding engine and fifth operator, residue algorithms and packets, the tower of powers of the primary 30030 (`selectedPrimaryPowers`), the mock theta coefficient bridges, crank parity and the crank-to-shadow reduction, the HM02 coefficients, the prime observable lemmas, the Dresden carriers and Stirling numbers. `lakefile.toml` has 40 roots and `check_proofs.py` audits 39 modules. The `*Smoke.lean` files are executable checks; apart from the shared `FifthOrderSmokeCommon`, they are not Lake roots. |
| `controls/` | [`OrderTest.lean`](controls/OrderTest.lean), the fixed-target order control for the 17 named mock theta series. Its axiom output is recorded in [`order-test.log`](../evidence/current/profinite-mock-theta/order-test.log). The replay command is in the [research handoff](../docs/reviews/2026-11-24-cram-research-handoff.md#reproduce-the-starting-point). |

## Import order of the core (`universal/`)

Read from the import lines on 25 December 2026.

- `ExactObservation` → `UniversalLift` → `ReferenceChange`, `DresdenLifts`.
- `RingReadout`, `IntegerSpecialization`, `CoupledAnchors`, `ResidueAlgorithms` and `ResidueSeries` import only Std.
- `CostedReadout` ← `UniversalLift`, `RingReadout`, `IntegerSpecialization`. `StarLift` ← `IntegerSpecialization`. `ResiduePrimitives` ← `IntegerSpecialization`, `ResidueAlgorithms`.
- `ProfiniteObservations` ← `CoupledAnchors`, `ExactObservation`. `WindingEngine` (fifth operator) ← `ProfiniteObservations`, `IntegerSpecialization`. `CoefficientObservations` ← `ResidueSeries`, `ProfiniteObservations`. `Stirling` ← `ResidueSeries`, `StarLift`.
- `CrankWeightedEuler` ← `CrankShadowRecurrence`. `HM02Coefficients` ← `MockThetaShadow`. `PrimeObservableInvisibility` ← `PrimeObservableCenter`. `PrimeObservableCenter` and `PrimeObservableTie` import only Std.
- `UniversalKElimination` reaches every other Lake root, directly or transitively, except `Stirling`, `HM02Coefficients`, the three `PrimeObservable` modules and the smoke helper `FifthOrderSmokeCommon`. `check_proofs.py` audits all of these but the helper, which has no theorem. See the action items below.

## Verification

From the repository root:

```sh
sh tools/verify_winding_engine.sh
python3 tools/verify_profinite_mock_theta.py --lean lean
```

The first runs the core audit in a fresh temporary directory, the Mathlib `PrimaryResidueTower` target with its module audits, and the integer controls. The second also builds the package and runs the smoke modules. `verification.json` and `verification.log` in `universal/` are generated and git-ignored.

## Rules these proofs serve

- A1: no floating point variables on any production or CRAM path. Exact integers, rationals as integer pairs, residue tuples.
- A2 (22 July 2026): no Garner, no mixed radix, nothing that introduces synthetic emission into residue space. The number-line read is fine.
- The winding K is derived on demand from readings, never carried or stored. The Safe Basis {2, 3, 5, 7, 11, 13} stays unbroken; sisters take arbitrary moduli and are counted by lcm.

## Hygiene action items (CRAM_HYGIENE_REPORT.md, pass 1, 2026-12-17)

Each item mirrors the numbered entry in [CRAM_HYGIENE_REPORT.md](../CRAM_HYGIENE_REPORT.md). Items marked applied were done in that pass; the rest wait for the owner.

- [x] [5] README | formal/README.md — formal/ and formal/controls/ had no README. formal/README.md created: folder map, import order of the core read from the import lines, verification commands, A1/A2/K rules in the owner's words. controls/ is covered there.
- [ ] [12] SECURITY | (git history) — The author field of 20 commits carries the owner's personal address while 26 commits use the GitHub noreply address. No history rewrite proposed. For future commits set user.email to the noreply address on every machine; GitHub's 'block command line pushes that expose my email' can enforce it. Owner decides.
- [x] [27] CI/DEPS/AGENT | AGENTS.md — The 17 December text scoped the Garner/mixed-radix ban to 'the residue compute path'. That line is gone: AGENTS.md on main now states the ban with no scope, as the owner's A2 does (checked 25 December 2026).
- [ ] [28] CI/DEPS/AGENT | .github/ — No hosted workflows exist, matching AGENTS.md:3 (hosted CI retired except NINE65_v7's floating-point check). None needed. No CI added.
- [ ] [29] SECURITY | AGENTS.md, .agents/skills/cram-mock-theta-bridge/ — The five committed agent-context files contain no machine-specific path, host or personal address. Reviewed, not propagated. No change.
- [ ] [30] SECURITY | .gitignore — Ignores .lake/, olean/ilean and the generated formal/universal verification files. Proposed: add both entries. Not added in this pass.
- [ ] [31] SECURITY | (this pass's changed files) — A scan of the 25 files this pass adds or changes for machine paths, scratch locations, personal addresses and model identifiers found none. None needed.
- [x] [32] STALE | evidence/current/winding-engine/SHA256SUMS — 7 of 20 recorded digests no longer match the tree; each traces to a later commit. The 2026-11-29 record is untouched. A dated 2026-12-17 note listing each change and commit was appended to its README.
- [ ] [33] COLLECTED | (v8 documents section) — The custodian's 'v8 documents section' is specific to NINE65 v8 and has no counterpart in this repository. Nothing collected. Named once as a friction; no copy made.
- [ ] [34] FILED | (archive) — Every file under formal/ is a Lake root, an audit input, a smoke program or a linked control. Nothing archived or deleted.
