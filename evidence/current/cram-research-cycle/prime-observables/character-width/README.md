# PO-MINE-STRUCT: prime-width gains in the order-34 character readout

The same routing and characters as [Dirichlet-34](../../dirichlet-34/README.md) are used on the pinned draft baseline `d6fd08d38dd7875f965a2290b4725de9ae01723a`. The primary reading is `r=n mod 30030`, the sister is `s=n mod 17`, and `R=(r+8(15(s-r) mod 17)) mod 34`. Let `chi` be the quadratic character modulo 17 and `psi(n)=chi(n)` for odd n, zero otherwise. The observable here is the finite weighted power `w(n)n^j mod p^K`, or its sum over independently bound sources. The reference computes the **same** observable directly from signed integers, not a different character or projection.

## The parity mask changes whether the dyadic bonus is usable

At j=2, p=2 and target width K=3, the existing order-34 route is enough for the **induced** character. For an odd n, writing n=2t+1 gives n²−1=4t(t+1), divisible by 8. For an even n the weight is zero. Hence `psi(n)n² = psi(n) mod 8`, with no extra 2-adic source digit. This works termwise for arbitrary independently chosen lifts of the routed classes; no cancellation between terms is assumed.

For the **primitive** character, even unit-under-17 sources are not masked. Sources 18 and 510528 have the same entire primary reading and mod-17 sister, but their primitive weighted squares are 4 and 0 mod 8. Thus the classical odd-square bonus cannot simply be assigned to all sources. At K=4 the induced square needs an authentic mod-8 read for odd n: n and n+8h have squares congruent mod 16, while 1 and 1021021 share the entire primary, mod-17 and mod-4 reads but yield 1 and 9 mod 16.

## An odd-prime exponent bonus, with separate degree control

For p=17 and j=34, a unit read modulo 17^(K−1) suffices for K≥2: the coefficient of the linear increment is divisible by 17 and the higher increments start at depth 2(K−1)≥K. The character is unchanged on that fiber, and any nonunit mod 17 already has zero weight. For the induced character the parity still comes separately from the existing route. Thus raising a source unit to exponent 34 saves one 17-adic digit versus the full-width reference. If a smaller depth is available, vary one unmasked term while holding all others fixed; for K≥3 the unit pair `1, 1+2*17^(K−2)` has difference of powers of valuation exactly K−1 by the unit-power valuation theorem. An unrelated retained primary frame does not remove that ambiguity: at K=4, the witnesses 1 and 8678671 agree on the entire original primary, sister and mod-289 read but give weighted 34th-power outputs 1 and 78609 mod 83521. At degree two the same pair gives 1 and 4625 mod 4913, so a square does **not** get the 17-adic bonus.

## Reproducibility and scope

`node replay.cjs` checks 177,276 signed inputs over complete relevant periods, the separating pairs, and the original canonical second moments (136 and −272). That canonical moment uses known labels; the width result concerns authentic routed lifts or independent source observations, not a speedup for summing a fixed known table. No scalar winding is reconstructed. The residue bounds do not by themselves establish a saving for the Bernoulli mixture or post-normalization of a Dirichlet special value, and say nothing about zeros or primes in progressions.
