# Infinite third-order \(f\) completion and exact mod-11 shadow sectors

## A01 — the differential identity for every upper-half-plane point

Let \(z=x+iy\), \(y>0\), \(Q=e^{2\pi iz}\), and define
\[
 f(u)=\sum_{n\ge0}\frac{u^{n^2}}{\prod_{j=1}^n(1+u^j)^2},\qquad
 \varepsilon_m=\begin{cases}1&m\equiv1\pmod6,\\-1&m\equiv5\pmod6,\\0&\text{otherwise}.\end{cases}
\]
At \(m=0\) use \(\varepsilon_0=0\). The exact functions audited in Lean are
\[
 M(z)=Q^{-1}f(Q^{24})+\sum_{m\ge1} A_m(y)Q^{-m^2},\qquad
 A_m(y)=-2\varepsilon_m\operatorname{erfc}(2m\sqrt{\pi y}),\qquad
 \Theta(z)=\sum_{m\ge1}\varepsilon_m mQ^{m^2}.
\]
In particular the holomorphic part has a \(Q^{-1}\) term and starts thereafter with \(Q^{23}\). The shadow is the signed unary series \(Q-5Q^{25}+7Q^{49}-11Q^{121}+\cdots\). The Lean function is a sum over all natural indices with a zero mode at \(m=0\).

The \(f\) series is holomorphic on \(|u|<1\). On \(|u|\le\rho<1\) the \(n\)-th term has norm at most \(\rho^{n^2}(1-\rho)^{-2n}\). Its \(n\)-th root tends to zero for \(0<\rho<1\); the case \(\rho=0\) is immediate. All denominators are nonzero there, and the locally uniform sum is holomorphic. Composing with \(Q^{24}\) and multiplying by \(Q^{-1}\) therefore gives a holomorphic function on \(y>0\).

The complementary error function is \(1-\frac2{\sqrt\pi}\int_0^u e^{-t^2}\,dt\). For \(u>0\) the Gaussian integral gives \(\operatorname{erfc}(u)=\frac2{\sqrt\pi}\int_u^\infty e^{-t^2}dt\le e^{-u^2}/(u\sqrt\pi)\), using \(t/u\ge1\) in the tail. Differentiation of the amplitude gives
\[
 A_m'(y)=4\varepsilon_m m y^{-1/2}e^{-4\pi m^2y}.
\]
On \(y\ge a>0\), a mode has norm at most \(e^{-2\pi m^2a}/(\pi m\sqrt a)\). The \(x\) derivative has norm at most \(2m e^{-2\pi m^2a}/\sqrt a\), and the \(y\) derivative at most \(6m e^{-2\pi m^2a}/\sqrt a\). These estimates follow by the product rule and \(|Q^{-m^2}|=e^{2\pi m^2y}\). The Gaussian bounds are summable, so on a neighborhood of every upper-half-plane point, the full correction is real differentiable and its derivative is the sum of the real derivatives. This is a proof about the infinite function.

For \(\partial_{\bar z}=(\partial_x+i\partial_y)/2\) and \(\xi_{1/2}U=2i\sqrt y\,\overline{\partial_{\bar z}U}\), the holomorphic part contributes zero. In a mode \(\partial_{\bar z}(A_m Q^{-m^2})=(i/2)A_m' Q^{-m^2}\). Conjugating and multiplying by \(2i\sqrt y\) gives \(\sqrt y A'_m\overline{Q^{-m^2}}=4\varepsilon_m mQ^{m^2}\). The last equality uses \(e^{-4\pi m^2y}\overline{Q^{-m^2}}=Q^{m^2}\). Summing proves \(\xi_{1/2}M(z)=4\Theta(z)\) for every \(y>0\).

Lean covers this at `hasSum_radialF`, `differentiableAt_normalizedF`, `summable_nonholomorphicModes`, `hasFDerivAt_nonholomorphicPart` and `xiHalf_mockCompletion`. The series calculus uses Mathlib's locally uniform limit and real derivative interchange theorems, along with the Gaussian tail estimates in the adapter. No modular-transformation assumption is used in the differential argument.

## A02 — exact projected equivalence

For \(r\bmod11\), use \(\zeta=e^{2\pi i/11}\) and \(P_rU(z)=11^{-1}\sum_{j=0}^{10}\zeta^{-rj}U(z+j/11)\). Real horizontal translation leaves the height unchanged. Conjugate linearity of \(\xi_{1/2}\) conjugates the finite Fourier factors, giving \(\xi_{1/2}P_rU=P_{-r}\xi_{1/2}U\). For \(\Theta\), absolute convergence permits reordering eleven translates and the mode sum. Exact character orthogonality then gives
\[
 \xi_{1/2}(P_rM)(z)=4\sum_{m^2\equiv-r\ (11)}\varepsilon_m mQ^{m^2}.
\]
The square classes mod 11 are \(0,1,3,4,5,9\), giving the identically zero projected classes \(1,3,4,5,9\).

For the converse, each remaining bin has a nonzero coefficient. The table gives the leading witness in each bin. A signed label \(m\equiv1\pmod6\) contributes \(4m Q^{m^2}\), and its negative cannot also lie in that same signed class. Hence its amplitude cannot cancel at its square exponent.

| Completion class | Signed leading label | Degree | \(\xi_{1/2}\) coefficient |
|---:|---:|---:|---:|
| 0 | −11 | 121 | −44 |
| 2 | 19 | 361 | 76 |
| 6 | 7 | 49 | 28 |
| 7 | 13 | 169 | 52 |
| 8 | −5 | 25 | −20 |
| 10 | 1 | 1 | 4 |

