# Two-bit transport across mock theta orders 5, 7 and 3

**Scope:** classical all-degree identities in (Z/4Z)[[q]], with an exact replay through degree 1,800. No Lean, analytic completion, or historical-intent claim. The source packets are the original degree-indexed coefficients modulo 4 plus explicitly identified auxiliary parity streams. No target coefficients enter either construction.

Let E_m = product_{n>=1}(1-q^(mn)) and P = 1/E_1. [Wang, Theorem 4.1](https://arxiv.org/pdf/2007.03664) proves that the third-order f is P modulo 4; pairing the ±n terms in Watson’s expansion shows that f/P − 1 is 4 times an integer series. The first term of that series is −q², so P already aliases the target at degree 2 modulo 8. Any third-bit construction has to distinguish them.

## Source corrections

Use g_3(x,Q) = sum_{n>=0} Q^(n(n+1))/((x;Q)_{n+1}(Q/x;Q)_{n+1}), with the convention of [Chen, §2](https://link.springer.com/article/10.1186/s13660-018-1748-1). Only its parity is needed below.

- Fifth-order: take f₀+2q²g₃(q²,q¹⁰) and f₁+2q³g₃(q⁴,q¹⁰). By Chen (3.22), (3.27), their product is E₅⁵/(E₁ E₁₀²). Indeed the two theta components multiply to that ratio by J_{1,5}J_{2,5}=E₁E₅ and J_{5,10}=E₅²/E₁₀. Since (1−x)^4≡(1−x²)^2 mod 4, the product reduces to E₅/E₁.
- Seventh-order: take 2+2qg₃(q,q⁷)−F₀, F₁/q−2qg₃(q²,q⁷), and F₂−2q²g₃(q³,q⁷). Chen (3.46)–(3.48) gives J_{a,7}²/E₁ for a=3,1,2; the product is E₇⁴/E₁ because the three J factors together cover the six nonzero classes mod 7 and include the zero class thrice. The extra factor E₇⁴/E₂₈ is congruent to E₁₄²/E₂₈. Expanding this as the product of (1−q^(14n))/(1+q^(14n)) gives 1+2 Σ_{m>=1}q^(14m²) mod 4: the divisor count is odd exactly for squares. This factor is its own inverse mod 4. Multiplying by it gives E₂₈/E₁.

For b=5,28, consecutive copies of E_b/E₁ at q, q^b, q^(b²), … telescope coefficientwise to P. All denominator factors have unit constant coefficient; the seventh-order q-shift removes a known leading degree, not an arithmetic inverse of a nonunit. Every coefficient uses only finitely many ladder levels.

## Replay and limits

Run `node verify.cjs`. The runner derives originals and auxiliaries directly from their definitions with residue add/multiply; the unrestricted partition product and original third-order f are held-out controls. Both corrected routes match all 1,801 coefficients. Uncorrected fifth route first disagrees at degree 2 (0 versus 2); uncorrected seventh at degree 1 (3 versus 1); omitting only the square correction at degree 14 (1 versus 3).

The corrections use independent auxiliary reads, not information recovered from the parity of the originals. The product identities also supply a direct partition-only baseline; the result is a transport identity, not an optimality or speed claim. It does not supply a bridge to a radial limit, a general signed shadow recovery, or evidence of historical intent.
