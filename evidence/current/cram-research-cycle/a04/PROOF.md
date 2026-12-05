# A04 — reflected order-34 to order-10 transport

## Exact finite and radial inputs

Write \(e(x)=\exp(2\pi i x)\). Here 34 and 10 label the orders of roots of unity for the same third-order function \(f\). At an even primitive root \(\zeta\) of half-order \(k\), the finite value is
\[
 B_k(\zeta)=-4\sum_{n=0}^{k-1}\zeta^{n+1}\prod_{j=1}^n(1+\zeta^j)^2.
\]
The factor at \(j=k\) annihilates the remaining terms. Reduction of the finite polynomial by the appropriate cyclotomic gives \(B_5(z)=4z-4z^2+8z^3\) at order 10. At order 34 the coefficients of \(B_{17}(z)\) in ascending degree are
\[
(-4,8,-4,8,-8,12,-8,8,-4,8,-12,12,-8,8,-8,12).
\]
These are the two exact `boundaryValue_cyclotomic` results. They evaluate the finite sums at their respective primitive roots and do not entail an identity between different orders.

Analytically \(f(t\zeta)-(-1)^k b(t\zeta)\to B_k(\zeta)\) along \(t\uparrow1\) through \(0<t<1\), where \(b=(q;q)_\infty/(-q;q)_\infty^2\). Both half-orders are odd, so the compensator is added. [Folsom–Ono–Rhoades, Theorem 1.1](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/E5B26EC3C0DC7D16CD0D6C2AEB53C063/S2050508613000036a.pdf/mock_theta_functions_and_quantum_modular_forms.pdf#page=4).

The pinned order-34 Lean theorem is `radialF_add_radialB_tendsto_order34`. The general `radialF_compensated_tendsto_boundary` already covers order 10 at this revision. The new audit explicitly specializes it in `order10_compensated_positive`. For both odd half-orders, a classical proof matching the source uses Watson's disk identity \(f+b=2\phi(-q)\). In the Watson series, a full \(k\)-block at \(\zeta\) divides its term by 2, since the denominator doubles and \((-\zeta)^k=1\). Thus the boundary absolute magnitudes sum. For each \(|v|=1\), the identity
\[
 |1+x^2v|^2-x^2|1+v|^2=(1-x^2)^2
\]
with \(x=t^{n+1}\) bounds the successive radial term ratio by the corresponding boundary ratio. Dominated convergence therefore gives the actual radial series limit before its finite Watson sum is identified with \(B_k\). At order 34, `fPackets34_tendsto_order10_period_unconditional` also converts the original interior Taylor packets into the solved order-34 value along every admissible radial sequence, with a suitable cutoff threshold at each radius. This diagonal result concerns a growing cutoff.

## The named transport theorem

Set \(x=-1/34\), \(x'=-1/10\) and \(s=-1/24\). Let
\[
 A=\begin{pmatrix}1&0\\24&1\end{pmatrix},\qquad
 C_d=(1+i)\sqrt{6}\,e(-1/(24d)).
\]
Then \(A\in\Gamma(24)\), \(24x+1=5/17>0\), \(Ax=x'\), and the FKTY multiplier for \(A\) is 1. The normalization for the reflected rational cusp is \(\phi(-1/d)=C_d B_{d/2}(e(1/d))\), using \(F(-1;e(-1/d))=U(-1;e(1/d))\). The exact normalized equation is
\[
 \phi(x)-\sqrt{17/5}\,\phi(x')=P,\quad
 P=\int_{s}^{i\infty}\frac{\vartheta_{1,2,0}(u)}{\sqrt{u-x}}\,du .
\]
The ray is \(u=s+it\), \(t>0\). The principal root of \(u-x=-5/408+it\) approaches \(+i\sqrt{5/408}\). Substitution of \(A,x\) into Theorem 1.8 gives the displayed equation. The source's Corollary 1.3 supplies the reflected \(F/U\) equality and p. 322 supplies the normalization. [Folsom–Ki–Truong Vu–Yang, pp. 320–323](https://afolsom.people.amherst.edu/FKTY-JNT16.pdf#page=8).

Lean proves the equation without a general group-law hypothesis in `fkty_defect34_eq_period`. Its direct proof uses the holomorphic primitive of \(\vartheta(u)/\sqrt{u-x}\) on the upper half-plane. The inverse image under \(A\) of the ray above \(x'\) runs from \(x\) to \(s\); the checked theta transformation, derivative and principal square roots give its integral as \(\sqrt{17/5}\,\phi(x')\). Near the real endpoints the horizontal gaps are \(O(y^2)\), and the primitive increment is \(O(y^{-3/2})\) times the gap, hence tends to zero. With a common upper limit \(T\) of the primitive, the vertical limits are \(T-\phi(x)\) and \(T-P\). Subtracting gives \(\phi(x)-P=\sqrt{17/5}\,\phi(x')\). In `fktyTheta_eq_xiHalf`, \(\vartheta(u)=2\Theta(u/24)=\xi_{1/2}M_f(u/24)/2\) for positive height.

Solving gives the exact `boundary34_from_period_and_ten_unconditional`
\[
 B_{17}(e(1/34))=\frac{P+\sqrt{17/5}\,C_{10} B_5(e(1/10))}{C_{34}} .
\]
The ratio \(C_{10}/C_{34}\) is \(e(-1/340)\). This relation uses the full period, plus the order-10 endpoint. It proves one cusp pair; the general `FKTYWeightHalfLaw` in the repository is a hypothesis in the corresponding abstract transfer. For signed source \(X\), translated endpoints carry unit phases \(e(X/34)\) and \(e(X/10)\). Removing them on complete packet arrays at \(N_{34}\ge17,N_{10}\ge5\) yields `normalizedPacketDefect_eq_period_unconditional`. A fixed cutoff of the authentic coefficient prefix is a separate approximation parameter.

## Tail and exact arithmetic layers

Let \(D\) be inclusive coefficient degree, \(M=\lfloor\sqrt{24D+1}\rfloor\), \(a=\pi/12\), \(d=5/408\). Reconstruction extracts the signed weights \(2m\varepsilon_m\), \(\varepsilon_m=1,-1,0\) by \(m\bmod6=1,5,\) or otherwise. Set \(p_m=\varepsilon_m e(-m^2/576)\). Nonzero labels are odd. The phase has \(p_{m+144}=-p_m\) and period 288. The vertical mode uses
\[
 K(t)=i/\sqrt{-d+it}, \qquad P_m=2m p_m\int_0^\infty e^{-a m^2t}K(t)\,dt.
\]
At the branch endpoint \(K(0)=1/\sqrt d\) and \(|K'(t)|\le1/(2d^{3/2})\). Replacing \(K(t)\) by \(K(0)\) leaves a per-mode error of at most \(1/(a^2d^{3/2}m^3)\), using \(\int_0^\infty t e^{-a m^2t}\,dt=1/(a^2 m^4)\). Sum \(\sum_{m>M}m^{-3}\le1/(2M^2)\).

If \(B\) bounds the magnitude of the first omitted block's 288 prefixes, complete blocks cancel and all subsequent prefixes have the same bound. Abel summation against \(1/m\) bounds the leading tail by \(2B/(a\sqrt d(M+1))\). Apply the estimates first to finite differences; the proved period convergence supplies the infinite limit. Dividing by \(|C_{34}|=\sqrt{12}\) and multiplying by a unit source phase gives the translated error allowance
\[
 \frac{2B}{a\sqrt d(M+1)\sqrt{12}}
 +\frac{1}{2a^2d^{3/2}M^2\sqrt{12}}.
\]
At degree 4267, Lean verifies \(M=320\), \(B=12\) and the strict \(4/5\) translated tail for all signed \(X\) and stabilized packet cutoffs, using the authentic prefix in `translated_tail_4267`. The primary branch and source-phase cancellation are part of the theorem.

The finite complex mode integral can be evaluated by setting \(w=\sqrt{-d+it}\), so \(K(t)\,dt=2\,dw\). For \(\lambda=a m^2\) and \(v=\sqrt{-i\lambda}=(1-i)\sqrt{\lambda/2}\), this gives the exact moment
\[
 \frac{\sqrt\pi}{v}\,e^{i\lambda d}\operatorname{erfc}(v\,i\sqrt d).
\]
The upper endpoint in the \(vw\) coordinate tends out along the positive real direction, making the complementary error function tend to zero. The scripts apply complex balls to this finite expression. The standalone finite-period and terminating-defect centers each have radius \(10^{-14}\) at degree 4267. Those are enclosures of two different finite computations. The discrepancy between them is a separate period truncation.

| Case | Inclusive readings | Last possible label / active modes | Prefix bound | Translated truncation budget | Total certified radius for the three fixtures |
|---|---:|---:|---:|---:|---:|
| Published Lean baseline and current Arb replay | 4268 | 320 / 107 | 12 | \(4/5\), from Lean | \(0.800000000006\) |
| Earlier smaller prefix, exact recovered Arb replay | 1618 | 197 / 66 | \(3307/500\) | \(71/100\), from Arb and the classical estimate above | \(0.710000000006\) |

The smaller-prefix Arb bounds are \(0.6654490749614\ldots\) for the Abel term and \(0.0399986113349\ldots\) for the kernel remainder. The input checkout is `0e31e6e9a0acaeff006f8d625533dc5931967dbc`. The replay reconstructs the authentic parity independently with the odd-part product, checks all 288 prefixes, checks the order-10 contribution against the terminating value, and tests the same-primary alias and missing or wrong-source sister. Both radius calculations add three Euclidean rounding allocations of \(2\cdot10^{-12}\), for the finite moment contribution, the order-10 contribution, and the final translated rotation and rounding. Both executable certificates exercise the sources \(-1,0,30030\). The smaller prefix has no checked Lean tail declaration at this pin.

# C05 — all-index derivative seam

The new warning-as-error check proves the derivative of
\(a_k(t^{-3k}-t^{3k+1})\) for every integer \(k\), and verifies that at \(t=1\) it equals \(-(6k+1)a_k\), including negative indices. The theorem `TheoryC05.derivative_bridge` passes this derivative through the whole bilateral series given a summable derivative majorant on the open ball around 1 of radius \(1/2\) and the local identity with \((1-t)G(t)\), for \(G\) differentiable at 1. It concludes \(\sum_k(6k+1)a_k=G(1)\). The summands vanish at \(t=1\), furnishing the pointwise convergence hypothesis of Mathlib's derivative interchange. No arbitrary truncation is used.

To apply it to the crank, set \(a_k=q^{k(3k+1)/2}\). The quintuple product after pulling out \(1-t\) has \(G(1)=E(q)^3(q;q^2)_\infty^2\), where \(E(q)=(q;q)_\infty\). Since \((q;q^2)_\infty=E(q)/E(q^2)=1/(-q;q)_\infty\), this is \(E(q)^2 b(q)=E(q)^2 C(-1;q)\). Folsom–Ono–Rhoades (1.5) defines \(C(w;q)=E(q)/((wq;q)_\infty(w^{-1}q;q)_\infty)\). The pinned `radialB_eq_pochhammers` and new `signed_crank_product` check the signed product normalization. `crankEuler` is the pinned coefficient-level truncated product for those same factors; `crankEuler_degree_one` yields \(w+w^{-1}-1\). At \(w=-1\) this is \(-3\), whereas the ordinary singleton contributes \(-1\). Thus the analytic generating convention still needs the \(-2q\) correction when starting with ordinary partitions. [FOR, equation (1.5)](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/E5B26EC3C0DC7D16CD0D6C2AEB53C063/S2050508613000036a.pdf/mock_theta_functions_and_quantum_modular_forms.pdf#page=5).

The source inventory found the calculus of integer powers and convergent derivative series, and no reusable quintuple-product theorem in pinned Mathlib or Theory. The shortest remaining Lean gate is the literal local bilateral-to-factored-quintuple equality for these \(a_k\), with its quantitative derivative majorant and the value of the remaining product at \(1\). To start from ordinary partition data at all sizes, the coefficient theorem identifying ordinary crank counts with the Euler product for \(n>1\) is another input; the pinned finite checks and degree-one correction leave that exact theorem separate. [Chan, quintuple product (1.1)](https://doi.org/10.1155/IJMMS.2005.2511) · [Andrews–Garvan, Theorem 1](https://doi.org/10.1090/S0273-0979-1988-15637-6).
