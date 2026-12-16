# Block products for exact reflected pressure

The [prefix-free jump](../reflected-prefix-free/README.md) needed 34,504 sampled positions for the first depth-12 query. This replay gives the same four exact absolute pressure digits, outgoing fields, and scale by evaluating **2,090 factors** instead, grouped into 1,078 strands. The one-time unit-phase products now need 44 factor evaluations rather than 2,662 positions. No new checkpoint is claimed. A factor evaluation can be more expensive than one sequential sample; this counts evaluations, not runtime or total memory.

## Derivation

Write p=11. Use the [prime return clock](../reflected-reserve/README.md) on y. Its iterate S_j=t^(p^j) moves y by a multiple of p^j, and at an argument displaced by h∈p^jℤₚ it obeys S_j(y+h)≡S_j(y)+h mod p^(j+2). Thus, on a progression indexed by repetitions of S_j, y has a constant first difference modulo p^(j+2).

For a positive-depth class r, the stride in the return index is p^(r−1). Split every partial range of class positions into strands by position modulo p²; one stride down a strand applies S_(r+1). After dividing the center orbit by p^(r−1), its successive unit readings are an arithmetic progression modulo p⁴ with increment divisible by p². All members of each strand have the same admit/skip tag since exact-depth filtering depends only on the position modulo p. For the two depth-zero classes, split by position modulo p instead: S₁ makes y an arithmetic progression modulo p³, hence p·y an arithmetic progression modulo p⁴ with increment divisible by p². Applying the one or two unit-denominator projective updates after that return point retains this property.

On an admitted strand, the factor F/(2·unit(D)) is a rational function with unit denominator of the corresponding coordinate. Its second and higher displacement terms vanish modulo p⁴ when that displacement is divisible by p². The factors therefore have the form a+iδ modulo p⁴ and δ²=0 there. A strand of k admitted positions contributes exactly
```
a^k · (1 + (δ/a) · k(k−1)/2) mod p⁴.
```
Obtain a and δ from the first two source-bound reads, or a alone for a singleton. A skipped strand contributes 1. This applies to suffixes as well as prefixes, and it leaves the existing complete-period factors and exact omit-depth count guard unchanged.

## Evidence

For both the 16- and 17-digit setups, the replay compares 70 group products to direct single-factor products on fixed spans, including ranges straddling period boundaries. It retains the nine separate streamed control checkpoints through input 50,000 and matches all nine previous indexed reads (including the exact class counts and multipliers for the unchanged 17-digit setup). At input 468,461,217,251, absolute pressure remains 8,304 modulo 14,641. No factor or digit comes from a referee; the omitted-depth negative control still refuses. Setup precision, phase compiler, and temporary coefficients are still charged. This is a four-digit scoped arithmetic theorem and replay on the named reflected fixture, not a Lean result or general fluid claim.

Run `node replay.cjs 17` and `node replay.cjs 16`. Compare the respective receipts.
