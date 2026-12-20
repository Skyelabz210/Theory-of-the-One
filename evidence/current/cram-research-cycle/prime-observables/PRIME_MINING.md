# Mining the prime-number structure

Two starting theorems, proved below and replayed with exact arithmetic. The goal is to learn which features follow from the primes and which depend on the chosen state or representation. See the [research queue](research-queue.json) for the ongoing orbit, adaptive-read, and arithmetic-transfer tracks.

## First nonlinear collision: one plane, two planes, never three

Work with a balanced three-plane initial density deviation d and zero momentum, background b>0. The first exact grouped step gives d'=d/2 and J'=Dd/6, where D is the previous-minus-next shift, because the initial nonlinear flux is zero. The next nonlinear pressure source is

    g_i = V_i²/(36 U_i),    U_i=2b+d_i,    V_i=(Dd)_i.

For p≥5, the denominator has a surviving p-power after cancellation precisely when v_p(U_i)>2v_p(V_i). The positive deficit is the depth. Exclude U_i=0 from the exact rational domain; a zero reading at finite width is only a divisibility lower bound.

### Single-plane law

Over balanced residue pairs (d_0,d_1) modulo p^W, the affine map to (U_i,V_i) is a bijection: the determinant is ±2. The two coordinates thus have independent uniform readings in this declared ensemble, not along a trajectory. At threshold k≥1, when v_p(V_i)=s, a sufficient depth-W observation for deficit at least k is s known and U_i divisible by p^(2s+k), with 2s+k≤W. Exactly

    (p−1)p^(2W−3s−k−1)

balanced classes meet the test for that s. Sum over 0≤2s≤W−k. Residue classes past the observation cutoff are unclassified, not ruled out. In the Haar limit the tail is p^(2−k)/(p²+p+1), hence p/(p²+p+1) for a pole.

### Joint law and the exceptional background

Let m=v_p(b), so ΣU_i=6b has valuation m. Suppose i and j are both true poles, and let a=min(v_p U_i,v_p U_j), attained at i. Up to sign V_i=U_i+2U_j−6b. If a≤m then V_i has valuation at least a, so i cannot be a pole. Otherwise V_i and V_j both have valuation m. It follows that the two depths are at least k and l iff
     
    v_p(U_i)≥2m+k and v_p(U_j)≥2m+l.

The converse follows directly from the same fixed-sum identity. Three true poles are impossible since all three U_i would then have valuation >m, contradicting their sum. The two U coordinates are independent uniform under the declared ensemble. Thus the joint Haar tail is p^(−4m−k−l), and the finite certified pair count is p^(2W−4m−k−l) if W≥max(2m+k,2m+l), zero otherwise. The last zero is an observation statement: a deeper actual pair can be unclassified.

If A is the single-plane certified count at k=1 and B the pair count at k=l=1, the counts of zero, one and two certified poles are p^(2W)−3A+3B, 3A−6B, and 3B. At W=1 and p∤b these reduce to p²−3p+6, 3(p−3), and 3. If p divides b, the double is invisible at the first digit; for p=5 and v_5(b)=1, it first becomes certified at width three, with exactly three balanced classes giving doubles. For finitely many distinct primes these input-ensemble events carry independent counts under CRT on a complete joint modulus. That does not assert independence of primes or of recurring poles on one orbit.

## Batched prime masks for a rational read

Let P be a declared squarefree product of candidate primes, h≥1, and let N,D be authentic readings of the numerator and nonzero denominator source mod P^h. The machine need not materialize the rational N/D. Compute

    n = gcd(N,P^h),  d = gcd(D,P^h),  g = gcd(n,d)
    C = d/g,        U = g/gcd(g,P^(h−1)).

Then gcd(C,P) marks confirmed surviving denominator primes, U marks unresolved primes, and the complementary factor of P marks absent primes. For a confirmed prime, C gives the exact surviving exponent if the denominator did not saturate; otherwise it gives a lower bound. Proof: the gcds provide the two truncated valuations at each declared prime. If both saturate, both an absent and a surviving prime can fit the same readings: choose respectively equal valuations h, or denominator valuation h+1 with numerator valuation h. Both constructions retain all other lanes by CRT. If only the denominator saturates and the numerator does not, it cannot cancel completely. This necessity is for independently extensible numerator and denominator source fibers; exact coupling can add information.

The unresolved product is the exact next candidate support *for presence only*. Known-present primes with an unknown exponent are a separate query. A native read on the unresolved support must come from the authentic source or from a proved coupled observation; it is not synthesized from the coarse mask. No prime outside P can be certified from that clipped observation: by CRT, an unobserved prime can be made to divide either source while preserving all reads. This is batched cancellation and scoped discovery within a candidate family, not unrestricted factorization.

**Targeted control.** With candidates {5,7,11,13,17,19}, h=4 and N a square, the batched read confirms 7·11 and leaves 13·17 unresolved. An authentic refinement only modulo (13·17)^6 distinguishes the true branch (13 survives; 17 cancels) from a coarse same-residue denominator variant where both cancel. The queried modulus is 47 bits instead of 124 for blanket six-level refinement; those are widths, not total compute or acquisition costs. The optional exact multiplicity query for 11 is separate.

Run `node prime-mining.cjs`. It independently checks 3,799,334 balanced source pairs at widths 1–4 (including backgrounds divisible by the test prime and mixed depth thresholds) and 20,450 batched exponent profiles. No same-orbit probability, asymptotic independence of primes, general fluid claim or new Lean build is inferred.

## Follow-up proofs and observables

- [Exact pole return clocks, unit cycles and prime reachability](prime-orbits/README.md)
- [Targeted winding read via UniversalLift](overlap-operator/README.md)
- [Sharp weighted-character widths at 2 and 17](character-width/README.md)
- [Lean-checked normalized odd and dyadic ties](tie-lemmas/README.md)
- [One-digit depth clocks: p11 deep poles every 33, p29 eventual simplicity](depth-clock/README.md)
