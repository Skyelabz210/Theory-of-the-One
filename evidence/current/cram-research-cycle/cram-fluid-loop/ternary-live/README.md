# Exact ternary potential and guarded odd-prime charts

Source: [dyadic nonlinear pressure fixture](../dyadic-live/README.md) at `b00793faa076e8475fffad2b2602300f65cd5ab4`; [Dresden decoder and compatible division](../dresden-carrier/README.md). Run `node replay.cjs`. Classical proof plus a separately implemented integer replay, not a Lean build. All results concern the exact, unrounded three-plane pulse d=(1,−1,0), J=0 at background 10,000. The recurrence can be taken over rational or p-integral values wherever it is defined; no claim of general long-time physical positivity.

## Ternary: pay once for the missing digit

Multiply density deviation d and momentum J at time 2 and later by 27, so the background B is 270,000. Let S be the previous-plane cyclic shift. On triples with sum zero, I+S+S²=0. Write d=(S−I)h, with sum h=0. The unique rational seed is h₀=(d₁−d₀)/3, h₁=h₀−d₁, h₂=h₀+d₀. At step 2 these are 3-integral. From d mod 3^(k+1), the compatible difference divided by 3 reads h mod 3^k. The replay produces the seed from the independently reduced exact prefix; the evolving chart sees only the resulting authentic readings, not the rational source.

For gᵢ=Jᵢ²/[2(B+dᵢ)], the grouped update becomes

    h' = [h+(I+S⁻¹)J]/2 + (I−S⁻¹)g
    J' = [−J+S²h]/2 + (S−S⁻¹)g.

Indeed Δ=S+S⁻¹−2I acts as −3I on zero-sum vectors. Also (S−S⁻¹)(S−I)=2S²−S−I=3S² there, and (S−I)(I−S⁻¹)=Δ. Substitute in the original streaming recurrence; applying S−I to h' gives exactly d'. Both sums stay zero.

Modulo 3 the pair of triples evolves in the following cycle:

    h=(1,0,2), J=(0,1,2)
    h=(2,0,1), J=(0,0,0)
    h=(1,0,2), J=(0,2,1)
    back to the first.

The density deviations mod 3 are all 1, all 2 and all 1, respectively. Thus B+dᵢ is a unit at every step of the projected chart. This proves that no new ternary digit is required at any later step for any fixed mod 3^k, and each physical density has reduced denominator exponent 3 forever after step 2. The mock-theta f packet actually carries h,J and is decoded before each update. Replay: 2,056 state checks at widths 1–8 with 144 coordinate comparisons to direct exact rational steps 2–4. Constant term 1 suffices for the packet inverse.

**Necessity control.** Adding (1,1,−2) to h leaves (d,J) mod 3 unchanged: the induced d change is (−3,0,3). The next J reads (2,2,2) instead of (0,0,0). Hence the direct readings cannot determine that target on the zero-sum domain. The source-bound seed digit separates them; it is not supplied by f. This does not assert that both states occur on this one pulse trajectory.

## Further prime charts

For p≠2,3, scale a pressure state by F=p^e and write each scaled density as B+d. With v_p(B+d)=1 and unit J at a pole, a source reading with one spare digit gives the unit (B+d)/p by exact compatible division. Scale the output by p, advancing the physical tag to pF. At the pole the nonlinear term becomes J²/[2((B+d)/p)]; all other sites use the old update times p. The extra digit is committed only at that event. Afterward the normalized modulo-p cycle proves that no later poles occur in that chart. A finite starting chart with spare digit loses one digit; an authentic pre-event source sister is required if the consumer insists on maintaining its original width.

- Mod 17: a pole at physical step 7, plane 2; 80-state unit cycle starting step 10.
- Mod 19: a pole at physical step 17, plane 1; 90-state unit cycle starting step 18.
- Once seeded from the exact prefix, mod 5, 7 and 13 have unit cycles of length 4, 12 and 60 respectively, at fixed scale exponents 4, 1 and 1. Mod 5 takes one transition after its step-2 seed to reach the cycle.

Nested widths 5 and 8 agreed through 256 transitions in all five runs, including after any rebase, and prefix checks used an independent rational oracle. This does not identify a full rational state; the earlier same-mass alias still applies.

## Prime 11: scale and observation width are different

At physical step 7 the density valuations across planes are (1,2,1), while momentum valuations are (0,1,0). The pressure term at the middle plane is integral after cancelling J²; the outer planes still require a one-power scale increase. A conservative rule multiplying by the maximal density valuation spends two powers of scale and loses useful structure. Instead let rᵢ=v_p(ρᵢ), sᵢ=v_p(Jᵢ), and choose β=max(0,max(rᵢ−2sᵢ)). For input known modulo p^w with observable rᵢ, rewrite the scaled nonlinear term as p^(β+2sᵢ−rᵢ) times the quotient of squared momentum unit and twice the density unit. Knowing those units to w−sᵢ and w−rᵢ gives a safe output width at least w−max(0,max rᵢ,max(2(rᵢ−sᵢ)−β)). This follows by bounding the separate unit perturbations; zero momentum residue can be treated as valuation at least w for this precision. At step 7 the physical scale exponent increases by one but this safe width allowance drops by two. A 16-digit and 22-digit cancellation-aware replay from step 4 agree on the recorded event prefixes and stop on unresolved density digits at steps 65 and 83. These are guards of this representation, not a proof that every possible 11-adic chart runs out of digits.
