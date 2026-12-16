import FORWatsonMultiplicity

/-! The Watson root at −1 in characteristic 3.

Over 𝔽₃ ordinary derivatives of order ≥ 3 vanish identically, so the
multiplicity is read from the integer Taylor coefficients cⱼ at −1, which
satisfy j!·cⱼ = Δ⁽ʲ⁾(−1). The proved cubic and quartic derivatives give
3c₃ = k·P₃(k) and 12c₄ = −k·P₄(k), so c₃ mod 3 depends on k mod 9 and c₄ mod 3
on k mod 36. Together with the odd-prime theorems this classifies every k > 0. -/

noncomputable section
namespace MockThetaAnalytic

open Polynomial

/-- The j-th Taylor coefficient at −1 of the unreduced integer Watson difference. -/
def watsonTaylorCoeff (k j : ℕ) : ℤ :=
  (taylor (-1) (watsonCongruenceDifference k (X : ℤ[X]))).coeff j

theorem factorial_mul_watsonTaylorCoeff (k j : ℕ) :
    (j.factorial : ℤ) * watsonTaylorCoeff k j =
      ((derivative^[j]) (watsonCongruenceDifference k (X : ℤ[X]))).eval (-1) := by
  rw [watsonTaylorCoeff, taylor_coeff, ← congrFun (factorial_smul_hasseDeriv (R := ℤ) (k := j))]
  simp [nsmul_eq_mul]

/-- Taylor coefficients at −1 commute with coefficient reduction. -/
theorem watson_taylor_coeff_map (p k j : ℕ) :
    (taylor (-1) (watsonCongruenceDifference k (X : (ZMod p)[X]))).coeff j =
      (watsonTaylorCoeff k j : ZMod p) := by
  let f := Int.castRingHom (ZMod p)
  have hmap : watsonCongruenceDifference k (X : (ZMod p)[X]) =
      (watsonCongruenceDifference k (X : ℤ[X])).map f := by
    have h := map_watsonCongruenceDifference (mapRingHom f) k (X : ℤ[X])
    simpa using h.symm
  rw [hmap, watsonTaylorCoeff, taylor_apply, taylor_apply,
    show (X + C (-1) : (ZMod p)[X]) = (X + C (-1) : ℤ[X]).map f by simp [f],
    ← map_comp, coeff_map]
  rfl

private theorem natTrailingDegree_eq_of_coeff {S : Type*} [Semiring S] {P : S[X]} {n : ℕ}
    (hlow : ∀ m < n, P.coeff m = 0) (hn : P.coeff n ≠ 0) : P.natTrailingDegree = n :=
  le_antisymm (natTrailingDegree_le_of_ne_zero hn)
    (le_natTrailingDegree (fun h => hn (by simp [h])) hlow)

private theorem rootMultiplicity_watson_of_taylor {p k n : ℕ}
    (hlow : ∀ m < n, (watsonTaylorCoeff k m : ZMod p) = 0) (hn : (watsonTaylorCoeff k n : ZMod p) ≠ 0) :
    (watsonCongruenceDifference k (X : (ZMod p)[X])).rootMultiplicity (-1) = n := by
  rw [rootMultiplicity_eq_natTrailingDegree, ← taylor_apply]
  exact natTrailingDegree_eq_of_coeff (fun m hm => by rw [watson_taylor_coeff_map]; exact hlow m hm)
    (by rw [watson_taylor_coeff_map]; exact hn)

private theorem iter_derivative_eq (j : ℕ) (P : ℤ[X]) :
    (derivative^[j+1]) P = derivative ((derivative^[j]) P) :=
  Function.iterate_succ_apply' _ _ _

theorem watsonTaylorCoeff_zero {k : ℕ} (hk : Odd k) : watsonTaylorCoeff k 0 = 0 := by
  have h := factorial_mul_watsonTaylorCoeff k 0
  rw [watson_quotient_spec hk.pos] at h
  simpa [hk.neg_one_pow] using h

theorem watsonTaylorCoeff_one {k : ℕ} (hk : Odd k) :
    watsonTaylorCoeff k 1 = 2*(k:ℤ)*(k+1) := by
  have h := factorial_mul_watsonTaylorCoeff k 1
  simp only [Function.iterate_one, watson_derivative_at_neg_one hk] at h
  simpa using h

