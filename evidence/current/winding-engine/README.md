# Winding engine verification

Local replay on 29 November 2026 used Theory of the One base `3b1f718546754c5621ccb6684c702a70b74c298f`, Lean `4.27.0-rc1` (compiler `2fcce7258eeb6e324366bc25f9058293b04b7547`) and Mathlib `3bdc7047b97538f795b725dc0713c28c0f53ed10`. The independent regression run used the same changed standard-library proof sources in a second checkout. [Architecture and theorem guide](../../../docs/WINDING_ENGINE.md)

| Check | Observed result |
|---|---|
| Fresh standalone compiler and axiom audit | 375 authored theorem declarations in the universal package, including eight in `WindingEngine`. Each was compiled in a new temporary directory. |
| Primary CRT and topology target | `lake --wfail build PrimaryResidueTower` passed for the five local Mathlib modules with the pinned dependency cache. |
| Six-module transitive axiom audit | 149 kernel declarations, including compiler-generated declarations. Each was checked for unsafe/partial definitions and unexpected axioms. Only `propext`, `Classical.choice` and `Quot.sound` were allowed. This count overlaps the core audit. |
| Earlier topology, characters, parameters and readout | All four independent-import type and axiom transcripts matched the earlier verified bundle byte for byte. The four proof sources were integrated as normal Lake roots. The original bundle SHA-256 was `dfb18184bce9e93a41d2b8776f713d945c0d2a46485282e7de11c5cdcaa7cabf`. |
| Independent integer controls | All 30,030 primary addresses were enumerated. All six omissions, 140 signed source/target cases, 60 star cases, 512 live target reads across 256 updates, and all 1,001 valid 77/143 pairs passed. Negative controls include a wrong-source coprime sister and a bijection that breaks overlap. |
| Published regression entry point | `tools/verify_profinite_mock_theta.py` passed the standalone audit, Lake build, closure smoke, and 44,196 mock-theta and crank assertions. |

The [verbatim output](audit.txt) includes the public types, named axiom reports and finite controls. The [source digests](SHA256SUMS) cover the proof sources introduced or restored here, their local build registrations, audit inputs and replay commands. No hosted job was used. The NINE65 source trace and its previously recorded geometry audit have their own pinned links in the proof guide. This replay covered the `PrimaryResidueTower` Mathlib target and the universal core. The broader analytic library, encrypted refresh and timing measurements fall outside this run.

## Reproduce locally

From the repository root, with the pinned Lean toolchain on PATH and the Mathlib dependencies available:

```sh
sha256sum -c evidence/current/winding-engine/SHA256SUMS
sh tools/verify_winding_engine.sh
```

On a fresh installation, Lake resolves dependencies from the adapter manifest. For the official prebuilt Mathlib cache, run the following once from `adapters/MockThetaAnalytic` before the replay:

```sh
lake exe cache get Mathlib.Data.Nat.Prime.Basic Mathlib.Topology.Instances.Nat \
  Mathlib.Topology.Compactness.Compact Mathlib.Topology.Separation.Hausdorff \
  Mathlib.Topology.ContinuousMap.Algebra Mathlib.Data.Setoid.Basic \
  Mathlib.Analysis.Normed.Group.AddCircle Mathlib.Data.ZMod.Basic \
  Mathlib.Algebra.Group.Subgroup.Basic
```

The published wider regression can be run separately from the root with `python3 tools/verify_profinite_mock_theta.py --lean lean`. That command regenerates its own existing receipt files in the checkout where it runs.

## 17 December 2026 — later changes to the recorded sources

This record keeps its 29 November date and scope. On 17 December, `sha256sum -c evidence/current/winding-engine/SHA256SUMS` reported 13 of 20 files OK and 7 changed. Each change comes from a later commit. `formal/universal/lakefile.toml`: 69cc919, 02f0e8a, af81176 and 002ccf7. `formal/universal/UniversalKElimination.lean`: 69cc919 and 02f0e8a. `formal/universal/check_proofs.py`: 69cc919, 02f0e8a, 029a3ce and 002ccf7. `tools/check_winding_engine.py`: 68f4c82. `adapters/MockThetaAnalytic/lakefile.toml`: 82be063, 2bac8cf and the sister-schedule commit. `adapters/MockThetaAnalytic/checks/PrimaryResidueAudit.lean` and `tools/verify_winding_engine.sh`: the sister-schedule commit. The same gate passed on the current tree with 457 core theorem declarations and ten module audits. That run is recorded in the [sister-schedule receipt](../sister-schedule/README.md).
