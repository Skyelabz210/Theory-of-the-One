# Proofs and scope

All character weights in the computation are integers. For the analytic interpretation the L-series is ∑w(n)n⁻ˢ over n≥1, with its standard continuation. The additive Gauss convention is exp(+2πia/q). A shadow degree d and a completion projector r have opposite sign in the repository convention.

## Primary routing

Write p=n mod 2 and u=n mod 11, where n is signed and the remainders are Euclidean. Among u and u+11 exactly one has parity p. Its mod-22 class is therefore

    read22(p,u) = (u+11·((p−u) mod 2)) mod 22.

This proves `read22_correct`. It implements the integer-specialization target-lane projection for the two actual primary readings. For the full Safe Basis M=30030 the reduced target period is 22/gcd(M,22)=1. The coefficient of any proposed winding is zero modulo 22. Consequently the repository's `transduceTray` produces the same singleton result for every proposed winding, proving `reduced_period` and `primary_transduction`. The runtime route needs neither a sister acquisition nor a stored quotient.

Set χ(n)=0 for n divisible by 11, +1 for n mod 11 in {1,3,4,5,9}, and −1 otherwise. These five residues are the distinct nonzero squares. Hence χ is the Legendre symbol (n/11). Reducing to the eleven representatives also proves the named Lean equality `chi_eq_legendre`. Define ψ(n)=χ(n) for odd n, zero otherwise. Its restriction to units modulo 22 is the pullback along reduction to units modulo 11. Both χ and ψ evaluated at the returned mod-22 class equal their values at n, proving `route`. Multiplicativity of χ follows from the quadratic character law. A product is odd exactly when both factors are odd, giving multiplicativity of ψ. Since −1 is a nonsquare modulo 11, both characters are odd. These are `primitive_mul`, `induced_mul` and `odd_characters`.

The conductor of χ is 11: it is nontrivial and 11 is prime. The conductor of ψ divides 11 by induction, and it is nontrivial (on the units 1 and 13 it takes opposite signs). Its values on all integers have least period 22. To see the two logically needed lanes, restrict the observer by deleting parity. The sources 1 and 15016 agree on every odd primary lane, while ψ is 1 and 0. Deleting 11 instead leaves 5 and 2735 indistinguishable on every retained primary lane, while ψ is +1 and −1. This proves the collision assertions in `omitted_lanes`. Both pairs are distinguished unconditionally by the full primary. The replay also injects an equal-valued reading from a different event with the same primary address. The in-process reference checks its event identity before evaluating. Same-source, operation, phase and epoch are issuance assumptions; a caller who can forge the expected event can forge this test.

## Moments and L-values

For j=0,1,2 put Sⱼ(w)=∑ₐ₌₁ᵠ aʲw(a), including the zero weight at a=q. For χ the positive residues are 1,3,4,5,9 (sum 22) and the negative residues are 2,6,7,8,10 (sum 33). For ψ the positive residues are 1,3,5,9,15 (sum 33) and the negative residues are 7,13,17,19,21 (sum 77). Squaring the same representatives gives second moments −121 and −968. Thus the triples are (0,−11,−121) and (0,−44,−968). Also χ(2)=χ(−1)=−1. These evaluations prove `moments`. The numerators qS₀−2S₁ are 22 and 88, proving `cleared_values`.

