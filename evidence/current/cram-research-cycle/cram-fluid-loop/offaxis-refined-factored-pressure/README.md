# Exact factored pressure at the fourth finer-grid collision

Fixed source: N=16, ε=1/32, ν=1/48, Δt=1/32, target t=1/8, modes (3,3) and (−1,1). This is the same matched physical checkpoint as the [amplitude certificate](../offaxis-refined-amplitude-series/README.md).

## Why the fourth norm is unnecessary

Let a third-collision donor's fields be (R,U,V)/S with S=72² D L, where L is the already authenticated local quadratic scale. These symbols refer to cleared integer coefficient polynomials in the quartic basis, not decoded physical state fractions. For a planar direction e, set Z=e_x U+e_y V. Its grouped outgoing population is represented by a quotient leaf

    w [2(R+3Z)R + 9Z² − 3(U²+V²)] / (72 S R).

This follows directly by substituting the scaled inputs into the collision. If each of R,U,V has every conjugate magnitude bounded by H, the leaf numerator has every conjugate bounded by 56 w H². For this real quartic basis, each signed integer coordinate is at most the maximum conjugate magnitude. The lane period greater than twice that bound authenticates the coordinates, one leaf at a time, without lifting U or V. The same period reads the cleared R, bounded by H; S stays factored. Centered lift is exact, not rounding.

For a target orbit, sum the incoming leaves for its density and sum the same leaves weighted by q·e for its projected momentum. The ratio of these two *expressions* is the velocity projection, so the final pressure is the exact weighted sum of its squares with the usual phase and Fourier normalization. There is no need to combine all donor denominators into an expanded fourth-collision density polynomial and authenticate its norm. No fourth collision grid snapshot is reconstructed. The object returned is an exact source-bound quotient expression for each pressure, not one canonical numerator and denominator per mode.

The signed read uses a single bound across all leaves, 2·56·16·max(H)²; the largest stencil weight is 16. The prior fourth-norm route would square its much larger *post-combination* height and already exceeded the 10,000-digit probe cap. The new bound does not assert that the old sufficient width was minimal, or that an exact read has fixed cost at later times. Quadratic LCM construction and the factored leaf storage are real costs. Integer Euclidean selection inside the quadratic gcd changes a representative only; it never rounds the fluid state.

## Verified replay

Run `node verify-factored-fourth-pressure.cjs` to regenerate both the factored read and the separately written 260-bit full-19 physical comparator. Use `node factored-fourth-pressure.cjs --emit-circuit` to emit the exact leaves and coefficients, rather than normalizing either pressure to a large common fraction.

- The genuine cap check passes at **4,861 base-11 digits** per signed coordinate after the 4,858-digit third-norm probe. Maximum acquired leaf coordinate: 16,725 bits. These widths cost memory for separate leaves and auxiliary lanes; no runtime or constant-memory claim.
- There are 64 nonzero-phase orbits per mode, 71 in their union, and 639 outgoing leaves. The replay checks their positive physical intervals and stores 73 density/scale pairs. The phase support deliberately permits a zero projected momentum.
- All 2,556 held-out leaf-coordinate checks and 2,556 one-primary-period leaf fault controls pass. For each mode and each of four roots in mod 65537³ the fourth density, projected momentum and final pressure match the independent full-19 stream; a one-period leaf fault changes each target observable in at least one root.
- The two real evaluations have widths 2 and 7 in units of 2⁻²⁶⁰ and lie strictly inside the independent physical comparator enclosures. No interval is fed into lane acquisition or the fluid state. Exact conservation is the grouped equilibrium sum identity; the independent scalar control checks it on every step.

The previously verified [bivariate phase symmetry](../offaxis-refined-amplitude-series/bivariate-phase.md) and [Padé obstruction](../offaxis-refined-amplitude-series/pade-obstruction.md) are useful but not required for this exact leaf route. Canonical rational normalization, general continuum convergence, and Navier–Stokes regularity are not claimed.
