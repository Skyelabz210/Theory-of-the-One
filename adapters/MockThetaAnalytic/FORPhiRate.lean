import FORPhiRadial

/-! Explicit radial rate for the Watson series at primitive roots of even order.

For a primitive root `ζ` of order `2k` and `0 < t ≤ 1` the term recursion
`T_{n+1}(q) = T_n(q) · (-q)^(2n+1) / (1 + q^(2n+c))` is compared at `q = tζ` and at `q = ζ`.
The ratio at radius `t` is dominated by the endpoint ratio, and the two ratios differ by at most
`4(n+1)(1-t)/m` times the endpoint ratio, where `m` bounds every endpoint factor `‖1+ζ^(2j+c)‖`
from below. One induction gives `‖T_n(tζ) - T_n(ζ)‖ ≤ (2(1-t)/m) n(n+1) ‖T_n(ζ)‖`. The endpoint
norms satisfy `‖T_{n+k}‖ = ‖T_n‖ / 2`, so the weighted sum `∑ n(n+1)‖T_n‖` is a finite sum over the
first block. At order 34 this yields `‖φ(tζ) - φ(ζ)‖ ≤ K_ζ (1-t)` with an explicit `K_ζ`. -/

noncomputable section
namespace MockThetaAnalytic

open Complex Finset Filter Set
open scoped Topology

/-- On the unit circle, a radial shrink of the denominator costs at most a factor two. -/
theorem norm_one_add_le_two_mul_shrink {s : ℝ} (hs0 : 0 ≤ s) (hs1 : s ≤ 1) {v : ℂ} (hv : ‖v‖ = 1) :
    ‖1 + v‖ ≤ 2 * ‖1 + (s:ℂ) * v‖ := by
  have h1 : ‖1 + v‖ ≤ ‖1 + (s:ℂ) * v‖ + (1 - s) := by
    have hdec : (1:ℂ) + v = (1 + (s:ℂ) * v) + ((1 - s : ℝ) : ℂ) * v := by push_cast; ring
    calc ‖1 + v‖ = ‖(1 + (s:ℂ) * v) + ((1 - s : ℝ) : ℂ) * v‖ := by rw [← hdec]
      _ ≤ ‖1 + (s:ℂ) * v‖ + ‖((1 - s : ℝ) : ℂ) * v‖ := norm_add_le _ _
      _ = ‖1 + (s:ℂ) * v‖ + (1 - s) := by
        rw [norm_mul, hv, mul_one, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg (by linarith)]
  have h2 : 1 - s ≤ ‖1 + (s:ℂ) * v‖ := by
    have := norm_sub_norm_le (1:ℂ) (-((s:ℂ) * v))
    rw [norm_neg, norm_mul, hv, mul_one, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg hs0,
      norm_one, sub_neg_eq_add] at this
    exact this
  linarith

theorem one_sub_pow_le_mul {t : ℝ} (ht0 : 0 ≤ t) (N : ℕ) :
    1 - t ^ N ≤ N * (1 - t) := by
  have h := one_add_mul_le_pow (show (-2:ℝ) ≤ t - 1 by linarith) N
  have e : (1 + (t - 1)) ^ N = t ^ N := by ring_nf
  rw [e] at h
  nlinarith [h]

theorem abs_pow_succ_sub_pow_le {t : ℝ} (ht0 : 0 ≤ t) (ht1 : t ≤ 1) (n c : ℕ)
    (hc1 : 1 ≤ c) (hc2 : c ≤ 2) : |t ^ (2*n+1) - t ^ (2*n+c)| ≤ 1 - t := by
  obtain rfl | rfl : c = 1 ∨ c = 2 := by omega
  · simp; linarith
  · have e : t ^ (2*n+1) - t ^ (2*n+2) = t ^ (2*n+1) * (1 - t) := by ring
    rw [e, abs_of_nonneg (mul_nonneg (pow_nonneg ht0 _) (by linarith))]
    exact mul_le_of_le_one_left (by linarith) (pow_le_one₀ ht0 ht1)

