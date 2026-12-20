# The digit needed at output step 2,050

On the original three-plane integer pulse at prime 11, the input to collision 2,049 has density valuations (0,0,1) and unit momenta on all three planes. Plane indices start at zero. The chart's physical scale exponent is 500. Write ρ₂ = 11u for the normalized density on plane 2. After a one-power scale increment, its pressure contribution is J₂²/(2u). The requested output is a residue modulo 11ʷ. The next digit of ρ₂, at exponent w, becomes the top required digit of u after compatible division by 11. The other two densities are units and produce no independent missing pressure digit at this collision.

| Requested width w | Digit of ρ₂ at exponent w | Top digits of the two true pressure contrasts at output 2,050 | Prior certified input depth | New certified input depth |
|---:|---:|:---|---:|---:|
| 6 | 0 | (5,4) | 6 | 7 |
| 144 | 8 | (10,2) | 144 | 145 |

Here cᵢ=gᵢ−g₂ for i=0,1, with the scale increment included in g. At both output widths their six-digit residues are (845756, 748417). The digit of the actual density and the high digits of the resulting contrasts are different quantities.

## Why this digit is sufficient and why it matters

Holding the w-digit fields fixed, change ρ₂ by m·11ʷ. Then u changes by m·11^(w−1). Modulo 11ʷ the resulting change in both contrasts is

    m · 11^(w−1) · J₂²/(2u²).

The quadratic term vanishes at the requested precision for both widths. In this collision u ≡ 6 and J₂ ≡ 1 modulo 11, so the coefficient is 2 modulo 11. This is one common base-11 digit affecting both contrasts. Current w-digit momentum and the extra density digit suffice to evaluate both. The prior chart's leading uncertainty direction in balanced coordinate order (d₀,d₁,J₀,J₁) is (1,1,2,10) mod 11. Since the density deviations sum to zero, motion along this direction changes the hidden plane-2 digit by −2 times its parameter. The verifier enumerates all eleven choices inside that prior enclosure. They leave all ordinary w-digit fields unchanged and give eleven different contrast pairs, with the predicted slope. The test concerns states admitted by that enclosure. It does not posit eleven different outcomes from the exact same integer seed.

## Same registers, sharper treatment of a pole

The previous chart charged the local precision loss ℓ twice in different parts of its enclosure: it propagated physical uncertainty through the derivative, and separately bounded evaluation of the chosen center only modulo 11^(N−ℓ). This second allowance was safe but unnecessarily broad. The center is an explicit balanced integer representative of a residue class. Evaluate the image of that representative modulo the original 11ᴺ, then enclose the difference from the true physical state by the derivative and the existing exact quadratic-remainder bound. Unresolved physical digits remain unresolved unless the resulting enclosure certifies them.

In code the change is local. For the center density B+d with B=10000·11ᵉ, let r be its observable valuation. When e≥r, compute its unit as d/11ʳ + 10000·11^(e−r) in the original ring. A shift at or above the ring width contributes zero. When e<r, take the exact compatible division of the balanced center sum by 11ʳ. Use the signed center for the momentum unit as well. The pressure unit inverse and pressure readout always use a modulus at most 11ᴺ. Dividing the public scale first avoids materializing a growing power. These operations evaluate the chart representative; interpreting it as the unique physical fraction would invalidate the argument.

The basis first differs at output 5 and the certified depth first improves by one digit at output 8. That extra information survives to step 2,049. No exceptional case keyed to a late pole, its digit, or the saved itinerary occurs in the producer. The chart keeps four center coordinates at N=252 or N=390, with at most 16 basis entries modulo 11⁴, exactly as before. Its derivative scratch still uses 11⁵, and its existing bounded integer product workspace has the same size class. There is no extra residue lane, high-digit cache, history, prefix rewind, floating-point calculation, or physical fraction reconstruction.

## Forward execution and independent checks

Both fixed profiles certified all fields and contrasts through output 2,062. The two additional passing poles were inputs 2,049 and 2,052, for a total of 431. At the next pole, input 2,062, the certified output depths fell to 5 and 143, respectively. The chart refused output 2,063 at the requested widths. This is the limit of this certificate and representation in the experiment.

The producer runs in a subprocess whose only data inputs are the integer seed (in the source), its fixed configuration and the run horizon. It writes an append-only trace. The verifier separately runs the previous source from the same integer seed in one forward pass with its pre-existing fixed 910-digit audit budget, consuming precision down to 407 digits. It never refills and supplies nothing to either producer. Results across both profiles:

- 24,756 field-coordinate comparisons at the seed and all 2,062 certified outputs.
- 8,248 pressure-contrast comparisons across all certified transitions, including 1,724 at poles.
- 4,128 checks of the entire uncertainty enclosure, including its correlation basis, through the first refused output at its actual certified depth.
- Independent reproduction of both original refusals, the authentic hidden digits, and the 11-way ambiguity in each prior enclosure.

This is an executable finite result on the named fixture, with the local modular argument above. It is not a new Lean build or an all-time fixed-precision guarantee.

## Reproduce

Python 3.10 or later, with assertions enabled. There are no package dependencies or downloads. Run from the directory containing this file:

    python verify.py

To run a producer alone, e.g. at six digits:

    python chart.py 252 6 --shape 4 --steps 2200 --trace six.jsonl

The producer stops when its certificate cannot return the requested width. In results/trace-6.jsonl and results/trace-144.jsonl each row gives output step, scale exponent, interleaved density deviations and momenta, last scale increment, last two scaled contrasts, and certified field depth. results/poles.csv includes the first refused pole, explicitly flagged. results/receipt.json includes the digit-to-contrast tables and both first-refusal records. controls/ holds the two previously delivered Python reference implementations with their original hashes checked by verify.py. Only the offline verifier imports these references.

[Corpus pressure contrasts and closure controls](https://github.com/Skyelabz210/Theory-of-the-One/tree/57fcbdd01a3ecb586dd06424f024ae3f70994089/evidence/current/cram-research-cycle/cram-fluid-loop/projective-contrast) · [Derivative and exact nonlinear remainder](https://github.com/Skyelabz210/Theory-of-the-One/tree/cbf6eed979d23a8a916a13051cbde571ef911e7a/evidence/current/cram-research-cycle/cram-fluid-loop/recurrent-precision)
