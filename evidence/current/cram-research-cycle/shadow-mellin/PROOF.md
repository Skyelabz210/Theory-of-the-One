# The Mellin integral of the third-order differential shadow

For the completion H of the normalized third-order mock theta function q⁻¹f(q²⁴), set F(y) = ξ₁/₂H(iy) and F₀(y) = ξ₁/₂(project₁₁(0) H)(iy), for y > 0. Use the integer nome Q = exp(2πiz). The theorem `MockThetaAnalytic.ShadowMellin.three_hasMellin` proves absolute convergence and the values of all three integrals on Re(s) > 1.

Write C(s) = Γ(s)/(2π)ˢ and D(s) = 4L(2s−1,χ₆). The character χ₆ has value +1 on 1 mod 6, −1 on 5 mod 6, and zero elsewhere. The integral here is with respect to dy on (0,∞), weighted by y^(s−1), using the real logarithm of the positive height for the complex power.

| Integrand before weighting | Integral |
|---|---|
| F | C(s)D(s) |
| F₀ | −11^(1−2s) C(s)D(s) |
| F − F₀ | (1+11^(1−2s)) C(s)D(s) |

## Classical proof matching the declarations

1. The checked differentiation theorem for H gives the unary expansion with coefficient 4nχ₆(n) at positive square degree d=n², and zero elsewhere. At z=iy its mode is exp(−2πdy). The projected differentiation theorem selects 11 dividing n², equivalently 11 dividing n. This proves `ray_expansion` and `zero_expansion`. The first full mode has coefficient 4 at degree 1. The first selected mode has coefficient −44 at degree 121.
2. Put σ=Re(s)>1. For d>0, the integral of the absolute value of a single weighted mode equals |a(d)|Γ(σ)/(2πd)^σ, by the substitution u=2πdy. There is no constant term. Summing these masses is bounded by 4Γ(σ)/(2π)^σ times the convergent series ∑ n^(1−2σ), also for either selection. The pointwise sums on the positive ray are measurable and are dominated in integral by the sum of these masses. This proves the three absolute-integrability claims in `three_convergent` and justifies exchanging sum and integral.
3. The same substitution gives the complex Mellin integral of mode d as Γ(s)/(2πd)^s. Summing the coefficients gives C(s) times ∑ 4χ₆(n)n^(1−2s) = C(s)D(s). In the zero sector put n=11k. Multiplicativity and χ₆(11)=−1 give the factor −11^(1−2s). Subtracting the selected series gives the complementary factor. This proves `three_mellin` after normalization. Combining its equalities with absolute convergence gives the unnormalized `three_hasMellin` statement.

The factor has two independent origins. The full primary tray {2,3,5,7,11,13} already provides the mod-11 selection, while the actual signed unary coefficient provides its minus sign. For example, signed lattice roots 1 and −30029 have identical six readings and weights 4 and −120116. The theorem takes the repository's analytic function as input. It supplies no new acquisition or provenance protocol. Its domain stops at Re(s)>1. Evaluation of raw f at a cusp and analytic continuation are separate questions.

## Independent exact control at s=2

We use signed roots m=6j+1 with |m|≤1100. With v=m²y each contribution to the normalized integral is (4m/m⁴) times the physical kernel (2π)²∫ v exp(−2πv)dv. We enclose the kernel by rational lower and upper sums on 16,384 cells in [0,4], with rational bounds for π and outward-rounded exponential steps. At v≥4, the geometric majorant for the remaining integral is 12 exp(−4·2π). The omitted root sum is bounded in absolute value by 2/1100² before applying the kernel enclosure. An independent evaluator uses odd roots and the character modulo 3 through 1200, with a separate root-tail bound and the predicted factor −1/1331.

| Sector | Physical ray enclosure | Independent Dirichlet enclosure |
|---|---|---|
| Full | [3.9750558, 3.9811616] | [3.9781057, 3.9781086] |
| Zero | [−0.0029928, −0.0029848] | [−0.0029889, −0.0029888] |
| Complement | [3.9780424, 3.9841527] | [3.9810945, 3.9810974] |

All three interval pairs overlap. Halving the physical decay rate to π while keeping the normalization fixed makes all three pairs disjoint. Reversing the selected sign is also detected. The code uses integer and rational arithmetic. The all-s result comes from the Lean proof.

Checked build: [29-module source and axiom receipt](receipt.json). Exact control: [replay output](exact-replay.txt).
