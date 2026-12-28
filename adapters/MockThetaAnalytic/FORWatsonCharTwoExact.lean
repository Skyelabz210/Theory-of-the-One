import FORWatsonCharTwoEven

/-! Exact multiplicity of the root −1 of the Watson difference over 𝔽₂ (node D8b).

`FORWatsonCharTwoEven` proves the lower bound `2^(e+1) ≤ rootMultiplicity (-1)` at `k = h·2^e`.
This module proves equality. Over `𝔽₂[X]`, write `M = X^(2k)+1`. For even `k` the difference is
`Δ_k = M · C` with `C(1) = 1`; for odd `k` the cofactor is the one of `FORWatsonCharTwo`.

For even `k`, `Δ_k = (N + W) + E_k` with `N = ∑_{n<k} T_n` and `W = ∑_{m=1}^k P_m`, and `E_k` the
sign-free expression of node 5b. Each part has an exact quotient by `M`:

* `N + W = M · A` with `A(1) = 1`. Node 5a gives `M ∣ T_n + P_(k-n)`. The quotients `a_n` satisfy
  `X^(2n+1) a_n + P_(k-n-1) = (1+X^(2n+1)) a_(n+1)`. Evaluating at 1, `a_n(1) = P_(k-n-1)(1) =
  0^(k-n-1)`, so only `n = k-1` contributes (`watson_symmetry_quotients`).
* `V + (1+P_k) U = M · B` with `B(1) = 0`, where `V = ∑_{m<k} P_m`. The identity of node 5b
  holds over `ℤ[X]` modulo `X^(2k) - 1` with the sign-free partial sum `U⁻` in place of `U`; the
  integer quotient `B_ℤ` is differentiated at 1, using `P_m(1) = 2^m`, `2 P_m'(1) = m² 2^m`,
  `U⁻(1) = 1`, `(U⁻)'(1) = 3` (`k ≥ 2`). This gives `2k · B_ℤ(1) = -2k · 2^k`, hence
  `B_ℤ(1) = -2^k`, which is even, so `B(1) = 0` after reduction mod 2 (`watson_cyclic_quotient`).

Then `C = A + B` has `C(1) = 1`, and with `X^h + 1 = (X - (-1)) T`, `T(-1) ≠ 0` for odd `h`,
`M = (X^h+1)^(2^(e+1))` gives multiplicity exactly `2^(e+1)`.

Scope: this is a statement over `𝔽₂[X]` about the polynomial `watsonCongruenceDifference`; it makes
no claim about other characteristics or about the continuum. -/

noncomputable section
namespace MockThetaAnalytic

open Finset Polynomial KElimination.QuantumRadial KElimination.ResidueSeries

private theorem two_eq_zero_poly : (2 : (ZMod 2)[X]) = 0 := by
  exact_mod_cast CharP.cast_eq_zero (ZMod 2)[X] 2



section ExactQuotient

private theorem adjoin_two_eq_zero (k : ℕ) :
    (2 : AdjoinRoot (X^(2*k)+1 : (ZMod 2)[X])) = 0 := by
  calc (2 : AdjoinRoot (X^(2*k)+1 : (ZMod 2)[X]))
      = AdjoinRoot.mk (X^(2*k)+1 : (ZMod 2)[X]) 2 := (map_ofNat (AdjoinRoot.mk _) 2).symm
    _ = AdjoinRoot.mk (X^(2*k)+1 : (ZMod 2)[X]) 0 := by rw [two_eq_zero_poly]
    _ = 0 := map_zero _

private theorem adjoin_root_pow (k : ℕ) :
    (AdjoinRoot.root (X^(2*k)+1 : (ZMod 2)[X]))^(2*k) = 1 := by
  have h := AdjoinRoot.eval₂_root (X^(2*k)+1 : (ZMod 2)[X])
  simp only [eval₂_add, eval₂_pow, eval₂_X, eval₂_one] at h
  linear_combination h - adjoin_two_eq_zero k

/-- Node 5a over `𝔽₂[X]`: for even `k` and `n ≤ k`, `X^(2k)+1` divides `T_n + P_(k-n)`, where
`T_n = X^(n²) ∏_{n ≤ j < k} (1+X^(2j+1))` and `P_m = ∏_{j<m} (1+X^(2j+1))`. -/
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

