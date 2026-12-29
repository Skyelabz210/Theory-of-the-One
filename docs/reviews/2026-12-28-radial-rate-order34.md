# An explicit rate for the order-34 radial limit (nodes F5 and D6)

**Date:** 28 December 2026, extended 29 December 2026 (node F5b-1)  
**Status:** Lean theorems and a ball-arithmetic replay. The bound is explicit and valid. The first constant $K_\zeta$ is 229 to 700 times the limiting slope $|\Phi'(\zeta)|$, which no constant can undercut (measured, section 2). The second constant $K^{B}_\zeta$ (exact factor norms, section 1a) is 3.53 to 3.84 times smaller than $K_\zeta$ at the 16 roots and still 59.7 to 198.3 times the slope. At the radii of the existing order-34 receipts both are true and say nothing. Covered: the rate for $\Phi$ and for the compensated $f+b$ at every primitive 34th root, with both constants. The series statements are general in the order. Not covered: one constant for all orders (measured not to exist), the truncation error, the sharp constant, node D7.

## 1. Result

Write $T_n(q)=\dfrac{(-q)^{n^2}}{\prod_{j<n}(1+q^{2j+c})}$ and $\Phi(q)=\sum_{n\ge0}T_n(q)$ for $c=2$. This $\Phi$ is the Lean `watsonPhi q`, Ramanujan's $\phi(-q)$. For a primitive root $\zeta$ of order 34 let $a_r=|T_r(\zeta)|$ and

$$m_\zeta=\min_{0\le j<17}|1+\zeta^{2j+2}|=2\sin\tfrac{\pi}{34}=0.184536718926604\ldots,\qquad K_\zeta=\frac{2}{m_\zeta}\sum_{r=0}^{16}a_r\,(2r^2+70r+1768).$$

Every primitive 34th root has the same $m_\zeta$, because $\zeta^2$ runs over the primitive 17th roots.

**Lean** (`FORPhiRate.lean`, `FOROrder34Rate.lean`, axioms `propext`, `Classical.choice`, `Quot.sound` only):

```lean
theorem watsonPhi_radial_rate (ζ : ℂ) (hζ : IsPrimitiveRoot ζ 34) (t : ℝ) (ht : 0 < t) (ht' : t ≤ 1) :
    ‖watsonPhi ((t:ℂ)*ζ) - watsonPhi ζ‖ ≤ phiRateConstant ζ * (1 - t)

theorem radialF_add_radialB_rate_order34 (ζ : ℂ) (hζ : IsPrimitiveRoot ζ 34) (t : ℝ) (ht : 0 < t) (ht' : t < 1) :
    ‖radialF ((t : ℂ) * ζ) + radialB ((t : ℂ) * ζ) - boundaryValue 17 ζ‖ ≤ 2 * phiRateConstant ζ * (1 - t)
```

Here `phiRateConstant ζ` is $K_\zeta$ written as a finite expression in the first 17 endpoint terms and the least endpoint factor (`endpointGap34`). The second bound is the first one times two. Inside the disc Watson's identity gives $f+b=2\Phi$ (`watson_compensated_identity`), and the finite boundary value is $2\Phi(\zeta)$ (`two_mul_watsonPhi_eq_boundaryValue34`, from `watsonPhi_head34`).

The series step is general in the order (`norm_watsonTerm_tsum_radial_rate`). For a primitive root of order $2k$, $c\in\{1,2\}$ with $k+c$ odd ($c=2$ is $\Phi$, $c=1$ is the $\psi$ series), and any $m>0$ with $m\le|1+\zeta^{2j+c}|$ for all $j$:

$$\Bigl|\sum_n T_n(t\zeta)-\sum_n T_n(\zeta)\Bigr|\le\frac{2(1-t)}{m}\sum_{r<k}a_r\bigl(2r^2+2(2k+1)r+2k(3k+1)\bigr),\qquad 0<t\le1.$$

At $k=17$ the weights are $2r^2+70r+1768$. The rate strengthens the radial limit already proved (`watsonPhi_radial_limit`, by dominated convergence) from a limit to a bound at order 34.

### 1a. The same induction with the exact factor norms (node F5b-1, 29 December)

The first constant replaces every endpoint factor norm $|1+\zeta^{2j+c}|$ by their least value $m$. Keep each one. With $g_s=1/|1+\zeta^{2s+c}|$ (period $k$, because $\zeta^{2k}=1$), $S_n=\sum_{s<n}g_s$ and $W_n=\sum_{s<n}(s+1)g_s$ (Lean `gapS`, `gapW`):

$$|T_n(t\zeta)-T_n(\zeta)|\le4(1-t)\,W_n\,a_n,\qquad\sum_nW_na_n=2\sum_{r<k}a_r\bigl(W_r+kS_r+kS_k+W_k\bigr).$$

Hence $\bigl|\sum_nT_n(t\zeta)-\sum_nT_n(\zeta)\bigr|\le K^{B}(1-t)$ with $K^{B}=8\sum_{r<k}a_r\bigl(W_r+kS_r+kS_k+W_k\bigr)$.

**Lean** (`FORPhiRateExact.lean`, axioms `propext`, `Classical.choice`, `Quot.sound` only; the binders `{ζ : ℂ} {k c : ℕ} {m : ℝ}` and `hk : 0 < k` of the first two statements are elided here, and `m` enters only as a hypothesis, any positive lower bound of the factor norms, that makes the sums summable: neither constant contains it):

