# Fixed normalized precision at reflected prime-11 pressure poles

On the [same reflected seed and exact equation](../reflected-deep/README.md), both original profiles pass the previous output refusals 765 and 1062 and continue through output **2400** without a refusal. They pass 799 poles apiece: 726 depth one, 66 depth two, 6 depth three and 1 depth four (input 1556). Their amplitude widths finish at 28 and 44, while the normalized widths remain 32 and 48. There is no rounding, prefix replay, or feedback from the independent reference. The two runs check 4,800 side pressures, 4,800 bump tags, 4,802 scale reads and 19,208 field coordinates against the wider four-coordinate recurrence, at the full declared carried amplitude widths, not just the requests of 6 and 12 digits. The exact balances and positivity follow from the unchanged reflected dynamics and [small-data result](../../prime-observables/prime-orbits/README.md). Run `node replay.cjs` and compare `receipt.json`.

## Why a reserve persists

Keep amplitude a at w digits, X=x/a and J=j/a at k digits, with k equal to the fixed cap. Set λ=b_e/a for b_e=10000·11^e. At a pole let r=v₁₁(λ−X)>0 and B=11^r. The side momentum J is a unit. Define

    F = B(X−J)/2 + J²/[2((λ−X)/B)].
    a' = aF,  X' = 1,  J'+1 = B(X−J)/F,  λ' = Bλ/F.

These are the exact collision and sum identities from the previous chart with the common factor a canceled *before* the normalized read. F is a unit and known to k−r digits; the leading B in each normalized reset restores the full k digits. Thus output pressure and amplitude are determined at w'=min(w,k−r), while the normalized chart holds k fixed. At unit steps no width is lost. From startup, w=k−max(depth seen) rather than paying every rise in depth. For a local perturbation of the source by one multiple of 11^k in the density, division at depth r cannot generally deliver beyond k−r (see the prior same-packet alias). The reserve is a different authentic packet, not a way to recover the digit from the old packet.

The replay does not store λ: e is the sum of bump depths, so e+w≥k and b_e/a mod 11^k is determined directly by a mod 11^(max(0,k−e)), giving zero when e≥k. This same omission is available to the previous graded chart by its invariant k≤w+e. Both fit the same three-slot peak bound of 3k residue digits (each slot at most k), excluding public scale/counters and temporary work; the new chart may use more significant digits *at a given late step*. This is not an end-to-end memory or speed benchmark, nor a result for the original nonsymmetric 2063 path.

## Why even this reserve has a limit

From the first paired pole onward the normalized momentum j is a unit, and u=x/j and v=b_e/j obey

    u' = [(u−1)(v−u)+1] / [(u−1)(v−u)−1].

This comes from canceling the exact common factors in the ratio of the two reflected output equations; it does not divide by the nonunit density. At input 5 the first paired pole has depth 2, u≡6 and v≡6 mod11; its reset takes u to −1 and makes v≡0. From input 6 the three consecutive residues of u are −1,1/3,0 modulo 11, all with unit denominators. Every subsequent pole update has unit momentum because its pressure term is a unit, and the two unit-density steps preserve unit momentum (their ratio denominator is a unit). This proves recurrence of the mod-11 pole and e→∞. For every fixed m, once e≥m we have v=0 mod 11^m. The projective law is then φ(u)=(u²−u−1)/(u²−u+1) at that precision.

Set T=φ³ on 11ℤ₁₁. Its expansion at zero has integral coefficients (the three denominators along the orbit are units); T(0)=−11/7 and T'(0)=−72/49≡1 mod11. Thus t(y)=T(11y)/11=y+c+11G(y), c=−1/7, and G mod11 has degree at most two. The translation t mod11 visits all residues. Summing G on one cycle gives zero mod11, as does the sum of G'; consequently S₁=t^11 satisfies S₁(y)≡y+11c and S₁'(y)≡1 mod121. For S_n=t^(11^n), the derivative stays 1 mod121 by composition, and Taylor coefficients of order ≥2 are multiples of 11 since S_n is the identity coefficientwise mod11. For h divisible by 11^n this gives S_n(y+h)≡S_n(y)+h mod11^(n+2). Induction by eleven successive increments yields S_n(y)−y≡11^n c mod11^(n+1) at every y, so t has one full cycle at every residue level. The independent homogeneous replay checks return sizes 1, 11, 121, 1331 and 14641 over u mod 11^m for m=1,…,5.

Once e≥m there is exactly one paired pole of depth *at least* m every 3·11^(m−1) input steps. This is an eventual clock at each specified m, not a claim about its earliest occurrence. In particular actual depths are unbounded; this fixed k and any positive output width eventually refuse, even though no shallow repeat spends more amplitude. That is a limitation of this chart, not a no-go for every CRAM representation. None of this restarts general Navier–Stokes or establishes a continuum result.
