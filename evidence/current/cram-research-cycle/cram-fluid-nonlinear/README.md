# Nonlinear D3Q19 collision performed by CRAM

Run node replay.cjs for verification and node replay.cjs --lane-only to bypass the scalar oracle. This is the same half-relaxation physical update as the earlier prototype, not a replacement integer collision law.

## Two distinct paths

For a grid sharing denominator \(D\), let \(F_i\) be the directional numerators at a cell, \(R=\sum_iF_i\), \(J=\sum_i c_iF_i\), \(s_i=c_i\cdot J\), \(a_i=36w_i\), and \(Q_i=2R^2+6Rs_i+9s_i^2-3J\cdot J\). The exact update before streaming is
\[
f_i^\star=\frac{72F_i+a_iQ_i/R}{144D}.
\]

1. **Homogeneous coordinates in all fixed lanes.** Let \(L=\prod_jR_j\) on the grid and \(H_j=\prod_{k\ne j}R_k\). Within each lane a prefix product and reverse running product give \(L,H_j\) with \(O(\#\text{cells})\) modular multiplications. Because \(R_jH_j=L\) as an integer identity, run \(F_i^\star=72LF_i+a_iH_jQ_i,\ D^\star=144LD\). This does not require a scalar \(L\), an LCM, \(L/R_j\), a division by a nonunit, or a single widened value in the operator. Streaming retains the common denominator coordinate. These are authentic numerator and denominator lanes, **not** plain residues of the rational when the denominator is a nonunit.
2. **Normalized unit sisters.** An independent sister field with \(144\), the current physical denominators, and every local physical density invertible can evolve the exact field images of \(f_i\) directly. Batch the density inverses by one inverse of their product and two product scans; \(144^{-1}\) is a fixed field constant (the replay recalculates it once per sister call). Refuse that route if the product is a nonunit. No common scale is evolved in this path. This does not assert that every sister survives or that a surviving field alone recovers a rational.

The numerator formula is the ordinary equilibrium \(w_i\rho[1+3c_i\cdot u+(9/2)(c_i\cdot u)^2-(3/2)|u|^2]\) averaged with the input. Therefore mass, momentum, equilibrium stress and the half-collision inverse are unchanged on the original admissible domain. Conservation and inverse were checked against exact values throughout the fixture; positivity outside the test is not claimed.

## Readouts and negative controls

- **Exact rational query from field readings only.** At the first step, the rest population at cell 3 is \(31627/62208\). Since the nonnegative input has \(R\le330\), \(|J_k|\le R,\ |c_i\cdot J|\le2R\), and \(a_i\le12\), the unreduced numerator is bounded by \(780\cdot330^2\) and the positive denominator by \(144\cdot144\cdot330\). If \(P\) is the product of independently live sisters, \(P>2UV\) for the declared bounds \((U,V)\) guarantees uniqueness: \(nd'-n'd\) is divisible by \(P\) and has magnitude at most \(2UV\). Merge only this requested observable at the boundary and run extended Euclidean rational reconstruction, checking the bounds and congruence. One small sister is refused under the same certificate.
- **Actual shared-factor readout.** A dependent modulus \(2^{48}\), fixed before the step, sees a denominator with valuation 33 and recovers the odd reduced value modulo 2 for cell 3, velocity \((1,0,0)\). Both its raw Safe Basis mod-2 coordinates are zero. This works because \(X/2^{33}\bmod 2\) is determined by \(X\bmod 2^{34}\) under the observed divisibility; it does not identify the whole rational.
- **Homogeneous collapse.** If two input densities vanish in one lane, the total product and every leave-one-out product vanish there. The homogeneous operator can thus produce an all-zero lane even though the underlying fluid is not zero. All six primary lanes have collapsed after step two on this fixture. The normalized sisters 65537, 1000000007 and 1000000009 preserve their distinct exact readings through step three. A separate authentic density-numerator 17 control explicitly refuses the field path at 17. A refusal is not a zero observation.
- **Do not confuse execution with capacity.** The independent scalar oracle's common-scale size goes from 224 bits after step one to 175770 bits after step three. The lane operator never builds that scale. The homogeneous route nevertheless loses useful information through common factors, and fixed live sisters guarantee only a declared bounded readout. The replay does not establish arbitrary-precision or arbitrary-time reconstructibility, a production performance improvement, or Navier–Stokes regularity.

Three variable-density 3D steps: 23130 homogeneous comparisons, 6156 normalized field comparisons, 57 local rational-equation checks, plus the two boundary reads and refusal controls. The lane-only run repeats both boundary reads with no scalar oracle. This is classical arithmetic and exact executable evidence, not a new Lean formalization.