```lean
theorem norm_watsonTerm_radial_rate_exact (hζ : IsPrimitiveRoot ζ (2*k)) (hc : Odd (k+c)) (hc1 : 1 ≤ c) (hc2 : c ≤ 2)
    (t : ℝ) (ht : 0 < t) (ht' : t ≤ 1) (n : ℕ) :
    ‖watsonTerm c ((t:ℂ)*ζ) n - watsonTerm c ζ n‖ ≤ 4 * (1 - t) * gapW ζ c n * ‖watsonTerm c ζ n‖

theorem tsum_gapW_mul_norm_watsonTerm (hζ : IsPrimitiveRoot ζ (2*k)) (hc : Odd (k+c)) (hm : 0 < m)
    (hmj : ∀ j : ℕ, m ≤ ‖1 + ζ^(2*j+c)‖) :
    ∑' n : ℕ, gapW ζ c n * ‖watsonTerm c ζ n‖ =
      2 * ∑ r ∈ range k, ‖watsonTerm c ζ r‖ * (gapW ζ c r + k * gapS ζ c r + k * gapS ζ c k + gapW ζ c k)

theorem watsonPhi_radial_rate_exact (ζ : ℂ) (hζ : IsPrimitiveRoot ζ 34) (t : ℝ) (ht : 0 < t) (ht' : t ≤ 1) :
    ‖watsonPhi ((t:ℂ)*ζ) - watsonPhi ζ‖ ≤ phiRateConstantExact ζ * (1 - t)

theorem radialF_add_radialB_rate_order34_exact (ζ : ℂ) (hζ : IsPrimitiveRoot ζ 34) (t : ℝ) (ht : 0 < t) (ht' : t < 1) :
    ‖radialF ((t : ℂ) * ζ) + radialB ((t : ℂ) * ζ) - boundaryValue 17 ζ‖ ≤ 2 * phiRateConstantExact ζ * (1 - t)

theorem phiRateConstantExact_le (ζ : ℂ) (hζ : IsPrimitiveRoot ζ 34) : phiRateConstantExact ζ ≤ phiRateConstant ζ
```

with `phiRateConstantExact ζ = 8 * ∑ r ∈ range 17, ‖watsonPhiTerm ζ r‖ * (gapW ζ 2 r + 17 * gapS ζ 2 r + 17 * gapS ζ 2 17 + gapW ζ 2 17)`. The last theorem says that the new constant is never worse than the first one: with $g_s\le1/m$ one has $m\,(W_r+17S_r+17S_{17}+W_{17})\le\frac{r^2+35r+884}{2}$, and $8\cdot\frac{r^2+35r+884}{2m}=\frac2m(2r^2+70r+1768)$, exactly the first weights. The series step is general in the order (`norm_watsonTerm_tsum_radial_rate_exact`, with $c\in\{1,2\}$ and $k+c$ odd as before).

## 2. What the constant is

Replayed with python-flint balls (section 7). At the principal root $\zeta=e^{2\pi i/34}$, $K_\zeta=1{,}572{,}318.74$. The conjugate root $\bar\zeta$ gives the same value. The eight conjugate classes:

| $a$ in $\zeta=e^{2\pi ia/34}$ (and $34-a$) | $K_\zeta$ | $K^{B}_\zeta$ (section 1a) | $K_\zeta/K^{B}_\zeta$ | $\lvert\Phi'(\zeta)\rvert$, measured | $K_\zeta/\lvert\Phi'(\zeta)\rvert$ | $K^{B}_\zeta/\lvert\Phi'(\zeta)\rvert$ |
|---|---|---|---|---|---|---|
| 1 | 1,572,318.7 | 445,639.08 | 3.528 | 2,247 | 700 | 198.3 |
| 3 | 560,327.5 | 146,331.39 | 3.829 | 2,264.5 | 247 | 64.6 |
| 5 | 515,833.0 | 134,333.15 | 3.840 | 2,247.2 | 230 | 59.8 |
| 7 | 514,095.2 | 134,175.66 | 3.832 | 2,248.1 | 229 | 59.7 |
| 9 | 652,246.7 | 173,130.08 | 3.767 | 2,281.7 | 286 | 75.9 |
| 11 | 552,344.6 | 146,238.54 | 3.777 | 2,247.0 | 246 | 65.1 |
| 13 | 540,706.2 | 140,827.43 | 3.839 | 2,272.5 | 238 | 62.0 |
| 15 | 670,777.1 | 177,865.31 | 3.771 | 2,256.4 | 297 | 78.8 |

$\Phi'(\zeta)=\sum_nT_n(\zeta)D_n$ with $D_n=\sum_{j<n}\frac{2j+c}{1+\zeta^{2j+c}}-(c-1)n$ is the radial derivative at the endpoint, from $\frac{d}{dt}\log T_n(t\zeta)$ at $t=1$. The measured error divided by $1-t$ converges to it. At $t=1-10^{-6}$ every root is within 1% of $|\Phi'(\zeta)|$, and at $t=0.9999$ and $t=0.999999$ the certified lower bounds on error$/(1-t)$ are at least 2,042.89 and 2,244.56 at all 16 roots. So the exponent 1 of $(1-t)$ is attained. Only the constant is loose.

**Where the factor 700 at the principal root lives** (A, B and C from partial sums to 510 terms with proved tails added, E from the derivative formula; B is now the Lean constant $K^{B}_\zeta$ of section 1a, whose closed form lies between the summed partial sum and the partial sum plus its proved tail):

| Constant | Meaning | Value | Ratio to the next |
|---|---|---|---|
| A | the first Lean constant $K_\zeta$ | 1,572,318.7 | A/B = 3.53 |
| B | the same induction with the exact factor norms $4(i+1)/\lvert1+\zeta^{2i+2}\rvert$ in place of $4(i+1)/m$, now proved in Lean (`phiRateConstantExact`) | 445,639.08 | B/C = 6.30 |
| C | $\sum_na_n\lvert D_n\rvert$: an endpoint-derivative bound without cancellation over $n$ | 70,727.1 | C/E = 31.5 |
| E | $\lvert\Phi'(\zeta)\rvert$, which no constant can undercut and which the sampled ratios approach from below | 2,247.5 | |