/-- The cyclic modulus `X^(2k)+1` is not zero for `k > 0`. -/
theorem watson_cyclic_modulus_ne_zero {k : ℕ} (hk : 0 < k) : (X^(2*k)+1 : (ZMod 2)[X]) ≠ 0 := by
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
  have hM := watson_cyclic_modulus_ne_zero hk0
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
        ((X : (ZMod 2)[X])^(2*k) * watsonDen (X : (ZMod 2)[X]) 1 (k-(n+1))) * two_eq_zero_poly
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



section IntegerLift

variable {A : Type*} [CommRing A]

/-- The sign-free product `∏_{i<n} ((x²)^(i+1) - 1)`. -/
def watsonQProd (x : A) (n : ℕ) : A := ∏ i ∈ range n, ((x^2)^(i+1) - 1)

/-- The partial sum `U⁻ = ∑_{n<k} x^(n+1) ∏_{i<n} ((x²)^(i+1) - 1)`. -/
def watsonUMinus (x : A) (k : ℕ) : A := ∑ n ∈ range k, x^(n+1) * watsonQProd x n

/-- The cyclic identity of node 5b, written with the named partial sum `watsonUMinus`. -/
theorem watson_prefix_sum_eq_uminus (x : A) (k : ℕ) (hx : x^(2*k) = 1) :
    ∑ m ∈ range k, watsonDen x 1 m = (watsonDen x 1 k - 1) * watsonUMinus x k :=
  watson_odd_prefix_sum_identity x k hx

/-- Ring homomorphisms commute with the denominators `P_m`. -/
theorem map_watsonDen {B : Type*} [CommRing B] (f : A →+* B) (x : A) (c m : ℕ) :
    f (watsonDen x c m) = watsonDen (f x) c m := by
  simp [watsonDen, map_prod]

/-- Ring homomorphisms commute with the sign-free partial sum. -/
theorem map_watsonUMinus {B : Type*} [CommRing B] (f : A →+* B) (x : A) (k : ℕ) :
    f (watsonUMinus x k) = watsonUMinus (f x) k := by
  simp [watsonUMinus, watsonQProd, map_sum, map_prod]

/-- Over ℤ the cyclic identity holds modulo `X^(2k) - 1`. -/
theorem watson_prefix_sum_dvd_int (k : ℕ) :
    ((X : ℤ[X])^(2*k) - 1) ∣
      ∑ m ∈ range k, watsonDen (X : ℤ[X]) 1 m -
        (watsonDen (X : ℤ[X]) 1 k - 1) * watsonUMinus (X : ℤ[X]) k := by
  have hroot : (AdjoinRoot.root ((X : ℤ[X])^(2*k) - 1))^(2*k) = 1 := by
    have h := AdjoinRoot.eval₂_root ((X : ℤ[X])^(2*k) - 1)
    simp only [eval₂_sub, eval₂_pow, eval₂_X, eval₂_one] at h
    linear_combination h
  have hid := watson_prefix_sum_eq_uminus (AdjoinRoot.root ((X : ℤ[X])^(2*k) - 1)) k hroot
  rw [← AdjoinRoot.mk_eq_zero]
  have hmap : AdjoinRoot.mk ((X : ℤ[X])^(2*k) - 1)
      (∑ m ∈ range k, watsonDen (X : ℤ[X]) 1 m -
        (watsonDen (X : ℤ[X]) 1 k - 1) * watsonUMinus (X : ℤ[X]) k) =
      ∑ m ∈ range k, watsonDen (AdjoinRoot.root ((X : ℤ[X])^(2*k) - 1)) 1 m -
        (watsonDen (AdjoinRoot.root ((X : ℤ[X])^(2*k) - 1)) 1 k - 1) *
          watsonUMinus (AdjoinRoot.root ((X : ℤ[X])^(2*k) - 1)) k := by
    have h1 := map_watsonUMinus (AdjoinRoot.mk ((X : ℤ[X])^(2*k) - 1)) (X : ℤ[X]) k
    have h2 := fun m => map_watsonDen (AdjoinRoot.mk ((X : ℤ[X])^(2*k) - 1)) (X : ℤ[X]) 1 m
    rw [AdjoinRoot.mk_X] at h1 h2
    simp only [map_sub, map_mul, map_sum, map_one, h1, h2]
  rw [hmap, hid, sub_self]

/-- Over ℤ, `P_m(1) = 2^m`. -/
theorem eval_one_watsonDen_int (m : ℕ) : (watsonDen (X : ℤ[X]) 1 m).eval 1 = 2^m := by
  induction m with
  | zero => simp [watsonDen]
  | succ m ih =>
    rw [watsonDen_one_succ, eval_mul, ih]
    simp [pow_succ]

