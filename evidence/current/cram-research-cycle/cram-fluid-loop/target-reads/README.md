# Choose the readout before paying for pressure

Pinned [limb source](../limb-source/README.md), [prime-11 observability](../eleven-observability/README.md), and [eight-plane reference](../periodic-row/README.md), revision `fb31c7de5c371fa398b6a47c230b82f0f9493d2f`. Run `node replay.cjs`. The identities are classical and the controls exact; no Lean build or timing claim.

## A local next-state target with no pressure solve at all

Write the one-step grouped update on any periodic row as d'=d+(S−I)J+Δq and J'=SJ+Dq, with D=S−S⁻¹ and Δ=S+S⁻¹−2I. The flux q here includes all terms in the negative moving group and can be arbitrary. Multiplying the first equation by D and subtracting Δ times the second gives

    D d' − Δ J' = D d + Δ J.

The unknown flux cancels since D and Δ commute, and D(S−I)−ΔS=Δ. An authentic current stencil reading needs neither pressure reciprocals nor an extra residue digit, even at a nonunit pole. Keep the original physical scale for that target. If comparing with a separately rebased output, multiply by its exact scale ratio only at the comparison boundary. The replay uses arbitrary signed fluxes on four row sizes and checks 7,552 local coordinates, including known scale bumps. An independent specialist checked 150,144 such equalities across lengths 3–48.

There is a complete one-step linear criterion: ⟨a,d'⟩+⟨b,J'⟩ ignores arbitrary pressure iff Δa−Db=0. Necessity follows by choosing q in each coordinate separately, and sufficiency by the same pairing. Over Q, or a field of odd characteristic not dividing the row length, Δ has only the constant kernel and is invertible on the zero-sum subspace. Under those hypotheses the family is spanned by total d, total J, and linear combinations of the local outputs Dd'−ΔJ'. Indeed, for zero-sum a,b choose c with −Δc=b and use the kernel condition to infer a=−Dc on that subspace. The criterion itself remains valid over any ring; the dimension statement does not. For an even row, alternating momentum is the structural special case D=0, Δ=−4 on that mode, so its sign-flip readout is direct from the initial alternating sum, with no pressure computation. The paired local readouts in general do not close over time: the opposite-sign combination can see pressure on its next update.

### Named mod-11 checks

At physical step 4 the pressure pole is on plane 1 (zero-indexed). Its own next momentum is J₀+q₀−q₂, so the bad reciprocal is not on the source path. At the old scale the exact six-digit read is 1,766,240 mod 11^6; the wider modular reference confirms it after adjusting scale. At step 7 the three individual next momenta each have 11 possible readings under the 121 balanced hidden-density perturbations, but the local pressure-blind combination has one. This is an actual target distinction, not a reinterpretation of a full collision.

## A late nonlinear target is smaller output, not automatically cheaper work

For comparison the replay starts from each original exact seed and asks for one normalized nonlinear flux contrast g₀−g_(N−1) at six digits, with the pressure bump at that collision included in its scale. A memoized expression evaluator makes only source-bound modular queries. Valuations are charged and sourced online: no prefilled itinerary. Compare with the same cache warmed by six-digit field outputs at every step, and an independent uniform guarded modular reference. Counts below are state and pressure cache fills/upgrades including guard work, not timing or best-possible complexity.

| Fixture, final physical step | Local target mod 11^6 | Target-only state / pressure fills | Warm state / pressure fills | Peak digits (both modes) |
|---|---:|---:|---:|---:|
| Three-plane pulse, 256 | 258316 | 58,946 / 29,511 | 51,099 / 25,574 | 72 |
| Eight-plane cold, 64 | 1083465 | 13,413 / 6,762 | 8,624 / 4,372 | 21 |
| Eight-plane alternating, 64 | 403620 | 10,615 / 5,361 | 5,976 / 3,046 | 19 |

The exact target matches in all three cases, as do the warm fields, density valuations and scale tags against the independent forward reference. Target-only incurs more cache work here because guard-first discovery and subsequent wider requests re-enter earlier nodes. This negative result is specific to the tested query order. The earlier bound of 33 extra export digits is an independent high-depth observation result for a different target family; it is not a runtime comparator for this six-digit test. The independent t249 test of scaled full moving-group q₁−q₀ (not the same target as g₀−g_(N−1)) found the same workload reversal. No fractions were expanded and no arithmetic was rounded.

Next: compose targets only where the pressure kernel supports it, rather than assume the one-step identity closes the state. Keep the exact source and verified pressure-sensitive counterexample as controls. No general continuum result or Navier–Stokes restart.
