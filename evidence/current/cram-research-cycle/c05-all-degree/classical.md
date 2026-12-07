# C05 · Weighted crank parity and the signed square coefficient

For every natural degree n and cutoff J ≥ n, the Euler-square weighted coefficient of ordinary partition crank parity, with the singleton correction, equals the signed square coefficient at 24n+1. Both functions in this statement are the independent definitions on the PR #9 base. The exact Lean statements are `CrankCompose.all_degree_crank_shadow` and `CrankCompose.ordinary_crank_signed_square`. The second spells out the sum over `PartitionCrank11.partitions`.

Write C(n)=Σ_{λ⊢n}(−1)^crank(λ)−2·[n=1]. Let E(q)=∏_{i≥1}(1−qⁱ) and U(n)=shadowCoeff(24n+1). At a positive square m²=24n+1, U(n)=m for m≡1 modulo 6 and U(n)=−m for m≡5 modulo 6. Elsewhere U(n)=0. The exact all-degree identity is

    [qⁿ] E(q)² Σ_d C(d)qᵈ = U(n).
    Σ_n U(n)qⁿ = E(q)⁵ / E(q²)².

Since an Euler factor of degree greater than n contributes only its constant to this coefficient, every J≥n is sufficient. At n=1 the sole partition has crank −1, so ordinary parity is −1, the corrected coefficient is −3, and the Euler-square weighted coefficient is −5.

## Classical proof of the composition

Fix D≥0 and a commutative ring R with q^(D+1)=0. All series at q below consist of finitely many contributing terms. Use W=2D+2 and let E, B, and O denote the products at the first W positive, even, and odd exponents respectively. Grouping positive exponents in pairs gives E=OB. Each factor of B is a unit since q is nilpotent. These assertions still hold when R has zero divisors.

**The three Jacobi sums.** Apply the previously proved finite Jacobi theorem to the pairs of initial exponents (0,1), (1,1), (4,2). Their charges m have respective energies m(m−1)/2, m², and 3m²+m, and carry sign (−1)^m. Denote their values at t=1 by J, K, and S. The first product has the factor 1−1, so J=0. The second product gives K=BO². In the third, the factors have exponents 2,4,0 modulo 6. Grouping the even Euler product into these three progressions gives S=B. The finite products may be extended to 2W or 3W for grouping, because each added factor equals one. These are `scalar_J`, `scalar_K`, and `scalar_residual`.

**Extract the linear term.** In the dual-number ring R[ε]/(ε²), t=1+ε is a unit and t^m=1+mε for every integer m. This follows by induction for nonnegative m and inversion for negative m. Substitute t in the first Jacobi identity. Its positive product has the single degree-zero factor 1−t=−ε. After taking its ε component the remaining products contribute their constant components, one copy of E from each of the three factors. Thus

    M_J = Σ_m m(−1)^m q^{m(m−1)/2} = −E³.

This is `linear_J`. The proof extracts the second coordinate of the dual number, an operation valid even when R has zero divisors. For the second Jacobi sum, substitution of t² gives first moment M_K=Σ_j 2j(−1)^j q^{j²}. Only its product with J is needed, and J=0.

**Dissect the product.** The coefficient at q-degree d and charge c in JK has pairs m+2j=c, m(m−1)/2+j²=d. Fix j and change m to c=m+2j, with inverse c−2j. Under this bijection the sign is (−1)^{c−j}. Separating c=−3k, 3k+1, 3k+2 covers the three disjoint residue classes. In the first two use s=j+k and s=k−j respectively. Both give d=k(3k+1)/2+3s²+s, with opposite signs. The last class cancels by j↦2k+1−j. The difference of the two surviving charges is −(6k+1). The earlier square-support lemma identifies this exact weight with U(k(3k+1)/2), because 24·k(3k+1)/2+1=(6k+1)². Summing first by degree, then by the residual index s, yields

    M_J K + J M_K = −S · Σ_{n=0}^D U(n) qⁿ.

In `evaluated_dissection`, finite support and both index changes are proved before applying this equality in R. Terms above D vanish by q^(D+1)=0. In particular this step does not replace a finite root-address observation by an analytic value.

**Cancel and extract.** Substitution gives E³BO²=B·Σ U(n)qⁿ. Cancel the unit B and multiply by B². Since OB=E this gives B²·Σ U(n)qⁿ=E⁵. This universal finite-precision identity is `CrankCompose.unary_product`.

Finally specialize R to the residue ring Fin L, L>0. The recursive product and Horner evaluation in the core agree with these products and the sum over degrees 0 to D. Applying `all_degree_iff_unary_product` recovers the integer coefficients of the literal weighted crank. Its separating argument uses the first possible discrepancy z in degree n, b=|z|+2, L=b^(n+1), q=b mod L. Equal finite evaluations force b^(n+1) to divide bⁿz, whence z=0. This gives the claimed result at every J≥n and completes the Lean composition.

## Evidence

The prerequisite is the preserved local checkpoint on Theory-of-the-One PR #9, head `de2f89a187d98135357261cf3bb07d42aa5656b6`. The proof uses Lean 4.27.0-rc1 and Mathlib `3bdc7047b97538f795b725dc0713c28c0f53ed10`. The classical dissection follows Carlitz and Subbarao, §2. [Primary source](https://www.math.ualberta.ca/~subbarao/documents/1972Quintuple.pdf#page=2)

The signed-charge, partition, degree-320, and small nilpotent-ring replays are independent regression tests. The all-degree result is proved in Lean. Its hypotheses and conclusion concern formal integer coefficients. Theorem statements and their actual transitive axiom reports appear in the build transcript.
