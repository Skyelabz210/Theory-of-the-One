# An explicit rate for the order-34 radial limit (nodes F5 and D6)

**Date:** 28 December 2026  
**Status:** Lean theorem and a ball-arithmetic replay. The bound is explicit and valid. Its constant is 229 to 700 times the limiting slope $|\Phi'(\zeta)|$, which no constant can undercut (measured, section 2), so at the radii of the existing order-34 receipts it is true but says nothing. Covered: the rate for $\Phi$ and for the compensated $f+b$ at every primitive 34th root. The series statement is general in the order. Not covered: one constant for all orders (measured not to exist), the truncation error, the sharp constant, node D7.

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

## 2. What the constant is

Replayed with python-flint balls (section 7). At the principal root $\zeta=e^{2\pi i/34}$, $K_\zeta=1{,}572{,}318.74$. The conjugate root $\bar\zeta$ gives the same value. The eight conjugate classes:

| $a$ in $\zeta=e^{2\pi ia/34}$ (and $34-a$) | $K_\zeta$ | $\lvert\Phi'(\zeta)\rvert$, measured | $K_\zeta/\lvert\Phi'(\zeta)\rvert$ |
|---|---|---|---|
| 1 | 1,572,318.7 | 2,247 | 700 |
| 3 | 560,327.5 | 2,264.5 | 247 |
| 5 | 515,833.0 | 2,247.2 | 230 |
| 7 | 514,095.2 | 2,248.1 | 229 |
| 9 | 652,246.7 | 2,281.7 | 286 |
| 11 | 552,344.6 | 2,247.0 | 246 |
| 13 | 540,706.2 | 2,272.5 | 238 |
| 15 | 670,777.1 | 2,256.4 | 297 |

$\Phi'(\zeta)=\sum_nT_n(\zeta)D_n$ with $D_n=\sum_{j<n}\frac{2j+c}{1+\zeta^{2j+c}}-(c-1)n$ is the radial derivative at the endpoint, from $\frac{d}{dt}\log T_n(t\zeta)$ at $t=1$. The measured error divided by $1-t$ converges to it. At $t=1-10^{-6}$ every root is within 1% of $|\Phi'(\zeta)|$, and at $t=0.9999$ and $t=0.999999$ the certified lower bounds on error$/(1-t)$ are at least 2,042.89 and 2,244.56 at all 16 roots. So the exponent 1 of $(1-t)$ is attained. Only the constant is loose.

**Where the factor 700 at the principal root lives** (partial sums to 510 terms, proved tails added):

| Constant | Meaning | Value | Ratio to the next |
|---|---|---|---|
| A | the Lean constant $K_\zeta$ | 1,572,318.7 | A/B = 3.53 |
| B | the same induction with the exact factor norms $4(i+1)/\lvert1+\zeta^{2i+2}\rvert$ in place of $4(i+1)/m$ | 445,639.3 | B/C = 6.30 |
| C | $\sum_na_n\lvert D_n\rvert$: an endpoint-derivative bound without cancellation over $n$ | 70,727.1 | C/E = 31.5 |
| E | $\lvert\Phi'(\zeta)\rvert$, which no constant can undercut and which the sampled ratios approach from below | 2,247.5 | |

Over the eight classes A/B is 3.53 to 3.84, B/C is 5.65 to 6.30 and C/E is 10.5 to 31.5. The first factor is a refactor of the existing induction. The second needs the derivative along the radius. The third needs a signed argument over $n$.

**At the radii of the receipts.** The compensated bound at the principal root is $2K_\zeta(1-t)$. At $t=0.981$ it is 59,748 and at $t=0.8$ it is 628,927. The finite boundary value $B_{17}(\zeta)=2\Phi(\zeta)$ has modulus about 11.4. The bound drops below 1 only for $1-t<3.18\times10^{-7}$. The measured distance of $f+b$ to the boundary is already below 1 at $1-t\approx2.2\times10^{-4}$. The existing [34th-root receipt](../../evidence/current/quantum-radial/watson34.json) prints $f+b$ at four radii. Against it the bound reads (measured distance, Lean bound, ratio): $t=0.999$: 2.502, 3,144.6, 1,256.7; $t=0.9998$: 0.7546, 628.9, 833.5; $t=0.99995$: 0.2137, 157.2, 735.6; $t=0.99999$: 0.04448, 31.45, 707.1. The ratio tends to $K_\zeta/|\Phi'(\zeta)|=699.6$ and the measured slope $|f+b-B_{17}|/(2(1-t))$ rises to 0.989 of $|\Phi'(\zeta)|$ at the last radius.

