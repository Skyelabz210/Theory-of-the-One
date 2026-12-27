import FORWatsonCharTwoEven

/-! WORK IN PROGRESS (unfinished) — not part of the verified package.

Stage 10 of the exactness proof (node D8b) for the Watson difference over 𝔽₂ at even `k`.
Compile from `adapters/MockThetaAnalytic` with `lake env lean wip/FORWatsonCharTwoExact_stage10.lean`
after building `FORWatsonCharTwoEven`. It is outside the Lake roots and outside the analytic receipt.

What this stage contains (compiles; no unproved placeholders):
* `watson_symmetry_dvd`: `X^(2k)+1` divides `X^(n²) S_n + P_(k-n)` for even `k`, `n ≤ k`.
* `watson_symmetry_quotients`: the exact quotient `A` of the summed symmetry defect has
  `A(1) = 1`; only the last summand `n = k-1` contributes, by the recursion
  `X^(2n+1) a_n = (1+X^(2n+1)) a_(n+1) + P_(k-n-1)` between consecutive quotients.

What is still missing: the cyclic part `V + (1+P_k) U = (X^(2k)+1) B` with `B(1) = 0`
(stage 11 sets up the integer lift), the assembly of `Δ_k = (X^(2k)+1)(A+B)` with cofactor value 1,
and the multiplicity statement `rootMultiplicity (-1) Δ_k = 2^(e+1)` for `k = 2^e h`, `h` odd.
-/


open Finset Polynomial KElimination.QuantumRadial KElimination.ResidueSeries

noncomputable section
namespace MockThetaAnalytic

section ExactQuotient

private theorem two_eq_zero_poly'' : (2 : (ZMod 2)[X]) = 0 := by
  exact_mod_cast CharP.cast_eq_zero (ZMod 2)[X] 2

private theorem adjoin_two_eq_zero (k : ℕ) :
    (2 : AdjoinRoot (X^(2*k)+1 : (ZMod 2)[X])) = 0 := by
  calc (2 : AdjoinRoot (X^(2*k)+1 : (ZMod 2)[X]))
      = AdjoinRoot.mk (X^(2*k)+1 : (ZMod 2)[X]) 2 := (map_ofNat (AdjoinRoot.mk _) 2).symm
    _ = AdjoinRoot.mk (X^(2*k)+1 : (ZMod 2)[X]) 0 := by rw [two_eq_zero_poly'']
    _ = 0 := map_zero _

private theorem adjoin_root_pow (k : ℕ) :
    (AdjoinRoot.root (X^(2*k)+1 : (ZMod 2)[X]))^(2*k) = 1 := by
  have h := AdjoinRoot.eval₂_root (X^(2*k)+1 : (ZMod 2)[X])
  simp only [eval₂_add, eval₂_pow, eval₂_X, eval₂_one] at h
  linear_combination h - adjoin_two_eq_zero k

theorem watson_symmetry_dvd {k : ℕ} (hk : Even k) {n : ℕ} (hn : n ≤ k) :
    (X^(2*k)+1 : (ZMod 2)[X]) ∣
      X^(n^2) * ∏ j ∈ Ico n k, (1 + X^(2*j+1)) + watsonDen (X : (ZMod 2)[X]) 1 (k-n) := by
  have h2 := adjoin_two_eq_zero k
  have hroot := adjoin_root_pow k
  have hsym := watson_symmetry_lemma (AdjoinRoot.root (X^(2*k)+1 : (ZMod 2)[X])) k hk hroot n hn
  rw [← AdjoinRoot.mk_eq_zero]
  have hmap : AdjoinRoot.mk (X^(2*k)+1 : (ZMod 2)[X])
      (X^(n^2) * ∏ j ∈ Ico n k, (1 + X^(2*j+1)) + watsonDen (X : (ZMod 2)[X]) 1 (k-n)) =
      AdjoinRoot.root (X^(2*k)+1 : (ZMod 2)[X])^(n^2) *
        ∏ j ∈ Ico n k, (1 + AdjoinRoot.root (X^(2*k)+1 : (ZMod 2)[X])^(2*j+1)) +
      watsonDen (AdjoinRoot.root (X^(2*k)+1 : (ZMod 2)[X])) 1 (k-n) := by
    simp [watsonDen, map_prod, AdjoinRoot.mk_X]
  rw [hmap, hsym]
  linear_combination (watsonDen (AdjoinRoot.root (X^(2*k)+1 : (ZMod 2)[X])) 1 (k-n)) * h2

/-- At 1 every factor `1 + X^(2j+1)` vanishes over 𝔽₂. -/
theorem eval_one_watsonDen_char_two (m : ℕ) :
    (watsonDen (X : (ZMod 2)[X]) 1 m).eval 1 = 0^m := by
  have h : (1 + 1 : ZMod 2) = 0 := by decide
  simp [watsonDen, eval_prod, h, prod_const]

private theorem add_eq_zero_zmod_two {x y : ZMod 2} (h : x + y = 0) : x = y := by
  revert x y; decide