theorem watsonTaylorCoeff_two {k : ℕ} (hk : Odd k) (hk3 : 3 ≤ k) :
    watsonTaylorCoeff k 2 = -(k:ℤ)*((k:ℤ)^3+2*(k:ℤ)^2+3*k+5) := by
  have h := factorial_mul_watsonTaylorCoeff k 2
  simp only [iter_derivative_eq, Function.iterate_zero, id,
    watson_second_derivative_at_neg_one hk hk3] at h
  norm_num [Nat.factorial] at h
  linarith

theorem watsonTaylorCoeff_three {k : ℕ} (hk : Odd k) (hk3 : 3 ≤ k) :
    3*watsonTaylorCoeff k 3 = (k:ℤ)*((k:ℤ)^5+3*(k:ℤ)^4+6*(k:ℤ)^3+16*(k:ℤ)^2+41*k+83) := by
  have h := factorial_mul_watsonTaylorCoeff k 3
  simp only [iter_derivative_eq, Function.iterate_zero, id,
    watson_third_derivative_at_neg_one hk hk3] at h
  norm_num [Nat.factorial] at h
  linarith

theorem watsonTaylorCoeff_four {k : ℕ} (hk : Odd k) (hk5 : 5 ≤ k) :
    12*watsonTaylorCoeff k 4 = -(k:ℤ)*((k:ℤ)^7+4*(k:ℤ)^6+10*(k:ℤ)^5+34*(k:ℤ)^4+
      127*(k:ℤ)^3+430*(k:ℤ)^2+1236*k+2718) := by
  have h := factorial_mul_watsonTaylorCoeff k 4
  simp only [iter_derivative_eq, Function.iterate_zero, id,
    watson_fourth_derivative_at_neg_one hk hk5] at h
  norm_num [Nat.factorial] at h
  linarith

private theorem cast_three_eq_zero_iff (c : ℤ) : (c : ZMod 3) = 0 ↔ (3:ℤ) ∣ c :=
  ZMod.intCast_zmod_eq_zero_iff_dvd c 3

