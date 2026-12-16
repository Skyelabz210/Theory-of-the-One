# FL-THETA-2109-OBSERVABLE: exact partial recovery at the plane-1 pole

Pinned source: draft branch commit 40d7cee2029299482f782e0d41da6331cc02e0ed, step-2076-compact-shape/replay.cjs. Run this derivative `node replay.cjs`; outputs in receipt.json. It differs at the existing refusal branch, leaving the compressed trajectory/candidate and independent full reference intact. No new source digits, rewind, wider referee feedback, rounding, packed payload growth or full-fraction reconstruction. No complete state at 2109 and no advancement of the candidate beyond 2108. Separate tests use a mathematical local alias, not two continuations of one exact seed.

The original two payloads (676 and 1034 bytes excluding tags/temporaries) emit the following exact projections at the otherwise refused output 2109. On both profiles the input has scale e=512, shape order k=3, a=w=6 or 144, density valuations (0,1,0), and all momenta units. The pole is plane 1, bump 11. The basis is b0=(594,1,473,1170), b1=(121,0,1089,1089), coordinates (d0,d1,J0,J1). The packet is center + 11^w·(span(b0,b1)+11³ Z₁₁⁴). Pressure contrasts are Cij=gi−gj; all output fields are in the declared updated scale.

* Exact individual widths for (d0',d1',d2',J0',J1',J2',C02,C12,C01) are (w−1,w−1,w−1,w−1,w+1,w−1,w+1,w−1,w−1). Thus J1' and C02 each read 7/145 digits; the rest 5/143. [Draft PR #8](https://github.com/Skyelabz210/Theory-of-the-One/pull/8) reports the analogous but distinct plane-0 case at output 2063: C12 survived rather than C02.
* Five compensated projections (d0'−C12,d1'+2C12,J0'+C12,J1',C02) are determined at w+1 by just the w known input digits. The producer uses two unit inverses, 2ρ0 and 2ρ2, modulo 11^w (plus fixed inverses of 2 and 6); it never evaluates the pole g1 or checks a wider result before producing these values. These projections and their checked receipt do not make the full state recoverable or certify any new field vector.
* J1'−23C02 is sharp at w+3 (9/147). Its read uses the already-stored center mod11^(w+2), two unit inversions at that precision, and the existing shape to certify uncertainty cancellation. It needs no authentic new source digit. It does not imply that J1' or C02 separately enjoys those extra digits.

## Proof of exactly what the packet determines

All admitted perturbations preserve the exact valuation branch: ρ0,ρ2 and each J are units, ρ1 has valuation one and all variations are divisible by 11^w with w≥6. On that branch g0,g2 are 11·analytic unit-denominator functions, hence differences divisible by 11^(w+1). The linear transport terms also have factor 11. Let Y=(d0',d1',J0',J1',C02,C12). The only residue variation mod11^(w+1) is the pole pressure g1 variation, giving direction b=(1,−2,−1,0,0,1). At g1=11 J1²/(2ρ1), density variation δρ1=11^w c0 (mod11^(w+2)) because b0's second coordinate is 1, b1's is 0 and the tail starts at 11^(w+3). The density derivative has valuation −1 with unit leading coefficient; the momentum derivative has valuation 0. The nonlinear remainder from the exact reciprocal law has valuation at least 2w−2≥w+1. Consequently the coefficient of b mod11^(w+1) is 11^(w−1) times an invertible affine function of c0 mod121 (other source terms vanish at these precisions). This gives exactly 121 distinct vectors, verified by exhaustive c0=0…120 in each profile (242 cases). In particular the first alias separates every lower-width field and contrast at its next digit; direct local comparison through output 2110 still separates at w−1 for d0,d1,J0,C12. No claim that partial recovery is a Markov state.

To compute the five surviving coordinates, evaluate G_i=g_i/11 at i=0,2 and C02=11(G0−G2). In order the five reads become
    11(d0+J2−J1)/2 − 2C02
    11(d1+J0−J2)/2 + C02
    11((d2−d1)/6 − J0/2)
    11((d0−d2)/6 − J1/2) + C02
    C02
at updated scale. Both extended individual widths are sharp: the first basis displacement causes changes precisely at 11^(w+1) in both J1' and C02. This is directly evaluated without linear approximations in the witness.

For the sharper combination let L=J1'−23 C02. It is 11 times an analytic unit-denominator function; under any uncertainty from the packet its Taylor remainder is divisible by 11^(2w+1)≥11^(w+4). The line derivative along b0 can therefore be checked modulo 11^(w+3) using one exact representative displacement. The ratio of the normalized first-generator differences in J1' and C02 is 23 mod121; subtracting 23 C02 clears the first two error digits. Along b1, every coordinate is already divisible by 11², so scaled analytic variations are multiples of 11^(w+3). The tail gives at least 11^(w+4). This certifies all representatives at w+3; the two generator witnesses separate precisely at 11^(w+3) after cancellation, term by term. The read is explicitly evaluated without pole division as
    11((d0−d2)/6−J1/2 +(1−23)(G0−G2)) mod 11^(w+3).
Only temporary arithmetic at known capacities is needed. The proofs are classical plus exact executable checks, not Lean claims or continuum generalization.

An independent `node cross-check.cjs` compares the five pole-independent reads with the matched true trajectory and reproduces the sharp combined read and its alias; see `cross-check.json`.