Over the eight classes A/B is 3.53 to 3.84, B/C is 5.65 to 6.30 and C/E is 10.5 to 31.5. The first factor is the refactor of the existing induction that node F5b-1 carries out. The second needs the derivative along the radius. The third needs a signed argument over $n$.

A correction of the earlier table, noted once: it gave B as 445,639.3. That was the summed partial sum plus its proved tail, an upper bound. The closed form proved in Lean is 445,639.08 at 15 digits (445,639.081650934), and the partial sum plus tail encloses it, so the earlier value was high by 0.2 and changes none of the ratios shown.

**What a mean-value route would give (probe G9, 29 December).** The constant $C=\sum_na_n|D_n(1)|=70{,}726.8$ is the limit as $t\to1$ of what the mean-value inequality needs. For $t<1$ it needs $\sup_{t\le s\le1}|D_n(s)|/s$ in place of $|D_n(1)|$, with $D_n(s)=n^2-\sum_{j<n}(2j+c)\,y_j/(1+y_j)$ and $y_j=\zeta^{2j+c}s^{2j+c}$, so that $s\,\frac{d}{ds}\log T_n(s\zeta)=D_n(s)$ and $D_n(1)$ is the $D_n$ above. Sampled at 73 values of $s$ in $[t,1]$ (a lower estimate of the supremum, so a measurement and not a bound), the constant $C(t)=\sum_na_n\max_s|D_n(s)|/s$ at the principal root is:

| $t$ | $C(t)$ | $C(t)/C$ | $C(t)/K^{B}_\zeta$ | measured error$/(1-t)$ | $2C(t)(1-t)$ |
|---|---|---|---|---|---|
| 1/2 | 284,225.3 | 4.019 | 0.638 | 11.708 | 284,225 |
| 4/5 | 178,932.0 | 2.530 | 0.402 | 29.141 | 71,572.8 |
| 0.981 | 150,865.7 | 2.133 | 0.339 | 258.44 | 5,732.9 |
| 0.999 | 119,720.9 | 1.693 | 0.269 | 1,251.1 | 239.44 |
| 0.9999 | 77,684.5 | 1.098 | 0.174 | 2,043.1 | 15.537 |
| $1-10^{-6}$ | 70,796.9 | 1.001 | 0.159 | 2,244.9 | 0.1416 |

At the root $a=7$ the ratios $C(t)/C(1)$ are 3.93, 2.46, 2.02, 1.60, 1.09 and 1.001. So the route would be 2.9 to 6.3 times better than $K^{B}_\zeta$ in the radii of the table, and its constant is not one number: $C$ is only the limit. A bound with the single constant $C$ for all $0<t\le1$ is not what this route gives, because $D_n(s)\to n^2$ as $s\to0$ and $\sum_na_nn^2=142{,}168$ at the principal root. This corrects the first form of node F5b-2, which promised the constant $C$.

**At the radii of the receipts.** The compensated bound at the principal root is $2K_\zeta(1-t)$ with the first constant and $2K^{B}_\zeta(1-t)$ with the exact one. At $t=0.981$ they are 59,748 and 16,934, and at $t=0.8$ they are 628,927 and 178,256. The finite boundary value $B_{17}(\zeta)=2\Phi(\zeta)$ has modulus about 11.4 (lower end 11.406837). The first bound drops below 1 only for $1-t<3.18\times10^{-7}$ and the exact one only for $1-t<1.12\times10^{-6}$. The exact bound drops below $|B_{17}(\zeta)|$ for $1-t<1.28\times10^{-5}$. The measured distance of $f+b$ to the boundary is already below 1 at $1-t\approx2.2\times10^{-4}$. The existing [34th-root receipt](../../evidence/current/quantum-radial/watson34.json) prints $f+b$ at four radii. Against it the first bound reads (measured distance, Lean bound, ratio): $t=0.999$: 2.502, 3,144.6, 1,256.7; $t=0.9998$: 0.7546, 628.9, 833.5; $t=0.99995$: 0.2137, 157.2, 735.6; $t=0.99999$: 0.04448, 31.45, 707.1. The ratio tends to $K_\zeta/|\Phi'(\zeta)|=699.6$ and the measured slope $|f+b-B_{17}|/(2(1-t))$ rises to 0.989 of $|\Phi'(\zeta)|$ at the last radius. The exact bound at the same radii is 891.28, 178.26, 44.564 and 8.9128, with ratios 356.2, 236.2, 208.5 and 200.4, tending to $K^{B}_\zeta/|\Phi'(\zeta)|=198.3$.

**Growth with the order** (all primitive roots of every order $2k\le48$, five radii each, $c=2$ for odd $k$ and $c=1$ for even $k$):

| order $2k$ | 2 | 10 | 24 | 34 | 46 | 48 |
|---|---|---|---|---|---|---|
| largest $K$ | 8.0 | 3,755.5 | 158,198.5 | 1,572,318.7 | 11,630,542 | 11,351,122 |
| largest $\lvert\Phi'\rvert$ | 2.0 | 106.3 | 478.2 | 2,281.9 | 4,862.8 | 2,708.3 |
| largest $K^{B}$ (exact factor norms) | 8.0 | 2,383.5 | 57,117.5 | 445,639.1 | 2,644,756.9 | 2,499,682.3 |

