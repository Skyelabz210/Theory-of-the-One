# A03 — the compensated radial values at −1 and \(i\)

For \(|q|<1\), put
\[
 f(q)=\sum_{n\ge0}\frac{q^{n^2}}{\prod_{j=1}^{n}(1+q^j)^2},
 \qquad
 b(q)=\prod_{j\ge1}\frac{1-q^j}{(1+q^j)^2}
     =\frac{(q;q)_\infty}{(-q;q)_\infty^2}.
\]
Here \((a;q)_\infty=\prod_{j\ge0}(1-aq^j)\). These are the pinned Lean functions `radialF` and `radialB`. The product equals the original comparator \((q;q^2)_\infty\sum_{m\in\mathbb Z}(-1)^m q^{m^2}\) by the Gauss product. The checked quotient is `radialB_eq_pochhammers`, and `radialPlus_mul_radialB_eq_gauss` gives the Gauss product form. This is the ordinary \(q\)-disk variable. There is no \(q^{-1}\) factor or input dilation by 24 in this observable.

At a primitive root \(\zeta\) of even order \(2k\), take \(q=t\zeta\) with \(0<t<1\) and \(t\uparrow1\). Equivalently \(q=e^{2\pi i(\alpha+iy)}\), \(y\downarrow0\), for \(\alpha=1/2\) or \(1/4\). The regularization is the actual interior difference \(f(q)-(-1)^k b(q)\). Folsom–Ono–Rhoades, Theorem 1.1, identifies its radial limit with \(-4U(-1;\zeta)\), where
\[
 U(-1;\zeta)=\sum_{n=0}^{k-1}\zeta^{n+1}\prod_{j=1}^{n}(1+\zeta^j)^2.
\]
The factor at \(j=k\) terminates the endpoint expression. At \(-1\) the single summand is \(-1\). At \(i\) the two summands are \(i\) and \((1+i)^2i^2=-2i\). Hence the signed regularization is \(f(-t)+b(-t)\to4\) and \(f(it)-b(it)\to4i\). The paper prints both examples immediately after Theorem 1.1. [Folsom–Ono–Rhoades, eqs. (1.1)–(1.2), Theorem 1.1 and the examples](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/E5B26EC3C0DC7D16CD0D6C2AEB53C063/S2050508613000036a.pdf/mock_theta_functions_and_quantum_modular_forms.pdf#page=4).

## Analytic proof matching the Lean route

The analytic bridge is on the interior of the disk. Write
\[
  P_n(q)=\frac{(-q)^{n^2}}{\prod_{j=0}^{n-1}(1+q^{2j+2})},
  \qquad
  S_n(q)=\frac{(-q)^{n^2}}{\prod_{j=0}^{n-1}(1+q^{2j+1})}.
\]
The pinned adapter proves Watson's identities \(f+b=2\sum_{n\ge0}P_n\) and \(f-b=-4\sum_{n\ge1}S_n\). They are `watson_compensated_identity` and `watson_compensated_sub_identity`, proved there from convergent product-series identities and cancellation of the nonzero plus product. The two series are the third-order \(\phi(-q)\) and \(\psi(-q)\) with the indicated starting indices. The corresponding false-theta radial description appears in [Zudilin, Theorem 2](https://arxiv.org/pdf/1309.2053#page=2).

- On the ray \(q=-t\), \(|P_{n+1}/P_n|=t^{2n+1}/(1+t^{2n+2})\le 1/2\). Use \(1+t^{2n+2}\ge 2t^{n+1}\) and \(t^{2n+1}\le t^{n+1}\). Termwise convergence with the summable bounds \(2^{-n}\) gives \(\sum_{n\ge0}P_n(-1)=\sum_{n\ge0}2^{-n}=2\), yielding \(4\).
- On \(q=it\), the ratio magnitude for \(S_n\) is \(t^{2n+1}/\sqrt{1+t^{4n+2}}\le 1/\sqrt2\). Thus the entire sum beginning at \(n=1\) has a radial limit given by its terms at \(i\). There the denominator gains \((1+i)(1-i)=2\) every two terms, and the numerator is unchanged under \(n\mapsto n+2\). With \(S_0(i)=1\), \(S_1(i)=(-1-i)/2\), the sum from \(n=0\) is \(2(S_0+S_1)=1-i\). The sum from \(n=1\) is \(-i\), giving \(4i\).

The repo proves the general domination and geometric block reduction in `watsonTerm_radial_limit` and `watsonTerm_tsum_eq_two_mul_sum`. The odd and even limits feed `radialF_compensated_tendsto_watson`, then `watsonFiniteBoundary_eq_boundaryValue` identifies the terminating \(U\)-expression. `radialF_compensated_tendsto_boundary_of_half_power` supplies the analytic limit, with the half-power identities \((-1)^1=-1\) and \(i^2=-1\). The pinned algebraic theorems `boundaryValue_at_neg_one` and `boundaryValue_at_fourth_root` supply the values. `TheoryA03.compensated_at_neg_one` and `TheoryA03.compensated_at_i` replay the two full statements. A finite evaluation appears only after the convergence step.

## Exact contrast with raw \(f\)

**Classical divergence on both rays.** For fixed \(0<t<1\), the nonzero product for \(b\) converges absolutely because its factors differ from 1 by \(O(t^j)\). Thus prefix bounds along full blocks pass to the infinite product. For \(0\le v\le u<1\),
\[
 \frac{1+u}{(1-u)^2}\,\frac{1-v}{(1+v)^2}
 \ \ge\ \frac{1}{1-u^2}.
\]
Indeed \(1-v\ge1-u\) and \((1+u)/(1+v)^2\ge1/(1+u)\).

At \(-t\), take consecutive pairs \(u=t^{2m+1}\), \(v=t^{2m+2}\). Every block is positive and at least 1. The first block gives \(b(-t)\ge(1-t^2)^{-1}\). The compensated limit then implies \(f(-t)\to-\infty\) on the real line.

At \(it\), use consecutive groups of four and write \(a=t^{4m+1}\), \(u=t^{4m+2}\), \(c=t^{4m+3}\), \(v=t^{4m+4}\). The even-indexed factors give the bound \((1-u^2)^{-1}\) above. The odd-indexed factors have product of moduli
\((1+a^2)^{-1/2}(1+c^2)^{-1/2}\ge(1+a^2)^{-1}\). The block is therefore at least \([(1-u^2)(1+a^2)]^{-1}\), which is in turn at least \((1+a_{\mathrm{next}}^2)/(1+a^2)\) for \(a_{\mathrm{next}}=t^{4m+5}\le u\). Keep the stronger first-block bound and telescope from the second block onward. This gives
\[
 |b(it)|\ge\frac{1}{(1-t^4)(1+t^2)(1+t^{10})}
          \ge \frac{1}{4(1-t^4)}.
\]
Since \(f(it)-b(it)\to4i\), the triangle inequality shows \(|f(it)|\to\infty\). Changing the regularization sign likewise leaves an uncompensated multiple of the divergent product.

**Lean's totalized boundary expressions.** At \(\zeta^k=-1\), every \(f\)-term with \(n\ge k\) divides by zero and becomes zero under Lean's field convention. The finite remainder gives `radialF (-1) = 1` and `radialF I = 3/2`. These equalities are exact controls on direct substitution in the formal definition. The classical raw series has a pole in the summand at \(n=k\) there. Radial divergence above is a separate classical proof.

# F01 — exact observation and a constructive signed example

Let \(D\) be the admitted source type, \(O:D\to R\) the observation and \(F:D\to Y\) the requested value. A decoder on the image of \(O\) exists iff \(O(x)=O(y)\) implies \(F(x)=F(y)\) for all \(x,y\in D\). Necessity applies the decoder to the common reading. For sufficiency, choose any preimage of each observed value and assign its \(F\)-value. The fiber condition makes this independent of the choice. Lean's `ExactObservation.recoverable_iff` uses `Classical.choose` for existence and assumes neither finiteness nor injectivity of \(O\). No output is specified for a reading outside the image. The construction by choice asserts existence without giving an efficient executable decoder or evidence of source authenticity. `refined_observation_suffices` additionally requires a forgetful map preserving the old reading on each same source. `collision_obstructs_query` requires both an actual observation equality and a target inequality on admitted sources.

For the concrete check take \(D=\mathbb Z\), \(O_0(x)=x\bmod30030\), \(F(x)=x\bmod780\) with Euclidean residues. The admitted integers \(0,30030\) have the same primary observation and target values \(0,390\). `TheoryF01.no_primary_decoder` gives the corresponding obstruction. Add an authentic mod-4 sister to obtain \(O(x)=(b,s)=(x\bmod30030,x\bmod4)\). Then \(s-b\) is even, and
\[
 k=((s-b)/2)\bmod2,\qquad y=b+30030k
\]
has both the primary and sister residues. Thus \(x-y\) is divisible by \(\operatorname{lcm}(30030,4)=60060=77\cdot780\). `TheoryF01.project_exact` proves that the explicit residue function \(y\bmod780\) gives the target for every signed input using the two readings. The decoder on the admitted image is `TheoryF01.sister_decoder` and has no choice axiom. The computation only needs the winding class mod 2. Source or epoch binding for live inputs remains a separate engineering condition.

The generic affine theorem `ProfiniteObservations.combined_target_recoverable_iff` takes a fixed shell, a positive target and positive anchor moduli. It checks whether \(b/\gcd(M,b)\) divides the joint reduced winding period. In the concrete example the target requires a factor 2 and the mod-4 sister supplies it. The direct signed decoder is the explicit construction for this fixture.
