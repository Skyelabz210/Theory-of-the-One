# Look ahead to the next mod-11 pressure loss

Pinned source: [prime-11 observability](../eleven-observability/README.md) at `9f187f6cf1997ee42efc36923460f53e68a2be49`. Run `node replay.cjs`. Independent derivation and exact replay, not a Lean build. Applies to the original three-plane pulse at the named pressure poles.

## The first producer

Let p=11, P=p^w with w≥3, and at physical step 6 scale density deviations d and momenta J by 11. Use the four free zero-sum coordinates x=(d₀,d₁,J₀,J₁). A balanced representative x* of the known mod-P state defines the provisional evolution. Authentic source readings modulo pP of the two forms

    L₀=9d₀+8J₀+7J₁
    L₁=4d₀+7d₁+7J₀+3J₁

supply the missing digits a,b: subtract L_i(x*) from the corresponding source reading, take the least nonnegative residue mod pP, and divide the compatible gap by P. This is exact normalized phase subtraction in the Dresden form. It asks for two projections one level deeper, not all four source coordinates. These source views can be kept as tagged inputs to the existing reversible packet; the replay doesn't generate extra digits from a narrower lane.

To derive them, vary x=x*+Pδ. At step 6 the density is a unit on all three planes, and mod 11 the state is d=(8,6,8), J=(2,0,9). For q=(d−3J)/6+J²/[2(110000+d)], its two partials are 1/6−J²/(2ρ²) and −1/2+J/ρ. These give coefficient vectors (3,2,3) and (8,5,2). Differentiate the ordinary streaming law to get δd at step 7. At that pole, the scaled nonlinear coefficient of δd is (9,4,5) at output order p^(w−1); the momentum variations start at order p^w and do not change that digit. Subtract plane 2's flux to obtain the two rows above. Unit Taylor remainders start at p^(2w); at the next pole the valuation of the density quadratic remainder is at least 2w−3, enough for w≥3. Linear terms from hidden digits vanish at the rebased target width.

If a,b are the flux-contrast corrections, the full step-8 correction is p^(w−1) times:

    density  (b−2a, a−2b, a+b)
    momentum (−b, a, b−a).

The two rows are independent (the minor on the two density columns is nonzero mod 11). The output map on their contrasts has trivial kernel. Exhaustive 11^4 hidden-digit variations give 121 distinct pairs, despite matching every direct mod-P input, both current pressure contrasts mod P, and even the step-7 direct state mod P. All predicted contrasts and step-8 fields agreed; the separate width 3–12 sample added 5,760 field checks. Two base-11 digits suffice and are necessary on this observation fiber. Current width-w flux or mock-theta packetization alone cannot create them.

## The next pole exposes genuinely deeper information

From the same step-6 state, perturb d₀ by p^(w+1) and d₂ by −p^(w+1), keeping all momenta. At width five, the two states agree on the **entire** one-extra-level source frame and therefore also on both predictive digits above. Their step-8 outputs still agree mod p^w, but their step-18 outputs differ mod p^w after crossing the step-17 pole. This is a finite, stronger counterexample to recycling just those first two forecasts as a recurrent chart.

In the checked widths 3–12, conditioned on the entire step-6 source frame mod p^(w+1), the next deeper plane-contrast response took one dimension: for a perturbation p^(w+1)δ, the step-18 top-digit correction was

    (δd₀+7δd₁+8δJ₀+8δJ₁) · (3,0,4,4,4,7) mod 11

in interleaved density/momentum order. The replay computes the basis columns independently, checks linearity on 121 selected inputs at width five, and checks another 5,760 field values across widths 3–12. This is a finite certificate conditional on that intermediate source frame, not a proof that three sparse reads suffice for both poles without the intervening information. A recurrent chart still needs an authentic producer or a different observation with a proved separation property.
