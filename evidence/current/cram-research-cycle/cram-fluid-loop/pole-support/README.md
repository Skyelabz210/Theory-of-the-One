# Skip a named pressure pole, or carry two pressure slices

Source: original grouped three-plane pulse d=(1,−1,0), J=0, b=10,000. Run `node replay.cjs`. All runtime reads in this receipt are integers or residues with exact scale tags; no rounding, full rational materialization, or general Navier–Stokes claim.

## Exact support and a source-native six-digit read

Write the grouped map as x'=A x+G q and H=(D,−Δ) as in [two-step composition](../compose-targets/README.md). For k intervening linear steps,
    
    H A^k G = 2D(1−S⁻¹)(S^k−I).

This follows from A^k=((1,S^k−I),(0,S^k)) and D−Δ=2(1−S⁻¹). With three planes the polynomial is 0, 6(S²−S), or 6(I−S), for k congruent to 0, 1, or 2 modulo 3. Coalesce periodic taps before acquiring them. For two steps the middle source (the queried plane) is omitted and the entire last pressure slice cancels. A zero direct coefficient at longer horizons is not automatically a zero dependency through the next nonlinear pressure producer.

It is stronger on the physical balanced triple: the exact linear part L=((1/2,D/2),(D/6,−1/2)) satisfies L²=0 since D²=−3I on zero-sum triples. With g_i=J_i²/[2(b+d_i)] and G=(Δ,D)^T, H G=0, and H L G=−6D. Thus H(x_(t+2))=−6Dg_t with no linear source term.

At t=4 the evolved source has density valuations (0,1,0) and the requested physical read is H_1 at t=6. Only plane 0 and plane 2 are inverted; plane 1 is not opened. Result: 1,278,350 mod 11⁶ in the original scale. A different wider moving-population replay gives 14,061,850 mod 11⁷ after multiplying the target by 11 to match its scale tag. Five source digits are refused, and asking for plane 0 with the same unit-only policy correctly reaches the nonunit and refuses. The original integer seed produces all checked states. A prior positive small-data certificate covers this pulse.

## Four stored pressure contrasts evolve the whole balanced triple

Since L G=(Δ,−D)^T and L²=0, for t≥2 the exact state is

    d_t=Δ(g_(t−1)+g_(t−2)),    J_t=D(g_(t−1)−g_(t−2)).

Each pressure slice can be stored relative to plane 2. This is not just an export trick: iterate the local nonlinear pressure law on those fields and move the prior slice forward with the same exact scale tag. The mean of each old slice is unnecessary. On this balanced triple the two-pair representation is invertible over Q and Z_11: D and Δ invert on zero-sum triples, and 2 is a unit. The chart removes two fields compared with six redundant field coordinates; an optimally balanced ordinary field state already has four. No memory superiority relative to that optimal state is asserted.

From 76 seed digits, the recurrence matched 1,530 coordinates of a wider full moving-population replay at their retained widths, through step 256. It made 762 local nonlinear inversions from steps 2 through 255; 54 steps in that interval bumped the scale. At step 256 it retained ten digits at physical scale exponent 66. Continuing the same guarded recurrence without adding digits first refuses at step 295, with one digit left and scale exponent 75. This is a genuinely recurrent coordinate, but not an indefinitely fixed-precision chart. It has not yet generated a missing guard digit from the stored contrasts. Exact pole omission for a chosen output and internal pressure needed to advance all outputs remain separate.

As a longer-horizon warning, a controlled pressure edit of +2 at an initially uniform plane 1 has no direct lag-two entry in the plane-0 output at horizon three. Streaming it into the authentic next pressure law nevertheless changes that output by −2/1667 (7 mod 11) through the next slice. This edit is a dependency control, not a second solution with the same autonomous initial data. The strictly autonomous counterexample is in the preceding composition receipt.
