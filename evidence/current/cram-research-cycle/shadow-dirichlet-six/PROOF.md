# Dirichlet series of the differential shadow of Ramanujan’s third-order f

For the repository's completion H of Q⁻¹f(Q²⁴), the differential shadow has a degree-indexed Dirichlet series with value D(s)=4L(2s−1,χ₆) for Re(s)>1. Keeping Fourier degrees divisible by 11 gives −11^(1−2s) D(s). Keeping the complementary degrees gives (1+11^(1−2s)) D(s). All three statements, including convergence, are checked in Lean by `MockThetaAnalytic.ShadowDirichlet.three_series`. All powers of positive numbers with complex exponent use the real logarithm.

## What had already been established

Theory main was read at `a22121a76928ad361c9dfc333c6b1db7348b7dd6` and draft PR #5 at `03be3e91e1448abd7da1af2eae2ad6dc3a3f3f34`. The existing HM02 manuscript already derives the Mellin and Euler-factor formulas classically. Its core file proves all-degree coefficient selection. Its general-purpose analytic adapter is marked pending. This checkpoint reuses the byte-identical HM02 coefficient file from the draft and builds the mod-11 Fourier projection and the three convergent Dirichlet sums directly. The published Dirichlet-22 checkpoint covers a different character. [Draft index](https://github.com/Skyelabz210/Theory-of-the-One/blob/03be3e91e1448abd7da1af2eae2ad6dc3a3f3f34/evidence/current/cram-research-cycle/README.md) · [HM02 classical proof and scope](https://github.com/Skyelabz210/Theory-of-the-One/blob/03be3e91e1448abd7da1af2eae2ad6dc3a3f3f34/evidence/current/cram-research-cycle/hm02/README.md) · [HM02 coefficient source](https://github.com/Skyelabz210/Theory-of-the-One/blob/03be3e91e1448abd7da1af2eae2ad6dc3a3f3f34/formal/universal/HM02Coefficients.lean)

## Named source and Fourier convention

Let Q=exp(+2πiz) with Im z>0. The source is the actual real-differentiable `MockThetaAnalytic.mockCompletion`. The theorem `xiHalf_mockCompletion` gives ξ₁⁄₂H(z)=4·shadowSeries(Q). At root magnitude n, `shadowTerm` is `shadowWeight n` times Q^(n²). The exact integral coefficient before the factor four is `shadowCoeff d`. The sign applies to the amplitude. The exponent in this differential shadow is positive n². The correction in H has negative Fourier frequency −n², and ξ conjugates the translation phase. At projector r the differential output selects degrees −r modulo 11. In sector zero the two labels coincide. The integer nome is also the repository's `shadowNome (24*z)`, with the physical change of variable already included. [Completion and projection](https://github.com/Skyelabz210/Theory-of-the-One/blob/a22121a76928ad361c9dfc333c6b1db7348b7dd6/adapters/MockThetaAnalytic/MockCompletion.lean) · [Signed lattice and coefficients](https://github.com/Skyelabz210/Theory-of-the-One/blob/a22121a76928ad361c9dfc333c6b1db7348b7dd6/formal/universal/MockThetaShadow.lean) · [Convergent unary modes](https://github.com/Skyelabz210/Theory-of-the-One/blob/a22121a76928ad361c9dfc333c6b1db7348b7dd6/adapters/MockThetaAnalytic/ShadowConvergence.lean)

## Matched proofs

1. **Character and signed coefficient.** The units mod 6 are 1 and 5, with 5²≡1. Send them to +1 and −1 and send all nonunits to zero. This gives a multiplicative character of the residue ring. On odd n it agrees with the nonprincipal mod-3 character. Killing the even residues gives its level-six induction. The actual signed roots are m=6j+1 with j integral. For every positive n coprime to 6, exactly one of n,−n belongs to this lattice. Its signed value is nχ₆(n); for the other n the coefficient is zero. Consequently A(n²)=4nχ₆(n), where A(d)=4·shadowCoeff(d), and A(d)=0 on nonsquares. In particular A((6j+1)²)=4(6j+1). Multiplying the literal Fourier modes by four gives ξ₁⁄₂H=4Σχ₆(n)nQ^(n²). These are `chi_is_levelSix`, `chi_mul`, `coeff_square`, `coeff_signed` and `xi_from_weights`. The core `shadowCoeff_ne_zero_iff` supplies the nonsquare assertion for every degree.

2. **Selection and the actual analytic projector.** Primality of 11 gives 11|n² iff 11|n. An authentic lane ℓ=m mod 11 therefore selects sector zero of |m|² exactly at ℓ=0, including signed m and zero. With n=11k, complete multiplicativity gives χ₆(11k)=−χ₆(k) and the weight becomes −11χ₆(k)k. The exponent becomes 121k². Hence shadowDegreeBin(0,u)=−11·shadowSeries(u¹²¹). The Lean equality uses unconditional tsum reindexing; for the analytic evaluation |u|<1 the source's summability theorem gives ordinary absolute convergence. Putting u=Q in the existing projected ξ identity gives ξ₁⁄₂(P₀H)(z)=−44·shadowSeries(Q¹²¹). The first surviving term is −44Q¹²¹. These are `degree_zero`, `signed_lane_zero`, `zero_series` and `xi_zero_series`.

