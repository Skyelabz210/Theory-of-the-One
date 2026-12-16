# Prime return classes carry absolute fluid pressure across long gaps

This is an exact **checkpoint jump**, not a streamed replay or a continuum claim. It uses the reflected three-plane seed `d=(2,−1,−1), J=0, b=10000`. All pressure and field numbers below are residues of the same scaled variables as in the [streamed chart](../reflected-depth8/README.md), modulo 11⁴=14,641.

| Input | Actual depth | Density unit | Incoming j | Absolute pressure | Outgoing j |
|---:|---:|---:|---:|---:|---:|
| 416828 | 6 | 11098 | 6959 | 6679 | 7962 |
| 3798899 | 7 | 14226 | 5299 | 12853 | 1788 |
| 9113582 | 8 | 13259 | 8949 | 108 | 14533 |
| 301421147 | 9 | 1139 | 2492 | 13151 | 1490 |
| 301421148 | 0 | 1 | 1490 | 745 | 12406 |
| 1587574433 | 11 | 8840 | 11771 | 3304 | 11337 |
| 1587574434 | 0 | 1 | 11337 | 12989 | 4956 |

The realization of depth ≥10 skips directly to depth 11 at input 1,587,574,433. There are zero exact depth-ten inputs before that point. The previously predicted density units at depth 9 and 11 now feed **absolute pressure**, not just the normalized projective phase. We also compute the transition after each, including the full reflected outgoing fields and the scale exponent in the receipt.

## Classical derivation

After exact setup at input 47, `v=0 mod 11^16` persists. The normalized projective orbit is `u→ϕ(u)=(u²−u−1)/(u²−u+1)` at that precision. On the phase `u=0 mod 11`, write `u=11y`, and let the three-step return map on y be t. The [return-clock proof](../reflected-depth7/README.md) gives a full cycle modulo 11^k for t: the coefficientwise iterate-lifting proof uses `t^11^k(y)=y+11^k V_k(y)`, with the same nonzero constant translation mod 11. The other two phases have unit density. Their collision factors need u only modulo 11⁴, so each is periodic in the return index with period 11³.

For exact depth r≥1, the source-bound return index n belongs to a single class `n=n_r+11^(r−1)ℓ`. A sample in that class is admitted only if it has exact depth r; when its normalized density unit is divisible by 11 it is a deeper sample, handled by a different class. By the clock period at y modulus 11^(r+3), the resulting factor-or-skip pattern has period 11⁴ in ℓ. The width bound holds for all included r≤11 here. For every r≥1 the complete-period multiplier is exactly −1: the full cycle visits each unit w=D/11^r once, and the map w↦−(11^(2r)w+11^r+w^(-1))/2 permutes units. It is bijective modulo 11, and its derivative is a unit, yielding unique lifts digit by digit. Inverse pairing leaves only ±1, so the product is −1. All eleven replay products agree. In both unit and pole phases use the same exact relation:
    
    D = v−u, F = (u−1)D−1,
    j_{t+1} = j_t · F / (2 · unit(D)) mod 11⁴.

Every admitted multiplier is a unit. For each class multiply the product of one period raised to the number of complete periods, then the remaining prefix. Multiplication is commutative; classes can be multiplied without reconstructing the time-ordered list of collisions. The guard sums admitted counts across classes and requires exactly one per input from the setup to the target, so unsupported deeper reads cannot silently drop out. Weighting the same counts by r yields the exact accumulated scale. The pressure read then uses the incoming j and the authenticated local unit, without a wider referee feeding either.

## Checks and cost

`node replay.cjs` compiles 163,713 periodic entries (two unit phases of 1,331 each, and eleven classes of 14,641 each), plus a 14,641-slot unit inverse lookup. The implementation retains 163,726 product-prefix slots and 163,726 count-prefix slots across the thirteen periods, the temporary composition ladder, and a separate 16-digit source setup, rather than claiming constant total memory. The jumper is exact and does not replay the intervening trajectory. The independent cap-13 streamed comparator runs only as a control through input 50,000 (nine checkpoints), not as part of the jump. At the three distant checkpoints within the streamed scope (first depths 6, 7, 8), output pressure and fields agree with the existing exact matching traces. The seven target results also agree across the 15- and 16-digit setups. Neither the distant checkpoints nor the period compression establish a result on the nonsymmetric fixture or a Lean theorem.
