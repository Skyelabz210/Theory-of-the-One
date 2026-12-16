# Ordinary crank parity and the Euler quotient

Write E(q)=∏_{j≥1}(1−qʲ). For the repository's decreasing partitions λ let c(λ) be its ordinary crank. The empty partition has crank zero. Define Oₙ=Σ_{λ⊢n}(−1)^c(λ) and Cₙ=Oₙ−2·[n=1]. All infinite expressions here denote formal power series over the integers. Only finitely many factors or summands affect a given degree.

**Theorem.** For every n≥0 and J≥n, Cₙ is coefficient n of ∏_{j=1}^J (1−qʲ)/(1+qʲ)², exactly the repository's `QuantumRadial.crankEuler (−1) (−1) J n`. Consequently

    Σ Cₙ qⁿ = E(q)/∏(1+qʲ)² = E(q)³/E(q²)².

The last equality uses (1−qʲ)(1+qʲ)=1−q²ʲ. All denominators have constant coefficient one. In particular the ordinary signed sum itself has degree-one coefficient −1. The Euler quotient has −3.

## Divide literal partitions into disjoint classes

Let t be the number of ones. For t>0, c(λ) is the number of parts strictly greater than t, minus t. The t ones supply (−q)ᵗ. Each occurrence of a part j≥2 then contributes +qʲ for j≤t and −qʲ for j>t. An arbitrary multiplicity sums a geometric series. If parts are bounded by J≥t, the t-ones generating series is

    (−q)ᵗ · ∏_{j=2}^t (1−qʲ)⁻¹ · ∏_{j=t+1}^J (1+qʲ)⁻¹.

In Lean, deleting one largest allowed part is the second branch of the existing partition enumerator. This deletion preserves the number of ones when j≥2 and toggles the sign exactly when j>t. At maximum part 1 the only partition of n is 1ⁿ. These facts prove sector_base, sector_step and sector_divide, including the exact match to MockTheta.divideBinomial. The count of ones is at most n. Thus summing the sectors through any cap J≥n visits each enumerated partition once, proving ordinary_eq_sectors and ordinary_at_cap.

In the t=0 class the empty partition contributes one. For each possible largest part j≥2 remove its first occurrence. The remaining parts are arbitrary in [2,j] and the sign is (−1)ʲ, independent of any repetition of j. Hence

    Z_J = 1 + Σ_{j=2}^J (−q)ʲ ∏_{i=2}^j (1−qⁱ)⁻¹.

The unsigned counts in [2,j] obey the same remove-one-part recurrence with sign +1. This proves zero_base, clean_step and zero_step. For the singleton [1], the literal crank is −1. Subtracting two at this degree gives corrected_one.

## Sum the classes

For a rigorous finite calculation at any cutoff, choose B=N+1≥1 and evaluate in a commutative ring with qᴮ=0. Every 1±qʲ, j≥1, is a unit by a finite geometric series. Define

    U_t = ∏_{i=1}^t (1−qⁱ)⁻¹,     V_t = ∏_{i=1}^t (1+qⁱ)⁻¹,
    H_t = ∏_{i=1}^t (1+qⁱ)/(1−qⁱ),     x = −q.

At cap B the t>0 term above equals xᵗ(1−q)V_B H_t. The zero-ones term becomes

    Z_B = 2q + (1−q) Σ_{t=0}^B U_t xᵗ.

Indeed the t≥2 terms are exactly the largest-part terms in Z_B. The t=0 and t=1 terms together give (1−q)−q; adding 2q leaves one.

For any h₀,…,h_T satisfying (1−qⁱ⁺¹)hᵢ₊₁=(1−a qⁱ)hᵢ for i<T, put P(x)=Σ_{i=0}^T hᵢxⁱ. Equating like powers gives the exact polynomial identity

    (1−x)P(x) = (1−a x)P(qx) + (a qᵀ−1)h_T xᵀ⁺¹.

All interior coefficients cancel by the recurrence. This proves finite_remainder, including the endpoint term. If xᵀ⁺¹=0 and xqᵀ=0, iterate the identity at x,qx,…,qᵀ⁻¹x. Clearing factors before each step gives finite_product,

    ∏_{i=0}^{T−1}(1−xqⁱ) P(x) = ∏_{i=0}^{T−1}(1−axqⁱ) h₀.

Apply this first with T=B, x=−q, h_t=U_t and a=0. It gives Σ U_t xᵗ=V_B. Apply it again with h_t=H_t and a=−q. It gives

    V_B⁻¹ Σ H_t xᵗ = ∏_{i=1}^B (1−qⁱ⁺¹).

Combine Z_B with the t>0 sum and subtract 2q. The missing t=0 contribution in the second sum cancels the first finite sum. Multiplication by V_B⁻² gives ∏_{i=1}^B(1−qⁱ), since qᴮ⁺¹=0. These are the nilpotent-ring identities corrected_euler and corrected_eta_quotient. Lean supplies the needed units by finite geometric sums. No q-binomial identity is assumed.

## Recover exact integer coefficients

The repository's formal binomial divider is a two-sided inverse to multiplication by 1+u qʲ. Horner evaluation through degree N at qᴺ⁺¹=0 takes a j-step coefficient shift to multiplication by qʲ. Its recurrence for crankEuler therefore has the same cleared product as the literal sum. Every factor with index greater than N evaluates to one. Both evaluations agree at any allowed cutoff J≥N.

Here is the separation argument used by corrected_eq_crankEuler and ordinary_parity_product. Fix J and suppose both coefficient lists agree below n≤J. Let D be their integer difference in degree n, b=|D|+2, L=bⁿ⁺¹, and evaluate at q=b in ℤ/Lℤ. The common lower coefficients cancel. Equality implies bⁿD=0 modulo L. Since |bⁿD|<L, bⁿD=0 as an integer, so D=0. Strong induction includes n=0. Choosing b from a hypothetical discrepancy proves an equality of integers; it is a proof device, with no runtime observation or winding requirement.

## Scope and controls

The unrestricted coefficient equality is kernel-checked. The separate exact Python replay enumerates 99,133 literal partitions through size 36, checks each ones-class, and compares 101 coefficients with direct division of E(q)³ by E(q²)². Modulo 11, (7) and (3,1,1,1,1) share a crank residue but contribute opposite signs. A producer providing only that residue needs parity or other sufficient source evidence to supply the sign. The replay also detects dropping the singleton correction and using the degree-zero product at degree one.

The next independent C05 statement is the weighted Euler-square specialization (or the requisite quintuple-product identity plus its derivative). The earlier derivative bridge has explicit product and analytic hypotheses. This checkpoint supplies the ordinary-crank input identity. The differential ξ action and acquisition from actual residue observations are separate theorems and contracts. N02 is outside this checkpoint.

The [subsequent recurrence theorem](shadow-recurrence.md) gives a second formal route to the remaining weighted specialization.