**Growth with the order** (all primitive roots of every order $2k\le48$, five radii each, $c=2$ for odd $k$ and $c=1$ for even $k$):

| order $2k$ | 2 | 10 | 24 | 34 | 46 | 48 |
|---|---|---|---|---|---|---|
| largest $K$ | 8.0 | 3,755.5 | 158,198.5 | 1,572,318.7 | 11,630,542 | 11,351,122 |
| largest $\lvert\Phi'\rvert$ | 2.0 | 106.3 | 478.2 | 2,281.9 | 4,862.8 | 2,708.3 |

The largest $K$ grows by 7.4 between orders 34 and 46, and the measured slope by 2.13. The slope itself is unbounded in the order, so no order-independent constant can hold. This is measured to order 48 and is not proved.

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

## 4. Test dependency graph

| Node | Claim | Test and inputs | Gate | Status | Next |
|---|---|---|---|---|---|
| R1 | $\lvert T_n(t\zeta)-T_n(\zeta)\rvert\le\frac{2(1-t)}{m}n(n+1)a_n$ | Lean `norm_watsonTerm_radial_rate`. Replay at order 34: 16 roots, 10 radii from $10^{-3}$ to $1-10^{-6}$, $n\le150$ | Pass: theorem with standard axioms and no violated pair. Fail: any pair above the bound | PASS. 24,160 pairs, 0 violations, largest lhs/rhs 0.498 | none |
| R2 | $\sum n(n+1)a_n$ equals the finite weighted sum | Lean `tsum_weighted_norm_watsonTerm`. Replay: closed form minus the partial sum to 510 terms must be non-negative and within its proved tail bound | Pass: both at 16 roots | PASS. Worst case 0.982 of the proved tail bound | none |
| R3 | $\lvert\Phi(t\zeta)-\Phi(\zeta)\rvert\le K_\zeta(1-t)$ | Lean `watsonPhi_radial_rate`. Replay: interior sums of 510 terms plus the proved tail at 16 roots and 10 radii | Pass: no violated pair | PASS. 160 pairs, 0 violations | none |
| R4 | The compensated sum obeys $2K_\zeta(1-t)$ | Lean `radialF_add_radialB_rate_order34`, resting on `watson_compensated_identity`. Replay (G7): the four radii and the finite boundary value printed by the independent [34th-root receipt](../../evidence/current/quantum-radial/watson34.json), computed there by `check_watson_radial34.py` with mpmath | Pass: theorem with standard axioms, every measured distance below the bound, and $4\sum_{r<17}T_r(\zeta)$ equal to that receipt's boundary value | PASS. 4 of 4 samples within the bound, ratios 707 to 1,257; boundary values agree to $1.4\times10^{-85}$ | none |
| R5 | The replay can fail | Ten mutants: constant divided by 1,000; $(1-t)^2$; weight $n(n+1)$ dropped; gap replaced by 2; series constant divided by 1,000; compensated constant $2K$ divided by 1,000 against the independent receipt; two altered weight coefficients; two altered derivative formulas | Pass: each refuted by at least one sampled point or root | PASS. 1,004, 596, 675, 30, 48 and 3 refuting points; 16 of 16 roots for each of the other four | none |
| R6 | The exponent 1 is attained | Certified lower bound on error/$(1-t)$ at $t=0.9999$ and $1-10^{-6}$; derivative formula $\Phi'=\sum T_nD_n$ against the measured slope | Pass: lower bounds above 0 and slope within 1% of $\lvert\Phi'\rvert$ at all 16 roots | PASS (measured). Lower bounds 2,042.89 and 2,244.56; $\lvert\Phi'\rvert$ from 2,247 to 2,281.9 | none |
| R7 | Where the slack lives | Chain A, B, C, E of section 2 at the 16 roots | Pass: A $\ge$ B and C $\ge$ E at every root | PASS (measured). Factors 3.5 to 3.8, 5.6 to 6.3, 10.5 to 31.5 | F5b |
| R8 | The general-order statement is what is proved | Replay R1 to R3 and R6 at every primitive root of every order $2k\le48$, five radii each | Pass: no violation and slope within 1% at all 243 roots | PASS (measured). 73,950 term pairs, 1,215 series pairs, 0 violations | none |
| D6-U | One constant serves all orders | Largest $K$ and largest $\lvert\Phi'\rvert$ by order, from R8 | Pass: a bound independent of $k$. Fail: the slope grows with $k$ | FAIL as a uniform statement, MEASURED: slope 2.0 at order 2, 4,862.8 at order 46 | State D6 as explicit constants per order. Test a closed form for the growth rate |
| F5b-1 | The same induction with the exact factor norms gives constant B | Lean: replace $4(n+1)/m$ by $4(n+1)/\lvert1+v_n\rvert$ in step 3 and sum | Pass: a Lean bound with constant B at order 34, 3.5 to 3.8 times better | OPEN | Define the weight $\sum_{i<n}4(i+1)/\lvert1+\zeta^{2i+c}\rvert$ and redo steps 3 to 6 |
| F5b-2 | An endpoint-derivative bound along the radius gives constant C | Lean: derivative of $T_n(s\zeta)$ in $s$, domination, mean value inequality | Pass: a Lean bound with constant C, a further 5.6 to 6.3 times | OPEN | After F5b-1 |
| F5c | The radial and truncation errors add up for one receipt | Combine R3 or F5b with the truncation bound of the degree-1,617 receipt | Pass: a Lean inequality for $\lvert f_N+b_N-B_{17}\rvert$ at the receipt radius | OPEN | Meaningful only once the constant is small enough at 0.8 and 0.981 |