/-- One recursion: if every term obeys `u (n+1) = u n * f n`, `b (n+1) = b n * g n`, the ratio `f` is
dominated by `g` and differs from it by at most `(n+1) E` times `‖g n‖`, then the terms differ by at
most `E n (n+1) / 2` times `‖b n‖`. -/
theorem norm_sub_le_of_ratio {u b f g : ℕ → ℂ} {E : ℝ} (hE : 0 ≤ E)
    (hu : ∀ n, u (n+1) = u n * f n) (hb : ∀ n, b (n+1) = b n * g n) (h0 : u 0 = b 0)
    (hfg : ∀ n, ‖f n‖ ≤ ‖g n‖) (hd : ∀ n, ‖f n - g n‖ ≤ ‖g n‖ * ((n+1) * E)) (n : ℕ) :
    ‖u n - b n‖ ≤ E * (n * (n+1) / 2) * ‖b n‖ := by
  induction n with
  | zero => simp [h0]
  | succ n ih =>
    have hstep : u (n+1) - b (n+1) = (u n - b n) * f n + b n * (f n - g n) := by
      rw [hu, hb]; ring
    have hbn := norm_nonneg (b n)
    have hgn := norm_nonneg (g n)
    have hnn : (0:ℝ) ≤ n := Nat.cast_nonneg n
    calc ‖u (n+1) - b (n+1)‖ = ‖(u n - b n) * f n + b n * (f n - g n)‖ := by rw [hstep]
      _ ≤ ‖u n - b n‖ * ‖f n‖ + ‖b n‖ * ‖f n - g n‖ := by
          refine (norm_add_le _ _).trans ?_
          rw [norm_mul, norm_mul]
      _ ≤ (E * (n * (n+1) / 2) * ‖b n‖) * ‖g n‖ + ‖b n‖ * (‖g n‖ * ((n+1) * E)) := by
          refine add_le_add (mul_le_mul ih (hfg n) (norm_nonneg _) (by positivity)) ?_
          exact mul_le_mul_of_nonneg_left (hd n) hbn
      _ = E * (((n+1 : ℕ) : ℝ) * (((n+1 : ℕ) : ℝ) + 1) / 2) * ‖b (n+1)‖ := by
          rw [hb, norm_mul]; push_cast; ring


