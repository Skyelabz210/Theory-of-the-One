# Fifth-order signed swap at the native q = −1 cusp

**Evidence:** classical radial error proof and independent exact cyclotomic endpoint replay. No Lean check of this bridge. This uses the bilateral compensation of Bajpai et al. and does not assert that the existing CRAM residue decoder implements it. Source of shadow masks and Fourier normalization: [HM01](../hm01/README.md).

## Statement and observed variables

Write \(z=x+iy\), \(Q=e^{2\pi iz}\), \(q=Q^{60}\), and fix \(x=1/120\). Let \(J_i(z)=Q^{d_i}(f_i(q)-B_i(q))\), where \((d_0,d_1)=(-1,11)\) and \(B_i\) are the bilateral compensators in [Bajpai et al., (2.1)](https://arxiv.org/pdf/2202.12141#page=5). Let \(E_i=-H_i^-\) be the negative nonholomorphic part in the HM01 normalization. \(P_{13,0}\) averages over \(z+j/13\) for \(0\le j<13\). Then
\[
P_{13,0}(J_0,J_1)(x+iy)=(-E_1(169(x+iy)),E_0(169(x+iy)))+O(y)
\]
as \(y\to0^+\), in either component. Both limits equal
\[
(-2\zeta_{120}^{-1},\,2\zeta_{120}^{-49}),\qquad \zeta_{120}=e^{2\pi i/120}.
\]
The estimate remains uniform over inclusive product-summand cutoffs \(N\ge12\). The analogous result for an adaptive Fourier cutoff of the same compensated series is given below.

## Product-summand estimate

By the published identity \(f_i-B_i=-2\psi_i\), the summands before the factor \(-2\) are
\(q^{(n+1-i)(n+2-i)/2}\prod_{j=1}^n(1+q^j)\), for \(n\ge0\).
Every translated native root \(\xi\) has order \(L=2\) (the first) or \(L=26\) (the other twelve). Set \(q=r\xi\) and \(t=1-r\). In the block of factors indexed \(bL+j\), \(1\le j\le L\), compare \(r^{bL+j}\) with \(s=r^{bL}\). The frozen product is \(1-s^L\); telescoping the products and using \(1-r^j\le jt\) bounds the difference by \(C_L s t\), where \(C_L=2^{L-1}L(L+1)/2\). The product of any collection of subsequent complete blocks is bounded by \(\exp(C_L t/(1-r^L))\le\exp(C_L)\), and the final partial block has norm at most \(2^L\). In the first two blocks the factors at indices \(L/2\) and \(3L/2\) are both \(O(t)\). Thus for \(n\ge2L\) the product is \(O(t^2)\) uniformly in \(n\); summing these terms costs at most a constant times \(t^2/(1-r)=t\) since each triangular exponent is at least \(n\). The finitely many other summands are polynomials, each differing from its endpoint by \(O(t)\). The endpoint has no terms beyond \(L/2-1\), so the same bound holds uniformly for any cutoff containing all endpoint terms. Here \(t=1-e^{-120\pi y}\le120\pi y\), and the Fourier shifts are smooth and bounded near the cusp.

### Adaptive Fourier cutoff for the compensated series

Let \(c_i(k)\) be the coefficient of \(q^k\) in \(f_i-B_i\). Any contributing summand has \(n\le\sqrt{2k}\), and the sum of absolute coefficients of its product is \(2^n\). Therefore \(|c_i(k)|\le4\cdot2^{\sqrt{2k}}\le4e^{2\sqrt{k}}\). For \(K\ge\lceil16/t^2\rceil\) and \(k>K\) this gives \(|c_i(k)q^k|\le4e^{-tk/2}\), using \(r^k\le e^{-tk}\). The omitted Fourier tail is at most \(4e^{-t(K+1)/2}/(1-e^{-t/2})=o(t)\) as \(t\to0^+\), uniformly in the phase and over these cutoffs. The bound also applies after the fixed \(Q\)-shifts and translation average, with a bounded multiplicative constant. This is a sufficient cutoff for the true compensated Fourier coefficients, not an efficiency claim or a proof that the CRAM pipeline supplies those coefficients.

## Shadow estimate and signed routing

From the incomplete-gamma correction in [Zwegers, §4.4](https://arxiv.org/pdf/0807.4834v1), with the normalization in HM01, write
\[
E_i(x+iy)=\sum_{m>0} A_i(m)e^{-2\pi i x m^2}\,g(hm),\qquad
h=\sqrt{2\pi y},\quad g(u)=e^{u^2}\operatorname{erfc}(\sqrt2 u).
\]
The odd period-60 masks have \(+1\) on \(\{1,11,19,29\}\) and \(\{7,13,17,23\}\) respectively, \(-1\) on the opposite classes, and zero otherwise. On each translated cusp \(x_j=x+j/13\), \(c(m)=A_i(m)e^{-2\pi i x_j m^2}\) has period \(P=780\) and is odd. For each \(a=1,\dots,P\), shifted [Euler–Maclaurin](https://dlmf.nist.gov/2.10) on \(g(Ph(b+a/P))\), \(b\ge0\), gives a common integral term divided by \(Ph\), a constant \((1/2-a/P)g(0)\), and a linear term \(-Ph\, B_2(a/P)g'(0)/2\), with \(O(h^2)\) remainder (fixed \(P\)). The derivative condition follows, for example, from
\(g(u)=(2/\sqrt{\pi})e^{-u^2}\int_0^\infty e^{-v^2-2\sqrt2 uv}\,dv\);
the third derivative is absolutely integrable on \([0,\infty)\). The integral term cancels by zero mean and the linear term cancels because \(B_2(1-u)=B_2(u)\). The endpoint is thus the finite moment \(\sum_{a=1}^{780}c(a)(1/2-a/780)\), with error \(O(h^2)=O(y)\).

At positive height, projecting \(E_i\) keeps \(13\mid m^2\), hence \(m=13n\). The signed mask identities \(A_0(13n)=-A_1(n)\) and \(A_1(13n)=A_0(n)\) give the exact swap at \(169z\). The correction has no factor 13: its coefficient is the signed mask, whereas differentiation inserts the root-index weight in the differential shadow.

## Exact endpoint check

Run `node verify_cusp.js` in this directory. It builds \(\Phi_{1560}\) by exact monic division. At each of the 13 translated cusps it compares both finite product values to the correction moments after clearing the denominator 1560. It then checks both signed projections at scale 169 and both simpler endpoint values, including nonvanishing. Equality is in \(\mathbb Z[X]/(\Phi_{1560})\); there is no floating point or numerical root evaluation in the replay.

**Still open:** implementation from authentic CRAM coefficient readings, pinned Lean checks of these finite cyclotomic equalities and the two analytic estimates, and extension to other cusps or families. The adaptive Fourier estimate concerns the true compensated series and is not a verified throughput bound.
