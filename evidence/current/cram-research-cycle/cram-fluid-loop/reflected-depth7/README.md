# Seven-digit live fluid chart reaches the first depth-eight pole

The reflected chart now matches **four exact base-11 digits of absolute pressure and the outgoing fields through output 9,113,582** on the same named seed. The previous chart stopped at output 416,829; this chart passes that depth-six collision and the first depth-seven collision at output 3,798,900. Its first actual refusal is output **9,113,583** (depth eight on input 9,113,582). A separate cap-13 amplitude reference checked every admitted collision, with no feedback into the producer.

The live chart is unchanged: seven digits for u=x/j and v=b/j and four digits for j. As before, v becomes zero at working precision after bootstrap. Only the compiled phase record gained precision. No prefix replay at a pole, physical fraction reconstruction or rounding.

| First input | Actual depth | Density unit modulo 11⁴ | Matched absolute pressure modulo 11⁴ |
|---:|---:|---:|---:|
| 416828 | 6 | 11098 | 6679 |
| 3798899 | 7 | 14226 | 12853 |

The 9,113,581 certified post-startup transitions include 2,282 deep reads: 2,075 depth four, 189 depth five, 17 depth six, one depth seven. At the new refusal the separate reference reads pressure 108 modulo 11⁴, but that is not supplied to the candidate.

## Why the same affine record shape works through depth seven

Use the [source-bound bootstrap and clock](../reflected-cocycle/README.md), now at projective modulus 11¹¹, complete at input 35, e=11. On the depth-at-least-four block put z=u/11⁴. Writing S=t^1331 and S(y)=y+11³V(y), the block map is z↦z+V(11³z). Because V is coefficientwise constant modulo 11, every coefficient of degree d≥2 has valuation at least 3d+1. Thus all quadratic and higher terms vanish modulo 11⁷. Its linear coefficient β is 1 modulo 11⁴, so (β−1)² also vanishes at this precision. The existing one-anchor affine jump with exponent from the public input index remains exact at seven digits of z. Dividing its read by 11^(r−4) supplies four known digits of (v−u)/11^r for r≤7. At r=8 the same record supplies at most three. Adding 11⁷ to the z residue preserves the actual depth-eight branch but changes the fourth unit digit, giving the read's exact information boundary. The cap-13 referee verifies the physical tag there.

The record now contains a three-digit phase index, seven digits each for the anchor and constant, and three for (β−1)/11⁴: 20 static base-11 digits before public bootstrap/phase metadata. This is not a whole-memory or speed claim. Compiler bootstrap uses eleven digits and a temporary exact composition ladder. The shadow chart uses a distinct independently evaluated block clock only as a check. Run `node replay.cjs` and compare `receipt.json`.

## Separate phase-only result: the next mathematical boundary

The independent phase compiler verifies a stronger statement without claiming a streamed pressure history beyond the stopping point. At modulus 11⁸ the actual quadratic coefficient has valuation 7, but the accumulated quadratic sum vanishes mod11 at every depth≥5 phase: ℓ≡5, z0≡7, α≡3, so its five-term prefix is 7²+10²+2²+5²+8²=242. Thus an eight-digit affine record should suffice at the first depth-eight pressure collision. Exact source-bound phase read: density unit **13259** modulo 11⁴ at input 9113582.

At the first depth-nine input 301421147 the same cancellation no longer provides the extra required digit. The affine-only guess is 11787; the exact quadratic correction gives **1139**, differing by 8·11³. For modulus through 11¹⁰, write f(z)=α+βz+γz². Since the terms γ² and γ(β−1) vanish, add γ times the translation-family sum of squares to the exact affine iterate:
    
    n z0² + α z0 n(n−1) + α² n(n−1)(2n−1)/6.

Higher degree terms are divisible by 11¹⁰. The independent `node phase-check.cjs` verifies 64 matched block evaluations and separate exact source endpoints; compare `phase-check.json`. These are density-unit reads, not claims of absolute-pressure streaming to those further inputs.
