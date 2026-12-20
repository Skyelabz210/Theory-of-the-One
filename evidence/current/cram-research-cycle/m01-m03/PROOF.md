# Coefficient and reciprocal audit

## M01 · The 17 last-letter summands

Use (a;s)ₙ = ∏ from i = 0 to n−1 of (1−a sⁱ), and T(n) = n(n+1)/2. An empty product is one. Each row is the indicated monomial multiplied by the factor column and then summed over the indicated source index. The coefficient is formal and unnormalized. In particular the table uses no modular-completion scale or fractional power. [Gordon–McIntosh, §2](https://www.researchgate.net/publication/227197410_A_Survey_of_Classical_Mock_Theta_Functions) · [Chen, Theorem 3.2 and equations (3.46)–(3.48)](https://link.springer.com/article/10.1186/s13660-018-1748-1) · [Garvan, equations (1.3)–(1.5)](https://arxiv.org/pdf/1907.04803#page=3)

| Order | Series | Source index | Monomial degree | Factor multiplying the monomial |
|---:|---|---|---|---|
| 3 | f | n ≥ 0 | n² | 1/(-q;q)ₙ² |
| 3 | φ | n ≥ 0 | n² | 1/(-q²;q²)ₙ |
| 3 | ψ | n ≥ 1 | n² | 1/(q;q²)ₙ |
| 3 | χ | n ≥ 0 | n² | ∏₁≤ⱼ≤ₙ (1−qʲ+q²ʲ)⁻¹ |
| 5 | f₀ | n ≥ 0 | n² | 1/(-q;q)ₙ |
| 5 | φ₀ | n ≥ 0 | n² | (-q;q²)ₙ |
| 5 | ψ₀ | n ≥ 0 | T(n+1) | (-q;q)ₙ |
| 5 | χ₀ | n ≥ 0 | n | 1/(qⁿ⁺¹;q)ₙ |
| 5 | F₀ | n ≥ 0 | 2n² | 1/(q;q²)ₙ |
| 5 | f₁ | n ≥ 0 | n(n+1) | 1/(-q;q)ₙ |
| 5 | φ₁ | n ≥ 0 | (n+1)² | (-q;q²)ₙ |
| 5 | ψ₁ | n ≥ 0 | T(n) | (-q;q)ₙ |
| 5 | χ₁ | n ≥ 0 | n | 1/(qⁿ⁺¹;q)ₙ₊₁ |
| 5 | F₁ | n ≥ 0 | 2n(n+1) | 1/(q;q²)ₙ₊₁ |
| 7 | 𝓕₀ | n ≥ 0 | n² | 1/(qⁿ⁺¹;q)ₙ |
| 7 | 𝓕₁ | n ≥ 1 | n² | 1/(qⁿ;q)ₙ |
| 7 | 𝓕₂ | n ≥ 0 | n(n+1) | 1/(qⁿ⁺¹;q)ₙ₊₁ |

The third-order Lean declarations in row order are MockTheta.mockCoeff, MockThetaPhi.phiCoeff, MockThetaPsi.psiCoeff and MockThetaChi.chiCoeff. The latter uses the factor identity (1+x)(1−x+x²) = 1+x³, so its trinomial reciprocal is the quotient of the two finite products in the Gordon–McIntosh notation. For order five the two MockThetaFifth modules each use cases f, phi, psi, chi, bigF of their coefficient function. MockThetaSeventh uses cases f0, f1, f2. For third-order ψ, its Lean index 0 is a zero placeholder. For seventh-order 𝓕₁, the Lean index k is the printed n−1. Its leading degree is (k+1)², with denominator exponents k+1 through 2k+1. This equals the denominator at index k of 𝓕₂. Their numerator degrees differ by k+1, the exact content of f1_summand_eq_f2_shift. The initial summands of 𝓕₀, 𝓕₁ and 𝓕₂ are 1, q/(1−q) and 1/(1−q). Both fifth-order χ₁ and F₁ have the initial geometric term 1/(1−q). Their zero-index contributions continue in every coefficient degree.

### Convention controls

The standard fifth-order convention here takes ψ₀ starting at q and ψ₁ starting at 1. Equivalently 1+2ψ₀ has the expansion with (-1;q)ₙ after shifting the positive indices by one. In that comparison (-1;q)ₙ = 2(-q;q)ₙ₋₁ for n≥1. This calculation compares the expansions over the integers and uses no division by 2 in a residue ring. A source convention with the ψ₁ exponent T(n+1) loses its constant term. The independent test checks both constant coefficients. [Gordon–McIntosh, equation (2.2)](https://www.researchgate.net/publication/227197410_A_Survey_of_Classical_Mock_Theta_Functions)

The pinned fifth-order review reports two readings from the IMSc transcription: a first f₀ denominator 1+q² and a repeated q⁶ at n=3 in f₁. The IMSc file was unavailable to this replay, so these readings are attributed to that review. The modern defining product yields [q²]f₀=−1 and exponent 12 at that f₁ index. Folsom p. 4143 prints n²+n in χ₀ while her p. 4144 records the Watson relation for χ₀. The printed exponent would give [q]χ₀=0, whereas Chen and Garvan give the linear exponent and [q]χ₀=1. The independent control verifies that coefficient and the Watson relation through q⁴⁰. For χ₁ it compares χ₁ with 2F₁+q⁻¹φ₁(−q), reading φ₁ one degree farther. [Pinned fifth-order review](https://github.com/Skyelabz210/Theory-of-the-One/blob/188aeb79622fe67f977327293eb6d133df54e72c/docs/reviews/2026-11-20-fifth-order-mock-theta.md) · [Folsom, pp. 4143–4144](https://afolsom.people.amherst.edu/Folsom-PAMS-Mock-Final.pdf)

### Matched finite cutoff proof

Each unshifted product or reciprocal has no negative degrees. Its constant term is one because every positive-degree factor has constant term one. The explicit third-order ψ placeholder is zero in every degree. All leading-degree entries are nondecreasing in their Lean index and at least that index. A coefficient at degree d therefore receives no contributions after index d. More sharply, for any prefix containing indices 0 through N−1, if d < e(N), monotonicity gives d < e(k) for each k≥N. Those omitted terms vanish. Thus the prefix gives exactly the named coefficient. At d=e(N), a first omitted genuine summand has leading term one (unless the coefficient ring is trivial). For linear fifth-order χ₀ and χ₁, the uniform strict criterion is d<N. A square cutoff would miss genuine contributions there. For 𝓕₀, 𝓕₁ and 𝓕₂ the first omitted degrees are N², (N+1)² and N(N+1).

Lean crosswalk: supports and prefix_exact dispatch to the pinned formal theorems. fifthZero_at_first_degree and fifthOne_at_first_degree prove the ten fifth-order edge statements by constant-term preservation under multiplication and reciprocal. The separate audit prints the existing third-order ψ and seventh-order leading and shift results. The convolved source-indexed test compares every actual coefficient through d=41. It also checks the zero below each positive leading degree and the leading value at Lean indices 0 through 10. Separately it compares two fifth-order Watson identities through degree 40 and 14 Garvan Euler-weighted equalities through degree 108. These are finite comparisons of cited identities. Formal coefficient stability supplies no analytic tail bound in |q|<1 or at a root of unity.

## M03 · A single squared factor over an arbitrary commutative ring

Let j>0, R be a commutative ring and put x=qʲ. Write a_d,b_d for coefficients of formal series A,B, with shifted entries below degree zero defined as zero. Multiplication by (1+x)² has coefficient action

    a_d ↦ a_d + 2a_(d−j) + a_(d−2j).

Solve (1+x)²B=A degree by degree by taking b_d = a_d − 2b_(d−j) − b_(d−2j). Positive stride puts both referenced entries below d, so induction gives an existing and unique B. Substituting the recurrence proves multiplication after solving is the identity. Since the same triangular equations have unique solutions, solving after multiplication is also the identity. Equivalently one can solve the unit-constant binomial twice, as in the pinned implementation. Taking A=1 identifies the unique reciprocal. It has coefficients (−1)^k(k+1) at d=jk and zero elsewhere, since the square of the geometric series in −x has k+1 ordered pairs contributing at xᵏ.

In characteristic two, (1+x)²=1+x². Solving the doubled-stride binomial gives the same series by uniqueness. For the reciprocal its coefficients are one at multiples of 2j and zero elsewhere. Over Z/4Z the coefficient at qʲ is 2, so characteristic-four arithmetic preserves the middle contribution. Over Z/6Z the first eight residues at j=1 are (1,4,3,2,5,0,1,4), including genuine nonunits. No coefficient needs to be inverted. The only leading coefficient in the recurrence is one.

Lean crosswalk: square_coefficient proves the expanded action over a general ring. multiply_divide, divide_multiply and unique_reciprocal give both inverse laws and the reciprocal identification. divide_square_recurrence is the displayed coefficient formula. square_inverse_char_two proves the stronger equality for division of any A. finite_reductions kernel-checks the displayed integer-lift reductions and the j=2 off-stride case. The Python recurrence runs directly in seven residue rings over six strides with independent geometric-coefficient and multiplication checks. This checkpoint replays denominatorAction_inverse and inverseSquaredPochhammer_unique for the actual finite product used by third-order f.
