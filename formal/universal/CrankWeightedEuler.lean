import CrankShadowRecurrence

namespace KElimination.CrankWeightedEuler
open Lean.Grind MockTheta CrankParityProduct CrankShadowRecurrence CrankParitySectors
variable {R : Type} [CommRing R]
attribute [local instance] Ring.intCast

private theorem ev_sub (q : R) (f g : Nat → Int) (n : Nat) :
    ev q (fun d => f d - g d) n = ev q f n - ev q g n := by
  induction n generalizing f g with
  | zero => simp only [ev]; grind
  | succ n ih =>
    simp only [ev]
    rw [ih (fun d => f (d+1)) (fun d => g (d+1))]
    grind

private theorem ev_factor (q : R) (N j : Nat) (hn : q^(N+1)=0) (f : Nat → Int) :
    ev q (mulBinomial j (-1) f) (N+1) = (1-q^j)*ev q f (N+1) := by
  have he : mulBinomial j (-1) f = fun d => f d - shift j f d := by
    funext d; unfold mulBinomial; omega
  rw [he, ev_sub, ev_shift _ _ _ _ hn]; grind

theorem eulerSquare_eval (q : R) (N J : Nat) (hn : q^(N+1)=0) (f : Nat → Int) :
    ev q (eulerSquare J f) (N+1) = (prod (minusP q) J)^2 * ev q f (N+1) := by
  induction J with
  | zero => simp only [eulerSquare, prod]; grind
  | succ j ih =>
    rw [eulerSquare, ev_factor _ _ _ hn, ev_factor _ _ _ hn, ih]
    change _ = (prod (minusP q) j * (1-q^(j+1)))^2 * _
    grind

/-- Literal Euler-square weighted, singleton-corrected ordinary crank at every nilpotent
precision, with the denominator cleared. The cutoff J=D+1 is sufficient. -/
theorem weighted_eta_quotient (q : R) (D : Nat) (hn : q^(D+1)=0) :
    (prod (minusP (q*q)) (D+1))^2 * ev q (weighted (D+1)) (D+1) =
    (prod (minusP q) (D+1))^5 := by
  rw [weighted, eulerSquare_eval _ _ _ hn]
  have h := corrected_eta_quotient q D hn
  calc
    _ = (prod (minusP q) (D+1))^2 *
      ((prod (minusP (q*q)) (D+1))^2 * ev q corrected (D+1)) := by grind
    _ = _ := by rw [h]; grind

theorem weighted_stable (n J : Nat) (hn : n ≤ J) : weighted J n = weighted n n := by
  induction J with
  | zero =>
    have e : n=0 := by omega
    subst n; rfl
  | succ j ih =>
    by_cases h : n ≤ j
    · change mulBinomial (j+1) (-1) (mulBinomial (j+1) (-1) (eulerSquare j corrected)) n = _
      simp only [mulBinomial, shift, if_neg (show ¬j+1 ≤ n by omega)]
      simpa using ih h
    · have e : n=j+1 := by omega
      subst n; rfl

/-- A single concrete interface for completing C05. Its right side contains only
the independently defined signed unary coefficients and finite Euler products. -/
theorem all_degree_iff_unary_product :
    (∀ J n : Nat, n≤J → unary n = weighted J n) ↔
    (∀ (D L : Nat) [NeZero L] (q : Fin L), q^(D+1)=0 →
      (prod (minusP (q*q)) (D+1))^2 * ev q unary (D+1) =
        (prod (minusP q) (D+1))^5) := by
  constructor
  · intro h D L _ q hq
    have e := ev_congr q unary (weighted (D+1)) (D+1) (fun i hi => h _ _ (by omega))
    rw [e, weighted_eta_quotient _ _ hq]
  · intro h J n hj
    rw [weighted_stable _ _ hj]
    induction n using Nat.strongRecOn with
    | ind n ih =>
      rw [← weighted_stable n (n+1) (by omega)]
      apply eq_at_of_nilpotent_eval unary (weighted (n+1)) n
      · intro i hi
        rw [weighted_stable i (n+1) (by omega)]
        exact ih i hi (by omega)
      · intro L _ q hq
        apply cancel_euler_square (q*q) n (n+1) (nil_multiple q q _ hq)
        rw [h n L q hq, weighted_eta_quotient _ _ hq]

end KElimination.CrankWeightedEuler

#print axioms KElimination.CrankWeightedEuler.eulerSquare_eval
#print axioms KElimination.CrankWeightedEuler.weighted_eta_quotient
#print axioms KElimination.CrankWeightedEuler.weighted_stable
#print axioms KElimination.CrankWeightedEuler.all_degree_iff_unary_product