The largest $K$ grows by 7.4 between orders 34 and 46, the largest $K^{B}$ by 5.9, and the measured slope by 2.13. Over the roots of one order the ratio $K/K^{B}$, least to greatest, is 1.00 to 1.00 at order 2, 1.58 to 1.61 at order 10, 2.77 to 2.96 at order 24, 3.53 to 3.84 at order 34, 4.40 to 4.85 at order 46 and 4.54 to 5.03 at order 48, so the refinement gains more as the order grows. The slope itself is unbounded in the order, so no order-independent constant can hold. This is measured to order 48 and is not proved.

## 3. The proof on paper

Fix a primitive root $\zeta$ of order $2k$, $c\in\{1,2\}$ with $k+c$ odd, $0<t\le1$ and $m\le|1+\zeta^{2j+c}|$ for all $j$. Put $v_n=\zeta^{2n+c}$, $s_n=t^{2n+c}$ and $f_n(q)=\dfrac{(-q)^{2n+1}}{1+q^{2n+c}}$, so that $T_{n+1}(q)=T_n(q)f_n(q)$.

1. **A shrunken denominator costs a factor two** (`norm_one_add_le_two_mul_shrink`). For $0\le s\le1$ and $|v|=1$: $|1+v|\le|1+sv|+(1-s)\le2|1+sv|$, because $1-s\le|1+sv|$.
2. **Domination.** $|f_n(t\zeta)|\le|f_n(\zeta)|$, from the existing `radialFactor_le` with $x=\sqrt{s_n}$. The same lemma gives `norm_watsonTerm_radial_le`, which the series step uses for summability at radius $t$.
3. **The two ratios differ by $O((n+1)(1-t))$.** The numerator of $f_n(t\zeta)-f_n(\zeta)$ is, up to a unit, $-(1-t^{2n+1})+(t^{2n+1}-t^{2n+c})v_n$. Bernoulli gives $1-t^N\le N(1-t)$ (`one_sub_pow_le_mul`) and $|t^{2n+1}-t^{2n+c}|\le1-t$ for $c\in\{1,2\}$ (`abs_pow_succ_sub_pow_le`). So the numerator has modulus at most $2(n+1)(1-t)$. Step 1 turns the denominator into $|1+v_n|^2/2$. Hence $|f_n(t\zeta)-f_n(\zeta)|\le|f_n(\zeta)|\,(n+1)E$ with $E=4(1-t)/m$.
4. **Induction** (`norm_sub_le_of_ratio`). With $u_n=T_n(t\zeta)$ and $b_n=T_n(\zeta)$, $u_{n+1}-b_{n+1}=(u_n-b_n)f_n(t\zeta)+b_n\,(f_n(t\zeta)-f_n(\zeta))$. Steps 2 and 3 give $|u_n-b_n|\le E\,\frac{n(n+1)}{2}\,|b_n|$, that is
 $$|T_n(t\zeta)-T_n(\zeta)|\le\frac{2(1-t)}{m}\,n(n+1)\,a_n\qquad(\texttt{norm\_watsonTerm\_radial\_rate}).$$
5. **The weighted endpoint sum is a finite sum.** The $k$ endpoint factors multiply to 2, so $T_{n+k}(\zeta)=T_n(\zeta)/2$ (`watsonTerm_add_halfOrder`, `norm_watsonTerm_add_halfOrder`). Writing $n=kq+r$ and using $\sum2^{-q}=2$, $\sum q2^{-q}=2$, $\sum q^22^{-q}=6$:
 $$\sum_nn(n+1)a_n=\sum_{r<k}a_r\bigl(2r^2+2(2k+1)r+2k(3k+1)\bigr)\qquad(\texttt{tsum\_weighted\_norm\_watsonTerm}).$$
 Summability of $n^ja_n$ is `summable_pow_mul_norm_watsonTerm`.
6. **Series** (`norm_watsonTerm_tsum_radial_rate`). Subtract the two sums termwise and use steps 4 and 5. At order 34 take $m=$ `endpointGap34 ζ` (`endpointGap34_pos`, `endpointGap34_le`), which gives `watsonPhi_radial_rate`.
7. **Compensated corollary** (`radialF_add_radialB_rate_order34`). Apply `watson_compensated_identity` and `two_mul_watsonPhi_eq_boundaryValue34`, then multiply by $|2|=2$.

**The exact factor norms (node F5b-1).** Steps 3 to 7 are rerun with the norm of each endpoint factor kept.

3′. Put $m_n=|1+\zeta^{2n+c}|$ itself in place of the least value $m$ in step 3. That step used only $m\le|1+v_n|$ at the one index $n$ (the per-factor lemma is now stated for any $m$ with $0<m\le|1+v_n|$: `watsonRatio_radial_step`). So $|f_n(t\zeta)-f_n(\zeta)|\le|f_n(\zeta)|\,(n+1)\,\frac{4(1-t)}{m_n}$, and the budget at index $n$ is $e_n=\frac{4(1-t)(n+1)}{m_n}$.
4′. **Induction with a budget per index** (`norm_sub_le_of_ratio_var`). The same recurrence $u_{n+1}-b_{n+1}=(u_n-b_n)f_n(t\zeta)+b_n(f_n(t\zeta)-f_n(\zeta))$, with $|f_n(t\zeta)|\le|f_n(\zeta)|$ and $|f_n(t\zeta)-f_n(\zeta)|\le e_n|f_n(\zeta)|$, gives $|u_n-b_n|\le\bigl(\sum_{i<n}e_i\bigr)|b_n|$. No sign or monotonicity of $e$ is needed. Here $\sum_{i<n}e_i=4(1-t)W_n$, which is the term inequality of section 1a.
5′. **The weighted sum is still finite.** $g_s$ has period $k$, so $S_{n+k}=S_n+S_k$ and $W_{n+k}=W_n+kS_n+W_k$ (`gapS_add_period`, `gapW_add_period`). With $T_{n+k}(\zeta)=T_n(\zeta)/2$ and $n=kq+r$, $\sum_nW_na_n=\sum_{r<k}a_r\sum_q2^{-q}\bigl(W_r+q\,(kS_r+W_k)+\tbinom q2kS_k\bigr)$, and $\sum2^{-q}=2$, $\sum q2^{-q}=2$, $\sum\binom q22^{-q}=2$ give $2\sum_{r<k}a_r(W_r+kS_r+kS_k+W_k)$ (`tsum_gapW_mul_norm_watsonTerm`). Summability uses $W_n\le\frac{n(n+1)}{2m}$ (`gapW_le`) and `summable_pow_mul_norm_watsonTerm`.
6′. **Series and order 34.** Subtract termwise as in step 6 (`norm_watsonTerm_tsum_radial_rate_exact`). At $k=17$, $c=2$ and $m=$ `endpointGap34 ζ` this is `watsonPhi_radial_rate_exact`, and the compensated corollary multiplies by 2 (`radialF_add_radialB_rate_order34_exact`).
7′. **Never worse than the first constant** (`phiRateConstantExact_le`): section 1a.

