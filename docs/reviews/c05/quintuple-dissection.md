# C05 • From ordinary crank parity to the signed square series

This checkpoint applies to Theory-of-the-One PR #9, commit `de2f89a187d98135357261cf3bb07d42aa5656b6`. It proves a finite Jacobi triple product at arbitrary precision, the full signed charge dissection and its first moment, and a necessary and sufficient remaining product identity for the repository’s literal coefficients. The mathematical derivation below gives the full identity. The last composition is proved in Lean in [the next step](quintuple-composition.md).

## The two coefficients

Write E(q)=∏_{i≥1}(1−qⁱ). Let C(n) be the sum of (−1)^crank over the ordinary partitions of n, using the empty partition at n=0. At n=1 the ordinary partition (1) contributes −1. The repository uses C(n)−2·[n=1], whose coefficient at 1 is −3. PR #9 proves the corresponding product E(q)³/E(q²)². The Euler-square weight multiplies this by E(q)². The independently defined target is U(n)=shadowCoeff(24n+1). If 24n+1 is a square m² with m positive, it receives +m for m≡1 mod 6 and −m for m≡5 mod 6. All other coefficients vanish. In particular U(1)=−5.

## 1. Finite Jacobi theorem in an arbitrary commutative ring

Assume q^(D+1)=0. Take integers u,v≥0, g=u+v>0 and A,B≥2D+2. The A positive slots are (1−t q^(u+ga)) for 0≤a<A. The B negative slots are (1−t⁻¹ q^(v+gb)) for 0≤b<B. Put T(m)=m(m−1)/2 and H(m)=uT(m+1)+vT(m), valid also for negative m. At fixed Laurent charge m the signed coefficient is zero off −B≤m≤A. Inside that interval it is

    (−1)^m q^H(m) · G(B+m,A−m),
    G(l,r) = E_{l+r}(q^g) / (E_l(q^g) E_r(q^g)).

Here E_n(x)=∏_{i=1}^n(1−xⁱ). Every denominator is a unit, since x is nilpotent. Clearing the unit denominator gives G(l+1,r+1)=G(l+1,r)+(q^g)^(r+1)G(l,r+1). The numerator equality is 1−x^(l+r+2)=(1−x^(r+1))+x^(r+1)(1−x^(l+1)). Both edge values are one. Adding a positive slot replaces the coefficient at m by its previous value minus q^(u+gA) times the previous value at m−1. The exponent identity is u+gA+H(m−1)=H(m)+g(A+1−m). Reflecting m and swapping u,v and A,B gives the negative-slot recurrence. Induction from the empty product proves the displayed coefficient formula, including the two edges.

If H(m)>D the slot is zero. Otherwise |m|≤H(m)+1≤D+1 and both rectangle indices are at least D. Euler factors above D equal one. The Gaussian coefficient becomes 1/E_D(q^g). Thus multiplying the rectangle by E_D(q^g) leaves (−1)^m q^H(m) at every charge. Equality of Laurent coefficients proves equality of the polynomials. Evaluation at any unit t is a ring homomorphism. This proves `rectangle_closed`, `jacobi_coefficient`, `jacobi_laurent` and `jacobi_evaluate`. The three specializations (u,v)=(0,1),(1,1),(4,2) have energies T(m), m² and 3m²+m respectively, as proved in `three_jacobi_costs`.

## 2. The product of the two sums

Write J(t;q)=(t,q/t,q;q)∞ and K(t;q)=J(qt²;q²). At charge c=m+2j and q-degree d=T(m)+j² the coefficient of JK is the sum of (−1)^(c−j). Use the unique representative of each charge in one of the following classes.

| Charge c | Change of variable | Degree and sign |
|---|---|---|
| −3k | s=j+k | P(k)+3s²+s, sign (−1)^s |
| 3k+1 | s=k−j | P(k)+3s²+s, sign −(−1)^s |
| 3k+2 | j′=2k+1−j | Same degree and charge; opposite sign |

Here P(k)=k(3k+1)/2. Substitution into m=c−2j verifies each quadratic identity. The third map is an involution without integer fixed points. The first two maps are bijective. At fixed d all the sums are finite, and all contributing k,j,s are covered by the stated finite intervals in the code. Multiplying coefficients by the charge gives the linear coefficient at t=1+ε, ε²=0, since (1+ε)^c=1+cε for every integer c. The constant terms cancel. The signed difference of charges is −3k−(3k+1)=−(6k+1).

