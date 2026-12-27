import FORWatsonMultiplicity

/-! The Watson difference in characteristic two at odd half-periods.

For odd k the boundary term −(D−1)(−2U) vanishes modulo 2. Every remaining
cleared summand contains the final denominator factor 1+X^(2k), which is
(X^k+1)² in characteristic two. The cofactor keeps only the last summand at
X = −1 = 1, so the root at −1 has multiplicity exactly 2. -/

noncomputable section
namespace MockThetaAnalytic

open Finset Polynomial KElimination.QuantumRadial KElimination.ResidueSeries

private theorem two_eq_zero_poly : (2 : (ZMod 2)[X]) = 0 := by
  exact_mod_cast CharP.cast_eq_zero (ZMod 2)[X] 2

private theorem frobenius_one_add (m : ℕ) :
    (1 + X^(2*m) : (ZMod 2)[X]) = (X^m+1)^2 := by
  rw [add_sq, mul_one, one_pow, mul_comm 2 m, pow_mul, two_eq_zero_poly]
  ring

/-- The cofactor of (X^k+1)² in the Watson difference for odd k = m+1. -/
def watsonCharTwoCofactor (m : ℕ) : (ZMod 2)[X] :=
  ∑ n ∈ range (m+1), (-X)^(n^2) * ∏ j ∈ Ico n m, (1+X^(2*j+2))

/-- In characteristic two, (X^k+1)² divides the Watson difference at odd k. -/
theorem watson_char_two_factor {m : ℕ} (hk : Odd (m+1)) :
    watsonCongruenceDifference (m+1) (X : (ZMod 2)[X]) =
      (X^(m+1)+1)^2 * watsonCharTwoCofactor m := by
  have hne : ¬ Even (m+1) := Nat.not_even_iff_odd.mpr hk
  simp only [watsonCongruenceDifference, if_neg hne, watsonClearedNumerator, watsonCharTwoCofactor]
  rw [show (-2 : (ZMod 2)[X]) = 0 by rw [neg_eq_zero]; exact two_eq_zero_poly,
    zero_mul, mul_zero, sub_zero, mul_sum]
  apply sum_congr rfl
  intro n hn
  rw [prod_Ico_succ_top (Nat.lt_succ_iff.mp (mem_range.mp hn)),
    show 2*m+2 = 2*(m+1) by ring, frobenius_one_add]
  ring

theorem watson_char_two_sq_dvd {k : ℕ} (hk : Odd k) :
    (X^k+1 : (ZMod 2)[X])^2 ∣ watsonCongruenceDifference k (X : (ZMod 2)[X]) := by
  obtain ⟨m, rfl⟩ : ∃ m, k = m+1 := ⟨k-1, by have := hk.pos; omega⟩
  exact ⟨_, watson_char_two_factor hk⟩

/-- Only the final summand survives at X = −1 = 1. -/
theorem watsonCharTwoCofactor_eval (m : ℕ) : (watsonCharTwoCofactor m).eval (-1) = 1 := by
  have hneg : (-1 : ZMod 2) = 1 := rfl
  simp only [watsonCharTwoCofactor, eval_finset_sum, eval_mul, eval_prod, eval_pow, eval_neg,
    eval_add, eval_one, eval_X, hneg, one_pow, one_mul]
  rw [sum_eq_single m]
  · simp
  · intro n hn hne
    have hlt : n < m := by have := mem_range.mp hn; omega
    apply prod_eq_zero (mem_Ico.mpr ⟨le_rfl, hlt⟩)
    rfl
  · intro h; exact absurd (mem_range.mpr (Nat.lt_succ_self m)) h

/-- For odd `h` the polynomial `X^h + 1` over 𝔽₂ has the simple root `-1 = 1`: it factors as
`(X - (-1)) * T` with `T(-1) ≠ 0`, since `T(-1) = h = 1` in 𝔽₂. -/
theorem odd_cofactor_char_two {h : ℕ} (hh : Odd h) :
    ∃ T : (ZMod 2)[X], X^h+1 = (X-C (-1))*T ∧ T.eval (-1) ≠ 0 := by
  have hdvd : (X-C (-1) : (ZMod 2)[X]) ∣ X^h+1 :=
    dvd_iff_isRoot.mpr (by simp [IsRoot.def]; decide)
  obtain ⟨T,hT⟩ := hdvd
  refine ⟨T,hT,?_⟩
  have hd := congrArg (fun P : (ZMod 2)[X] => P.derivative.eval (-1)) hT
  have he : Even (h-1) := by obtain ⟨j,rfl⟩ := hh; exact ⟨j, by omega⟩
  simp only [derivative_add, derivative_X_pow, derivative_one, add_zero, eval_mul, eval_C,
    eval_pow, he.neg_one_pow, derivative_mul, derivative_sub, derivative_X, derivative_C,
    sub_zero, one_mul, eval_add, eval_sub, eval_X, sub_self, zero_mul, add_zero] at hd
  rw [← hd]
  have : ((h : ℕ) : ZMod 2) = 1 := by
    rw [ZMod.natCast_eq_iff]; obtain ⟨j,rfl⟩ := hh; exact ⟨j, by simp [ZMod.val_one]; ring⟩
  simp [this]

/-- For every odd half-period the root −1 of the Watson difference over 𝔽₂
has multiplicity exactly 2. -/
theorem watson_rootMultiplicity_char_two_of_odd {k : ℕ} (hk : Odd k) :
    (watsonCongruenceDifference k (X : (ZMod 2)[X])).rootMultiplicity (-1) = 2 := by
  obtain ⟨m, rfl⟩ : ∃ m, k = m+1 := ⟨k-1, by have := hk.pos; omega⟩
  obtain ⟨T,hT,hTval⟩ := odd_cofactor_char_two hk
  let cofactor := T^2 * watsonCharTwoCofactor m
  have hv : cofactor.eval (-1) ≠ 0 := by
    simp only [cofactor, eval_mul, eval_pow, watsonCharTwoCofactor_eval, mul_one]
    exact pow_ne_zero _ hTval
  have hf : watsonCongruenceDifference (m+1) (X : (ZMod 2)[X]) = cofactor*(X-C (-1))^2 := by
    rw [watson_char_two_factor hk, hT]
    simp only [cofactor]
    ring
  have hn : cofactor ≠ 0 := fun hz => hv (by simp [hz])
  rw [hf, rootMultiplicity_mul_X_sub_C_pow hn, rootMultiplicity_eq_zero hv, zero_add]

end MockThetaAnalytic
