# All-time real envelope and the cost of not rounding to zero

Source: [exact grouped pressure and dyadic nonvanishing proof](../dyadic-live/README.md), plus [contrast-first pressure](../projective-contrast/README.md), pinned at `12c3f59e6eb2067f534c0c0a3321cedb2d32693e`. Run `node replay.cjs`. The replay checks the rational constants, linear basis, and independent reduced-rational steps 0–5. The statements for all later steps follow from the inequalities below, not from a long scalar replay. This is a classical proof with exact tests, not a Lean build.

## A positive small-data basin on three planes

Use real or rational balanced triples (d,J) at background b>0, with each triple summing to zero and m=||(d,J)||∞. Let S be the previous-plane shift, C=S−S⁻¹ and Δ=S+S⁻¹−2I. On zero-sum triples C²=−3I. The grouped dynamics T=L+N are

    L(d,J)=(d/2+CJ/2, −J/2+Cd/6)
    N(d,J)=(Δg,Cg),  g_i=J_i²/[2(b+d_i)].

The shift identity gives L²=0; directly, ||L||∞≤3/2. At m<b, 0≤g_i≤m²/[2(b−m)] so ||N||≤m²/(b−m); use |Δg|≤2 max g and |Cg|≤max g. Let a=38/25. If m≤b/100, then

    ||Tx||≤(3/2+1/99)m < a m,
    ||T²x||≤[(3/2)/(b−m)+a²/(b−am)]m² < (4/b)m².

For the second inequality, expand T²=L·N(x)+N(Tx), and use the certified positive denominators. In units of b, the coefficient is bounded by (3/2)/(1−1/100)+a²/(1−a/100)<4, verified by exact rational comparisons. Because (4/b)m≤1/25, the even-time ball is invariant and the odd-time norm is bounded by a times the preceding even-time norm. The trajectories remain balanced by the streaming rule. In particular the density and all outgoing group populations are positive at every step: with ρ=b+d, the moving groups are ρ/6±J/2+J²/(2ρ)>0, and the stationary group is 2ρ/3−J²/ρ>0. These follow by inserting ρ≥(1−a/100)b and |J|≤(a/100)b; the replay checks both strict inequalities. The basin is one explicit sufficient domain, not a sharp stability radius.

## Named pulse: never exactly zero at any finite step, yet doubly exponential decay

Take b=10,000 and initial d=(1,−1,0), J=0. Its exact step-2 norm is 299999999/35999999910000 < 1/120000. With c=4/b=1/2500, this gives c·||x₂||<2^(−28). For n≥1 the two-step inequality now yields

    ||x_(2n)|| ≤ c⁻¹(c·||x₂||)^(2^(n−1))
              < 2^[12 − 28·2^(n−1)].
    ||x_(2n+1)|| ≤ (38/25) ||x_(2n)||.

The independently verified all-step dyadic invariant says that when scaled by 2^(t+3), the residues of the three density deviations are odd, odd, and 2 mod 4 at every t≥2. Thus all three deviations are nonzero at every finite t≥2. The real estimate and the dyadic certificate together distinguish an arbitrarily small signal from zero. Neither says that a finite residue chart reconstructs the full rational state.

## A representation lower bound without materializing the late fractions

If d_i=a_i/q_i is reduced and nonzero, q_i≥1/|d_i| because |a_i|≥1. Adding integer b does not change the reduced denominator. At even t=2n each *individual* density denominator therefore exceeds 2^[28·2^(n−1)−12]. At step 20 this is more than 14,324 bits, and at step 40 more than 14,680,052 bits. The stored computation evaluates these small exponents, not the enormous denominators or late rational states.

This establishes an intrinsic growth limit for canonical rational density materialization while the fixed dyadic (and ternary) projected charts remain meaningful. It does not prescribe a width for all exact representations, prove a recurrent prime-11 chart, claim computational speedup, or address a larger mesh or continuum model.