The identity 24P(k)+1=(6k+1)² identifies the surviving weight with the existing `shadowWeight_signed_lattice`. Conversely a supported root m≡1,5 mod 6 gives respectively k=(m−1)/6 or k=−(m+1)/6. P(i)=P(j) implies (i−j)(3(i+j)+1)=0, hence i=j. Reordering the finite sums by s proves that the first moment in degree d is exactly

    − Σ_{s : 3s²+s ≤ d} (−1)^s U(d−3s²−s).

These are the statements of `charge_zero`, `charge_one`, `charge_two`, `covers_charges`, `unary_support` and `jacobi_jet_eq_literal_unary`. For d=1,c=2 the representatives (m,j)=(2,0),(0,1) contribute +1 and −1. Dropping either changes the coefficient.

## 3. Classical composition in formal series

For each D work in (ℤ[q]/q^(D+1))[ε]/(ε²), so every displayed equality can be read coefficientwise with finite products. The third Jacobi specialization at t=1 groups product factors with exponents 2,4,0 mod 6 and gives Σ_s(−1)^s q^(3s²+s)=E(q²). Section 2 therefore gives [ε]JK=−E(q²)Σ_n U(n)q^n.

On the product side, the unique q-degree-zero factor of J is 1−t=−ε. The paired degree-i factors are (1−(1+ε)x)(1−(1−ε)x)=(1−x)². For K the same identity holds with (1±ε)² in place of (1±ε). The finite version of this calculation is `product_first_order`. Thus [ε]JK=−E(q)³ E(q²)∏_{i odd≥1}(1−qⁱ)². Extracting the ε component and canceling the unit E(q²) gives

    Σ_n U(n)q^n = E(q)³ (E(q)/E(q²))² = E(q)⁵ / E(q²)².

This uses no convergence or numerical differentiation. Comparing the ε components is legitimate in the specified free square-zero extension. Canceling arbitrary nilpotent ε in a general ring would be invalid. The signed-charge arrangement follows the two-Jacobi argument in Carlitz and Subbarao, §2. [Primary paper](https://www.math.ualberta.ca/~subbarao/documents/1972Quintuple.pdf#page=2)

## 4. Exact Lean boundary

`eulerSquare_eval` follows by applying the finite shift identity to each of the two binomial multiplications at every stage. Combining it with PR #9’s `corrected_eta_quotient` proves `weighted_eta_quotient` for the literal corrected ordinary crank. Above the requested degree each added binomial acts as the identity, giving `weighted_stable`.

The all-degree target is now equivalent in Lean to the following single independently specified statement. For every D,L, with L>0, and every q in Fin L with q^(D+1)=0,

    E_{D+1}(q²)² · ev(q,U,D+1) = E_{D+1}(q)⁵.

Here ev reads coefficients 0 through D. The right side of `all_degree_iff_unary_product` contains no crank computation. To prove the reverse implication, compare the two finite evaluations and cancel the Euler denominator using a finite geometric inverse. Suppose the lower coefficients agree and the first discrepancy is z at n. Put b=|z|+2, L=b^(n+1), q=b mod L. Equal evaluations force L to divide b^n z. Since |b^n z|<L and b>0 this implies z=0. This coefficient-separation argument was already used inside the ordinary-crank proof. The patch factors it into `eq_at_of_nilpotent_eval` and reapplies it without changing the prior theorem’s statement.

**The step after this one.** Compose the three proved `jacobi_evaluate` specializations in the square-zero extension at finite precision, collect the q-degrees via `jacobi_jet_eq_literal_unary`, and identify the resulting Euler factors with the core’s `prod` and `ev` in the displayed formula. Sections 1–3 give the classical proof; the connecting theorem is `CrankCompose.ordinary_crank_signed_square`, proved in [the composition](quintuple-composition.md). The integer replay checks all 321 degrees through 320 and enumerates 11,732 actual partitions through degree 26. Neither check is used as a premise in Lean. The work concerns formal coefficients; the analytic ξ action and acquisition of live sister readings have separate hypotheses.