## 4. Test dependency graph

| Node | Claim | Test and inputs | Gate | Status | Next |
|---|---|---|---|---|---|
| R1 | $\lvert T_n(t\zeta)-T_n(\zeta)\rvert\le\frac{2(1-t)}{m}n(n+1)a_n$ | Lean `norm_watsonTerm_radial_rate`. Replay at order 34: 16 roots, 10 radii from $10^{-3}$ to $1-10^{-6}$, $n\le150$ | Pass: theorem with standard axioms and no violated pair. Fail: any pair above the bound | PASS. 24,160 pairs, 0 violations, largest lhs/rhs 0.498 | none |
| R2 | $\sum n(n+1)a_n$ equals the finite weighted sum | Lean `tsum_weighted_norm_watsonTerm`. Replay: closed form minus the partial sum to 510 terms must be non-negative and within its proved tail bound | Pass: both at 16 roots | PASS. Worst case 0.982 of the proved tail bound | none |
| R3 | $\lvert\Phi(t\zeta)-\Phi(\zeta)\rvert\le K_\zeta(1-t)$ | Lean `watsonPhi_radial_rate`. Replay: interior sums of 510 terms plus the proved tail at 16 roots and 10 radii | Pass: no violated pair | PASS. 160 pairs, 0 violations | none |
| R4 | The compensated sum obeys $2K_\zeta(1-t)$ | Lean `radialF_add_radialB_rate_order34`, resting on `watson_compensated_identity`. Replay (G7): the four radii and the finite boundary value printed by the independent [34th-root receipt](../../evidence/current/quantum-radial/watson34.json), computed there by `check_watson_radial34.py` with mpmath | Pass: theorem with standard axioms, every measured distance below the bound, and $4\sum_{r<17}T_r(\zeta)$ equal to that receipt's boundary value | PASS. 4 of 4 samples within the bound, ratios 707 to 1,257; boundary values agree to $1.4\times10^{-85}$ | none |
| R5 | The replay can fail | Twenty mutants. The ten of 28 December: constant divided by 1,000; $(1-t)^2$; weight $n(n+1)$ dropped; gap replaced by 2; series constant divided by 1,000; compensated constant $2K$ divided by 1,000 against the independent receipt; two altered weight coefficients; two altered derivative formulas. The eight of 29 December (gate G8): exact term constant $4(1-t)$ divided by 1,000; budget $(i+1)$ replaced by $i$; $K^{B}$ divided by 1,000; $2K^{B}$ divided by 1,000 against the independent receipt; the closed form of the exact weighted sum without $kS_r$, without the block term $kS_k+W_k$, with the weight $s$ for $s+1$, and with the block term counted twice. The two of the probe (gate G9): $C(t)$ divided by 100 against the measured error, and $D_n(s)$ without the $n^2$ term | Pass: each refuted by at least one sampled point, radius or root | PASS. 1,004, 596, 675, 30, 48 and 3 refuting points and 16 of 16 roots for each of four (28 December); 1,308, 37, 48 and 4 refuting points and 16 of 16 roots for each of four (29 December); 6 of 6 radii and 1 of 1 radius for the probe | none |
| R6 | The exponent 1 is attained | Certified lower bound on error/$(1-t)$ at $t=0.9999$ and $1-10^{-6}$; derivative formula $\Phi'=\sum T_nD_n$ against the measured slope | Pass: lower bounds above 0 and slope within 1% of $\lvert\Phi'\rvert$ at all 16 roots | PASS (measured). Lower bounds 2,042.89 and 2,244.56; $\lvert\Phi'\rvert$ from 2,247 to 2,281.9 | none |
| R7 | Where the slack lives | Chain A, B, C, E of section 2 at the 16 roots | Pass: A $\ge$ B and C $\ge$ E at every root, and B equal (to the enclosure) to the closed form of section 1a | PASS (measured). Factors 3.5 to 3.8, 5.6 to 6.3, 10.5 to 31.5 | B is now proved (F5b-1). C: F5b-2 |
| R8 | The general-order statement is what is proved | Replay R1 to R3 and R6 at every primitive root of every order $2k\le48$, five radii each | Pass: no violation and slope within 1% at all 243 roots | PASS (measured). 73,950 term pairs, 1,215 series pairs, 0 violations | none |
| D6-U | One constant serves all orders | Largest $K$ and largest $\lvert\Phi'\rvert$ by order, from R8 | Pass: a bound independent of $k$. Fail: the slope grows with $k$ | FAIL as a uniform statement, MEASURED: slope 2.0 at order 2, 4,862.8 at order 46 | State D6 as explicit constants per order. Test a closed form for the growth rate |
| F5b-1 | The same induction with the exact factor norms gives constant B | Lean: replace $4(n+1)/m$ by $4(n+1)/\lvert1+v_n\rvert$ in step 3 and sum (section 1a, `FORPhiRateExact.lean`) | Pass: a Lean bound with constant B at order 34, 3.5 to 3.8 times better, and a replay that checks the closed form, the term and series inequalities, $K^{B}\le K$, $K^{B}\ge\lvert\Phi'\rvert$ and the compensated bound against the independent receipt | PASS. Lean: `watsonPhi_radial_rate_exact`, `radialF_add_radialB_rate_order34_exact`, `phiRateConstantExact_le`, axioms `propext`, `Classical.choice`, `Quot.sound`. Replay (R9): $K^{B}=445{,}639.08$ at the principal root, $K/K^{B}$ 3.528 to 3.840 | F5b-2 |
| R9 | The exact constant is the proved one and is valid | Gate G8 at the 16 roots: $\sum_nW_na_n$ against its closed form (partial sum to 510 terms, proved tail $\le$ tail bound), $W_{n+1}-W_n=(n+1)g_n$ with $g$ of period 17, $\lvert T_n(t\zeta)-T_n(\zeta)\rvert\le4(1-t)W_na_n$ at 10 radii and $n\le150$, the exact right side never above the first one, series inequality at 10 radii, $\lvert\Phi'\rvert\le K^{B}\le K$, and $2K^{B}(1-t)$ against the four radii of the independent receipt; the same term and series checks at all 243 roots of orders 2 to 48 | Pass: no violation, $\lvert\Phi'(\zeta)\rvert\le K^{B}_\zeta\le K_\zeta$ at every root, and the closed form within its enclosure | PASS (measured). 24,160 term pairs at order 34 and 73,950 over the 243 roots, 0 violations (largest lhs/rhs 0.4981); 0 violations in the series pairs; $K^{B}/\lvert\Phi'\rvert\ge59.68$ at order 34 (least over the orders 2 to 48: 4.0 at order 2); $K/K^{B}\in[3.528,3.840]$ at order 34; closed form minus partial sum at most 0.0196; compensated distance within $2K^{B}(1-t)$ at 4 of 4 radii, ratios 356.2 to 200.4; boundary values agree to $1.4\times10^{-85}$ | none |
| R10 | The mean-value route can give a constant near C (probe) | Gate G9 at the roots $a=1$ and $a=7$: $C(t)=\sum_na_n\max_s|D_n(s)|/s$ over 73 values of $s$ in $[t,1]$ at six radii from 1/2 to $1-10^{-6}$; $D_n(1)$ of the general form against the telescoped $D_n$ of G5; error$/(1-t)\le C(t)$; $C(t)\ge C(1)$; $C(t)$ not rising with $t$; $C(1-10^{-6})\le1.01\,C(1)$ | Pass: all of these at both roots. Fail: any of them, which would put the route or the formula in doubt | PASS (measured, sampled lower estimate; a probe, not a certificate). Principal root: $C(1)=70{,}726.8$, $C(t)/C(1)$ = 4.019, 2.530, 2.133, 1.693, 1.098, 1.001; $C(t)/K^{B}$ from 0.638 down to 0.159; general and telescoped $D_n(1)$ agree to $10^{-540}$ | F5b-2 |
| F5b-2 | A mean-value bound along the radius gives a $t$-dependent constant $C(t)\to C$ | Lean: $\frac{d}{ds}T_n(s\zeta)=T_n(s\zeta)D_n(s)/s$, domination $|T_n(s\zeta)|\le a_n$, the mean-value inequality, and a proved upper bound of $\sup_{t\le s\le1}|D_n(s)|/s$ (the hard step: R10 only samples it; $|D_n'(s)|\le s^{-1}\sum_{j<n}(2j+c)^2/|1+y_j|^2$ and $|1+y_j|\ge\sqrt{s^{2j+c}}\,|1+\zeta^{2j+c}|$ are the natural start) | Pass: a Lean bound $|\Phi(t\zeta)-\Phi(\zeta)|\le C(t)(1-t)$ with an explicit proved $C(t)$ below $K^{B}_\zeta$ for $t\ge1/2$, or for $t\ge t_0$ with $t_0$ stated, and a replay of each inequality. Fail: a proved $C(t)$ that exceeds $K^{B}_\zeta$ at every $t$, or that holds only for $1-t$ below a tiny $\varepsilon$ (then state $\varepsilon$) | OPEN (R10 gives the target: 0.16 to 0.64 of $K^{B}_\zeta$) | Bound the supremum (node F5b-2a), starting with the second-order majorant of $|D_n(s)-D_n(1)|$ and a measurement of its size |
| F5b-3 | The per-factor numerator estimate can be sharpened in $t$ | Replace $|1+sv|\ge\sqrt s\,|1+v|$-type lower bounds for the shrunken factors, which use $|1+sv|^2=(1-s)^2+s\,|1+v|^2$ | Pass: a Lean bound below $K^{B}$ at order 34 with a replay of every inequality used. Fail: a $t$-dependent constant that does not beat $K^{B}$ at the receipt radii | OPEN (HYPOTHESIS_ACTIVE, no number measured) | After F5b-2, or in its place if F5b-2 stalls |
| F5c | The radial and truncation errors add up for one receipt | Combine R3, R9 or F5b with the truncation bound of the degree-1,617 receipt | Pass: a Lean inequality for $\lvert f_N+b_N-B_{17}\rvert$ at the receipt radius | OPEN | Meaningful only once the constant is small enough at 0.8 and 0.981 (it is not: $2K^{B}(1-t)$ is 178,256 at 0.8 and 16,934 at 0.981). Needs receipts nearer the boundary, or the signed argument over $n$ |

## 5. Frictions, each turned into a test

- **A true bound that is empty at the receipts' radii.** F5 asked for a bound "the order-34 tail receipt can use". The bound is stated for the same objects as the receipt (`radialF`, `radialB`, `boundaryValue 17 ζ`) and it is explicit, so that part is met. Numerically the first constant gives a result below 1 only for $1-t<3.2\times10^{-7}$, the exact one (F5b-1) only for $1-t<1.12\times10^{-6}$, and the receipts sit at 0.8 and 0.981. This is a loose constant, not a wrong exponent (R6). Tests: F5b-2, F5b-3 and F5c. Even constant C would be 70,727, still above 1 at $t=0.981$, so the cancellation over $n$ is what a useful bound at those radii needs.
- **A first-order bound cannot certify the radii of the receipts, whatever its constant.** Gate G9 records error$/(1-t)$ = 258.4 at $t=0.981$ and 29.1 at 0.8, against the limit 2,247, so $|\Phi(t\zeta)-\Phi(\zeta)|$ is about 4.9 and 5.8 there. That is as large as $|\Phi(\zeta)|=|B_{17}(\zeta)|/2$, 5.70, and the compensated distance is about 9.8 at 0.981. The exact slope would give $2\cdot2{,}247\cdot0.019=85$ there, so even the sharp linear constant overshoots the distance by a factor 8.7. The linear regime starts nearer the boundary: the measured slope of the compensated distance divided by $|\Phi'(\zeta)|$ is 0.557, 0.839, 0.951 and 0.989 at $t=0.999$, 0.9998, 0.99995 and 0.99999 (gate G7), so it is reached only at the last radius. Test: node F5c is stated for a second-order bound or for receipts nearer the boundary, not for a better constant alone.
- **F5b-1 is a 3.5 to 3.8 times gain, not a 700 times one.** The exact factor norms remove the factor A/B of section 2 and nothing else. The constant is still 198 times the limiting slope at the principal root and 59.7 times at the best root (node R9). The remaining factors B/C and C/E need the derivative along the radius and a signed argument over $n$. Tested as F5b-2 and F5c rather than argued.
- **The constant is a formula in Lean, not a decimal.** The decimals above are interval outputs of the replay. Lean proves the inequality with `phiRateConstant ζ`. Evaluating it to a decimal inside Lean would need norms of cyclotomic expressions at 16 roots. Not attempted.
- **No uniform constant in the order.** D6 listed rate and uniformity together. The rate holds with an explicit constant at every order. Uniformity in the order fails in the only sense the data allow, because the limiting slope itself grows (node D6-U). Uniformity over the roots of one order holds trivially, since each order has finitely many roots and each constant is finite.
- **The compensated step stops at $t<1$.** `watson_compensated_identity` needs $|q|<1$. The $\Phi$ bound holds for $0<t\le1$.
- **A numeric slip in the first table, corrected.** Section 2 first gave B as 445,639.3, the partial sum plus its proved tail. The closed form is 445,639.08. Stated once in section 2. The replay now computes B as the closed form and checks that the partial sum plus tail agrees.
- **Replay precision.** The first version of the replay used 256-bit balls. The term recursion widens them, to $8\times10^{-12}$ at term 339, and the endpoint-doubling gate refused to pass. Raising the precision to 2,048 bits removed this, and the receipt records the precision. At $k=1$ the proved tail bound for the weighted sum is an equality, so its comparison carries a $10^{-30}$ allowance.
- **An earlier sketch had the wrong gap.** The least endpoint factor is $2\sin(\pi/34)=0.18454$, not $\sin(\pi/17)\approx0.1837$. Corrected before the proof was written; both the Lean definition and the replay compute the gap from the factors.
- **Truncation is not in this note.** A receipt's error is the radial part plus the truncation part at its degree and radius. This note supplies the radial part only (node F5c).

## 6. Scope

- **Lean-checked.** The theorems of sections 1 and 1a, with the axioms listed there. The adapter's audit includes all three modules (`FORPhiRate`, `FOROrder34Rate`, `FORPhiRateExact`).
- **Replayed, not proved.** All decimals in section 2 (the constants as numbers, the slopes, the ratios, the sampled $C(t)$) and the measured nodes R4 (replay part), R6 to R10 and D6-U. Arb balls are a baseline library, not a formal proof. The cross-check against `watson34.json` compares two programs that share the Watson identity but not code, series rule or library (mpmath there, python-flint here).
- **Not established.** A sharp or small constant (the exact constant is proved but is 59.7 to 198.3 times the limiting slope), a bound uniform in the order, the truncation part of a receipt, the infinite transform of node D7, and anything about the producer-side binding of node F4/D5. D7 can cite the rate and the summability of $n^ja_n$ as hypotheses. It is still open.
- Formal build success does not certify confidentiality, side channels, continuum theorems beyond the stated radial bound, or production integration.

## 7. Replay

From the repository root, with Lean `4.27.0-rc1`, Mathlib `3bdc7047b97538f795b725dc0713c28c0f53ed10`, python-flint 0.8.0 and Python 3.13:

```sh
python3 -I tools/check_phi_radial_rate.py --receipt evidence/current/quantum-radial/phi-radial-rate-order34.json
cd adapters/MockThetaAnalytic && python3 verify_analytic.py
```

The replay has ten gates, G0 to G9. G8 is the exact-factor-norm gate of this extension and G9 is the mean-value probe (a measurement of what node F5b-2 could give, not a certificate). The receipt records the precision, the block counts and the digest of the checker.

[Checker](../../tools/check_phi_radial_rate.py) · [Receipt](../../evidence/current/quantum-radial/phi-radial-rate-order34.json) · [`FORPhiRate.lean`](../../adapters/MockThetaAnalytic/FORPhiRate.lean) · [`FOROrder34Rate.lean`](../../adapters/MockThetaAnalytic/FOROrder34Rate.lean) · [`FORPhiRateExact.lean`](../../adapters/MockThetaAnalytic/FORPhiRateExact.lean) · [continuum review, rows F5 and D6](2026-12-17-safe-basis-to-continuum.md)

## 8. Results on this tree

### 28 December 2026 (first constant)

| Tag | Command | Result |
|---|---|---|
| [ran] | `python3 -I tools/check_phi_radial_rate.py --receipt evidence/current/quantum-radial/phi-radial-rate-order34.json` | Exit 0 in 35 s. `all_pass` is true for gates G0 to G7. Python 3.13.18, python-flint 0.8.0, 2,048 bits, 30 blocks, term index up to 150, orders up to 48. The receipt regenerates byte for byte |
| [ran] | `cd adapters/MockThetaAnalytic && python3 verify_analytic.py` | Exit 0 in 1,180.013 s. Clean rebuild, `Build completed successfully (3229 jobs)`, then `PASS analytic audit: 2373 declarations in 76 modules`. New: `FORPhiRate` 30 theorems and 32 declarations, `FOROrder34Rate` 2 and 2, all with `propext`, `Classical.choice` and `Quot.sound` at most. The receipt differs from the committed `verification.json` by two added sources, `AnalyticAudit.lean` and `lakefile.toml` changed, two added modules; core hashes and locked revisions are identical. It is installed as the new `verification.json` |
| [ran] | `sh tools/verify_winding_engine.sh` | Exit 0 in 150.804 s. 581 theorem declarations, `Build completed successfully (1821 jobs)`, the ten module audits and `PASS sister-schedule controls`. `formal/universal` is unchanged by this note, so this confirms that it still builds beside the new modules |
| [work] | the merged `main` before this change | Winding gate exit 0 in 381.401 s with 581 declarations. Analytic gate exit 0 in 1,129.615 s with 2,339 declarations in 74 modules, receipt identical to the committed one |

Source digests (sha256, first 16 hex digits): `FORPhiRate.lean` `4c5714996ad6b36c`, `FOROrder34Rate.lean` `8592706a2dbbbf32`, `AnalyticAudit.lean` `237769eddef24192`, `lakefile.toml` `0452b491971fc367`, `tools/check_phi_radial_rate.py` `e6ccb4d54c7ae060`, the receipt `bdda88ddbc2cd22a`, the independent receipt it reads (`watson34.json`) `d3c8d74d9fcd3c2f`. The first four are also recorded in full in `verification.json`. Limits: no sorry, admit or `native_decide` in the new modules, no floating point in any comparison of the replay, and nothing here is evidence about confidentiality, side channels or production integration.

### 29 December 2026 (exact factor norms and the probe)

| Tag | Command | Result |
|---|---|---|
| [ran] | `python3 -I tools/check_phi_radial_rate.py --receipt evidence/current/quantum-radial/phi-radial-rate-order34.json` | Exit 0 in 44.2 s. `all_pass` is true for gates G0 to G9 and all twenty controls are refuted. A second run, written elsewhere, is byte-identical. Python 3.13.18, python-flint 0.8.0, 2,048 bits, 30 blocks, term index up to 150, orders up to 48 |
| [ran] | `cd adapters/MockThetaAnalytic && python3 verify_analytic.py` | Exit 0 in 1,076.345 s. Clean rebuild, `Build completed successfully (3230 jobs)`, then `PASS analytic audit: 2402 declarations in 77 modules`. New: `FORPhiRateExact` 24 theorems and 28 declarations, and `FORPhiRate` gains `watsonRatio_radial_step` (31 theorems and 33 declarations), all with `propext`, `Classical.choice` and `Quot.sound` at most. The receipt differs from the committed `verification.json` by one added source (`FORPhiRateExact.lean`), three changed sources (`AnalyticAudit.lean`, `FORPhiRate.lean`, `lakefile.toml`) and one added module; core hashes and locked revisions are identical. It is installed as the new `verification.json` |
| [ran] | `sh tools/verify_winding_engine.sh` | Exit 0 in 137.576 s. 581 theorem declarations, `Build completed successfully (1821 jobs)`, the ten module audits and `PASS sister-schedule controls`. `formal/universal` is unchanged by this extension, so this confirms that it still builds beside the new module |
| [work] | the scratch compile of the new module before the gate | `lean -DwarningAsError=true` exit 0 on `FORPhiRateExact.lean` and on the refactored `FORPhiRate.lean`, and `#print axioms` on the eight headline declarations printed `[propext, Classical.choice, Quot.sound]` each |

Source digests, 29 December (sha256, first 16 hex digits): `FORPhiRate.lean` `75052cfadb650f14`, `FORPhiRateExact.lean` `739d35c63ebdf7a2`, `FOROrder34Rate.lean` `8592706a2dbbbf32` (unchanged), `AnalyticAudit.lean` `980a0a21e2a7d467`, `lakefile.toml` `e2edf9ad07939ba3`, `tools/check_phi_radial_rate.py` `fafd90244571bd1f`, the receipt `8a95fbb091a04eb9`, the independent receipt it reads (`watson34.json`) `d3c8d74d9fcd3c2f` (unchanged). The Lean digests are also recorded in full in `verification.json`. The 28 December digests above describe the tree of that date. Limits: no sorry, admit or `native_decide` in the new module, no floating point in any comparison of the replay, the sampled constants of node R10 are lower estimates and not bounds, and nothing here is evidence about confidentiality, side channels or production integration.
