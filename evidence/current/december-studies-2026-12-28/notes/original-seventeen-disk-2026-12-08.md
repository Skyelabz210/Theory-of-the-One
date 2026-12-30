# All 17 original mock theta functions: coefficients sum on the open disk (2026-12-08)

New Lean module `adapters/MockThetaAnalytic/OriginalSeventeenDisk.lean` (634 lines), built on the repository's own `CoefficientEvaluation` lemmas and the method of `FifthSeventhHolomorphic` / `ThirdOrderTaylor`. Local only; nothing pushed.

For each of the 14 functions not yet covered (third order φ, ψ, χ; fifth order f₀, φ₀, ψ₀, F₀, f₁, φ₁, ψ₁, χ₁, F₁; seventh order ℱ₁, ℱ₂), `<name>_both` proves:
1. the repository's existing integer coefficient constructor (`phiCoeff`, `psiCoeff`, `chiCoeff`, `MockThetaFifthZero/One.coeff`, `MockThetaSeventh.coeff`) sums to the classical hypergeometric series at every |q| < 1;
2. that series is holomorphic on the open disk.

With third-order f (`ThirdOrderTaylor`), fifth χ₀ and seventh ℱ₀ (`FifthSeventhHolomorphic`), all 17 are now covered.

Method: each finite row is evaluated exactly and dominated coefficientwise by a nonnegative row (division by 1 ± q^j dominated by division by 1 − q^j; numerator 1 + q^j by itself; trinomial via (1+x)/(1+x³)); the shifted double series is absolutely summable (quadratic exponents beat (2/(1−r))^(n+1); χ₁ uses the factor-start bound); `hasSum_shifted_family` regroups by degree; holomorphy follows from absolute summability of the coefficients at every radius below 1.

Checks: Lean 4.27.0-rc1, Mathlib 3bdc7047; `lake build OriginalSeventeenDisk` succeeded; all 14 `_both` theorems depend only on propext, Classical.choice, Quot.sound; no sorry. File sha256 b842d032d513ecca0ff436e934c0f1d9362f0b10a3bdeafeccb1914e13307621.

Scope: this is the analytic (disk) side for the coefficient constructors. It is independent of tray layout. The State = (mod M, mod A) structure in ResiduePrimitives is the proof-level abstraction; operations live on sister trays phase-locked to the Safe Basis through lanes 2 and 11.