3. **Degree-indexed Dirichlet sum.** Start from Σ_{d≥1}A(d)d^(−s). Off-square terms vanish. At d=n² its summand is 4χ₆(n)n^(1−2s). For σ=Re(s)>1 the absolute series is at most 4Σ_{n≥1}n^(1−2σ)<∞. The map n↦n² is injective for natural indices, so summing on squares gives 4L(w,χ₆), w=2s−1. Mathlib's LSeries convention sets its index-zero summand to zero. The proof explicitly handles that index before using division or complex powers. This is `full_hasSum`. Here L is the convergent Dirichlet series in the displayed half-plane. [Standard Dirichlet L-series](https://dlmf.nist.gov/25.15.E1)

4. **Zero sector and complement.** Define B(d)=A(d) when 11|d and zero otherwise. The imported all-degree `five_streams` gives B(121d)=−11 A(d), with B zero off multiples of 121. Reindex the absolutely convergent series along d↦121d. Its scalar multiplier is −11/121ˢ=−11^(1−2s). Equivalently, in the root sum replace n by 11k; χ₆(11)=−1. Subtracting its series from the full sum yields the complementary factor 1+11^(1−2s). This retains all n with 11∤n and removes the local Euler factor at 11. These are `zero_hasSum` and `complement_hasSum`.

5. **What the mod-11 quadratic character can do.** At every degree, (d/11) A(d)=A(d)−B(d). If 11|d the symbol is zero. If d is a square prime to 11 it is +1. At other degrees A(d)=0. This proves `degree_twist` for every d using Mathlib's actual Legendre symbol. It is a filter on supplied signed coefficients. On the first two nonzero degrees 1 and 25, for example, the symbol is +1 in both cases while A is +4 and −20. Combining this equality with the preceding three identities and the actual `MulChar (ZMod 6) ℤ` gives `three_series`. The certificate is Mathlib's `LSeriesHasSum`, which asserts convergence to the stated value.

## Acquisition and executable controls

The six logical primary lanes stay (2,3,5,7,11,13), with product 30,030. In the replay the bilateral lattice enumerator supplies a signed mode m=6j+1 and its six readings from the same occurrence. The 11-lane alone selects sector zero; the independently supplied signed amplitude is 4m. The readout needs neither a sister nor an independent winding because the requested mask is already observed by the primary. The program uses no Garner reconstruction. Its scalar m is the declared mathematical source and the weight is computed as a temporary output in this reference producer. No cross-process source-authentication guarantee or production coefficient acquisition is claimed.

Two discriminating observations survive the full calculation:

- Magnitudes 1 and 23 share a mod-22 reading and the same square phase mod 11. The signed roots are +1 and −23, yielding coefficients +4 and −92. Even all six primary readings of signed roots m=1 and m=−30,029 agree. Their coefficients are +4 and −120,116.
- At root cutoff N, the zero sector equals a rescaled full sum only through floor(N/11). At s=2 the full sum through root 6 is 496/125. The selected sum through root 66 is −496/166375. Reusing the same finite cutoff on both sides fails in both independently tested cases. This explains how an exact finite replay can otherwise give a misleading discrepancy.

The independent Python replay enumerates the bilateral source and compares it to positive roots evaluated via an independently constructed induced mod-3 character. It checks 4,037 root indices and all 4,226 degrees through 65², including nonsquares. At s=2,3 it compares exact rational sums, both complementary and scaled selected streams, and the mismatched-cutoff control. The Lean theorem covers all complex s with Re(s)>1. The proof does not use these fixtures as hypotheses.

## Rebuild directly from this branch

Use a clean checkout of the pinned main revision as `$PINNED_MAIN`, a pinned Lean binary as `$LEAN_BINARY`, and an adapter directory with the pinned Mathlib cache as `$ADAPTER_WITH_CACHE`. From the review branch repository root:

```sh
ADAPTER=adapters/MockThetaAnalytic
EVIDENCE=evidence/current/cram-research-cycle/shadow-dirichlet-six
WORK=$(mktemp -d)
cp "$EVIDENCE"/{AuditShadowL.lean,replay.py,verify.py,source-lock.json} "$WORK/"
cp "$ADAPTER/ShadowDirichlet.lean" formal/universal/HM02Coefficients.lean "$WORK/"
python3 -IB "$WORK/replay.py" > "$WORK/exact.log"
cmp "$WORK/exact.log" "$EVIDENCE/receipts/exact.log"
python3 -I "$WORK/verify.py" "$PINNED_MAIN" "$LEAN_BINARY" "$ADAPTER_WITH_CACHE" "$WORK/build" > "$WORK/lean.log"
cmp "$WORK/lean.log" "$EVIDENCE/receipts/lean.log"
cmp "$WORK/build/receipt.json" "$EVIDENCE/receipts/receipt.json"
```

This builds the source closure of the named audit, not all Lake targets. The compiled external dependency cache is reused at its pinned revisions.
