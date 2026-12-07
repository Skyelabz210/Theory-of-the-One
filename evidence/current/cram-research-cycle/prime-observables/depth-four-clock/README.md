# Third lift: the prime-11 depth-four clock

Same exact reflected three-plane source as the [second lift](../depth-three-clock/README.md). Keep H=(b_e−x)/(11j) modulo 1331. Acquire the side density mod 14641 and unit momentum mod 1331. H=0 exactly when the side pole depth is at least four.

When the incoming scale exponent e≥3, the physical background ratio v=b_e/j contributes a multiple of 11^4 to (u−1)(v−u) because v−u=11H. Thus the first pole map agrees with the homogeneous map mod 11^4. Its positive bump leaves e′≥4, making the following two unit updates homogeneous at this order as well. The denominators along 0→−1→1/3→0 stay units. Consequently the same three-fold rational substitution used at the previous lift applies mod 11^4, followed by exact division of its output by 11 and sign reversal. Its degree-three Taylor jet gives

    F(H) = 1141 + 243 H − 11 H² + 968 H³ (mod 1331).

Evaluating the analytic jet at H=0,1,2,3 suffices because the interpolation Vandermonde determinant is a unit mod 11. The included exact finite proof also checks this polynomial and compatibility with the previous lift for every one of the 1331 phases. At all phases F^121(H)=H+968 (mod 1331). Together with the single 121-cycle below and v11(968)=2, this gives one 1331-cycle.

The exact conservative prefix authenticates entry H=1072 at input 11, e=3; inputs 5 and 8 have smaller scales and depths 2 and 1. Enumerating the proved cycle gives the first depth-at-least-four input **1556**, then every **3993** inputs, exactly. An independent four-coordinate modular evaluator checked 529 returns through 1600, with first qualifying input 1556. Higher-width oracle values are comparisons, never used to advance the projected clock.

The two one-short local controls distinguish depths four versus three. Keep momentum fixed and hide one density digit to obtain H=289 versus 410 with identical raw density lane mod 1331. Or keep density fixed and hide one momentum digit to obtain H=289 versus 1257 with identical unit momentum lane mod121. Current depths are all one. The named controls are positive after undoing their public scale. This is a rectangular local source-packet result, not an all-time pressure or full-state capacity claim.

Run `node replay.cjs`. This is a classical proof plus exact finite replay; it is not a Lean build or general statement for larger depths.