/-- The per-factor step of the radial comparison at one index `n`, with a positive lower bound `m` for
that one endpoint factor `‖1 + ζ^(2n+c)‖`. The ratio at radius `t` is dominated by the endpoint ratio and
differs from it by at most `(n+1) 4(1-t)/m` times the endpoint ratio. -/
theorem watsonRatio_radial_step {ζ : ℂ} {k : ℕ} (hk : 0 < k) (hζ : IsPrimitiveRoot ζ (2*k))
    {c : ℕ} (hc : Odd (k+c)) (hc1 : 1 ≤ c) (hc2 : c ≤ 2)
    {m : ℝ} (hm : 0 < m) (t : ℝ) (ht : 0 < t) (ht' : t ≤ 1) (n : ℕ)
    (hBn : m ≤ ‖1 + ζ^(2*n+c)‖) :
    ‖(-((t:ℂ)*ζ))^(2*n+1) / (1 + ((t:ℂ)*ζ)^(2*n+c))‖ ≤ ‖(-ζ)^(2*n+1) / (1 + ζ^(2*n+c))‖ ∧
    ‖(-((t:ℂ)*ζ))^(2*n+1) / (1 + ((t:ℂ)*ζ)^(2*n+c)) - (-ζ)^(2*n+1) / (1 + ζ^(2*n+c))‖ ≤
      ‖(-ζ)^(2*n+1) / (1 + ζ^(2*n+c))‖ * ((n+1) * (4*(1-t)/m)) := by
  have hz : ‖ζ‖ = 1 := hζ.norm'_eq_one (by omega)
  have hE : 0 ≤ 4*(1-t)/m := div_nonneg (by linarith) hm.le
  have hv : ‖ζ^(2*n+c)‖ = 1 := by simp [hz]
  have hw : ‖ζ^(2*n+1)‖ = 1 := by simp [hz]
  have hB : (1 + ζ^(2*n+c)) ≠ 0 := watson_factor_ne_zero hk hζ hc n
  have hBpos : 0 < ‖1 + ζ^(2*n+c)‖ := lt_of_lt_of_le hm hBn
  have hs0 : 0 ≤ t^(2*n+c) := (pow_pos ht _).le
  have hs1 : t^(2*n+c) ≤ 1 := pow_le_one₀ ht.le ht'
  have hAn : ‖1 + ζ^(2*n+c)‖ ≤ 2 * ‖1 + ((t^(2*n+c) : ℝ) : ℂ) * ζ^(2*n+c)‖ :=
    norm_one_add_le_two_mul_shrink hs0 hs1 hv
  have hApos : 0 < ‖1 + ((t^(2*n+c) : ℝ) : ℂ) * ζ^(2*n+c)‖ := by linarith
  have hA : (1 + ((t^(2*n+c) : ℝ) : ℂ) * ζ^(2*n+c)) ≠ 0 := norm_pos_iff.mp hApos
  have hq : ((t:ℂ)*ζ)^(2*n+c) = ((t^(2*n+c) : ℝ) : ℂ) * ζ^(2*n+c) := by
    rw [mul_pow]; simp
  have hnum : (-((t:ℂ)*ζ))^(2*n+1) = -(((t^(2*n+1) : ℝ) : ℂ) * ζ^(2*n+1)) := by
    rw [Odd.neg_pow (odd_two_mul_add_one n), mul_pow]; simp
  have hnum1 : (-ζ)^(2*n+1) = -(ζ^(2*n+1)) := Odd.neg_pow (odd_two_mul_add_one n) ζ
  rw [hq, hnum, hnum1]
  have hdom : t^(2*n+1) * ‖1 + ζ^(2*n+c)‖ ≤ ‖1 + ((t^(2*n+c) : ℝ) : ℂ) * ζ^(2*n+c)‖ := by
    have ha : 0 < t^(2*n+c) := pow_pos ht _
    have hs' := radialFactor_le (Real.sqrt (t^(2*n+c))) (ζ^(2*n+c)) hv
    rw [show ((Real.sqrt (t^(2*n+c)) : ℝ) : ℂ)^2 = ((t^(2*n+c) : ℝ) : ℂ) by
      rw [← ofReal_pow, Real.sq_sqrt ha.le]] at hs'
    have hle : t^(2*n+1) ≤ Real.sqrt (t^(2*n+c)) := Real.le_sqrt_of_sq_le (by
      rw [← pow_mul]
      exact pow_le_pow_of_le_one ht.le ht' (by omega))
    exact (mul_le_mul_of_nonneg_right hle (norm_nonneg _)).trans hs'
  have hgn : ‖-(ζ^(2*n+1)) / (1 + ζ^(2*n+c))‖ = 1 / ‖1 + ζ^(2*n+c)‖ := by
    rw [norm_div, norm_neg, hw]
  have hfn : ‖-(((t^(2*n+1) : ℝ) : ℂ) * ζ^(2*n+1)) / (1 + ((t^(2*n+c) : ℝ) : ℂ) * ζ^(2*n+c))‖ =
      t^(2*n+1) / ‖1 + ((t^(2*n+c) : ℝ) : ℂ) * ζ^(2*n+c)‖ := by
    rw [norm_div, norm_neg, norm_mul, hw, mul_one, Complex.norm_real, Real.norm_eq_abs,
      abs_of_nonneg (pow_nonneg ht.le _)]
  constructor
  · rw [hfn, hgn]
    rw [div_le_div_iff₀ hApos hBpos]
    linarith
  · -- the difference of the two ratios
    have hdiff : -(((t^(2*n+1) : ℝ) : ℂ) * ζ^(2*n+1)) / (1 + ((t^(2*n+c) : ℝ) : ℂ) * ζ^(2*n+c))
          - -(ζ^(2*n+1)) / (1 + ζ^(2*n+c)) =
        ζ^(2*n+1) * ((1 + ((t^(2*n+c) : ℝ) : ℂ) * ζ^(2*n+c)) - ((t^(2*n+1) : ℝ) : ℂ) * (1 + ζ^(2*n+c))) /
          ((1 + ((t^(2*n+c) : ℝ) : ℂ) * ζ^(2*n+c)) * (1 + ζ^(2*n+c))) := by
      field_simp
      ring
    rw [hdiff, norm_div, norm_mul, norm_mul, hw, one_mul, hgn]
    -- numerator bound
    have hN : ‖(1 + ((t^(2*n+c) : ℝ) : ℂ) * ζ^(2*n+c)) - ((t^(2*n+1) : ℝ) : ℂ) * (1 + ζ^(2*n+c))‖
        ≤ 2 * ((n:ℝ)+1) * (1 - t) := by
      have e : (1 + ((t^(2*n+c) : ℝ) : ℂ) * ζ^(2*n+c)) - ((t^(2*n+1) : ℝ) : ℂ) * (1 + ζ^(2*n+c)) =
          ((1 - t^(2*n+1) : ℝ) : ℂ) + ((t^(2*n+c) - t^(2*n+1) : ℝ) : ℂ) * ζ^(2*n+c) := by
        push_cast; ring
      rw [e]
      refine (norm_add_le _ _).trans ?_
      rw [norm_mul, hv, mul_one, Complex.norm_real, Complex.norm_real, Real.norm_eq_abs, Real.norm_eq_abs]
      have h1 : |1 - t^(2*n+1)| ≤ (2*n+1) * (1 - t) := by
        rw [abs_of_nonneg (by linarith [pow_le_one₀ ht.le ht' (n := 2*n+1)])]
        have := one_sub_pow_le_mul ht.le (2*n+1)
        push_cast at this
        exact this
      have h2 : |t^(2*n+c) - t^(2*n+1)| ≤ 1 - t := by
        rw [abs_sub_comm]; exact abs_pow_succ_sub_pow_le ht.le ht' n c hc1 hc2
      nlinarith
    rw [div_le_iff₀ (mul_pos hApos hBpos)]
    have hfin : 1 / ‖1 + ζ^(2*n+c)‖ * (((n:ℝ)+1) * (4*(1-t)/m)) *
        (‖1 + ((t^(2*n+c) : ℝ) : ℂ) * ζ^(2*n+c)‖ * ‖1 + ζ^(2*n+c)‖) =
        ((n:ℝ)+1) * (4*(1-t)/m) * ‖1 + ((t^(2*n+c) : ℝ) : ℂ) * ζ^(2*n+c)‖ := by
      field_simp
    rw [hfin]
    have h3 : m / 2 ≤ ‖1 + ((t^(2*n+c) : ℝ) : ℂ) * ζ^(2*n+c)‖ := by linarith
    have h4 : 0 ≤ ((n:ℝ)+1) * (4*(1-t)/m) := by positivity
    have h5 : ((n:ℝ)+1) * (4*(1-t)/m) * (m/2) = 2 * ((n:ℝ)+1) * (1-t) := by field_simp; ring
    calc _ ≤ 2 * ((n:ℝ)+1) * (1-t) := hN
      _ = ((n:ℝ)+1) * (4*(1-t)/m) * (m/2) := h5.symm
      _ ≤ _ := mul_le_mul_of_nonneg_left h3 h4


/-- Radial rate of one term: the ratio recursion gives `‖u_n - b_n‖ ≤ 2(1-t)/m · n(n+1) · ‖b_n‖`. -/
theorem norm_watsonTerm_radial_rate {ζ : ℂ} {k : ℕ} (hk : 0 < k) (hζ : IsPrimitiveRoot ζ (2*k))
    {c : ℕ} (hc : Odd (k+c)) (hc1 : 1 ≤ c) (hc2 : c ≤ 2)
    {m : ℝ} (hm : 0 < m) (hmj : ∀ j : ℕ, m ≤ ‖1 + ζ^(2*j+c)‖)
    (t : ℝ) (ht : 0 < t) (ht' : t ≤ 1) (n : ℕ) :
    ‖watsonTerm c ((t:ℂ)*ζ) n - watsonTerm c ζ n‖ ≤
      (2*(1-t)/m) * ((n:ℝ)*(n+1)) * ‖watsonTerm c ζ n‖ := by
  have hE : 0 ≤ 4*(1-t)/m := div_nonneg (by linarith) hm.le
  have hfg_hd := fun n : ℕ => watsonRatio_radial_step hk hζ hc hc1 hc2 hm t ht ht' n (hmj n)
  have key := norm_sub_le_of_ratio (u := fun n => watsonTerm c ((t:ℂ)*ζ) n)
    (b := fun n => watsonTerm c ζ n)
    (f := fun n => (-((t:ℂ)*ζ))^(2*n+1) / (1 + ((t:ℂ)*ζ)^(2*n+c)))
    (g := fun n => (-ζ)^(2*n+1) / (1 + ζ^(2*n+c))) hE
    (fun n => watsonTerm_succ c _ n) (fun n => watsonTerm_succ c _ n) (by simp [watsonTerm])
    (fun n => (hfg_hd n).1) (fun n => (hfg_hd n).2) n
  refine key.trans (le_of_eq ?_)
  ring


theorem norm_watsonTerm_add_halfOrder {ζ : ℂ} {k : ℕ} (hk : 0 < k) (hζ : IsPrimitiveRoot ζ (2*k))
    {c : ℕ} (hc : Odd (k+c)) (n : ℕ) :
    ‖watsonTerm c ζ (n+k)‖ = ‖watsonTerm c ζ n‖ / 2 := by
  rw [watsonTerm_add_halfOrder hk hζ hc, norm_div]; simp

/-- Every polynomial weight keeps the endpoint norms summable. -/
theorem summable_pow_mul_norm_watsonTerm {ζ : ℂ} {k : ℕ} (hk : 0 < k) (hζ : IsPrimitiveRoot ζ (2*k))
    {c : ℕ} (hc : Odd (k+c)) (j : ℕ) :
    Summable (fun n : ℕ => (n:ℝ)^j * ‖watsonTerm c ζ n‖) := by
  have hk' : (1:ℝ) ≤ k := by exact_mod_cast hk
  have hkpos : (0:ℝ) < k := by linarith
  have hinv : 0 < 1 / (2 * (k:ℝ)) := by positivity
  have hinv' : 1 / (2 * (k:ℝ)) ≤ 1 / 2 := by
    rw [div_le_div_iff₀ (by positivity) (by norm_num)]; linarith
  set x : ℝ := 1 - 1 / (2 * (k:ℝ)) with hx
  have hx0 : 0 < x := by rw [hx]; linarith
  have hx1 : x < 1 := by rw [hx]; linarith
  have hxk : 1 / 2 ≤ x ^ k := by
    have h := one_add_mul_le_pow (show (-2:ℝ) ≤ -(1 / (2 * (k:ℝ))) by linarith) k
    have e : (k:ℝ) * -(1 / (2 * (k:ℝ))) = -(1/2) := by field_simp
    have e2 : (1 + -(1 / (2 * (k:ℝ)))) = x := by rw [hx]; ring
    rw [e, e2] at h
    linarith
  set C : ℝ := ∑ r ∈ range k, ‖watsonTerm c ζ r‖ / x ^ r with hC
  have hC0 : 0 ≤ C := Finset.sum_nonneg (fun r _ => by positivity)
  have hbound : ∀ n : ℕ, ‖watsonTerm c ζ n‖ ≤ C * x ^ n := by
    intro n
    induction n using Nat.strong_induction_on with
    | _ n ih =>
      by_cases hn : n < k
      · have h1 : ‖watsonTerm c ζ n‖ / x ^ n ≤ C :=
          Finset.single_le_sum (f := fun r => ‖watsonTerm c ζ r‖ / x ^ r)
            (fun r _ => by positivity) (Finset.mem_range.mpr hn)
        rwa [div_le_iff₀ (pow_pos hx0 n)] at h1
      · obtain ⟨n', rfl⟩ : ∃ n', n = n' + k := ⟨n - k, by omega⟩
        rw [norm_watsonTerm_add_halfOrder hk hζ hc]
        have h1 := ih n' (by omega)
        have h2 : 0 ≤ C * x ^ n' := by positivity
        calc ‖watsonTerm c ζ n'‖ / 2 ≤ C * x ^ n' * (1 / 2) := by linarith
          _ ≤ C * x ^ n' * x ^ k := mul_le_mul_of_nonneg_left hxk h2
          _ = C * x ^ (n' + k) := by rw [pow_add]; ring
  have hsum : Summable (fun n : ℕ => C * ((n:ℝ) ^ j * x ^ n)) :=
    (summable_pow_mul_geometric_of_norm_lt_one j
      (by rwa [Real.norm_eq_abs, abs_of_pos hx0])).mul_left C
  refine Summable.of_nonneg_of_le (fun n => by positivity) (fun n => ?_) hsum
  calc (n:ℝ) ^ j * ‖watsonTerm c ζ n‖ ≤ (n:ℝ) ^ j * (C * x ^ n) :=
        mul_le_mul_of_nonneg_left (hbound n) (by positivity)
    _ = C * ((n:ℝ) ^ j * x ^ n) := by ring

/-- The weighted endpoint sum is a finite sum over the first block. -/
theorem tsum_weighted_norm_watsonTerm {ζ : ℂ} {k : ℕ} (hk : 0 < k) (hζ : IsPrimitiveRoot ζ (2*k))
    {c : ℕ} (hc : Odd (k+c)) :
    ∑' n : ℕ, (n:ℝ) * ((n:ℝ) + 1) * ‖watsonTerm c ζ n‖ =
      ∑ r ∈ range k, ‖watsonTerm c ζ r‖ *
        (2 * (r:ℝ)^2 + 2 * (2 * (k:ℝ) + 1) * r + 2 * (k:ℝ) * (3 * (k:ℝ) + 1)) := by
  set w : ℕ → ℝ := fun n => ‖watsonTerm c ζ n‖ with hw
  have hw2 : ∀ n, w (n + k) = w n / 2 := fun n => norm_watsonTerm_add_halfOrder hk hζ hc n
  have S0 : Summable w := by simpa using summable_pow_mul_norm_watsonTerm hk hζ hc 0
  have S1 : Summable (fun n : ℕ => (n:ℝ) * w n) := by
    simpa using summable_pow_mul_norm_watsonTerm hk hζ hc 1
  have S2 : Summable (fun n : ℕ => (n:ℝ) ^ 2 * w n) := summable_pow_mul_norm_watsonTerm hk hζ hc 2
  -- block identities
  have e0 : ∑' n, w n = 2 * ∑ r ∈ range k, w r := by
    have h := S0.sum_add_tsum_nat_add k
    simp_rw [hw2] at h
    rw [tsum_div_const] at h
    linarith
  have e1 : ∑' n : ℕ, (n:ℝ) * w n = 2 * ∑ r ∈ range k, (r:ℝ) * w r + k * ∑' n, w n := by
    have h := S1.sum_add_tsum_nat_add k
    simp only [Nat.cast_add, hw2] at h
    have e : ∀ i : ℕ, ((i:ℝ) + k) * (w i / 2) = (1/2) * ((i:ℝ) * w i) + ((k:ℝ)/2) * w i :=
      fun i => by ring
    simp_rw [e] at h
    rw [(S1.mul_left _).tsum_add (S0.mul_left _), tsum_mul_left, tsum_mul_left] at h
    linarith
  have e2 : ∑' n : ℕ, (n:ℝ)^2 * w n =
      2 * ∑ r ∈ range k, (r:ℝ)^2 * w r + 2 * k * ∑' n : ℕ, (n:ℝ) * w n + (k:ℝ)^2 * ∑' n, w n := by
    have h := S2.sum_add_tsum_nat_add k
    simp only [Nat.cast_add, hw2] at h
    have e : ∀ i : ℕ, ((i:ℝ) + k)^2 * (w i / 2) =
        (1/2) * ((i:ℝ)^2 * w i) + (k:ℝ) * ((i:ℝ) * w i) + ((k:ℝ)^2/2) * w i := fun i => by ring
    simp_rw [e] at h
    rw [((S2.mul_left _).add (S1.mul_left _)).tsum_add (S0.mul_left _),
      (S2.mul_left _).tsum_add (S1.mul_left _), tsum_mul_left, tsum_mul_left, tsum_mul_left] at h
    linarith
  have hsplit : ∑' n : ℕ, (n:ℝ) * ((n:ℝ) + 1) * w n =
      ∑' n : ℕ, (n:ℝ)^2 * w n + ∑' n : ℕ, (n:ℝ) * w n := by
    rw [← S2.tsum_add S1]
    exact tsum_congr (fun n => by ring)
  have hrhs : ∑ r ∈ range k, w r * (2 * (r:ℝ)^2 + 2 * (2 * (k:ℝ) + 1) * r + 2 * (k:ℝ) * (3 * (k:ℝ) + 1)) =
      2 * ∑ r ∈ range k, (r:ℝ)^2 * w r + 2 * (2 * (k:ℝ) + 1) * ∑ r ∈ range k, (r:ℝ) * w r +
        2 * (k:ℝ) * (3 * (k:ℝ) + 1) * ∑ r ∈ range k, w r := by
    rw [Finset.mul_sum, Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib,
      ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl (fun r _ => by ring)
  show ∑' n : ℕ, (n:ℝ) * ((n:ℝ) + 1) * w n = _
  rw [hsplit, e2, e1, e0, hrhs]
  ring


/-- Series-level radial rate: the whole error is the explicit constant times `1 - t`. -/
theorem norm_watsonTerm_tsum_radial_rate {ζ : ℂ} {k : ℕ} (hk : 0 < k) (hζ : IsPrimitiveRoot ζ (2*k))
    {c : ℕ} (hc : Odd (k+c)) (hc1 : 1 ≤ c) (hc2 : c ≤ 2)
    {m : ℝ} (hm : 0 < m) (hmj : ∀ j : ℕ, m ≤ ‖1 + ζ^(2*j+c)‖)
    (t : ℝ) (ht : 0 < t) (ht' : t ≤ 1) :
    ‖∑' n : ℕ, watsonTerm c ((t:ℂ)*ζ) n - ∑' n : ℕ, watsonTerm c ζ n‖ ≤
      (2*(1-t)/m) * ∑ r ∈ range k, ‖watsonTerm c ζ r‖ *
        (2 * (r:ℝ)^2 + 2 * (2 * (k:ℝ) + 1) * r + 2 * (k:ℝ) * (3 * (k:ℝ) + 1)) := by
  have hsZ : Summable (fun n => watsonTerm c ζ n) := (summable_norm_watsonTerm hk hζ hc).of_norm
  have hsT : Summable (fun n => watsonTerm c ((t:ℂ)*ζ) n) :=
    Summable.of_norm_bounded (summable_norm_watsonTerm hk hζ hc)
      (fun n => norm_watsonTerm_radial_le hk hζ hc hc2 t ht ht' n)
  rw [← hsT.tsum_sub hsZ]
  have hw : Summable (fun n : ℕ => (n:ℝ) * ((n:ℝ) + 1) * ‖watsonTerm c ζ n‖) := by
    have h2 := summable_pow_mul_norm_watsonTerm hk hζ hc 2
    have h1 := summable_pow_mul_norm_watsonTerm hk hζ hc 1
    refine (h2.add h1).congr (fun n => by ring)
  have hg := (hw.mul_left (2*(1-t)/m)).hasSum
  rw [tsum_mul_left, tsum_weighted_norm_watsonTerm hk hζ hc] at hg
  refine tsum_of_norm_bounded hg (fun n => ?_)
  have h := norm_watsonTerm_radial_rate hk hζ hc hc1 hc2 hm hmj t ht ht' n
  rw [mul_assoc] at h
  exact h

/-- The least gap between the order-34 endpoint factors and the cut `-1`. -/
def endpointGap34 (ζ : ℂ) : ℝ :=
  (Finset.range 17).inf' ⟨0, by simp⟩ (fun j : ℕ => ‖1 + ζ^(2*j+2)‖)

theorem endpointGap34_pos (ζ : ℂ) (hζ : IsPrimitiveRoot ζ 34) : 0 < endpointGap34 ζ := by
  unfold endpointGap34
  rw [Finset.lt_inf'_iff]
  intro j _
  exact norm_pos_iff.mpr (watson_factor_ne_zero (k := 17) (by decide) hζ (c := 2) (by decide) j)

theorem endpointGap34_le (ζ : ℂ) (hζ : IsPrimitiveRoot ζ 34) (j : ℕ) :
    endpointGap34 ζ ≤ ‖1 + ζ^(2*j+2)‖ := by
  have e : ζ^(2*j+2) = ζ^(2*(j%17)+2) := by
    have h1 : 2*j+2 = (2*(j%17)+2) + 34*(j/17) := by omega
    rw [h1, pow_add, pow_mul, hζ.pow_eq_one, one_pow, mul_one]
  rw [e]
  exact Finset.inf'_le _ (Finset.mem_range.mpr (Nat.mod_lt _ (by norm_num)))

/-- The explicit constant of the order-34 radial rate. -/
def phiRateConstant (ζ : ℂ) : ℝ :=
  (2 / endpointGap34 ζ) *
    ∑ r ∈ range 17, ‖watsonPhiTerm ζ r‖ * (2 * (r:ℝ)^2 + 70 * r + 1768)

/-- At every primitive 34th root, φ(−q) approaches its endpoint value at the rate `1 - t`,
with the explicit constant `phiRateConstant ζ`. -/
theorem watsonPhi_radial_rate (ζ : ℂ) (hζ : IsPrimitiveRoot ζ 34)
    (t : ℝ) (ht : 0 < t) (ht' : t ≤ 1) :
    ‖watsonPhi ((t:ℂ)*ζ) - watsonPhi ζ‖ ≤ phiRateConstant ζ * (1 - t) := by
  have hm := endpointGap34_pos ζ hζ
  have h := norm_watsonTerm_tsum_radial_rate (k := 17) (by decide) hζ (c := 2) (by decide)
    (by decide) (by decide) hm (endpointGap34_le ζ hζ) t ht ht'
  have e : phiRateConstant ζ * (1 - t) = (2*(1-t)/endpointGap34 ζ) *
      ∑ r ∈ range 17, ‖watsonTerm 2 ζ r‖ *
        (2 * (r:ℝ)^2 + 2 * (2 * ((17:ℕ):ℝ) + 1) * r + 2 * ((17:ℕ):ℝ) * (3 * ((17:ℕ):ℝ) + 1)) := by
    unfold phiRateConstant
    norm_num [watsonPhiTerm, watsonTerm]
    ring
  rw [e]
  exact h

end MockThetaAnalytic
