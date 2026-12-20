# Source-bound phase read carries absolute pressure past deep reflected poles

On the [same reflected seed](../reflected-projective/README.md), a static phase record supplies the **unit part of the side density**, not just the depth or the pressure ratio. The absolute pressure, next momentum and next density each match a separate amplitude reference at all four requested base-11 digits through output **416828**. The same seven-digit shallow chart without the phase record first refuses at output **1557**. The new first refusal is **416829** (depth six), also verified by the separate reference. This is not an all-depth pressure formula, neither a continuum result nor a claim of lower total storage or faster runtime.

## Read and amplitude update

Keep u=x/j and v=b/j at seven digits and j at four digits. As in the prior proof, D=v−u, F=(u−1)D−1 is a unit. For exact r=ord₁₁(D), let d=D/11^r. The actual scaled pressure and next momentum are

    g = j/(2d),    j' = Fg,    x' = u'j'.

For r≤3 the seven-digit residue provides four digits of d directly. For depths four and five those four digits instead come from a precompiled phase record, and j stays a four-digit live amplitude. The v lane is always zero after bootstrap at working precision and can be omitted; the replay keeps it explicit. One-time compilation uses nine projective digits on the exact original seed up to input 29, when e=9 and u≡0 mod11. Since e is nondecreasing, v≡0 mod11⁹ thereafter. No later step requests those bootstrap digits or reads the wider reference.

## How the phase record is acquired

Let φ(u)=(u²−u−1)/(u²−u+1), T=φ³, and t(y)=T(11y)/11. The exact modular clock uses the anchor y=u/11=176543270 mod11⁸ at input 29. Compile t's integral Taylor coefficients via numerator and denominator division. Its coefficient of degree d≥1 is divisible by 11^(d−1), and composition preserves this bound: picking l nonconstant inner factors of total degree d in outer degree m costs at least (m−1)+(d−l)≥d−1. Thus all degrees above 8 vanish modulo 11⁸, including under composition; ordinary binary composition and evaluation give direct jumps, not a prefix replay. The single-cycle proof in the [reserve result](../reflected-reserve/README.md) permits lifting the index by testing eleven choices per phase digit. The first depth-four index relative to the anchor is 509 blocks of three, input 1556.

Write S_n=t^(11^n). The orbit lifting proof strengthens coefficientwise: in S_1 the sum of the quadratic G(y+ic) vanishes coefficientwise mod11, leaving y+11c mod11². If S_n=y+11^n V_n, V_n≡c coefficientwise mod11 and S_n'≡1 mod11², the same Taylor step in the ring of integral restricted series gives S_(n+1)=y+11^(n+1)V_(n+1), V_(n+1)≡c coefficientwise mod11. Here c=−1/7 and the relevant nonlinear terms are divisible by 11 as in the reserve proof.

For depth≥4 let z=u/11⁴, so y=11³z. In S_3(11³z)/11³ the coefficients of z² and higher are multiples of 11⁷; at five digits one 3993-input block is affine z↦α+βz. The compiler finds α=14787, β=117129 mod11⁵ and z0=135340 at the first block. Since β=1 mod11⁴, (β−1)²=0 mod11⁵. For elapsed block count ℓ, read

    z ≡ z0+ℓα+(β−1)(ℓz0+ℓ(ℓ−1)α/2) (mod 11⁵).

This division by two is exact before reduction. The producer takes r=4+ord₁₁(z) (capped at the depth-six refusal) and d=−z/11^(r−4) mod11⁴. At input 21521, ℓ=5, z=92147 and d=6264. A separate two-row affine clock implements a cross-check only. It does not choose the candidate's read.

## Checks, refusal, and cost

Run `node replay.cjs` and compare `receipt.json`. After startup the streaming producer tests 416827 consecutive inputs against the independent cap-11 amplitude chart, including 95 depth-four and 9 depth-five inputs. The first width-seven baseline refusal is at input 1556, output 1557. The next genuine depth-six input is 416828, also predicted by a phase lift. There five digits of z determine only three digits of its unit part. Perturbing z by 11⁵ preserves the packet and exact depth, but shifts the pressure-driving unit by 11³. With the other amplitude fixed and units nonzero, the fourth pressure digit is not determined by this five-digit residue alone. The reference verifies the depth, and knows four-digit pressure 6679 there; that value is never supplied to the producer. As with the earlier fixed-background alias, this is a limit of a finite read, not an impossibility for a higher source phase record on the exact original seed.

The persistent phase record can be encoded as index 509 (three base-11 digits), z0 and α (five each), and (β−1)/11⁴ (one): 14 static residue digits, plus the public starting input/scale, counters and configuration. The block count, if kept as separate mutable metadata, needs five digits for its value mod11⁵ and a phase index relative to the three-input clock. The wider composition ladder is compiler scratch, not free source acquisition. The replay uses arbitrary-precision integer operations for that compiler and no physical fractions, rounded values or reference feedback. This is an absolute reflected pressure result only on the stated fixture.