/-- Over ℤ, `2 P_m'(1) = m² 2^m`. -/
theorem deriv_eval_one_watsonDen_int (m : ℕ) :
    2 * (derivative (watsonDen (X : ℤ[X]) 1 m)).eval 1 = (m : ℤ)^2 * 2^m := by
  induction m with
  | zero => simp [watsonDen]
  | succ m ih =>
    rw [watsonDen_one_succ, derivative_mul]
    simp only [eval_add, eval_mul, derivative_add, derivative_one, derivative_X_pow,
      eval_one_watsonDen_int, eval_C, eval_pow, eval_X, eval_one, one_pow, zero_add]
    push_cast
    linear_combination 2 * ih

/-- Over ℤ, `2 (∑_{m<k} P_m)'(1) = 2^k (k² - 4k + 6) - 6`. -/
theorem deriv_eval_one_prefix_int (k : ℕ) :
    2 * (derivative (∑ m ∈ range k, watsonDen (X : ℤ[X]) 1 m)).eval 1 =
      2^k * ((k : ℤ)^2 - 4*k + 6) - 6 := by
  induction k with
  | zero => simp
  | succ k ih =>
    rw [sum_range_succ, derivative_add, eval_add, mul_add, ih, deriv_eval_one_watsonDen_int]
    push_cast
    ring


/-! Values at 1 of the sign-free products over ℤ. -/

/-- Over ℤ, the sign-free product vanishes at 1 for `n > 0`. -/
theorem eval_one_watsonQProd (n : ℕ) : (watsonQProd (X : ℤ[X]) n).eval 1 = 0^n := by
  induction n with
  | zero => simp [watsonQProd]
  | succ n ih =>
    have : watsonQProd (X : ℤ[X]) (n+1) = watsonQProd X n * (((X : ℤ[X])^2)^(n+1) - 1) := by
      simp [watsonQProd, prod_range_succ]
    rw [this, eval_mul, ih]
    have h : (((X : ℤ[X])^2)^(n+1) - 1).eval 1 = 0 := by
      simp only [eval_sub, eval_pow, eval_X, eval_one, one_pow, sub_self]
    rw [h, mul_zero, zero_pow (Nat.succ_ne_zero n)]

/-- Over ℤ, the derivative at 1 of the sign-free product with `n + 1` factors. -/
theorem deriv_eval_one_watsonQProd_succ (n : ℕ) :
    (derivative (watsonQProd (X : ℤ[X]) (n+1))).eval 1 = 0^n * (2 * ((n : ℤ) + 1)) := by
  have hs : watsonQProd (X : ℤ[X]) (n+1) = watsonQProd X n * (((X : ℤ[X])^2)^(n+1) - 1) := by
    simp [watsonQProd, prod_range_succ]
  rw [hs, derivative_mul]
  simp only [eval_add, eval_mul, derivative_sub, derivative_one, sub_zero, derivative_pow,
    eval_one_watsonQProd, eval_sub, eval_pow, eval_X, eval_one, one_pow, sub_self, mul_zero,
    zero_add, derivative_X, eval_C]
  push_cast
  ring


/-- Over ℤ, `U⁻(1) = 1` for every `k ≥ 1`. -/
theorem eval_one_watsonUMinus_succ (k : ℕ) : (watsonUMinus (X : ℤ[X]) (k+1)).eval 1 = 1 := by
  induction k with
  | zero => simp [watsonUMinus, watsonQProd]
  | succ k ih =>
    have h : watsonUMinus (X : ℤ[X]) (k+1+1) =
        watsonUMinus X (k+1) + X^(k+1+1) * watsonQProd X (k+1) := by
      simp [watsonUMinus, sum_range_succ]
    rw [h, eval_add, ih, eval_mul, eval_one_watsonQProd]
    simp

/-- Over ℤ, `(U⁻)'(1) = 3` for every `k ≥ 2`. -/
theorem deriv_eval_one_watsonUMinus (k : ℕ) :
    (derivative (watsonUMinus (X : ℤ[X]) (k+2))).eval 1 = 3 := by
  induction k with
  | zero =>
    simp [watsonUMinus, watsonQProd, sum_range_succ]
  | succ k ih =>
    have h : watsonUMinus (X : ℤ[X]) (k+1+2) =
        watsonUMinus X (k+2) + X^(k+3) * watsonQProd X (k+2) := by
      simp [watsonUMinus, sum_range_succ]
    rw [h, derivative_add, eval_add, ih, derivative_mul, eval_add, eval_mul, eval_mul,
      eval_one_watsonQProd, deriv_eval_one_watsonQProd_succ (k+1)]
    simp


