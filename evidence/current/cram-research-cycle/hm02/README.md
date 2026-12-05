# HM02 · Zero-degree projections of the third-order shadow

Source revision `8c2438413f0a2b4941aeb2ef1cde58368920c186`. The adapter uses
`leanprover/lean4:v4.27.0-rc1` and Mathlib
`3bdc7047b97538f795b725dc0713c28c0f53ed10`. The accompanying bundle contains REPLAY.md,
the execution receipt and the exact axiom output.

## Normalization and literature

Write $Q=e^{2\pi iz}$ and $y=\Im z>0$. The repository's
`mockCompletion` is $H=Q^{-1}f(Q^{24})+H^-$. Its source theorem
`xiHalf_mockCompletion` states $\xi_{1/2}H=4\Theta$, where
$\Theta(z)=\sum_{n\ge1}\chi_6(n)nQ^{n^2}$. The function $\chi_6$
is $1,-1,0$ on the classes $1,5,\{0,2,3,4\}$ modulo 6, respectively.
It is completely multiplicative. Nonunits form a multiplicatively absorbing
subset and the two units multiply as $\{1,-1\}$. The coefficient code uses
the original `shadowSign`, `shadowWeight`, `shadowCoeff` and `holomorphicCoeff`.

Bringmann and Ono, §2, equations (2.2)–(2.5), give the vector and its unary
theta integral and attribute its transformation law to Zwegers. Substituting
$24z$ in their $g_1$ gives the repository's primitive signed series
$-6g_1(24z)=\Theta(z)$. The normalization of $\xi$ here is the pinned
repository's. The calculations below concern that scalar Fourier
expansion. [Bringmann–Ono, Inventiones 165 (2006), 243–266](https://doi.org/10.1007/s00222-005-0493-5)

## Root selection and dilation

For $d>0$, put $t=\prod_{p\mid d}p^{\lceil v_p(d)/2\rceil}$ with empty
product 1. For $n>0$, fundamental factorization gives
$$d\mid n^2\iff (\forall p\mid d)\ v_p(d)\le 2v_p(n)
\iff (\forall p\mid d)\ \lceil v_p(d)/2\rceil\le v_p(n)\iff t\mid n.$$
At $n=0$ both divisibilities hold. Roots of zero are therefore a single
multiplicative progression of indices, even when $d$ has repeated primes.

Use the actual translation average
$$P_{d,0}F(z)=d^{-1}\sum_{j=0}^{d-1} F(z+j/d).$$
For an integer degree $k$ its multiplier is
$d^{-1}\sum_j e^{2\pi ijk/d}=\mathbf1_{d\mid k}$ by the finite geometric
sum, including negative $k$. At $d=11$ this is `project11 0` in
`ShadowProjection`. For fixed $y>0$ the unary series converges absolutely
by $\sum n e^{-2\pi yn^2}<\infty$. Apply the average termwise and write
$n=tm$ to get
$$P_{d,0}\Theta(z)=\sum_{m\ge1}\chi_6(tm)tm\,Q^{t^2m^2}
=\chi_6(t)t\,\Theta(t^2z).$$
If $2$ or $3$ divides $t$, every selected weight is zero. The pointwise
coefficient statement at every degree $k\ge0$ is
$$\mathbf1_{d\mid k}a_k=\chi_6(t)t\;\mathbf1_{t^2\mid k}a_{k/t^2},$$
where the right side is defined as zero off the dilation lattice and
$a_k=[Q^k]\Theta$.

| $d$ | $t$ | scale | first selected term |
|---:|---:|---:|---|
| 11 | 11 | −11 | $-11Q^{121}$ |
| 13 | 13 | +13 | $13Q^{169}$ |
| 121 | 11 | −11 | $-11Q^{121}$ |
| 1331 | 121 | +121 | $121Q^{14641}$ |
| 143 | 143 | −143 | $-143Q^{20449}$ |

The 11 and 121 shadow streams coincide at every degree. The 1331 stream
has zero coefficient at degree 121. On the holomorphic side the 11- and
121-projections differ at degree 143, as the control below shows.

## The differential kernel and its nonzero witnesses

In repository conventions $\xi_{1/2}F=2iy^{1/2}\overline{\partial_{\bar z}F}$.
Real translations preserve $y$ and the average has real coefficients, so
$\xi P_{d,0}F=P_{d,0}\xi F$. For $a>0$ the real chain rule gives
$\partial_{\bar z}(F(az))=a(\partial_{\bar z}F)(az)$. The ratio of
the two height factors is $y^{1/2}/(ay)^{1/2}=a^{-1/2}$. Hence
$$\xi_{1/2}[F(a\,\cdot)](z)=\sqrt a\,(\xi_{1/2}F)(az).$$
The source provides real differentiability of $H$ throughout the upper
half-plane. Using $a=t^2$ and the real sign $\chi_6(t)$ now gives
$$\xi_{1/2}\big(P_{d,0}H-\chi_6(t)H(t^2\,\cdot)\big)(z)
=4P_{d,0}\Theta(z)-4\chi_6(t)t\Theta(t^2z)=0.$$

The correction cancels as a Fourier series too. Its $n$-th mode is
$-2\chi_6(n)\operatorname{erfc}(\sqrt{4\pi n^2y})Q^{-n^2}$,
as defined in `ShadowMode` and summed in `ShadowInfinite`.
Those modes converge absolutely on each horizontal line by the repository's
majorant. In the average only $n=tm$ survive. Both the erfc argument and the
exponential agree exactly with the $m$-mode at $t^2z$, and its sign changes
by $\chi_6(t)$. Thus the kernel member is the holomorphic difference
$P_{d,0}H^+-\chi_6(t)H^+(t^2z)$ on the upper half-plane.

For $d>1$ the average removes the only possible negative degree of $H^+$,
namely $-1$. Since $f(0)=1$, the kernel member has principal coefficient
$-\chi_6(t)$ at $Q^{-t^2}$. In the table order these coefficients are
$+1,-1,+1,-1,+1$. All five functions are nonzero. A blanket nonzero
assertion for all positive $d$ is false. At $d=1$ the difference vanishes.
If $2\mid d$ or $3\mid d$, $\chi_6(t)=0$, the shadow/correction projection
vanishes, and no exponent $24j-1$ is divisible by $d$. This proves the
precise nonzero range $d>1$ and $\gcd(d,6)=1$.

This argument proves a differential kernel statement and holomorphy on the
upper half-plane. A weakly holomorphic modular-form conclusion would also
require a transformation law, multiplier and cusp conditions for the difference
on a specified common group. Those properties remain open in this work.

## Normalized Mellin transform and Euler-factor removal

For $s\in\mathbb C$ with $\sigma=\Re s>1$, define
$$\mathcal M_s(F)=\frac{(2\pi)^s}{\Gamma(s)}
\int_0^\infty F(iy)y^{s-1}\,dy,\qquad w=2s-1.$$
The gamma integral gives
$\int_0^\infty e^{-2\pi n^2y}y^{s-1}\,dy=\Gamma(s)(2\pi n^2)^{-s}$.
The integrated sum of absolute values is bounded by
$\Gamma(\sigma)(2\pi)^{-\sigma}\sum n^{1-2\sigma}<\infty$.
Thus integration and summation commute and
$$\mathcal M_s(\Theta)=\sum_{n\ge1}\chi_6(n)n^{-w}=L(w,\chi_6).$$
If the input is the repository's $\xi H$, divide its transform by four
for this same normalization. Here $\chi_6$ is the character modulo 6. It agrees on odd integers with the
nonprincipal character modulo 3 and vanishes on even integers, so this
normalization already omits the Euler factor at 2.

Dilation $y\mapsto t^2y$ multiplies the transform by $t^{-2s}$. Therefore
the selected stream contributes $\chi_6(t)t^{-w}L(w,\chi_6)$, and its
complement contributes $(1-\chi_6(t)t^{-w})L(w,\chi_6)$.
For a prime $p$, the complement is the sum over $p\nmid n$.
At $\Re w>1$, expanding the absolutely convergent geometric products
over prime powers and using unique factorization gives the Euler product
$\prod_\ell(1-\chi_6(\ell)\ell^{-w})^{-1}$. Removing the $p$ factor
therefore multiplies by $1-\chi_6(p)p^{-w}$. In particular,
$$\mathcal M_s((I-P_{11,0})\Theta)=(1+11^{-w})L(w,\chi_6),\qquad
\mathcal M_s((I-P_{13,0})\Theta)=(1-13^{-w})L(w,\chi_6).$$
Removing both primes successively gives the product of those two factors.
The complement of the single 143-projection gives $1+143^{-w}$ instead.
The 1331-complement multiplies by $1-11^{-2w}$, since roots divisible by
$11$ exactly once still survive. These are transforms of shadow Fourier
series. No Dirichlet-series assertion about $Q^{-1}f(Q^{24})$ is used.

## Matched control

From $f(q)=\sum_{m\ge0}q^{m^2}\prod_{j=1}^m(1+q^j)^{-2}$ the first seven
coefficients are $1,1,-2,3,-3,3,-5$. The first solution $j\ge0$ of
$11\mid24j-1$ is 6 and the same holds for 13. Both projected holomorphic
parts first contain $-5Q^{143}$. The corresponding 143-shadow starts at
$-143Q^{20449}$. In particular the matching holomorphic observations
coexist with opposite prime shadow scales and different shadow degrees.
All finite controls use integers or exact fractions. The Safe Basis,
sister-reading bindings and runtime representation are outside this calculation.