For Re(s)>1, absolute convergence permits grouping the Dirichlet series by classes modulo q. This gives q⁻ˢ∑w(a)ζ(s,a/q). Continuing this finite expression to s=0 and applying ζ(0,x)=½−x yields L(0,w)=S₀/2−S₁/q. The two exact numerators divided by 2q give 1 and 2. This step evaluates the continued function; at s=0 direct summation of the periodic coefficients is not convergent. [DLMF 25.15.3](https://dlmf.nist.gov/25.15.E3) · [DLMF 25.11.14](https://dlmf.nist.gov/25.11.E14)

Independently, deleting the even terms subtracts χ(2)χ(n/2) from the n-th coefficient when n is even. At an even n this cancels χ(n) by multiplicativity; at an odd n it leaves χ(n). This proves `delete_even_terms` over signed integers. Summing on the half-plane of absolute convergence and continuing gives L(s,ψ)=(1−χ(2)2⁻ˢ)L(s,χ). At zero the factor is 2. The Lean proof stops at the coefficient identity and cleared integer numerators for this analytic argument. [Dirichlet Euler product](https://dlmf.nist.gov/25.15.E2)

## Gauss sums and the imprimitive frequency control

For a weight w and root z the finite packet sums w(a)zᵃ for 0≤a<q. Induction on q gives `packet_eq_sum`. The two weight tables give these integer polynomials:

    T(z) = z − z² + z³ + z⁴ + z⁵ − z⁶ − z⁷ − z⁸ + z⁹ − z¹⁰
    U(t) = t + t³ + t⁵ − t⁷ + t⁹ − t¹³ + t¹⁵ − t¹⁷ − t¹⁹ − t²¹.

Let H(z)=1+z+⋯+z¹⁰. The named polynomial certificates give the following exact products in any commutative ring. Each follows by multiplying the displayed coefficients.

    T(z)² + 11 = H(z) · (11−11z+z²−3z³+5z⁴−3z⁵+z⁶−3z⁷+5z⁸−3z⁹+z¹⁰)
    U(z) − T(z²) = H(−z) · (z+2z⁴+2z⁵−2z⁷−2z⁸−z¹¹)
    U(z) − T(z) = H(z) · (z²−z³−z⁴+z⁵+z⁶−z⁷+z⁸−z⁹+z¹⁰−z¹¹).

These are `gauss_square_certificate`, `induction_certificate` and `even_frequency_certificate`. For any primitive eleventh root z in a field, z≠1 and (z−1)H(z)=z¹¹−1=0, so T(z)²=−11. For any primitive 22nd root t, t² has order 11, t¹¹=−1 and t≠−1. From (t+1)H(−t)=t¹¹+1 it follows that H(−t)=0. Hence U(t)=T(t²), and both squares are −11. These prove `gauss11_squared` and `gauss22_induced`. At frequency two, U(t²)=T(t²) by the third identity. The induced coefficient ψ(2) is zero. Thus the primitive formula that multiplies the base Gauss sum by the character at the frequency fails for this induced character. This is `even_frequency`.

There is a second way to see the sign in U(t)=T(t²). Put z=t². The odd representative a of a mod-11 class satisfies tᵃ=−z⁶ᵃ, since z⁶=t¹²=−t. Multiplication by 6 permutes the nonzero mod-11 classes and χ(6)=−1. The two minus signs cancel. For t=exp(+2πi/22), complex conjugation reverses the sign of the primitive sum because χ is odd. Its imaginary part is positive: in the sum of sines for residues 1,3,4,5,9 the only negative term is sin(18π/11)=−sin(4π/11). The term sin(6π/11)=sin(5π/11) exceeds its magnitude. Thus under this particular complex convention the common value is +i√11. This last choice of complex square-root sign is justified here classically.

The independent replay derives χ from squares, checks it against Euler's criterion, and performs convolution and monic polynomial division over the integers. It tests every additive frequency in each ring. In the basis 1,z,…,z⁹ of the eleventh cyclotomic quotient it obtains (1,2,0,2,2,2,0,0,0,2). In the 22nd quotient both U(t) and T(t²) have basis coefficients (−1,2,0,2,−2,2,0,0,0,2). A cyclic convolution before quotienting gives −10 at zero and 1 at all ten nonzero indices; applying H(z)=0 again gives −11.

## The precise shadow comparison and composition

On a positive unary Fourier degree d the repository's actual `shadowCoeff` can be nonzero in exactly the sectors 0,1,3,4,5,9. The five nonzero sectors are the positive values of χ. Sector zero also occurs: m=11 has unary weight −11. The finite support theorem and the eleven-entry table therefore prove `degree_mask`. The differential shadow of the normalized third-order completion q⁻¹f(q²⁴) projected at r selects the unary degree −r. Specifically, ξ₁⁄₂(Pᵣ f̂) vanishes identically exactly when χ(r)=+1; this is `completion_mask`, obtained from the existing upper-half-plane iff and the table. The statement quantifies over every point above the real axis. The projections Pᵣ f̂ themselves have nonzero holomorphic coefficients in all five sectors. For m=1 and 23, the mod-22 inputs and character values agree but the actual unary weights are +1 and −23. This proves `multiplier_control` and exhibits what information is lost by looking only at the residue mask.

Finally, for each signed n suppose p(n)=n mod 2 and u(n)=n mod 11. By `route`, applying the readout to those observations gives exactly χ and ψ as functions. Substituting these two equalities into the moment and Gauss theorems proves `routed_experiment`. An independent run acquired signed primary events once per packet position, fed the readout to the downstream computations and compared their moments and all 33 additive phases with a direct square-residue implementation.

## Five surviving projected completions

| Sector r | First index n | Fourier exponent 24n−1 | Coefficient |
|---:|---:|---:|---:|
| 1 | 1 | 23 | +1 |
| 3 | 2 | 47 | −2 |
| 4 | 8 | 191 | −6 |
| 5 | 3 | 71 | +3 |
| 9 | 5 | 119 | +3 |

**Classical proof.** Write Q=exp(2πiz). The holomorphic part is Q⁻¹f(Q²⁴). A monomial with exponent k survives Pᵣ precisely when k≡r mod 11, by the finite geometric sum over translations. The repository's convergent nonholomorphic terms have horizontal frequencies −m². Their amplitudes depend only on the height. Horizontal projection commutes with the convergent sum at positive height, and no negative square modulo 11 is in the five listed sectors. Thus the entire projected correction in those five sectors is zero. The first possible n in each remaining holomorphic series is the unique n in [0,10] with 24n−1≡r mod 11. Its coefficient in f follows directly by expanding the defining summands q^(j²)/∏_{h=1}^j(1+q^h)² up to n. The independent replay also enumerates all signed ranks of partitions through n=10.

To verify a value rather than just its leading coefficient, take z=i log(2)/(2π), so Q=1/2. Write aₙ=[qⁿ]f(q). At radius 1/2 the absolute coefficient mass is bounded by ∑ⱼ 2^(−j²)4^j. Each inverse-square factor has absolute coefficient mass (1−2^(−h))⁻²≤4. The first three majorants are 1, 2, 1; the fourth is 1/8, with successive ratios thereafter at most 1/32. Their sum is less than 5. Therefore |aₙ|≤5·2ⁿ. After factoring Q^(24n₀−1), a sector with first index n₀ has residual tail at most 5·2^(n₀)∑_{j≥1}2^(−253j)=5·2^(n₀)/(2^253−1)<1. This proves nonvanishing since each leading magnitude is at least one. This common-point argument is classical. New Lean proofs certify the five coefficients and labels, and the literal positive-frequency projection at exponent 23. The original Lean differential-shadow equivalence is retained.


For the impulse supported only at a<q, every term in the finite packet vanishes except its term zᵃ, proving `packet_impulse`.