/-- The derivative at 1 of the difference whose divisibility by `X^(2k) - 1` was shown. -/
theorem watson_prefix_sum_deriv_at_one (j : ℕ) :
    2 * (derivative (∑ m ∈ range (j+2), watsonDen (X : ℤ[X]) 1 m -
        (watsonDen (X : ℤ[X]) 1 (j+2) - 1) * watsonUMinus (X : ℤ[X]) (j+2))).eval 1 =
      -(4 * ((j : ℤ) + 2) * 2^(j+2)) := by
  have hP := eval_one_watsonDen_int (j+2)
  have hP' := deriv_eval_one_watsonDen_int (j+2)
  have hV' := deriv_eval_one_prefix_int (j+2)
  have hU := eval_one_watsonUMinus_succ (j+1)
  have hU' := deriv_eval_one_watsonUMinus j
  rw [derivative_sub, derivative_mul, derivative_sub, derivative_one, sub_zero]
  simp only [eval_sub, eval_add, eval_mul, eval_one]
  rw [hP, hU, hU']
  push_cast at hV' hP' ⊢
  linear_combination hV' - hP'

/-- The integer quotient of the cyclic identity has value `-2^k` at 1, for `k ≥ 2`. -/
theorem watson_int_quotient (j : ℕ) :
    ∃ B : ℤ[X], (∑ m ∈ range (j+2), watsonDen (X : ℤ[X]) 1 m -
        (watsonDen (X : ℤ[X]) 1 (j+2) - 1) * watsonUMinus (X : ℤ[X]) (j+2)) =
        (X^(2*(j+2)) - 1) * B ∧ B.eval 1 = -2^(j+2) := by
  obtain ⟨B, hB⟩ := watson_prefix_sum_dvd_int (j+2)
  refine ⟨B, hB, ?_⟩
  have h := congrArg (fun p : ℤ[X] => 2 * (derivative p).eval 1) hB
  simp only at h
  rw [watson_prefix_sum_deriv_at_one j, derivative_mul] at h
  simp only [eval_add, eval_mul, derivative_sub, derivative_X_pow, derivative_one, sub_zero,
    eval_C, eval_pow, eval_X, eval_one, one_pow, eval_sub, sub_self, zero_mul, add_zero,
    Nat.cast_mul, Nat.cast_ofNat] at h
  have hne : (4 * ((j : ℤ) + 2)) ≠ 0 := by positivity
  apply mul_left_cancel₀ hne
  push_cast at h
  linarith


end IntegerLift

section ReduceModTwo

/-- The cyclic part of the exact quotient: modulo 2 the quotient has value 0 at 1. -/
theorem watson_cyclic_quotient (j : ℕ) :
    ∃ B : (ZMod 2)[X],
      ∑ m ∈ range (j+2), watsonDen (X : (ZMod 2)[X]) 1 m +
        (watsonDen (X : (ZMod 2)[X]) 1 (j+2) + 1) * uPartial (j+2) (X : (ZMod 2)[X]) =
        (X^(2*(j+2)) + 1) * B ∧ B.eval 1 = 0 := by
  obtain ⟨BZ, hB, hBv⟩ := watson_int_quotient j
  let φ : ℤ[X] →+* (ZMod 2)[X] := Polynomial.mapRingHom (Int.castRingHom (ZMod 2))
  have hφX : φ (X : ℤ[X]) = X := by simp [φ]
  refine ⟨BZ.map (Int.castRingHom (ZMod 2)), ?_, ?_⟩
  · have h := congrArg φ hB
    have hD := fun m => map_watsonDen φ (X : ℤ[X]) 1 m
    have hU := map_watsonUMinus φ (X : ℤ[X]) (j+2)
    rw [hφX] at hD hU
    simp only [map_sub, map_mul, map_sum, map_one, map_pow, hD, hU, hφX] at h
    have hUp := watson_uPartial_char_two (X : (ZMod 2)[X]) two_eq_zero_poly (j+2)
    have hUm : watsonUMinus (X : (ZMod 2)[X]) (j+2) = uPartial (j+2) (X : (ZMod 2)[X]) := by
      rw [hUp]; rfl
    rw [hUm] at h
    have hφB : φ BZ = BZ.map (Int.castRingHom (ZMod 2)) := rfl
    rw [hφB] at h
    linear_combination h + (watsonDen (X : (ZMod 2)[X]) 1 (j+2) * uPartial (j+2) (X : (ZMod 2)[X]) -
      BZ.map (Int.castRingHom (ZMod 2))) * two_eq_zero_poly
  · have h1 := Polynomial.eval₂_at_apply (Int.castRingHom (ZMod 2)) (1 : ℤ) (p := BZ)
    simp only [map_one] at h1
    rw [eval_map, h1, hBv]
    have h2 : (2 : ZMod 2) = 0 := rfl
    simp [h2]

end ReduceModTwo


section Assembly

/-- The exact cofactor of the Watson difference at even `k = j + 2`: `Δ_k = (X^(2k)+1) C` with
`C(1) = 1`, from the symmetry quotient (value 1) and the cyclic quotient (value 0). -/
theorem watson_char_two_cofactor_two_add (j : ℕ) (hk : Even (j+2)) :
    ∃ C : (ZMod 2)[X],
      watsonCongruenceDifference (j+2) (X : (ZMod 2)[X]) = (X^(2*(j+2)) + 1) * C ∧
        C.eval 1 = 1 := by
  obtain ⟨A, hA, hAv⟩ := watson_symmetry_quotients hk (by omega)
  obtain ⟨B, hB, hBv⟩ := watson_cyclic_quotient j
  refine ⟨A + B, ?_, by rw [eval_add, hAv, hBv, add_zero]⟩
  set k := j + 2 with hkdef
  have h2 : (2 : (ZMod 2)[X]) = 0 := two_eq_zero_poly
  have hneg : ∀ a : (ZMod 2)[X], -a = a := fun a => by linear_combination (-a) * h2
  have hN : watsonClearedNumerator (X : (ZMod 2)[X]) 1 k =
      ∑ n ∈ range k, X^(n^2) * ∏ i ∈ Ico n k, (1 + X^(2*i+1)) := by
    unfold watsonClearedNumerator
    refine sum_congr rfl (fun n _ => ?_)
    rw [hneg X]
  have hA2 : ∑ n ∈ range k, X^(n^2) * ∏ i ∈ Ico n k, (1 + X^(2*i+1)) +
      ∑ n ∈ range k, watsonDen (X : (ZMod 2)[X]) 1 (k-n) = (X^(2*k)+1) * A := by
    rw [← sum_add_distrib]; exact hA
  have hS : ∑ n ∈ range k, watsonDen (X : (ZMod 2)[X]) 1 (k-n) =
      ∑ m ∈ range k, watsonDen (X : (ZMod 2)[X]) 1 (m+1) := by
    have hr := sum_range_reflect (fun m => watsonDen (X : (ZMod 2)[X]) 1 (m+1)) k
    rw [← hr]
    refine sum_congr rfl (fun n hn => ?_)
    have hn' := mem_range.mp hn
    show _ = watsonDen (X : (ZMod 2)[X]) 1 (k - 1 - n + 1)
    congr 1; omega
  have hshift : ∑ m ∈ range k, watsonDen (X : (ZMod 2)[X]) 1 (m+1) + 1 =
      ∑ m ∈ range k, watsonDen (X : (ZMod 2)[X]) 1 m + watsonDen (X : (ZMod 2)[X]) 1 k := by
    have h1 := sum_range_succ (fun m => watsonDen (X : (ZMod 2)[X]) 1 m) k
    have h2' := sum_range_succ' (fun m => watsonDen (X : (ZMod 2)[X]) 1 m) k
    simp only at h1 h2'
    have h0 : watsonDen (X : (ZMod 2)[X]) 1 0 = 1 := by simp [watsonDen]
    rw [h0] at h2'
    rw [← h1, ← h2']
  have hif : watsonCongruenceDifference k (X : (ZMod 2)[X]) =
      watsonClearedNumerator (X : (ZMod 2)[X]) 1 k -
        (watsonDen (X : (ZMod 2)[X]) 1 k - 1) * (1 + uPartial k (X : (ZMod 2)[X])) := by
    simp only [watsonCongruenceDifference, if_pos hk]
  rw [hif, hN]
  linear_combination hA2 - hS - hshift + hB -
    (watsonDen (X : (ZMod 2)[X]) 1 k - 1 + ∑ m ∈ range k, watsonDen (X : (ZMod 2)[X]) 1 m +
      watsonDen (X : (ZMod 2)[X]) 1 k * uPartial k (X : (ZMod 2)[X])) * h2

end Assembly

section Multiplicity

/-- The cyclic modulus is a power of `X^h + 1` over 𝔽₂: `X^(2·(h·2^e)) + 1 = (X^h+1)^(2^(e+1))`. -/
theorem watson_cyclic_modulus_eq_pow (h e : ℕ) :
    (X^(2*(h*2^e)) + 1 : (ZMod 2)[X]) = (X^h + 1)^(2^(e+1)) := by
  rw [add_pow_char_pow (p := 2), one_pow, ← pow_mul]
  congr 2
  ring

/-- The exact cofactor for every even half-period: `Δ_k = (X^(2k)+1) · Q` with `Q(1) = 1`. -/
theorem watson_char_two_even_cofactor {k : ℕ} (hk : Even k) (hk0 : 0 < k) :
    ∃ Q : (ZMod 2)[X],
      watsonCongruenceDifference k (X : (ZMod 2)[X]) = (X^(2*k) + 1) * Q ∧ Q.eval 1 = 1 := by
  obtain ⟨j, rfl⟩ : ∃ j, k = j + 2 := by
    obtain ⟨r, hr⟩ := hk
    exact ⟨k - 2, by omega⟩
  exact watson_char_two_cofactor_two_add j hk

/-- Node D8b for `k = h·2^e` with `h` odd and `e ≥ 1`: the root −1 of the Watson difference over 𝔽₂
has multiplicity exactly `2^(e+1)`. -/
theorem watson_rootMultiplicity_char_two_factored {h e : ℕ} (hh : Odd h) (he : 0 < e) :
    (watsonCongruenceDifference (h * 2^e) (X : (ZMod 2)[X])).rootMultiplicity (-1) = 2^(e+1) := by
  have hpos : 0 < h * 2^e := Nat.mul_pos hh.pos (by positivity)
  have hev : Even (h * 2^e) := by
    obtain ⟨e', rfl⟩ : ∃ e', e = e' + 1 := ⟨e - 1, by omega⟩
    exact ⟨h * 2^e', by ring⟩
  obtain ⟨Q, hQ, hQv⟩ := watson_char_two_even_cofactor hev hpos
  obtain ⟨T, hT, hTval⟩ := odd_cofactor_char_two hh
  have hf : watsonCongruenceDifference (h * 2^e) (X : (ZMod 2)[X]) =
      (T^(2^(e+1)) * Q) * (X - C (-1))^(2^(e+1)) := by
    rw [hQ, watson_cyclic_modulus_eq_pow, hT, mul_pow]
    ring
  have hneg : (-1 : ZMod 2) = 1 := rfl
  have hQ1 : Q.eval (-1) = 1 := by rw [hneg]; exact hQv
  have hv : (T^(2^(e+1)) * Q).eval (-1) ≠ 0 := by
    rw [eval_mul, eval_pow, hQ1, mul_one]
    exact pow_ne_zero _ hTval
  have hn : T^(2^(e+1)) * Q ≠ 0 := fun hz => hv (by simp [hz])
  rw [hf, rootMultiplicity_mul_X_sub_C_pow hn, rootMultiplicity_eq_zero hv, zero_add]

/-- Node D8b, exact form. For every `k > 0` the root −1 of the Watson difference over 𝔽₂ has
multiplicity exactly `2^(v₂(k)+1)`, where `v₂(k)` is the exponent of 2 in `k`. -/
theorem watson_rootMultiplicity_char_two {k : ℕ} (hk : 0 < k) :
    (watsonCongruenceDifference k (X : (ZMod 2)[X])).rootMultiplicity (-1) =
      2^(k.factorization 2 + 1) := by
  have hkeq : 2 ^ k.factorization 2 * (k / 2 ^ k.factorization 2) = k :=
    Nat.ordProj_mul_ordCompl_eq_self k 2
  have hnd : ¬ 2 ∣ k / 2 ^ k.factorization 2 := Nat.not_dvd_ordCompl Nat.prime_two hk.ne'
  have hodd : Odd (k / 2 ^ k.factorization 2) := Nat.odd_iff.mpr (Nat.two_dvd_ne_zero.mp hnd)
  generalize hh : k / 2 ^ k.factorization 2 = h at hkeq hodd
  generalize he : k.factorization 2 = e at hkeq ⊢
  subst hkeq
  rcases Nat.eq_zero_or_pos e with rfl | hepos
  · simpa using watson_rootMultiplicity_char_two_of_odd (by simpa using hodd)
  · rw [mul_comm]
    exact watson_rootMultiplicity_char_two_factored hodd hepos

end Multiplicity

end MockThetaAnalytic
