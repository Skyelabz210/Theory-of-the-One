# Pressure differences before scale: projective observer, exact cancellation, and a closure test

Pinned [prior recurrence evidence](../recurrent-precision/README.md) and [minimal bounded acquisition](../sparse-horizon/README.md) at `cbf6eed979d23a8a916a13051cbde571ef911e7a`. Run `node replay.cjs`. This is classical reasoning plus exact integer replay; no Lean build. The projective time predictor and its closure test concern the named nonlinear three-plane pulse. The positive exceptional states below are controls, not claimed states on that trajectory.

## The smallest exact local scale is set by contrasts

Let gᵢ=Jᵢ²/(2ρᵢ) in the current normalized pressure state, and p=11. The nonlinear contribution under streaming is (Δg,(S−S⁻¹)g). A constant vector is invisible. Set c=(g₀−g₂,g₁−g₂,0). The same streaming update results from c. The smallest nonnegative power to clear the nonlinear terms is

    β* = max(0, −v₁₁(g₀−g₂), −v₁₁(g₁−g₂)),

with v(0)=+∞. Sufficiency is immediate from the integral shift operators and the unit linear denominators 2 and 3. Necessity follows because on a balanced triple Δ=−3I. Projection from the full triple to the quotient by constants, then Δ, is invertible over the 11-adic integers on that quotient (the averaging factor 1/3 is a unit). Distinct fluxes may cancel before scaling, so computing separate reciprocal poles can overstate necessary scale. The raw contrast can also be queried from the cross-product numerator Jᵢ²ρⱼ−Jⱼ²ρᵢ and its bound denominator 2ρᵢρⱼ. In a fixed residue chart the division must be guarded by observations of the required units and available precision.

The replay decodes the scaled contrasts at a common observed precision, cancels only certified powers, and re-streams at the lower scale. It matches the original update after multiplying the lower-scale readout back to the generic scale. This proves an exact local operator, not an autonomous source for its future pressure inputs.

## Constant-leading exits and a realizable exception

For a generic positive scale bump β, the outgoing leading q is the leading nonlinear flux (linear terms carry 11^β). At least one of its coordinates is nonzero. If the leading flux is a common nonzero c, each density valuation satisfies rᵢ=β+2sᵢ, where sᵢ=v(Jᵢ). With s=min sᵢ and u=J/11^s, this gives

    Σρᵢ / 11^(β+2s) ≡ (Σuᵢ²)/(2c) mod 11.

For a zero-sum nonzero u mod 11, Σuᵢ² cannot vanish: substitute u₂=−u₀−u₁ and use that −3 is nonsquare mod 11. The argument also covers any zero J coordinate by noting that a common nonzero leading flux would require all three nonlinear terms nonzero. Since Σρ=30000·11^e has valuation e, a constant-leading exit must obey **β+2s=e**. This is a necessary condition, not a claim that the pulse can never satisfy it.

The exception really occurs. For any e>2s≥0 take J=11^s(1,−12,11), ρᵢ= (30000·11^e/266)(1,144,121)ᵢ. Densities are positive, total mass is exactly 30000·11^e, momentum sums to zero, and all gᵢ are exactly equal. The generic reciprocal bump would be e−2s; contrast-before-scale needs zero and produces the exact linear update. This is not merely disappearance of a leading digit. A separate family of positive integer-tagged states matches the normalized reading mod 11^e, preserves the same mass and momentum, yet changes a constant-leading exit to a nonconstant exit. The replay checks 72 of each construction. Thus neither conservation nor the direct low digits imply a definitive exit type.

## What it does and does not do on the named pulse

Starting from the finite step-4 seed, all 53 observed inter-pole return times in the replay to step 256 are correctly predicted from the projective flux class, using ten of the twelve possible classes. Only step 7 meets β+2s=e in that recorded pole list; its leading flux is nevertheless nonconstant. Consequently contrast-before-scale removes no generic bump on this particular replay. A return-time observer is not a producer of the next flux value.

The proposed chart carrying current pressure as well as direct density, momentum, and valuation tags is not closed at fixed width. At step 3 perturb d by ε(0,1,−1), ε=11^16/(1+11^50), keeping J fixed. The positive, equal-mass inputs agree modulo 11^16 in all direct readings and all three current pressure readings, with matching valuation tags. Their direct step-4 states still agree mod 11^16. Nevertheless their rebased pressure contrast q₁−q₀ at step 4 differs at order 15, and so does a direct step-5 field. This rejects even storing the full present flux, not just its projective class or its two current differences. The independently authenticated contrast can advance one step; the missing part is how the chart generates the next contrast. The earlier bounded two-read result remains the acquisition comparator. No all-time claim, general mesh extension, or general Navier–Stokes restart.