## 5. Frictions, each turned into a test

- **A true bound that is empty at the receipts' radii.** F5 asked for a bound "the order-34 tail receipt can use". The bound is stated for the same objects as the receipt (`radialF`, `radialB`, `boundaryValue 17 ζ`) and it is explicit, so that part is met. Numerically it gives a result below 1 only for $1-t<3.2\times10^{-7}$, and the receipts sit at 0.8 and 0.981. This is a loose constant, not a wrong exponent (R6). Tests: F5b-1, F5b-2 and F5c. Even constant C would be 70,727, still above 1 at $t=0.981$, so the cancellation over $n$ is what a useful bound at those radii needs.
- **The constant is a formula in Lean, not a decimal.** The decimals above are interval outputs of the replay. Lean proves the inequality with `phiRateConstant ζ`. Evaluating it to a decimal inside Lean would need norms of cyclotomic expressions at 16 roots. Not attempted.
- **No uniform constant in the order.** D6 listed rate and uniformity together. The rate holds with an explicit constant at every order. Uniformity in the order fails in the only sense the data allow, because the limiting slope itself grows (node D6-U). Uniformity over the roots of one order holds trivially, since each order has finitely many roots and each constant is finite.
- **The compensated step stops at $t<1$.** `watson_compensated_identity` needs $|q|<1$. The $\Phi$ bound holds for $0<t\le1$.
- **Replay precision.** The first version of the replay used 256-bit balls. The term recursion widens them, to $8\times10^{-12}$ at term 339, and the endpoint-doubling gate refused to pass. Raising the precision to 2,048 bits removed this, and the receipt records the precision. At $k=1$ the proved tail bound for the weighted sum is an equality, so its comparison carries a $10^{-30}$ allowance.
- **An earlier sketch had the wrong gap.** The least endpoint factor is $2\sin(\pi/34)=0.18454$, not $\sin(\pi/17)\approx0.1837$. Corrected before the proof was written; both the Lean definition and the replay compute the gap from the factors.
- **Truncation is not in this note.** A receipt's error is the radial part plus the truncation part at its degree and radius. This note supplies the radial part only (node F5c).

