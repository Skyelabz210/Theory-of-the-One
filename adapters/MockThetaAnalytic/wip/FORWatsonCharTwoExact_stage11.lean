import FORWatsonCharTwoEven

/-! WORK IN PROGRESS (unfinished) — not part of the verified package.

Stage 11 of the exactness proof (node D8b): the integer lift of the cyclic identity.
Compile from `adapters/MockThetaAnalytic` with `lake env lean wip/FORWatsonCharTwoExact_stage11.lean`
after building `FORWatsonCharTwoEven`. It is outside the Lake roots and outside the analytic receipt.

What this stage contains (compiles; no unproved placeholders):
* `watson_prefix_sum_dvd_int`: over `ℤ[X]`, `X^(2k) - 1` divides `∑_{m<k} P_m - (P_k - 1) U⁻`.
* values at 1 of `P_m` and of its derivative, and of the derivative of the prefix sum.

What is still missing: the value at 1 of `U⁻` and its derivative (equal to 1 and to 3 for `k ≥ 2`),
the cancellation giving `B_Z(1) = -2^k`, and the reduction modulo 2 giving `B(1) = 0`.
A numerical replay (k = 2..30, exact integer polynomial division) found `B_Z(1) = -2^k` for every
`k ≥ 2`; `k = 1` gives `-1` and is outside the range used.
-/


open Finset Polynomial KElimination.QuantumRadial KElimination.ResidueSeries

noncomputable section
namespace MockThetaAnalytic

section IntegerLift

variable {A : Type*} [CommRing A]

/-- The sign-free product `∏_{i<n} ((x²)^(i+1) - 1)`. -/
def watsonQProd (x : A) (n : ℕ) : A := ∏ i ∈ range n, ((x^2)^(i+1) - 1)

/-- The partial sum `U⁻ = ∑_{n<k} x^(n+1) ∏_{i<n} ((x²)^(i+1) - 1)`. -/
def watsonUMinus (x : A) (k : ℕ) : A := ∑ n ∈ range k, x^(n+1) * watsonQProd x n

theorem watson_odd_prefix_sum_identity' (x : A) (k : ℕ) (hx : x^(2*k) = 1) :
    ∑ m ∈ range k, watsonDen x 1 m = (watsonDen x 1 k - 1) * watsonUMinus x k :=
  watson_odd_prefix_sum_identity x k hx

theorem map_watsonDen {B : Type*} [CommRing B] (f : A →+* B) (x : A) (c m : ℕ) :
    f (watsonDen x c m) = watsonDen (f x) c m := by
  simp [watsonDen, map_prod]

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
  have hid := watson_odd_prefix_sum_identity' (AdjoinRoot.root ((X : ℤ[X])^(2*k) - 1)) k hroot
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

/-- Values at 1 over ℤ. -/
theorem eval_one_watsonDen_int (m : ℕ) : (watsonDen (X : ℤ[X]) 1 m).eval 1 = 2^m := by
  induction m with
  | zero => simp [watsonDen]
  | succ m ih =>
    rw [watsonDen_one_succ, eval_mul, ih]
    simp [pow_succ]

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

theorem deriv_eval_one_prefix_int (k : ℕ) :
    2 * (derivative (∑ m ∈ range k, watsonDen (X : ℤ[X]) 1 m)).eval 1 =
      2^k * ((k : ℤ)^2 - 4*k + 6) - 6 := by
  induction k with
  | zero => simp
  | succ k ih =>
    rw [sum_range_succ, derivative_add, eval_add, mul_add, ih, deriv_eval_one_watsonDen_int]
    push_cast
    ring

end IntegerLift

end MockThetaAnalytic
