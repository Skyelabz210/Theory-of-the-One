# Monotone functions: F' exists a.e., is integrable, and F(b) − F(a) ≥ ∫F'

Reading note: status words here are not verdicts. Every result stays active.

## Files

- `monotone_differentiation.tex` and `monotone_differentiation.pdf`: the submission (5 pages; pdflatex log has 0 warnings and 0 overfull boxes).
- `cantor_exact.py` and `cantor_exact_output.txt`: an exact-rational check (Python `fractions`, no floating point) of the Cantor-function computation in Section 5.

## Proof route

1. Extend F by F(a) on the left and F(b) on the right. The extension is increasing, bounded and Borel.
2. **Vitali covering lemma.** Proved in full using the 5r argument.
3. **Lemma 2.** E_{u,v} = {D₋F < u < v < D⁺F} is null. Use left intervals for D₋, then right intervals nested inside them for D⁺. Monotone telescoping gives v(s−2ε) ≤ u(s+ε), so s = 0.
4. **Lemma 3.** Reflection G(y) = −F(−y) turns {D₊F < u < v < D⁻F} into a set of the Lemma 2 form.
5. **Proposition 1.** Off a null set, D⁺ ≤ D₋ ≤ D⁻ ≤ D₊ ≤ D⁺, so all four Dini derivatives agree there (possibly +∞).
6. **Fatou step.** Set g_n = n(F(x+1/n) − F(x)). Then ∫ₐᵇ g_n = F(b) − n∫ₐ^{a+1/n} F ≤ F(b) − F(a). So ∫F' ≤ F(b) − F(a) < ∞, F' is integrable, and F' < ∞ a.e. Hence F is differentiable a.e.

Continuity of F is never used, so jumps are allowed.

## Exact companion (Cantor function, h = 3⁻ᵐ)

- ∫₀¹ g_h = 1 − 2^−(m+1), which tends to 1.
- m{g_h > 0} = 2(2/3)ᵐ − 3⁻ᵐ, which tends to 0.
- So the difference quotients keep their mass while it piles up on the null Cantor set, and ∫F' = 0 < 1. This is exactly where Fatou's inequality is strict.
- Checked for m = 0..8: all Darboux brackets contain the claimed value, and all support measures match exactly. Self-similarity F(x/3) = F(x)/2 and symmetry F(1−x) = 1 − F(x) both hold on the 3⁻⁶ grid.

## Points of tension, and the test DAG

- **No CRAM layer.** I did not attach a CRAM interpretation to this theorem, because none is derived for it. The only exact-arithmetic content is the Cantor computation, which is an independent check of the strict case, not a new method.
- **Lean status.** Part (i) is in Mathlib (`Monotone.ae_differentiableAt` and `MonotoneOn.ae_differentiableWithinAt` in `Mathlib/Analysis/Calculus/Monotone.lean`, seen in a sparse clone at commit 8c740df). I did not build Mathlib here, and I did not locate a Mathlib lemma for the integral inequality (iii).
  - T1: search Mathlib for the inequality ∫ₐᵇ F' ≤ F(b) − F(a) for monotone F.
  - T2: if it isn't there, formalize the Fatou step on top of T1's search result and `Monotone.ae_hasDerivAt`.
  - T3: build Mathlib at the pinned commit and check T2.
- **Section 5 scope.** The Cantor table is a finite check (m ≤ 8). The closed forms are proved in the text for every m, and the table confirms them independently.