If the least occupied positive absolute index in a bin is \(k\), divide the bin by \(Q^{k^2}\) along \(z=i(N+1)\) where \(N\to\infty\). For \(|Q|\le1/2\) the terms with \(m>k\) are bounded by \(4m 2^{-m}\) since \(m^2-k^2\ge m\), and each tends to zero. The divided bin tends to the nonzero coefficient at \(k\) by dominated convergence. Thus each of these bins is nonzero somewhere in the upper half-plane. This proves the identically-zero iff, without asserting pointwise nonvanishing at every \(z\).

Lean proves the formula in `xiHalf_project11_mockCompletion`, the leading-term test in `shadowDegreeBin_identically_zero_iff`, and the full quantifier in `xiHalf_project11_mockCompletion_eq_zero_iff`. The finite witness table is independently replayed by `exact_checks.py`. The class-10 witness with square exponent 1 independently detects a sign reversal error.

## Modular and growth ledger

- **Identification, classical.** Take \(H_0(\tau)=F_0(\tau)-G_0(\tau)\) in Bringmann–Ono §2, where \(F_0=e(-\tau/24)f(e(\tau))\), \(g_1(w)=-\frac16\sum_{m\equiv1(6)}m e(m^2w/24)\), and \(G_0=2i\sqrt3\int_{-\bar\tau}^{i\infty}g_1(w)(-i(w+\tau))^{-1/2}\,dw\). Use the principal root. On the vertical ray \(w=-\bar\tau+it\), the kernel is \((2\operatorname{Im}\tau+t)^{-1/2}\). For frequency \(a=\pi m^2/12>0\), integrate \(e^{-at}(2\operatorname{Im}\tau+t)^{-1/2}\) to get \(a^{-1/2}e^{2a\operatorname{Im}\tau}\Gamma(1/2,2a\operatorname{Im}\tau)\). Absolute interchange follows from \(\sum |m|e^{-\pi m^2\operatorname{Im}\tau/12}/a<\infty\) for each positive height. The coefficient in \(G_0\) is \(+\frac2{\sqrt\pi}\operatorname{sgn}(m)\), with that incomplete gamma and \(e(-m^2\tau/24)\). Set \(\tau=24z\) and use \(\Gamma(1/2,u^2)=\sqrt\pi\operatorname{erfc}(u)\). This identifies exactly \(H_0(24z)=M(z)\). The integral normalization is a classical comparison, separate from the Lean differential identity. [Bringmann–Ono, (2.2)–(2.5)](https://uva.theopenscholar.com/files/ken-ono/files/098_8.pdf#page=5)
- **Transformation.** Zwegers's unscaled completed vector \(H=(H_0,H_1,H_2)\) has \(H_0(\tau+1)=\zeta_{24}^{-1}H_0(\tau)\), \(H_1,H_2\) exchanged with \(\zeta_3\) under translation, and \(H(-1/\tau)=\sqrt{-i\tau}\,(H_1,H_0,-H_2)(\tau)\). Scaling the first inversion gives \(M(-1/(576z))=\sqrt{-24iz}\,H_1(24z)\). For the first row \(M(z+1)=M(z)\) also follows directly from the integer exponents in both portions and unchanged height. The local Lean declaration `mockCompletion_add_one_a01` checks this period in the scaled variable. The scalar group law on \(\Gamma_0(144)\), with the usual half-weight theta multiplier times \(\chi_{12}(d)\), is Bringmann–Ono Corollary 2.3. Vector inversion and the complete subgroup multiplier are external to the audited Lean declarations. [Theorem 2.1 and Corollary 2.3](https://uva.theopenscholar.com/files/ken-ono/files/098_8.pdf#page=6)
- **Harmonicity.** Classically \(\Delta_{1/2}M=0\) follows directly from the differential identity. On every strip \(a\le y\le b\) with \(a>0\), the second mode derivatives have a polynomial-in-\(m\) Gaussian majorant by differentiating \(A'_m\) and the exponential. Thus \(M\) is \(C^2\). The holomorphicity of \(4\Theta\) gives \(\partial_z(\sqrt y\,\partial_{\bar z}M)=0\) after conjugating the differential identity. Since \(\partial_z\sqrt y=-i/(4\sqrt y)\), this is \((-4y^2\partial_z\partial_{\bar z}+iy\partial_{\bar z})M=0\). Zwegers also gives harmonicity via the Casimir eigenvalue \(3/16\). No checked second-order Laplacian statement for this literal completion is in the pinned module.
- **Growth.** The displayed series gives the cusp-at-infinity principal term \(Q^{-1}\), with correction decaying at positive exponential rate. Classical all-cusp at-most-linear-exponential growth is in the weak Maass form assertion of Bringmann–Ono Corollary 2.3. This checkpoint does not duplicate the separate cusp-chart ticket or compute other chart principal parts. [Definition and Corollary 2.3](https://uva.theopenscholar.com/files/ken-ono/files/098_8.pdf#page=7)

## Observation and assumptions ledger

- The projection uses a genuine labeled Fourier exponent modulo 11 and acts on a specified complex function. A residue of an individual crank, a coefficient modulo the Safe Basis, and a Fourier exponent are different inputs.
- The hypotheses are positive imaginary part for the analytic statements and real differentiability at the relevant translates for generic projection commutation. The literal infinite completion discharges the latter. The proof does not take a boundary limit at height zero.
- The fourfold coefficient and the reversed class are consequences of the exact real-derivative and branch conventions above. Compare phase or degree residues only after the variable has been normalized.
- The external literature statements are not axioms used by the Lean build. The pinned module proves the differential identities without assuming inversion, harmonicity, or cusp growth.