theorem X_pow_two_mul_add_one_ne_zero {k : ℕ} (hk : 0 < k) : (X^(2*k)+1 : (ZMod 2)[X]) ≠ 0 := by
  intro h
  have h0 := congrArg (eval 0) h
  simp [zero_pow (by omega : 2*k ≠ 0)] at h0

/-- Node 5a with exact quotients: the quotient of the summed symmetry defect has value 1 at 1.
Only the last summand `n = k-1` contributes, as the final factor `P_1 = 1+X` does not vanish
to second order. -/
theorem watson_symmetry_quotients {k : ℕ} (hk : Even k) (hk0 : 0 < k) :
    ∃ A : (ZMod 2)[X],
      ∑ n ∈ range k, (X^(n^2) * ∏ j ∈ Ico n k, (1 + X^(2*j+1)) +
          watsonDen (X : (ZMod 2)[X]) 1 (k-n)) = (X^(2*k)+1) * A ∧ A.eval 1 = 1 := by
  have hdvd : ∀ n, n ≤ k → ∃ a : (ZMod 2)[X],
      X^(n^2) * ∏ j ∈ Ico n k, (1 + X^(2*j+1)) + watsonDen (X : (ZMod 2)[X]) 1 (k-n) =
        (X^(2*k)+1) * a := fun n hn => watson_symmetry_dvd hk hn
  choose! a ha using hdvd
  have hM := X_pow_two_mul_add_one_ne_zero hk0
  -- the step between consecutive quotients
  have hstep : ∀ n, n < k →
      X^(2*n+1) * a n + watsonDen (X : (ZMod 2)[X]) 1 (k-(n+1)) = (1 + X^(2*n+1)) * a (n+1) := by
    intro n hn
    have hT := ha n hn.le
    have hT1 := ha (n+1) hn
    have e1 : (X : (ZMod 2)[X])^(2*n+1) * (X^(n^2) * ∏ j ∈ Ico n k, (1 + X^(2*j+1))) =
        (1 + X^(2*n+1)) * (X^((n+1)^2) * ∏ j ∈ Ico (n+1) k, (1 + X^(2*j+1))) := by
      rw [prod_eq_prod_Ico_succ_bot hn]
      have : (X : (ZMod 2)[X])^((n+1)^2) = X^(n^2) * X^(2*n+1) := by ring
      rw [this]
      ring
    have e2 : X^(2*n+1) * watsonDen (X : (ZMod 2)[X]) 1 (k-n) =
        (X^(2*n+1) + X^(2*k)) * watsonDen (X : (ZMod 2)[X]) 1 (k-(n+1)) := by
      have hkn : k - n = (k - (n+1)) + 1 := by omega
      rw [hkn, watsonDen_one_succ]
      have : (X : (ZMod 2)[X])^(2*n+1) * X^(2*(k-(n+1))+1) = X^(2*k) := by
        rw [← pow_add]; congr 1; omega
      linear_combination (watsonDen (X : (ZMod 2)[X]) 1 (k-(n+1))) * this
    have key : (X^(2*k)+1 : (ZMod 2)[X]) * (X^(2*n+1) * a n +
        watsonDen (X : (ZMod 2)[X]) 1 (k-(n+1))) =
        (X^(2*k)+1) * ((1 + X^(2*n+1)) * a (n+1)) := by
      linear_combination (-(X^(2*n+1) : (ZMod 2)[X])) * hT + (1 + X^(2*n+1)) * hT1 + e1 + e2 +
        ((X : (ZMod 2)[X])^(2*k) * watsonDen (X : (ZMod 2)[X]) 1 (k-(n+1))) * two_eq_zero_poly''
    exact mul_left_cancel₀ hM key
  -- values at 1
  have hval : ∀ n, n < k → (a n).eval 1 = 0^(k-(n+1)) := by
    intro n hn
    have h := congrArg (eval 1) (hstep n hn)
    simp only [eval_add, eval_mul, eval_pow, eval_X, eval_one, one_pow, one_mul,
      eval_one_watsonDen_char_two] at h
    have h11 : (1 + 1 : ZMod 2) = 0 := by decide
    rw [h11, zero_mul] at h
    exact add_eq_zero_zmod_two h
  refine ⟨∑ n ∈ range k, a n, ?_, ?_⟩
  · rw [mul_sum]
    exact sum_congr rfl (fun n hn => ha n (mem_range.mp hn).le)
  · rw [eval_finset_sum, sum_eq_single (k-1)]
    · rw [hval (k-1) (by omega)]
      have : k - (k-1+1) = 0 := by omega
      rw [this]; simp
    · intro n hn hne
      have hlt : n < k := mem_range.mp hn
      rw [hval n hlt]
      have : k - (n+1) ≠ 0 := by omega
      simp [this]
    · intro h; exact absurd (mem_range.mpr (by omega)) h

end ExactQuotient

end MockThetaAnalytic
