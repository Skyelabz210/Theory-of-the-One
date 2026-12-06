# Fixed-width pressure through recurring prime-29 poles

This is a fluid-side use of the [one-digit depth clock](../../prime-observables/depth-clock/README.md). It runs the exact grouped three-plane fluid, starting with the same physical seed d=(2,−1,−1), J=0, b=10,000. The pressure law is unchanged; only the carried residue coordinates change. The construction concerns the reflection-invariant grouped fixture, not the original nonsymmetric step-2063 input, a spatial-mesh limit, or continuum Navier–Stokes.

## Preserve the extra density digit without demanding an extra amplitude digit

Write the scaled fields as d=(2x,−x,−x), J=(0,j,−j). At a simple paired pole the side density R=b_e−x has v_p(R)=1, j is a unit, and the exact update is

    g = j²/(2*(R/p)),
    x_plus = p*(x−j)/2 + g,
    j_plus = p*(x−j)/2 − g.

The center flux is identically zero. The two side fluxes are equal. The new amplitude a=x_plus is a unit, and the exact sum S=x_plus+j_plus=p*(x−j) is a p-multiple. To read W output digits, carry a modulo p^W and normalized state (X,J)=(x/a,j/a) modulo p^(W+1). Right after the pole initialize

    X=1, J=−1+S/a, lambda=b_(e+1)/a.

The extra normalized digit is authentic: S and the new background are both p-multiples, so multiplying their cleared unit parts by the inverse of a modulo p^W determines their full products modulo p^(W+1). This is exact quotient transport, not a reconstruction of x or j.

Between poles, hold a and lambda and update X,J by the original reflection recurrence over p^(W+1). The side density is a*(lambda−X). Where its unit is needed at the next simple pole, compute (lambda−X)/p at W digits, then take its inverse at W digits. Thus g=a*J²/[2*((lambda−X)/p)] is exact at the requested width. The new difference x−j uses only a,X,J at W digits; multiplying by p reconstructs the next S residue with the extra digit. Induction reinitializes the same fixed-width chart at every simple pole. No high-precision referee state enters the producer. Before the first pole, the symmetric raw chart at W+1 supplies the first simple division.

For this prime-29 seed the depth law proves all poles are simple, so the **lane widths do not have to grow** as poles accumulate. This is not a bound on total bits (a separate scale tag still advances) or a speed claim. The normalized evaluator uses W+1-digit coordinate and background registers and a W-digit amplitude register, plus arithmetic scratch.

## Executable comparison and failure controls

Run `node replay.cjs`. Two producers at target widths **6 and 32** independently complete **1,500 exact steps**, passing **150 poles each**. The separate conservative four-coordinate modular reference starts at width 200 and spends 150 digits. It checks 12,008 output coordinates, 3,002 scale reads, and 3,000 pressure fluxes with no discrepancy. Candidate widths were constant and no fractions, rounding, or source replay were used.

- **Prime 11 / deeper pole:** the small local reflected seed e=2, x=−33, j=1 enters with a simple pole and refuses input 3 when the next pole is deeper. The program does not pass a depth-two denominator to the simple chart.
- **One-short at prime 29:** at output width 6 the local states with x=−29 versus x=−29−29^6, j=1 and e=7, give identical six-digit fields and both have simple poles. Their fluxes are 297411661 and 584567747 modulo 29^6, agreeing in five digits but not six. The timing and depth tag alone do not provide the missing digit; the normalized chart preserves it.

Next fluid question: design a guarded chart for depth changes, then test actual paired and isolated pole sequences in the nonsymmetric pulse. Passing the symmetric prime-29 case does not repair step 2063.
