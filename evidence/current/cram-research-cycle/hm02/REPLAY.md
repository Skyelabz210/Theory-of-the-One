# Reproduce HM02

Implementation base: `8c2438413f0a2b4941aeb2ef1cde58368920c186`. The checked Lean source is now included in the UniversalKElimination Lake project. From the repository root, using the pinned `leanprover/lean4:v4.27.0-rc1`:

```sh
(cd formal/universal && lake build +HM02Coefficients:olean +PartitionCrank11:olean)
(cd formal/universal && lake env lean HM02Coefficients.lean)
(cd formal/universal && lake env lean MockThetaShadowSmoke.lean)
python3 evidence/current/cram-research-cycle/hm02/control.py
```

See the [original build receipt](BUILD_RECEIPT.txt) and [axiom output](AXIOMS.txt). Independently, the coordinator compared explicit prime-power factorization with square indicators and signed coefficients at 20,000 root indices for each of 16 moduli (320,000 comparisons). No new Lean rebuild is claimed by this review. The positive result is about all Fourier coefficients, not a bounded search or a certification for the full modular transformation.

The [analytic source candidate](HM02Shadow.lean.pending) is **not a verified Lean module** and is not a Lake build target. The original Mathlib cache returned HTTP 403, and the bounded source build did not reach the needed adapter modules. In a separate checkout with the pinned Mathlib cache, prepare `MockCompletion`, `ShadowProjection` and `Mathlib.Data.Nat.Factorization.Root` in the adapter's Lake environment, then temporarily copy the candidate to `adapters/MockThetaAnalytic/HM02Shadow.lean` and run `lake env lean HM02Shadow.lean` there. Record the exact build and axiom output before promoting it. The analytic series, chain rule and Mellin statements in the [classical proof](README.md) are separate from the checked coefficient theorem.