/-- The exceptional class: odd k ≡ 2 (mod 3). The root has multiplicity 4
when k ≡ 8 (mod 9) and 3 otherwise; for odd k, k ≡ 8 (mod 9) means k ≡ 17 (mod 18). -/
theorem watson_rootMultiplicity_char_three_exceptional {k : ℕ} (hk : Odd k) (h3 : k % 3 = 2) :
    (watsonCongruenceDifference k (X : (ZMod 3)[X])).rootMultiplicity (-1) =
      if k % 9 = 8 then 4 else 3 := by
  have hk5 : 5 ≤ k := by obtain ⟨j, rfl⟩ := hk; omega
  have hk3 : 3 ≤ k := by omega
  have hk3' : (k : ZMod 3) = 2 := by
    rw [← ZMod.natCast_mod, h3]; rfl
  have c0 := watsonTaylorCoeff_zero hk
  have c1 := watsonTaylorCoeff_one hk
  have c2 := watsonTaylorCoeff_two hk hk3
  have c3 := watsonTaylorCoeff_three hk hk3
  have hlow : ∀ m < 3, (watsonTaylorCoeff k m : ZMod 3) = 0 := by
    intro m hm
    interval_cases m
    · simp [c0]
    · rw [c1]; push_cast; rw [hk3']; exact (by decide : (2 * 2 * (2 + 1) : ZMod 3) = 0)
    · rw [c2]; push_cast; rw [hk3']
      exact (by decide : (-2 * (2 ^ 3 + 2 * 2 ^ 2 + 3 * 2 + 5) : ZMod 3) = 0)
  -- 3 ∣ c₃ exactly when 9 ∣ k·P₃(k), which depends only on k mod 9.
  have h9 : (k : ZMod 9) = ((k % 9 : ℕ) : ZMod 9) := (ZMod.natCast_mod k 9).symm
  have hc3 : (3:ℤ) ∣ watsonTaylorCoeff k 3 ↔ k % 9 = 8 := by
    have hiff : (3:ℤ) ∣ watsonTaylorCoeff k 3 ↔ (9:ℤ) ∣ 3*watsonTaylorCoeff k 3 := by
      constructor
      · rintro ⟨c, hc⟩; exact ⟨c, by rw [hc]; ring⟩
      · rintro ⟨c, hc⟩; exact ⟨c, by linarith⟩
    rw [hiff, c3, show (9:ℤ) = ((9:ℕ):ℤ) by rfl, ← ZMod.intCast_zmod_eq_zero_iff_dvd]
    push_cast
    rw [h9]
    have hr : k % 9 = 2 ∨ k % 9 = 5 ∨ k % 9 = 8 := by omega
    rcases hr with hr | hr | hr <;> rw [hr] <;> decide +revert
  by_cases h8 : k % 9 = 8
  · rw [if_pos h8]
    have c4 := watsonTaylorCoeff_four hk hk5
    have h36 : (k : ZMod 36) = ((k % 36 : ℕ) : ZMod 36) := (ZMod.natCast_mod k 36).symm
    apply rootMultiplicity_watson_of_taylor
    · intro m hm
      rcases Nat.lt_succ_iff_lt_or_eq.mp hm with hm | rfl
      · exact hlow m hm
      · exact (cast_three_eq_zero_iff _).mpr (hc3.mpr h8)
    · rw [Ne, cast_three_eq_zero_iff]
      rintro ⟨c, hc⟩
      have h36dvd : ((12*watsonTaylorCoeff k 4 : ℤ) : ZMod 36) = 0 := by
        rw [hc, ZMod.intCast_zmod_eq_zero_iff_dvd]; exact ⟨c, by ring⟩
      rw [c4] at h36dvd
      push_cast at h36dvd
      rw [h36] at h36dvd
      have hr : k % 36 = 17 ∨ k % 36 = 35 := by obtain ⟨j, rfl⟩ := hk; omega
      rcases hr with hr | hr <;> rw [hr] at h36dvd <;> revert h36dvd <;> decide +revert
  · rw [if_neg h8]
    exact rootMultiplicity_watson_of_taylor hlow
      (by rw [Ne, cast_three_eq_zero_iff, hc3]; exact h8)

private theorem slope_one_ne_zero : (2 * 1 * (1 + 1) : ZMod 3) ≠ 0 := by decide

private theorem three_power_factorization {k : ℕ} (hk : 0 < k) :
    ∃ e h : ℕ, ¬3 ∣ h ∧ k = 3^e*h ∧ k.factorization 3 = e := by
  have hp : Nat.Prime 3 := Nat.prime_three
  obtain ⟨e,h,hnd,heq⟩ := Nat.exists_eq_pow_mul_and_not_dvd hk.ne' 3 (by norm_num)
  have hh : h ≠ 0 := fun hz => hk.ne' (by simp [heq, hz])
  refine ⟨e,h,hnd,heq,?_⟩
  rw [heq, Nat.factorization_mul (pow_ne_zero _ (by norm_num)) hh,
    hp.factorization_pow, Finsupp.add_apply, Finsupp.single_eq_same,
    Nat.factorization_eq_zero_of_not_dvd hnd, add_zero]

/-- The exact multiplicity of −1 in the Watson difference over 𝔽₃ for every positive k. -/
theorem watson_rootMultiplicity_char_three {k : ℕ} (hk : 0 < k) :
    (watsonCongruenceDifference k (X : (ZMod 3)[X])).rootMultiplicity (-1) =
      if Odd k ∧ k % 3 = 2 then (if k % 9 = 8 then 4 else 3) else 3^(k.factorization 3) := by
  haveI : Fact (Nat.Prime 3) := ⟨Nat.prime_three⟩
  have hp3 : Odd 3 := ⟨1, rfl⟩
  rcases Nat.even_or_odd k with he | ho
  · rw [if_neg (fun h => (Nat.not_even_iff_odd.mpr h.1) he)]
    exact watson_rootMultiplicity_at_neg_one_of_even hp3 hk he
  by_cases h2 : k % 3 = 2
  · rw [if_pos ⟨ho, h2⟩]
    exact watson_rootMultiplicity_char_three_exceptional ho h2
  rw [if_neg (fun h => h2 h.2)]
  by_cases h0 : k % 3 = 0
  · obtain ⟨e,h,hnd,heq,hval⟩ := three_power_factorization hk
    have hh := (Nat.odd_mul.mp (heq ▸ ho)).2
    have he : 0 < e := by
      rcases Nat.eq_zero_or_pos e with rfl | he
      · simp at heq; subst heq; omega
      · exact he
    rw [hval, heq, mul_comm (3^e) h]
    exact watson_rootMultiplicity_odd_prime 3 h e hp3 hh he hnd
  · have h1 : k % 3 = 1 := by omega
    rw [Nat.factorization_eq_zero_of_not_dvd (by omega), pow_zero]
    apply watson_rootMultiplicity_one_of_nonzero_slope ho
    have hk' : (k : ZMod 3) = 1 := by rw [← ZMod.natCast_mod, h1]; rfl
    rw [hk']
    exact slope_one_ne_zero

end MockThetaAnalytic