## 6. Scope

- **Lean-checked.** The theorems of section 1, with the axioms listed there. The adapter's audit includes both modules.
- **Replayed, not proved.** All numbers in section 2 and the measured nodes R4 (replay part), R6 to R8 and D6-U. Arb balls are a baseline library, not a formal proof. The cross-check against `watson34.json` compares two programs that share the Watson identity but not code, series rule or library (mpmath there, python-flint here).
- **Not established.** A sharp or small constant, a bound uniform in the order, the truncation part of a receipt, the infinite transform of node D7, and anything about the producer-side binding of node F4/D5. D7 can cite the rate and the summability of $n^ja_n$ as hypotheses. It is still open.
- Formal build success does not certify confidentiality, side channels, continuum theorems beyond the stated radial bound, or production integration.

## 7. Replay

From the repository root, with Lean `4.27.0-rc1`, Mathlib `3bdc7047b97538f795b725dc0713c28c0f53ed10`, python-flint 0.8.0 and Python 3.13:

```sh
python3 -I tools/check_phi_radial_rate.py --receipt evidence/current/quantum-radial/phi-radial-rate-order34.json
cd adapters/MockThetaAnalytic && python3 verify_analytic.py
```

[Checker](../../tools/check_phi_radial_rate.py) · [Receipt](../../evidence/current/quantum-radial/phi-radial-rate-order34.json) · [`FORPhiRate.lean`](../../adapters/MockThetaAnalytic/FORPhiRate.lean) · [`FOROrder34Rate.lean`](../../adapters/MockThetaAnalytic/FOROrder34Rate.lean) · [continuum review, rows F5 and D6](2026-12-17-safe-basis-to-continuum.md)

## 8. Results on this tree, 28 December 2026

| Tag | Command | Result |
|---|---|---|
| [ran] | `python3 -I tools/check_phi_radial_rate.py --receipt evidence/current/quantum-radial/phi-radial-rate-order34.json` | Exit 0 in 35 s. `all_pass` is true for gates G0 to G7. Python 3.13.18, python-flint 0.8.0, 2,048 bits, 30 blocks, term index up to 150, orders up to 48. The receipt regenerates byte for byte |
| [ran] | `cd adapters/MockThetaAnalytic && python3 verify_analytic.py` | Exit 0 in 1,180.013 s. Clean rebuild, `Build completed successfully (3229 jobs)`, then `PASS analytic audit: 2373 declarations in 76 modules`. New: `FORPhiRate` 30 theorems and 32 declarations, `FOROrder34Rate` 2 and 2, all with `propext`, `Classical.choice` and `Quot.sound` at most. The receipt differs from the committed `verification.json` by two added sources, `AnalyticAudit.lean` and `lakefile.toml` changed, two added modules; core hashes and locked revisions are identical. It is installed as the new `verification.json` |
| [ran] | `sh tools/verify_winding_engine.sh` | Exit 0 in 150.804 s. 581 theorem declarations, `Build completed successfully (1821 jobs)`, the ten module audits and `PASS sister-schedule controls`. `formal/universal` is unchanged by this note, so this confirms that it still builds beside the new modules |
| [work] | the merged `main` before this change | Winding gate exit 0 in 381.401 s with 581 declarations. Analytic gate exit 0 in 1,129.615 s with 2,339 declarations in 74 modules, receipt identical to the committed one |

Source digests (sha256, first 16 hex digits): `FORPhiRate.lean` `4c5714996ad6b36c`, `FOROrder34Rate.lean` `8592706a2dbbbf32`, `AnalyticAudit.lean` `237769eddef24192`, `lakefile.toml` `0452b491971fc367`, `tools/check_phi_radial_rate.py` `e6ccb4d54c7ae060`, the receipt `bdda88ddbc2cd22a`, the independent receipt it reads (`watson34.json`) `d3c8d74d9fcd3c2f`. The first four are also recorded in full in `verification.json`. Limits: no sorry, admit or `native_decide` in the new modules, no floating point in any comparison of the replay, and nothing here is evidence about confidentiality, side channels or production integration.
