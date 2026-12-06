# Lossless packed shape passes output 2076

Both **nonsymmetric** three-plane profiles certify through output **2108** and first refuse **2109**, after 440 poles. Both full pressure contrasts and all fields are preserved at the requested 6 or 144 base-11 digits. The [previous producer](../step-2063-source-digit-trade/README.md) stopped first at 2076. This chart acquires four more authentic initial digits of d0 than that one, with d1=-1 and J=0 known structurally. The per-center width is fixed at 257 or 395 from startup, not increased at a pole. No rounding, rewind, whole fractions or reference feedback.

## Lossless codec and cost

The [pinned column reduction](../../prime-observables/bundle/chart.py) chooses a remaining entry of minimum valuation and normalizes it to a pure power of 11. Subtracting its column clears that pivot row in subsequent columns, preserving earlier zero rows. All residual entries retain at least the current valuation, so pivot valuations are nondecreasing. These invariants also hold on the initial axes.

In a four-row shape, column j has its j earlier zeros and its own known pivot; it has at most 3−j other entries. Store six padded entries of three digits and a three-digit metadata code for the completed pivot-row permutation (24 choices) and padded nondecreasing pivot depths (15 choices over {0,1,2}). Rank is an existing public tag. The resulting 21 shape digits replace 48 without weakening the enclosure. The replay encodes/decodes the entire payload through its byte representation and checks every component before each of 2109 attempted transitions per profile.

Keep four center and two contrast slots at full cap. Counts are now 1563 and 2391 base-11 payload digits (676 and 1034 packed bytes), versus 1566 and 2394 (678 and 1036) previously. Rank and other public tags, allocation overhead and temporary work are excluded. This is an actual pack/unpack test and a payload comparison, not a process memory or speed benchmark.

## Verification and new first refusal

Run `node replay.cjs` and compare `receipt.json`. The independent direct modular recurrence checks four balanced coordinates, both pressure contrasts, scale and bump: 16,864 comparisons per profile, including the previous 2050, 2053, 2063 and 2076 checkpoints. At input 2108 the next collision is a simple plane-1 pole at input scale 512. A first-generator displacement in the same carried enclosure changes the last requested digits of (d0,d1,J0,J1,g0−g2,g1−g2) by (1,9,10,0,0,1); lower digits and the valuation itinerary agree. The second stored generator gives zero in this control.

The separate `node source-alias.cjs` replay starts from two positive balanced sources, with d0 differing by 11^cap/(1+11^850) and the compensating change in d2. At caps 256/394, the sources share the capped readings and velocity initialization but differ at output 2096 by (6,6,6,5,5,5) in the last requested digit; they have the same valuation itinerary. At caps 257/395 the analogous alias separates output 2109 by (5,1,6,0,0,5). Thus old source prefixes cannot be made sufficient merely by repacking them on this admitted family. This is not a result for distinct exact continuations of the same seed. See `source-alias.json` for the receipts. The bounded result does not establish all-time dynamics or resolve continuum Navier–Stokes.
