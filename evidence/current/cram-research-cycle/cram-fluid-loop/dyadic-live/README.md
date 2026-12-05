# Fixed dyadic chart for unrounded nonlinear pressure

Pinned evidence: [original mock-theta pressure packet](../mock-theta-lift/README.md) and [Dresden carrier readout](../dresden-carrier/README.md), revision `f6edb7ebce65fbc35b03db425f5275e655e0cc6f`. Replay: `node replay.cjs`. Independent reviewers used separately normalized rational updates, and one independently reproduced the dyadic invariant and fixed-window recurrence. This is a classical derivation and exact execution, not a Lean build.

## Two outcomes: exact transport and finite readout

Write a cell as density a/d and momentum j/d (density includes the background b=10000). The common outgoing group tag is 6ad. The minus group's numerator is a(a−bd−3j)+3j², with corresponding plus numerator obtained by adding 6aj and stationary numerator by the exact mass balance. Align incoming group denominators by products of the other two local factors in each residue lane. This is a conservative polynomial transport of homogeneous data, no scalar winding, no arithmetic rounding, no inverse along the lane update. Encode/decode each chart's tagged fields with the unaltered Ramanujan f. Its constant term of one makes this packet layer invertible; the pass does not establish necessity or a speed gain from f.

Compare with a separately reduced BigInt rational recurrence, checking exact total density and momentum and positivity for the finite tests. Three planes, original pressure pulse, six steps: the *least* common denominator after reduction has 47 bits at step 2, 3,784 at step 5 and 15,173 at step 6. This growth is not a missing-gcd artifact. The unit readout on mod 17, mod 19 and the fixed auxiliary 65,519 and 65,521 agreed across all six steps for that pulse. Unreduced homogeneous tags can lose a unit before reduced rational transport does (e.g. mod 11); a zero triple is not a zero physical state. On triangle-wave initial data sampled on 8, 16 and 32 periodic planes, at common time 1/8 using steps 1, 2 and 4, the same native update agreed with the independent rational projections wherever the chart was a unit. The two large auxiliary charts remained units at all cells; mod 17 did not on both finer grids. These are finite same-time checks of the lattice rule, not convergence of the physical solution.

Full recovery is not automatic. At step 6 keep the same exact common denominator D. Let L be the lcm of all the tested recovery observers, small prime-power sisters, and auxiliary/check lanes in the alias replay (103 bits). Shift one density numerator by +L and its neighbor by −L, leaving the other fields unchanged. The distinct state has identical observations with that same denominator tag, equal total density and momentum, and positive densities, all checked exactly. It need not be another output of the same deterministic initial value problem; it disproves unique readout on the larger admitted class without temporal or range information.

## An all-step law for the three-plane fixture

Let d,J denote **density deviation and momentum multiplied by 2^e**, with 2-integral coordinates (denominators odd), and B=2^e b. At physical step 2, e=5 and the residues mod 4 satisfy: d₀,d₁ odd, d₂=2; J₀,J₁ odd, J₂=0. The two sums are exactly zero. Put

    Q_i = (d_i−3J_i)/3 + J_i²/(B+d_i).

For planes 0 and 1 the denominator is odd, and Q_i≡−J_i mod 4: an odd residue is its own inverse mod 4, and J_i²≡1. For plane 2, write J₂=4u and B+d₂=2v with v odd. Its nonlinear term is 8u²/v, hence Q₂≡2 mod 4. These denominators are nonzero by their valuations. Let S shift by one (entry i reads i−1), and Δ=S+S⁻¹−2I. Streaming at scale 2^(e+1) gives

    d' = 2d + 2(S−I)J + ΔQ
    J' = 2SJ + (S−S⁻¹)Q.

The first two entries of both vectors are odd; at index 2 the formulas give d'₂≡2−J₀−J₁≡2 and J'₂≡J₀+J₁≡0 mod 4. Both sums stay zero. Thus the normalized pattern propagates and at least one coordinate needs every bit of the exponent: at every t≥2 the maximum reduced power of 2 in the physical denominators is exactly e=t+3. This proves a fixed exponent on the physical integer scale cannot work indefinitely for this input; it does not require the expanded odd denominator or imply loss of positive physical density at untested times.

**The fixed sister still works.** On any fixed modulus 2^k (k≥2), invert the odd units directly. In plane 2 there is no nonunit reciprocal: read u=J₂/4 and v=(B+d₂)/2 by exact compatible division. The factor 8 means that only u,v mod 2^(k−3) are needed; both are determined by the available observations. At k≤3 the entire term vanishes modulo 2^k. Therefore the same fixed normalized sister advances without loss of its k digits while e is derived from the step index. The only materialized powers used in its arithmetic are below the chart width. The replay used k=2..12 for 256 transitions each, with 2,827 invariant state checks and 330 coordinate comparisons against the independent rational evolution on physical steps 2–6. This is exact *dyadic projection*, not complete rational reconstruction.

Next: make the exact target of odd-lane repair explicit at the first mod-13/17 losses; compare direct unit charts with source-bound local cancellation. No restart of the Navier–Stokes loop.
