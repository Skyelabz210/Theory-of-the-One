# Prime 11: one extra precision level, two independent digits

Pinned source: [odd-prime pressure chart](../ternary-live/README.md) at `696d3f08456608d405c969ded8b5b6e2ab02eb94`. Exact BigInt replay: `node replay.cjs`. The pole law and information counts were derived and checked by independent implementations. This is classical proof plus replay, not a Lean result. Denote p=11, and use the same named three-plane pulse and exact nonlinear grouped rule.

## Sharp division precision

In a pressure state already scaled by F, let ρᵢ=10000F+dᵢ, rᵢ=v_p(ρᵢ), sᵢ=v_p(Jᵢ). The scale increase selected for the next update is β=max(0,max_i(rᵢ−2sᵢ)). Direct normalized state known mod p^w must have observable rᵢ<w at all sites. The scaled collision is

    p^β(dᵢ−3Jᵢ)/6 + p^(β+2sᵢ−rᵢ)·unit(Jᵢ)^2/[2·unit(ρᵢ)].

The known precisions of the units are w−sᵢ and w−rᵢ. After adding the external exponent, the sufficient width drop is max(0,max_i(rᵢ−sᵢ−β),max_i(2rᵢ−2sᵢ−β)). It does **not** include max rᵢ as an additional width loss. The valuation observability guard is still separate. When J≡0 mod p^w, its unknown contribution has valuation at least β+2w−r and is invisible at the stated output width. No division rounds.

At steps 4 and 7, β=1 and the actual sufficient width drop is one. In particular step 7 does **not** require two extra precision levels. Nesting widths 16,22,60,80 confirmed the same retained readings and allowed checking up to physical steps 69,90,219,256 respectively (the last is the test horizon). There is still no fixed chart that avoids obtaining additional information indefinitely.

## Exact observability at the two poles

Keep all momenta unchanged, and perturb the balanced densities by p^w δ so the original chart cannot see them. On the isolated t=4 pole or the t=7 triple pole, the exact nonlinear difference at a cell is

    −p^β Jᵢ² p^w δᵢ / [2ρᵢ(ρᵢ+p^w δᵢ)].

The linear parts vanish at the target width. At these two poles, the top output digit of the flux change is δᵢ times weight 0 on inactive sites and −(unit(Jᵢ)/unit(ρᵢ))²/2 on the active sites. The density update sees its discrete Laplacian. For a three-cycle Δ=ones−3I over F₁₁, so it kills just common constants.

- **Step 4:** weights (0,9,0). There is one independent missing digit; the 121 balanced hidden density digit pairs give 11 distinct next density readings.
- **Step 7:** weights (9,4,5). If Δ diag(weights)δ=0, then diag(weights)δ is constant c. The balanced condition forces c·(5+3+9)=0 mod 11, hence c=0. Both hidden contrast digits matter: all 121 pairs give different next density readings. Here one additional precision *level* contains two independent digits across the state. The top digits of two scaled pressure contrasts are sufficient and necessary on this fixed-momentum density family.

The replay enumerates both 121-case families at width five, confirms that perturbations one precision level higher do not change the output, and independently checks 20 positive rational same-mass witnesses with the same momentum and direct readings but different final digits. These are alternate states in the tested observation fiber, not claims of two evolutions from the identical full initial state. A recurrent pressure-contrast chart still needs a producer for those missing digits; packing the existing direct readings cannot supply them.

## An online-prime control

Let ρ=a/b and J=c/d be reduced fractions. For p outside prior denominator support and {2,3}, the local pressure gains p iff v_p(a)>2v_p(c). If this is a lone pole, streaming carries it into neighboring output components with coefficient ±1; multiple poles can cancel and need an output check. A declared authentic composite observer A can detect a divisor with gcd(a mod A,A), restricted to its predeclared factor support. For a homogeneous nonreduced tag, the denominator must be a unit at the candidate prime or an explicit valuation cancellation is required. An authentic additional p-power reading can verify the pole; the composite gcd itself is not a certificate for all unseen primes.

For any fixed joint observation period M, take a prime p>M+1, p≠2,3, and compare positive densities (p−M,M+1,1) versus (p,1,1), with momenta (1,−1,0). The two states have the same fixed readings, total mass and momentum. Only the second has an isolated p pole. A compact exact control uses M=6, densities (4,9,1) versus (10,3,1) and p=5. This disproves arbitrary new-prime identification from fixed readings alone, not detection from fresh source observations or an exact producer that carries a richer symbolic state. No claims about a separate eight-step receipt are made here.

A difference itself gives one useful dynamic composite candidate: if a source certifies a nonzero exact numerator difference Δ=a_i−a_j and a source read at |Δ|, then gcd(a_i mod |Δ|,|Δ|)=gcd(a_i,a_j). It detects only shared factors. As an oracle control, direct reduced absolute-density numerators for the three-plane fixture give gcd 1 for all 21 pairs across steps 0–6. Thus these pairwise differences cannot discover any denominator prime by this shared-factor route on that bounded prefix. This control materializes the oracle numerators outside transport; it is not a claim of an implemented unseeded producer for |Δ| or an eight-step comparison.
