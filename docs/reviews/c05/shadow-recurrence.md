# Crank parity and the signed unary coefficients

Let `corrected n` be the sum of (−1) to the ordinary crank over the actual partitions of n, with two subtracted at n=1. The first two coefficients are 1 and −3. The all-degree identification of this input with the Euler quotient was first submitted with its standalone receipt in [research PR #5](https://github.com/Skyelabz210/Theory-of-the-One/tree/17cb577940c7487bdb0affe3a4885cf55637700d/evidence/current/cram-research-cycle/c05-literal-crank). The proof is now a regular package import. Its original [classical argument](ordinary-crank.md) includes the treatment of partitions without ones.

Write E for the formal Euler product. Define wₙ as coefficient n of E(q)² times the corrected series. Through degree J, the first J Euler factors suffice. Independently define sₙ by the repository's signed square readout at degree 24n+1. If that number is m², the readout is +m for m≡1 mod 6 and −m for m≡5 mod 6. Other degrees give zero. In particular, s₀=1, s₁=−5 and s₂=7.

## The proved reduction

For every n>0 the weighted crank coefficients satisfy

    n wₙ = −Σ_{j=1}ⁿ j Σ_{m=1}^{⌊n/j⌋} (3 + 2(−1)^(m−1)) w_{n−jm}.

Replacing w by s on both sides gives the matching statement for the signed input. Lean proves that this one identity for every positive n is **equivalent** to equality of the weighted crank and the signed unary coefficients on every prefix. It also proves the equivalence for each fixed cutoff J. [Formal statements](../../../formal/universal/CrankShadowRecurrence.lean)

To see the recurrence, logarithmically differentiate the finite product ∏(1−qʲ)³/(1+qʲ)² using D=q d/dq. A numerator factor contributes −j qʲ/(1−qʲ), and an inverse positive factor contributes −j qʲ/(1+qʲ). Expanding these two geometric series gives the multiplier 3+2(−1)^(m−1). The Lean argument uses the repository's formal binomial divider and proves the product rule coefficient by coefficient over the integers. At fixed degree n only j≤n and jm≤n contribute.

Grouping terms by k=jm gives the single convolution kernel −5σ₁(k)+4·[2 divides k]·σ₁(k/2). Indeed the weight is −5j when k/j is odd and −j when k/j is even. The second sum therefore restores four times the divisors of k/2. Lean states its theorem in the double-sum form above. The replay checks this regrouping independently.

Each positive degree on the right uses earlier coefficients. Two integer series with the same constant term and the same recurrence agree by induction, since multiplication by the positive integer n is injective on ℤ. This is an integer statement. Cancellation by n in an arbitrary residue ring requires its own justification. The normalization and the choice of signed input matter: using the unsigned square root gives +5 in degree one; omitting the crank singleton correction gives −3 after Euler-square weighting. The signed target is −5.

## Replay and the all-degree proof

From the repository root run `python3 -I tools/check_crank_parity.py`. It enumerates 99,133 partitions through size 36, checks the crank and Euler-square coefficients through degree 100, and checks the sparse signed input against the divisor recurrence through degree 4,096. Dropping the even-divisor correction first gives 10 in place of 14 at degree two. Run `python3 tools/verify_profinite_mock_theta.py --lean /path/to/pinned/lean` for the package build, axiom audit and smoke suites.

The two coefficient streams agree in every degree. Lean proves this through the weighted quintuple-product specialization, in `CrankCompose.all_degree_crank_shadow`, so by the equivalence above the recurrence also holds for s at **all** n. [All-degree proof](quintuple-composition.md) · [Lean source](../../../adapters/MockThetaAnalytic/CrankComposeFinal.lean) Transport to an analytic completion uses the separately normalized analytic theorems and their convergence hypotheses.
