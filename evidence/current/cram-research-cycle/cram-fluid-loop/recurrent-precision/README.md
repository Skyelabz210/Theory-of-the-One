# Composed pressure precision through step 256

Pinned [look-ahead source](../flux-lookahead/README.md) at `a0e855bf2708596844b4234eb46aa37aec8537c9`. Run `node tangent.cjs` and `node directed.cjs`. Two independent specialists checked the derivative approach or the projective return table. The coordinator replay is separate and exact. This is a classical proof and bounded certificate for one named, unrounded three-plane pulse, not a Lean build.

## Local budgets overcount the true composed requirement

From the exact step-6 seed, the 11-adic guard encounters 53 pole transitions through step 256. Summing sufficient local width losses gives 65 digits. This is a valid independent step-by-step budget, **not** the required end-to-end width. Modulo a fixed 11^K we instead compose the four-dimensional tangent operator after multiplying each step by 11^ℓ, where ℓ is that step's safe local loss. No rational-state materialization is needed to compute this operator. If the cleared product has minimum entry valuation v, the composed precision loss is h=Σℓ−v. The audit uses K=56, observes every required unit to that precision and certifies a nonzero entry with valuation below K.

Let B=11^β be the scale bump of that transition. For normalized density ρ and momentum J, the collision partials are

    ∂q/∂d = B/6 − BJ²/(2ρ²)
    ∂q/∂J = −B/2 + BJ/ρ.

Multiplying by 11^ℓ makes them integral. Apply them on the four zero-sum density and momentum inputs, then stream the tangent by the same shift and Laplacian. The scaling along the fixed itinerary is unchanged for a sufficiently deep perturbation.

## Why the derivative is sharp, not just a sensitivity heuristic

For increments (u,v) to (ρ,J), subtract the linear part from the rational term. The exact remainder is

    (B/2) · (v − Ju/ρ)^2/(ρ+u).

If both increments are in 11^n and n>v₁₁(ρ), this has valuation at least 2n−C, with C=max_i(0, r_i−β+2·max(0,r_i−s_i)), r_i=v₁₁ρ_i and s_i=v₁₁J_i. The transition uses only linear streaming after this local operation. With L_i the summed budget before transition i and L_T the terminal budget, an input perturbation known to be in 11^w remains in 11^(w−L_i) at each stage. Its local quadratic error after further linear transport is in 11^(2w−L_T−L_i−C_i+ℓ_i). The guard w>L_i+max(r_i,s_i) keeps the valuation itinerary stable (the test even checks this using observed s_i). Thus the maximum of these explicit thresholds certifies an ordinary Taylor remainder invisible modulo 11^w at the terminal read. In this deep neighborhood the nonzero tangent entry gives a sharp lower bound and all entries give the matching upper bound on the extra precision required. No such assertion is made for arbitrary low-width neighborhoods or alternative coordinates.

For step 256 the composed h is **32, not 65**, with conservative target-width threshold 132. The exact perturbation replay at target width 134 has identical step-6 source through 165 digits and a differing output digit at exponent 133. The perturbation has an exactly equivalent source residue representative with physical magnitude below one, preserves mass and momentum, and leaves the initial densities positive; later real positivity was not needed for the residue witness. A separate low-width (five-digit target) test exhibited the same numerical lower bound of 32 at step 256 by direct perturbations and verified nested sources. It is an observed lower bound at that lower target depth, not an assertion of universal sufficiency there.

## Why another genuine pole is expected after a nonconstant exit

After a positive 11-adic scale bump, modulo 11 the exiting state is (Δq,(S−S⁻¹)q), because the other terms carry the scale factor. Ignore common flux and overall nonzero scale. If q is nonconstant, the remaining projective classes on a three-plane row are exactly the eleven q=(1,a,0) and q=(0,1,0). The normalized background is a multiple of 11. The unit update is homogeneous on each projective class. Direct enumeration shows all 12 meet a zero-density plane with nonzero momentum within 0, 2, or 9 unit transitions. This proves the return statement **conditional on a nonconstant leading flux exit**. It does not rule out a future constant-flux exit, nor does it establish an all-time precision growth rate.

Next: either make the contrast digits part of a source-bound recurrent chart, or sharpen the exceptional exit condition. Packetization of already-known readings and a wider preload are controls, not autonomous producers. No general mesh or Navier–Stokes result.
