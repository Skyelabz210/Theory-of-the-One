# Exact uniqueness from a pressure denominator bound

## Conditional unique lift using all four real embeddings

Let K=Q(α), α=ζ16+ζ16⁻¹, and use the integral power basis 1,α,α²,α³. A candidate is A/d with A in Z[α], positive d coprime to the observed period P. The inert prime-11 chart gives the whole coefficient tuple: Frobenius on the four real primitive phase conjugates has order four, and the discriminant 2048 is prime to 11. At each split prime, use all four phase readings and invert their Vandermonde matrix. Both routes give actual coefficient congruences, not just one evaluation. Current P is 11^20 alone or its product with the two split-prime cubes.

Suppose two candidates A/d and C/e agree modulo P and all their conjugate values lie in the four independently proved intervals of lengths ℓ_i. Then A e−C d=P B for some B in Z[α]. If the candidates differ, its nonzero algebraic norm is an integer multiple of P⁴. But direct products of the four real embeddings give
```
|Norm(A e−C d)| ≤ (de)^4 · product_i ℓ_i.
```
Hence separate denominators d,e≤H are sufficient for uniqueness when H⁸ product_i ℓ_i < P⁴. For a known common denominator D, use D⁴ product_i ℓ_i < P⁴ instead, applying the same argument to A−C. This needs no bound on the individual numerator coordinates and is a strict sufficient condition, not a claim that a candidate exists or that the actual trajectory's denominator meets it.

`node denominator-window.cjs` computes the exact largest integers allowed by these strict inequalities, including the next-integer rejection. With the three observed periods, the two separate-denominator thresholds are approximately 5.28×10⁵¹ and 3.43×10⁵¹. For a common denominator the two caps are approximately 2.79×10¹⁰³ and 1.18×10¹⁰³. The tighter mode determines the simultaneous window. Because the energy-preserving alias family has unbounded denominators, this result and that alias are compatible. The next question is now a declared source-derived denominator cost, not a guess that more digits give the real pressure.

An explicit prime-11 basis control: in the published reduction z⁴+3z²−1=0, α=4z+z³. The columns for 1, α, α², α³ reduce to (1,0,0,0), (0,4,0,1), (5,0,2,0), (0,0,0,7) in the z basis. Their determinant is 1 mod 11. Thus coefficient-wise congruence in that chart does carry over to the integral α basis at width 20; this is not inferred from a single real phase sample.
