import Mathlib.Algebra.Polynomial.Roots

open Polynomial
namespace KElimination.RootSampling
variable {K : Type*} [Field K]

/-- A sharp sample count for arbitrary coefficients in K and a given degree budget. -/
theorem recover_iff (S : Finset K) (D : ℕ) :
    (∀ p q : K[X], p.natDegree ≤ D → q.natDegree ≤ D →
      (∀ x ∈ S, p.eval x = q.eval x) → p=q) ↔ D < S.card := by
  classical
  constructor
  · intro hall
    by_contra! h
    let p : K[X] := ∏ a ∈ S, (X-C a)
    have pd : p.natDegree = S.card := natDegree_finset_prod_X_sub_C_eq_card S id
    have mon : p.Monic := monic_prod_X_sub_C id S
    apply mon.ne_zero
    apply hall p 0 (pd.le.trans h) (by simp)
    intro x hx
    simp only [p,eval_prod,eval_sub,eval_X,eval_C,eval_zero]
    exact Finset.prod_eq_zero hx (sub_self x)
  · intro hs p q hp hq he
    exact eq_of_natDegree_lt_card_of_eval_eq' p q S he ((max_le hp hq).trans_lt hs)

theorem root_period_alias (p h : K[X]) (L : ℕ) (x : K) (hx : x^L=1) :
    (p+(X^L-1)*h).eval x = p.eval x := by simp [hx]

end KElimination.RootSampling
#check KElimination.RootSampling.recover_iff
#print axioms KElimination.RootSampling.recover_iff
#print axioms KElimination.RootSampling.root_period_alias
