# Two minimal source reads for the bounded pressure horizon

Pinned [composed tangent and remainder proof](../recurrent-precision/README.md) at `356e5f183a3f6f3fbe27fc639c73632e19a983a7`. Run `node replay.cjs`. Independent Smith elimination, direct row-divisibility certificate, and nonlinear exact replay. This is classical proof plus deterministic integer replay, not a Lean build.

## Exact source equivalence, not just a maximum width

The state at physical step 6 is scaled by 11 and has four independent zero-sum coordinates (d₀,d₁,J₀,J₁). Fix the pinned neighborhood in which the source state agrees mod 11^w with the named trajectory, with w≥132. The preceding remainder proof ensures the requested normalized state readouts at every time through step 256 equal their linear perturbation from the pinned reference modulo 11^w. In particular, to compare two states in this neighborhood, subtract the two expansions; the nonlinear errors vanish in the target read.

Let x change by 11^wδ. Align each tangent map to the common clearing factor 11^65. The observation kernel in δ is exactly the set of vectors taken to zero mod 11^65 by the corresponding cleared matrix. Compute the four Smith pivot valuations of the terminal 4×4 matrix and of the stack of 1,000 rows for all 250 transitions:

| Observation | Pivot valuations | Required extra depths |
|---|---|---|
| Step 256 only | 33, 64, 98, 181 | 32, 1, 0, 0 |
| Every step 7–256 | 33, 64, 65, 66 | 32, 1, 0, 0 |

Elimination runs modulo 11^230 with sufficient authentic unit precision from the pinned seed, dividing only compatible multiples of the current pivot. Both kernels have index 11^33, and the stacked kernel is contained in the terminal kernel, so they coincide. Thus **33 extra base-11 digits**, in an optimal source encoding, are necessary and sufficient to resolve the whole bounded trajectory in this neighborhood. Uniform extension by 32 on each of the four coordinates supplies 128 extra digits instead. This is an information count, not a measured speedup.

## Two explicit source forms

    G₀ = d₀ + 670166642972700241947548410522682·d₁
            + 1470177987202574982309434663931414·J₀
            + 985094022608473299592479477960207·J₁
    G₁ = d₁ + 8·J₀ + 4·J₁

Ask for authentic G₀ mod 11^(w+32) and G₁ mod 11^(w+1). Subtract each form's reading on any balanced representative of the known width-w state, and normalize each compatible gap by dividing by 11^w. The two corrections have widths 32 and 1. The coefficients of G₀ are characterized modulo 11^32 on the difference coordinate. The four-coordinate change (G₀,G₁,J₀,J₁) has determinant one. In that basis, the aligned stack columns are divisible by 11^33, 11^64, 11^65, 11^65, respectively. The replay checks all 4,000 divisibilities directly. Thus the listed forms give a sublattice inside the observation kernel, and equality of index proves they are sufficient and minimal together. No dependence on an implementation's choice of Smith basis.

## Actual acquisition and negative controls

Using the **original integer pulse as source**, the replay advances only modular values to step 6. At initialization momentum is authentically zero, so it does not perform a density inversion at that step. It then uses guarded, exact residue transitions and verifies the result against a separately seeded chart from the reduced rational prefix. It tracks the state internally on a sufficiently wide modular chart, not on inflated scalar fractions. This gives an authentic bounded producer for both source forms and demonstrates a narrow *export*, not a claim that producing the forms internally costs only 33 digits.

At target widths 132, 134, and 144, a representative built from only the ordinary observations plus the two authentic correction reads matches the independent modular reference at every step through 256: 3,012 independent output coordinates. Holding G₁ fixed but omitting the top G₀ digit first changes an output at step 247. Holding G₀ fixed but omitting the G₁ digit changes one already at step 8. Both omissions change step 256. Neither comparison rounds arithmetic. A reversible packet may carry the two tagged values; it does not generate them.

This resolves the bounded acquisition question. It does not eliminate wider internal observations for this producer, give a fixed-memory repeated-pole recurrence, apply at lower widths, or address another mesh or the continuum. The projective recurrent-chart ticket stays open.
