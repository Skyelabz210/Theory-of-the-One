# HM01 · The shadows of Ramanujan’s seventeen originals under degree selection at 11 and 13

Only third-order **f** and **χ**, with the positive arguments and integer scales below, have the ordered scalar factors **(−11,+13)**. Third-order **φ** and **ψ** have **(+11,−13)**. In each of the five fifth-order pairs, 13 interchanges subscripts with a sign. In seventh order, 11 permutes all three components and 13 acts as −13 on each. Every selected zero residue class contains nonzero coefficients. The row identities follow by reindexing sourced unary theta series and checking a finite period. The constants reported here are for the differential shadow of the stated completed function.

## The control and an independent contrast

Write Q = exp(2πiz), Im z > 0. The completed third-order f has holomorphic part Q⁻¹f(Q²⁴). Its differential shadow has coefficient 4m at degree m² for each **signed** m ≡ 1 mod 6. Thus the coefficients at 1, 25, 49, 121, 169 are 4, −20, 28, −44, 52. In this lattice 11 reverses the signed representative while 13 preserves it. This fixes the signs and the factor four independently of the other rows. The archived Lean theorem uses this integer scale. Guerzhoy–Kent–Ono display both the native theta with first term q^(1/24) and the scaled completion on their opening page. Applying ξ to their integral, or using the chain factor √24 in passing from native to integer scale, gives 4 times the primitive integer series. [Guerzhoy–Kent–Ono, §1](https://uva.theopenscholar.com/files/ken-ono/files/125.pdf#page=1) · [Zwegers, third-order Theorem 3.6 as restated in Klein–Kupka 3.25](https://pmc.ncbi.nlm.nih.gov/articles/PMC8599414/)

Klein–Kupka independently give the native completion vector with first component q^(−1/48)φ(√q) and third component 2q^(−1/48)ψ(√q). In Definition 3.20 their respective integrands are opposite sums of the four signed residue theta series at 1, 5, 7, 11 mod 24. Corollary 3.22 multiplies the integrand by −1/√12. Evaluating at 48z gives √48 from ξ, hence +2 and −2, respectively. Dividing the third component by two yields −1 for the unmultiplied ψ in the matrix. The two unit actions on the common residue weight are +1 and −1. For ψ, the coefficients at 121 and 169 are −11,+13, exactly as for χ. Their coefficients at 1 are −1 and +1. Two selected coefficients alone would give a false classification. [Klein–Kupka, Definition 3.20, Theorems 3.21/3.23 and Corollary 3.22](https://pmc.ncbi.nlm.nih.gov/articles/PMC8599414/)

## How to read the matrix

Each summand in the second column uses the original series variable t and starts at n=0 unless specified. Write P(a;s;k) = ∏_{j=0}^{k−1}(1−asʲ), and abbreviate the finite products as follows.

- D = P(−t;t;n), E = P(−t²;t²;n), Oₖ = P(t;t²;k), B = P(−t;t²;n).
- Jₖ = P(t^(n+1);t;k), L = P(tⁿ;t;n), Tₙ = n(n+1)/2. An empty product equals one.

In the shift column, **[a,b]X** denotes QᵃX(Qᵇ), including any indicated subtraction inside X. These are the integer coordinates used for selection. Define Θ(w) = Σ_{m>0} m w(m) Q^(m²). In the ξ column a symbol denotes Θ of that weight, with its actual scalar. The last two columns give the shadow whose argument must be replaced by Q^(p²), times the indicated scalar. **Self** means the ξ column on that very row. A named partner means the complete ξ column on the partner row of the same order. Each cell was checked over a complete period and against the directly expanded signed coefficients.

| Original | Defining summand | Shift or scale | Completion in the cited basis | Primary result | ξ | Degree 0 mod 11 | Degree 0 mod 13 |
|---|---|---|---|---|---|---|---|
| 3 f | t^(n²)/D² | [−1,24]f | component 1 of 3 | Z3 Thm 3.6, GKO §1 | 4U | −11 self | +13 self |
| 3 φ | t^(n²)/E | [−1,24]φ | component 1 of 6, scalar on subgroup | KK Def 3.20, Cor 3.22, Thm 3.23 | 2V | +11 self | −13 self |
| 3 ψ | t^(n²)/Oₙ, n≥1 | [−1,24]ψ | half of component 3 of 6, scalar on subgroup | KK Def 3.20, Cor 3.22, Thm 3.23 | −V | +11 self | −13 self |
| 3 χ | t^(n²)/∏_{j=1}ⁿ(1−tʲ+t^(2j)) | [−1,24]χ | scalar on a common subgroup via f and theta quotient | W p. 63, Z3 Thm 3.6 | U | −11 self | +13 self |
| 5 f₀ | t^(n²)/D | [−1,60]f₀ | H₅,₁ component 1 of 6 | Z Prop 4.10 | 2A₀ | +11 self | −13 f₁ |
| 5 f₁ | t^(n(n+1))/D | [11,60]f₁ | H₅,₁ component 2 | Z Prop 4.10 | 2A₁ | +11 self | +13 f₀ |
| 5 F₀ | t^(2n²)/Oₙ | [−1,120](F₀−1) | H₅,₁ component 3 | Z Prop 4.10 | −A₀ | +11 self | −13 F₁ |
| 5 F₁ | t^(2n(n+1))/Oₙ₊₁ | [71,120]F₁ | H₅,₁ component 4 | Z Prop 4.10 | −A₁ | +11 self | +13 F₀ |
| 5 φ₀ | t^(n²) B | [−1,120]φ₀ | H₅,₂ component 5 of 6 | Z Prop 4.13 | C₀ | −11 self | −13 φ₁ |
| 5 φ₁ | t^((n+1)²) B | [−49,120]φ₁ | H₅,₂ component 6 | Z Prop 4.13 | C₁ | −11 self | +13 φ₀ |
| 5 ψ₀ | t^(Tₙ₊₁) D | [−1,60]ψ₀ | half of H₅,₂ component 1 | Z Prop 4.13 | −A₀ | +11 self | −13 ψ₁ |
| 5 ψ₁ | t^(Tₙ) D | [11,60]ψ₁ | half of H₅,₂ component 2 | Z Prop 4.13 | −A₁ | +11 self | +13 ψ₀ |
| 5 χ₀ | tⁿ/Jₙ | [−1,120](χ₀−2) | 2H₅,₁−H₅,₂, component 3 | F eq (2.1), Prop 2.1 | −3A₀ | +11 self | −13 χ₁ |
| 5 χ₁ | tⁿ/Jₙ₊₁ | [71,120]χ₁ | 2H₅,₁−H₅,₂, component 4 | F eq (2.2), Prop 2.1 | −3A₁ | +11 self | +13 χ₀ |
| 7 ℱ₀ (i) | t^(n²)/Jₙ | [−1,168]ℱ₀ | H₇ component 1 of 3 | Z Prop 4.5, Cor 4.6 | 2S₀ | −11 ℱ₁ | −13 self |
| 7 ℱ₁ (ii) | t^(n²)/L, n≥1 | [−25,168]ℱ₁ | H₇ component 3 | Z Prop 4.5, Cor 4.6 | 2S₁ | +11 ℱ₂ | −13 self |
| 7 ℱ₂ (iii) | t^(n(n+1))/Jₙ₊₁ | [47,168]ℱ₂ | H₇ component 2 | Z Prop 4.5, Cor 4.6 | 2S₂ | −11 ℱ₀ | −13 self |

**Primary sources.** Z3 is S. Zwegers, *Mock θ-functions and real analytic modular forms*, Thm 3.6. GKO is Guerzhoy, Kent and Ono, *p-adic coupling of mock modular forms and shadows*, §1. W is G. N. Watson, *The Final Problem*, pp. 62–63. KK is D. Klein and J. Kupka, *Completions and algebraic formulas for the coefficients of Ramanujan’s mock theta functions*. [Zwegers 2001](https://doi.org/10.1090/conm/291/04907) · [GKO](https://uva.theopenscholar.com/files/ken-ono/files/125.pdf) · [Watson scan, printed p. 63](https://www.mi.uni-koeln.de/NumberTheory/teaching/Seminare/MockTheta/pages/vortragS06.pdf#page=31) · [Klein–Kupka](https://pmc.ncbi.nlm.nih.gov/articles/PMC8599414/)

Z is S. Zwegers, *Mock Theta Functions*, Chapter 4. F is A. Folsom, *A short proof of the mock theta conjectures using Maass forms*, pp. 4144–45. The 4+10+3 inventory uses the four original third-order products in Watson and the fifth- and seventh-order conventions in Bin Chen, Thm 3.2 and eqs (3.46)–(3.48), cross-checked against the pinned original-coefficient inventory. Zwegers §4.5 distinguishes the letter from later orders. The ten fifth-order summands also appear in D. Chen and L. Wang, eqs (6.1)–(6.10). [Zwegers thesis](https://arxiv.org/pdf/0807.4834v1) · [Folsom](https://afolsom.people.amherst.edu/Folsom-PAMS-Mock-Final.pdf#page=2) · [Bin Chen](https://pmc.ncbi.nlm.nih.gov/articles/PMC6061538/) · [Chen–Wang](https://arxiv.org/pdf/1811.07686v3)

## Signed weights and proof of the degree selector

The following table specifies each odd periodic function w. The listed representatives lie strictly between 0 and half the period. Give their negatives the opposite weight and give every other class weight zero, including any nonunits. This folds all positive and negative lattice indices contributing to the same square exactly once.

| w | Period | Weight +1 | Weight −1 |
|---|---:|---|---|
| U | 6 | 1 | — |
| V | 24 | 1,5,7,11 | — |
| A₀ | 60 | 1,11,19,29 | — |
| A₁ | 60 | 7,13,17,23 | — |
| C₀ | 120 | 1,59 | 11,19,29,31,41,49 |
| C₁ | 120 | 13,47 | 7,17,23,37,43,53 |
| S₀ | 84 | 1,41 | 13,29 |
| S₁ | 84 | — | 5,19,23,37 |
| S₂ | 84 | — | 11,17,25,31 |

Let Pₚ select every Fourier degree congruent to zero modulo p. On a series with support m², primality gives p ∣ m² exactly when m=pn. Substitution proves

**Pₚ Θ(w)(Q) = p Θ(w(p·))(Q^(p²)).**

For an exponent c m² the same statement holds when c is an integer unit modulo p. Rational native exponents require a stated integer coordinate first. If p divides c, the selector retains every term. An additive shift requires solving c m²+d ≡ 0 mod p anew. On the normalized one-periodic completion the translation average commutes with ξ at bin zero. At a nonzero bin ξ conjugates the projector’s character and reverses the bin. This argument addresses the shadow of the projected completion. The holomorphic Fourier coefficients need their own selector.

For a periodic mask of period L with gcd(p,L)=1, multiplication by p permutes the residues. A nonzero row is scalar precisely when w(pr)=λw(r) for **all** residues. Necessity follows by comparing coefficients at the distinct positive square degrees. For a Dirichlet character on its units extended by zero, λ is its value at p. An arbitrary supported unary theta need not have this property. If reindexing carries one mask to a signed second mask, the two rows are related after dilation. For a general basis, apply the permutation and expand the resulting weight in that basis, checking that it belongs to its span. A scalar modular transformation on a subgroup and this eigenvector condition are separate questions.

For example, A₀(13·1)=0 while A₀(1)=1. At 7, A₀(13·7)=A₀(31)=−1=−A₁(7). At 11, all four positive representatives of A₀ permute within the positive set. Thus 5 f₀ starts with coefficient 2 at degree 1, has +22 at 121, vanishes at 169, and first contributes to the 13 bin at 91²=8281 with −182. In seventh order S₀(11)=0, S₀(55)=+1, and 5 is the first positive support root for S₁ with S₁(5)=−1. This predicts and reproduces +110 at 55² for ℱ₀. Across the whole period the row action of 11 is S₀↦−S₁, S₁↦S₂, S₂↦−S₀. Its cube is the identity on these weights. For each fifth-order pair the square of the 13 action is minus the identity on the weights. The natural two-dimensional space cannot split into real scalar 13-eigenlines; complex eigenvalues ±i require taking combinations and a consistent normalization. These statements concern the pullback of weights, before multiplying by p at each selection.

## Deriving the weights from the completions

**Third order.** Watson gives (4χ−f)(t)(t;t)∞ = 3θ₄(0,t³)². On multiplying by the same q^(−1/24) shift as f, the right-hand quotient becomes 3θ₄(0,q³)²/η(τ), weakly holomorphic of weight 1/2 on a suitable common subgroup. Its ξ vanishes. This yields the stated χ completion and quarter-shadow. Watson also identifies 2φ(−q)−f(q) = f(q)+4ψ(−q) with a theta quotient, weakly holomorphic after the same shift (the quotient of products contributes the requisite q-power). At the negative argument those two rows consequently inherit U, with coefficients 2 and −1, respectively. At the positive argument the shift z↦z+1/48 and its compensating constant introduce the phase exp(2πi(m²−1)/48) on ξ, equal to (−1)^((m²−1)/24) on its support. This changes U into V. Both 121 and 169 reverse this phase relative to 1. [Watson, p. 63](https://www.mi.uni-koeln.de/NumberTheory/teaching/Seminare/MockTheta/pages/vortragS06.pdf#page=31) · [Klein–Kupka, Def 3.20](https://pmc.ncbi.nlm.nih.gov/articles/PMC8599414/)

**Fifth and seventh orders.** Zwegers uses F=H+G with H the completion, and G a combination of R-functions. In Def 4.1 the signed summation index is ν=m/h ∈ a+ℤ, where h is the denominator of a. For a term dRₐ,ᵦ(κz) in G, the shadow contribution in H is
√(2κ) conjugate(d) Σ ν exp(2πiνb) Q^(κν²/2).
This follows by differentiating the incomplete-gamma factor as in Prop 4.2(4) with ξ=2i√y conjugate(∂/∂z̄). The integer scales below make κ=2h². Hence the prefactor for a signed root m is 2m conjugate(d) exp(2πi mb/h). The omitted fractional shifts of the native holomorphic parts are recovered by undoing the substitution in the matrix. [Zwegers, Definitions 1.14 and 4.1, Proposition 4.2](https://arxiv.org/pdf/0807.4834v1)

- For f₀ and f₁, set τ=60z in H₅,₁. G uses R at 30τ, h=30, b=5/2. Residue pairs for components 1 and 2 are (1,11) and (13,23) with coefficients (ζ₁₂,ζ₁₂⁻¹) in each pair. The folded weights are 2A₀ and 2A₁. In H₅,₂ the correction reverses sign and the native ψ components carry a factor of two.
- For F₀ and F₁, set τ=240z, h=60. Their positive-argument components 3 and 4 use b=0, signed residue lists (19,29,49,59) and (13,23,43,53) with coefficients (−1,−1,+1,+1)/2 in G₅,₁. Folding yields −A₀ and −A₁. For positive-argument φ₀ and φ₁ use H₅,₂ components 5 and 6. In G₅,₁ keep the same respective residue lists, set b=5/2 and replace the coefficients by ζ₂₄^k/2 with k=(−5,5,1,−1) and (1,−1,−5,5). Reversing G for H₅,₂ yields C₀ and C₁. Forgetting the phases would give the wrong 11 action.
- Folsom gives χ₀=2F₀−φ₀(−t) and χ₁=2F₁+t⁻¹φ₁(−t). The combination 2H₅,₁−H₅,₂ in components 3 and 4 therefore has three times the respective H₅,₁ shadow. In component 3 the constant adjustment is χ₀−2. In component 4 the half-argument factor q^(−1/2) changes 71/240 to −49/240 for φ₁. Folsom’s separate integrals in Prop 2.1 recover the same b=0 residues and the factor three. [Zwegers, Props 4.10, 4.13, 4.14](https://arxiv.org/pdf/0807.4834v1) · [Folsom, eqs (2.1)–(2.2) and Prop 2.1](https://afolsom.people.amherst.edu/Folsom-PAMS-Mock-Final.pdf#page=3)
- For seventh order put τ=168z, h=42, κ=21·168. The native vector order is **0,2,1**. In the G₇ display before Prop 4.5 the pairs (13,41), (11,25), (23,37) use b=−1/2, −5/2, −3/2 respectively. After the outer minus is extracted the ζ₈₄ exponents are (−13,1), (29,−41), (15,−27). On replacing m by m+42 the phase reverses, giving period 84. Folding the signed integers with the outer minus retained yields 2S₀, 2S₂, 2S₁. [Zwegers, Prop 4.5 and Cor 4.6](https://arxiv.org/pdf/0807.4834v1)

## Conventions and limits of the evidence

The fifth-order F₀ and seventh-order ℱ₀ have different numerator exponents, denominators, shifts and vectors. The pinned fifth-order χ₀ and seventh-order ℱ₀ share a denominator row, but the numerators are tⁿ and t^(n²). Their shadows already disagree on which prime permutes the components. The fifth-order ψ₀ here starts at t and ψ₁ at 1. A source using 1+2ψ₀ requires its constant and factor conversion before comparison. Folsom p. 4143 prints n²+n for the numerator exponent of χ₀, which would kill its linear coefficient. The standard χ₀ has coefficient 1 at t, agrees with the Watson identity on her next page, and is the convention used in Prop 2.1 here. The IMSc letter-transcription link did not resolve in the web reader. The inventory and shifts above use the displayed papers and source-indexed repository controls. Watson’s later ω, ν, ρ and order-ten functions are outside the original seventeen. [Chen, Thm 3.2 and §3](https://pmc.ncbi.nlm.nih.gov/articles/PMC6061538/) · [Folsom pp. 4143–44](https://afolsom.people.amherst.edu/Folsom-PAMS-Mock-Final.pdf) · [Zwegers §4.5](https://arxiv.org/pdf/0807.4834v1)

At the pinned revision, ThirdOrderRows proves coefficient evaluation for the reciprocal-square rows defining f. MockCompletion identifies ξ of the full f completion with 4 times the primitive shadow. ShadowReadings observes degree-labeled coefficients in the primary frame and proves prefix/fiber properties for the parity reciprocal, eta sign and moment. The current replay of the repository’s f checker tested this route from actual formal f coefficients modulo 30030 through input degree 4267. The other sixteen shadow rows here come from their source completions. A same-source decoder from their residue readings remains unestablished. A source Fourier coefficient and its arithmetic residues have different evidence requirements. The comparison uses no added CRAM lanes, winding payload, mixed-radix reconstruction or invented sister readings. The Safe Basis stays {2,3,5,7,11,13}.

FifthSeventhHolomorphic establishes convergence, holomorphicity and coefficient evaluation for χ₀ and ℱ₀. Applying ξ to either holomorphic function alone gives zero. The nonholomorphic summand in its completed form is what supplies the mask above. FOREvenRoot.normalized_fPackets_tendsto_fkty obtains a **cusp value** by taking a radial limit after subtraction, phase and scale. Its output is fktyPhi(x) for rational x of even reduced denominator. None of these operations supplies a weight-3/2 differential shadow on the upper half-plane. Historical Lean audits, published analytic theorems, the reindexing proof here, and the finite Python checks are individually identified in RECEIPT.md.

**Next decision.** For a first comparative formalization beyond f, fifth-order (f₀,f₁) is a small test of the essential new behavior. Two period-60 masks give a signed swap at 13 and scalar +11 at 11, with no half-argument branch. The separate work item is to connect those masks to the analytic completion in Lean. A coefficient-reading reconstruction for this pair would need its own theorem.