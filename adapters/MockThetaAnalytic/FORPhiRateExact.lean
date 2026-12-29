import FOROrder34Rate

/-! Exact factor norms in the radial rate of the Watson series.

`FORPhiRate` bounds every endpoint factor `‖1 + ζ^(2j+c)‖` from below by one number `m`. Here the
induction keeps the norm of each factor. With `g_j = 1/‖1+ζ^(2j+c)‖` the recursion gives
`‖T_n(tζ) - T_n(ζ)‖ ≤ 4(1-t) (∑_{j<n} (j+1) g_j) ‖T_n(ζ)‖`. The sequence `g` has period `k` and
`‖T_{n+k}(ζ)‖ = ‖T_n(ζ)‖ / 2`, so the weighted sum `∑_n (∑_{j<n} (j+1) g_j) ‖T_n(ζ)‖` is a finite sum
over the first block: `2 ∑_{r<k} ‖T_r‖ (W_r + k S_r + k S_k + W_k)` with `S_r = ∑_{s<r} g_s` and
`W_r = ∑_{s<r} (s+1) g_s`. At order 34 the resulting constant is never larger than the one of
`FORPhiRate`, because `g_j ≤ 1/m` turns every partial sum into the old weight. -/

noncomputable section
namespace MockThetaAnalytic

open Complex Finset Filter Set
open scoped Topology

/-- The recursion of `norm_sub_le_of_ratio` with a separate budget `e n` for every index: the terms
differ by at most the partial sum of the budgets times `‖b n‖`. -/
theorem norm_sub_le_of_ratio_var {u b f g : ℕ → ℂ} {e : ℕ → ℝ}
    (hu : ∀ n, u (n+1) = u n * f n) (hb : ∀ n, b (n+1) = b n * g n) (h0 : u 0 = b 0)
    (hfg : ∀ n, ‖f n‖ ≤ ‖g n‖) (hd : ∀ n, ‖f n - g n‖ ≤ ‖g n‖ * e n) (n : ℕ) :
    ‖u n - b n‖ ≤ (∑ i ∈ range n, e i) * ‖b n‖ := by
  induction n with
  | zero => simp [h0]
  | succ n ih =>
    have hstep : u (n+1) - b (n+1) = (u n - b n) * f n + b n * (f n - g n) := by
      rw [hu, hb]; ring
    have hbn := norm_nonneg (b n)
    calc ‖u (n+1) - b (n+1)‖ = ‖(u n - b n) * f n + b n * (f n - g n)‖ := by rw [hstep]
      _ ≤ ‖u n - b n‖ * ‖f n‖ + ‖b n‖ * ‖f n - g n‖ := by
          refine (norm_add_le _ _).trans ?_
          rw [norm_mul, norm_mul]
      _ ≤ ((∑ i ∈ range n, e i) * ‖b n‖) * ‖g n‖ + ‖b n‖ * (‖g n‖ * e n) := by
          refine add_le_add (mul_le_mul ih (hfg n) (norm_nonneg _) (le_trans (norm_nonneg _) ih)) ?_
          exact mul_le_mul_of_nonneg_left (hd n) hbn
      _ = (∑ i ∈ range (n+1), e i) * ‖b (n+1)‖ := by
          rw [Finset.sum_range_succ, hb, norm_mul]; ring

/-- The reciprocal of the norm of the `j`-th endpoint factor `1 + ζ^(2j+c)`. -/
def gapInv (ζ : ℂ) (c j : ℕ) : ℝ := 1 / ‖1 + ζ^(2*j+c)‖

/-- `S_n = ∑_{j<n} g_j`, the partial sums of the reciprocal endpoint factor norms. -/
def gapS (ζ : ℂ) (c n : ℕ) : ℝ := ∑ j ∈ range n, gapInv ζ c j

/-- `W_n = ∑_{j<n} (j+1) g_j`, the same partial sums weighted by the factor index. -/
def gapW (ζ : ℂ) (c n : ℕ) : ℝ := ∑ j ∈ range n, ((j:ℝ) + 1) * gapInv ζ c j

theorem gapInv_nonneg (ζ : ℂ) (c j : ℕ) : 0 ≤ gapInv ζ c j := by
  unfold gapInv; positivity

theorem gapS_nonneg (ζ : ℂ) (c n : ℕ) : 0 ≤ gapS ζ c n :=
  Finset.sum_nonneg (fun j _ => gapInv_nonneg ζ c j)

theorem gapW_nonneg (ζ : ℂ) (c n : ℕ) : 0 ≤ gapW ζ c n :=
  Finset.sum_nonneg (fun j _ => mul_nonneg (by positivity) (gapInv_nonneg ζ c j))

theorem gapS_succ (ζ : ℂ) (c n : ℕ) : gapS ζ c (n+1) = gapS ζ c n + gapInv ζ c n :=
  Finset.sum_range_succ _ _

theorem gapW_succ (ζ : ℂ) (c n : ℕ) :
    gapW ζ c (n+1) = gapW ζ c n + ((n:ℝ) + 1) * gapInv ζ c n :=
  Finset.sum_range_succ _ _

/-- The endpoint factors repeat with period `k`, because `ζ^(2k) = 1`. -/
theorem gapInv_add_period {ζ : ℂ} {k : ℕ} (hζ : IsPrimitiveRoot ζ (2*k)) (c j : ℕ) :
    gapInv ζ c (j + k) = gapInv ζ c j := by
  unfold gapInv
  rw [show 2*(j+k)+c = (2*j+c) + 2*k by ring, pow_add, hζ.pow_eq_one, mul_one]

theorem gapS_add_period {ζ : ℂ} {k : ℕ} (hζ : IsPrimitiveRoot ζ (2*k)) (c n : ℕ) :
    gapS ζ c (n + k) = gapS ζ c n + gapS ζ c k := by
  induction n with
  | zero => simp [gapS]
  | succ n ih =>
    rw [show n + 1 + k = (n + k) + 1 by ring, gapS_succ ζ c (n + k), ih, gapInv_add_period hζ c n,
      gapS_succ ζ c n]
    ring

theorem gapW_add_period {ζ : ℂ} {k : ℕ} (hζ : IsPrimitiveRoot ζ (2*k)) (c n : ℕ) :
    gapW ζ c (n + k) = gapW ζ c n + (k:ℝ) * gapS ζ c n + gapW ζ c k := by
  induction n with
  | zero => simp [gapW, gapS]
  | succ n ih =>
    rw [show n + 1 + k = (n + k) + 1 by ring, gapW_succ ζ c (n + k), ih, gapInv_add_period hζ c n,
      gapW_succ ζ c n, gapS_succ ζ c n]
    push_cast
    ring

/-- With every endpoint factor at least `m` in norm, each `g_j` is at most `1/m`. -/
theorem gapInv_le (ζ : ℂ) (c : ℕ) {m : ℝ} (hm : 0 < m) (hmj : ∀ j : ℕ, m ≤ ‖1 + ζ^(2*j+c)‖) (j : ℕ) :
    gapInv ζ c j ≤ 1 / m :=
  one_div_le_one_div_of_le hm (hmj j)

theorem gapS_le (ζ : ℂ) (c : ℕ) {m : ℝ} (hm : 0 < m) (hmj : ∀ j : ℕ, m ≤ ‖1 + ζ^(2*j+c)‖) (n : ℕ) :
    gapS ζ c n ≤ n / m := by
  induction n with
  | zero => simp [gapS]
  | succ n ih =>
    rw [gapS_succ]
    have h := gapInv_le ζ c hm hmj n
    push_cast
    calc gapS ζ c n + gapInv ζ c n ≤ n / m + 1 / m := add_le_add ih h
      _ = ((n:ℝ) + 1) / m := by ring

theorem gapW_le (ζ : ℂ) (c : ℕ) {m : ℝ} (hm : 0 < m) (hmj : ∀ j : ℕ, m ≤ ‖1 + ζ^(2*j+c)‖) (n : ℕ) :
    gapW ζ c n ≤ ((n:ℝ) * (n+1) / 2) / m := by
  induction n with
  | zero => simp [gapW]
  | succ n ih =>
    rw [gapW_succ]
    have h1 := gapInv_le ζ c hm hmj n
    have h2 : ((n:ℝ) + 1) * gapInv ζ c n ≤ ((n:ℝ) + 1) * (1 / m) :=
      mul_le_mul_of_nonneg_left h1 (by positivity)
    push_cast
    calc gapW ζ c n + ((n:ℝ) + 1) * gapInv ζ c n
        ≤ ((n:ℝ) * (n+1) / 2) / m + ((n:ℝ) + 1) * (1 / m) := add_le_add ih h2
      _ = (((n:ℝ) + 1) * ((n:ℝ) + 1 + 1) / 2) / m := by ring

/-- Radial rate of one term with the exact factor norms:
`‖T_n(tζ) - T_n(ζ)‖ ≤ 4(1-t) W_n ‖T_n(ζ)‖`. -/
theorem norm_watsonTerm_radial_rate_exact {ζ : ℂ} {k : ℕ} (hk : 0 < k) (hζ : IsPrimitiveRoot ζ (2*k))
    {c : ℕ} (hc : Odd (k+c)) (hc1 : 1 ≤ c) (hc2 : c ≤ 2)
    (t : ℝ) (ht : 0 < t) (ht' : t ≤ 1) (n : ℕ) :
    ‖watsonTerm c ((t:ℂ)*ζ) n - watsonTerm c ζ n‖ ≤
      4 * (1 - t) * gapW ζ c n * ‖watsonTerm c ζ n‖ := by
  have hpos : ∀ i : ℕ, 0 < ‖1 + ζ^(2*i+c)‖ :=
    fun i => norm_pos_iff.mpr (watson_factor_ne_zero hk hζ hc i)
  have hstep := fun i : ℕ =>
    watsonRatio_radial_step hk hζ hc hc1 hc2 (hpos i) t ht ht' i le_rfl
  have key := norm_sub_le_of_ratio_var (u := fun n => watsonTerm c ((t:ℂ)*ζ) n)
    (b := fun n => watsonTerm c ζ n)
    (f := fun n => (-((t:ℂ)*ζ))^(2*n+1) / (1 + ((t:ℂ)*ζ)^(2*n+c)))
    (g := fun n => (-ζ)^(2*n+1) / (1 + ζ^(2*n+c)))
    (e := fun i => ((i:ℝ) + 1) * (4 * (1 - t) / ‖1 + ζ^(2*i+c)‖))
    (fun n => watsonTerm_succ c _ n) (fun n => watsonTerm_succ c _ n) (by simp [watsonTerm])
    (fun n => (hstep n).1) (fun n => (hstep n).2) n
  have hsum : ∑ i ∈ range n, ((i:ℝ) + 1) * (4 * (1 - t) / ‖1 + ζ^(2*i+c)‖) =
      4 * (1 - t) * gapW ζ c n := by
    unfold gapW gapInv
    rw [Finset.mul_sum]
    exact Finset.sum_congr rfl (fun i _ => by ring)
  have key' : ‖watsonTerm c ((t:ℂ)*ζ) n - watsonTerm c ζ n‖ ≤
      (∑ i ∈ range n, ((i:ℝ) + 1) * (4 * (1 - t) / ‖1 + ζ^(2*i+c)‖)) * ‖watsonTerm c ζ n‖ := key
  rw [hsum] at key'
  exact key'

theorem summable_gapS_mul_norm_watsonTerm {ζ : ℂ} {k : ℕ} (hk : 0 < k) (hζ : IsPrimitiveRoot ζ (2*k))
    {c : ℕ} (hc : Odd (k+c)) {m : ℝ} (hm : 0 < m) (hmj : ∀ j : ℕ, m ≤ ‖1 + ζ^(2*j+c)‖) :
    Summable (fun n : ℕ => gapS ζ c n * ‖watsonTerm c ζ n‖) := by
  have h1 := summable_pow_mul_norm_watsonTerm hk hζ hc 1
  refine Summable.of_nonneg_of_le (fun n => mul_nonneg (gapS_nonneg ζ c n) (norm_nonneg _))
    (fun n => ?_) (h1.mul_left (1 / m))
  calc gapS ζ c n * ‖watsonTerm c ζ n‖ ≤ ((n:ℝ) / m) * ‖watsonTerm c ζ n‖ :=
        mul_le_mul_of_nonneg_right (gapS_le ζ c hm hmj n) (norm_nonneg _)
    _ = (1 / m) * ((n:ℝ)^1 * ‖watsonTerm c ζ n‖) := by ring

theorem summable_gapW_mul_norm_watsonTerm {ζ : ℂ} {k : ℕ} (hk : 0 < k) (hζ : IsPrimitiveRoot ζ (2*k))
    {c : ℕ} (hc : Odd (k+c)) {m : ℝ} (hm : 0 < m) (hmj : ∀ j : ℕ, m ≤ ‖1 + ζ^(2*j+c)‖) :
    Summable (fun n : ℕ => gapW ζ c n * ‖watsonTerm c ζ n‖) := by
  have h1 := summable_pow_mul_norm_watsonTerm hk hζ hc 1
  have h2 := summable_pow_mul_norm_watsonTerm hk hζ hc 2
  refine Summable.of_nonneg_of_le (fun n => mul_nonneg (gapW_nonneg ζ c n) (norm_nonneg _))
    (fun n => ?_) ((h2.add h1).mul_left (1 / (2 * m)))
  calc gapW ζ c n * ‖watsonTerm c ζ n‖ ≤ (((n:ℝ) * (n+1) / 2) / m) * ‖watsonTerm c ζ n‖ :=
        mul_le_mul_of_nonneg_right (gapW_le ζ c hm hmj n) (norm_nonneg _)
    _ = (1 / (2 * m)) * ((n:ℝ)^2 * ‖watsonTerm c ζ n‖ + (n:ℝ)^1 * ‖watsonTerm c ζ n‖) := by ring

/-- The exactly weighted endpoint sum is a finite sum over the first block. -/
theorem tsum_gapW_mul_norm_watsonTerm {ζ : ℂ} {k : ℕ} (hk : 0 < k) (hζ : IsPrimitiveRoot ζ (2*k))
    {c : ℕ} (hc : Odd (k+c)) {m : ℝ} (hm : 0 < m) (hmj : ∀ j : ℕ, m ≤ ‖1 + ζ^(2*j+c)‖) :
    ∑' n : ℕ, gapW ζ c n * ‖watsonTerm c ζ n‖ =
      2 * ∑ r ∈ range k, ‖watsonTerm c ζ r‖ *
        (gapW ζ c r + (k:ℝ) * gapS ζ c r + (k:ℝ) * gapS ζ c k + gapW ζ c k) := by
  set w : ℕ → ℝ := fun n => ‖watsonTerm c ζ n‖ with hw
  have hw2 : ∀ n, w (n + k) = w n / 2 := fun n => norm_watsonTerm_add_halfOrder hk hζ hc n
  have S0 : Summable w := by simpa using summable_pow_mul_norm_watsonTerm hk hζ hc 0
  have SG : Summable (fun n : ℕ => gapS ζ c n * w n) :=
    summable_gapS_mul_norm_watsonTerm hk hζ hc hm hmj
  have SW : Summable (fun n : ℕ => gapW ζ c n * w n) :=
    summable_gapW_mul_norm_watsonTerm hk hζ hc hm hmj
  have e0 : ∑' n, w n = 2 * ∑ r ∈ range k, w r := by
    have h := S0.sum_add_tsum_nat_add k
    simp_rw [hw2] at h
    rw [tsum_div_const] at h
    linarith
  have eG : ∑' n : ℕ, gapS ζ c n * w n =
      2 * ∑ r ∈ range k, gapS ζ c r * w r + gapS ζ c k * ∑' n, w n := by
    have h := SG.sum_add_tsum_nat_add k
    simp only [gapS_add_period hζ, hw2] at h
    have e : ∀ i : ℕ, (gapS ζ c i + gapS ζ c k) * (w i / 2) =
        (1/2) * (gapS ζ c i * w i) + (gapS ζ c k / 2) * w i := fun i => by ring
    simp_rw [e] at h
    rw [(SG.mul_left _).tsum_add (S0.mul_left _), tsum_mul_left, tsum_mul_left] at h
    linarith
  have eW : ∑' n : ℕ, gapW ζ c n * w n =
      2 * ∑ r ∈ range k, gapW ζ c r * w r + (k:ℝ) * ∑' n : ℕ, gapS ζ c n * w n +
        gapW ζ c k * ∑' n, w n := by
    have h := SW.sum_add_tsum_nat_add k
    simp only [gapW_add_period hζ, hw2] at h
    have e : ∀ i : ℕ, (gapW ζ c i + (k:ℝ) * gapS ζ c i + gapW ζ c k) * (w i / 2) =
        (1/2) * (gapW ζ c i * w i) + ((k:ℝ) / 2) * (gapS ζ c i * w i) + (gapW ζ c k / 2) * w i :=
      fun i => by ring
    simp_rw [e] at h
    rw [((SW.mul_left _).add (SG.mul_left _)).tsum_add (S0.mul_left _),
      (SW.mul_left _).tsum_add (SG.mul_left _), tsum_mul_left, tsum_mul_left, tsum_mul_left] at h
    linarith
  have hrhs : ∑ r ∈ range k, w r *
        (gapW ζ c r + (k:ℝ) * gapS ζ c r + (k:ℝ) * gapS ζ c k + gapW ζ c k) =
      ∑ r ∈ range k, gapW ζ c r * w r + (k:ℝ) * ∑ r ∈ range k, gapS ζ c r * w r +
        ((k:ℝ) * gapS ζ c k + gapW ζ c k) * ∑ r ∈ range k, w r := by
    rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl (fun r _ => by ring)
  show ∑' n : ℕ, gapW ζ c n * w n = 2 * ∑ r ∈ range k, w r *
    (gapW ζ c r + (k:ℝ) * gapS ζ c r + (k:ℝ) * gapS ζ c k + gapW ζ c k)
  rw [eW, eG, e0, hrhs]
  ring

/-- Series-level radial rate with the exact factor norms. -/
theorem norm_watsonTerm_tsum_radial_rate_exact {ζ : ℂ} {k : ℕ} (hk : 0 < k)
    (hζ : IsPrimitiveRoot ζ (2*k))
    {c : ℕ} (hc : Odd (k+c)) (hc1 : 1 ≤ c) (hc2 : c ≤ 2)
    {m : ℝ} (hm : 0 < m) (hmj : ∀ j : ℕ, m ≤ ‖1 + ζ^(2*j+c)‖)
    (t : ℝ) (ht : 0 < t) (ht' : t ≤ 1) :
    ‖∑' n : ℕ, watsonTerm c ((t:ℂ)*ζ) n - ∑' n : ℕ, watsonTerm c ζ n‖ ≤
      (4 * (1 - t)) * (2 * ∑ r ∈ range k, ‖watsonTerm c ζ r‖ *
        (gapW ζ c r + (k:ℝ) * gapS ζ c r + (k:ℝ) * gapS ζ c k + gapW ζ c k)) := by
  have hsZ : Summable (fun n => watsonTerm c ζ n) := (summable_norm_watsonTerm hk hζ hc).of_norm
  have hsT : Summable (fun n => watsonTerm c ((t:ℂ)*ζ) n) :=
    Summable.of_norm_bounded (summable_norm_watsonTerm hk hζ hc)
      (fun n => norm_watsonTerm_radial_le hk hζ hc hc2 t ht ht' n)
  rw [← hsT.tsum_sub hsZ]
  have hw := summable_gapW_mul_norm_watsonTerm hk hζ hc hm hmj
  have hg := (hw.mul_left (4 * (1 - t))).hasSum
  rw [tsum_mul_left, tsum_gapW_mul_norm_watsonTerm hk hζ hc hm hmj] at hg
  refine tsum_of_norm_bounded hg (fun n => ?_)
  have h := norm_watsonTerm_radial_rate_exact hk hζ hc hc1 hc2 t ht ht' n
  rw [mul_assoc] at h
  exact h

/-- The exact-norm constant of the order-34 radial rate:
`8 ∑_{r<17} ‖T_r(ζ)‖ (W_r + 17 S_r + 17 S_17 + W_17)`, with `S` and `W` the partial sums of the reciprocal
endpoint factor norms `1/‖1+ζ^(2s+2)‖` and of `(s+1)` times them. -/
def phiRateConstantExact (ζ : ℂ) : ℝ :=
  8 * ∑ r ∈ range 17, ‖watsonPhiTerm ζ r‖ *
    (gapW ζ 2 r + 17 * gapS ζ 2 r + 17 * gapS ζ 2 17 + gapW ζ 2 17)

/-- At every primitive 34th root, `φ(-q)` approaches its endpoint value at the rate `1 - t` with the
constant `phiRateConstantExact ζ`, which keeps the norm of every endpoint factor. -/
theorem watsonPhi_radial_rate_exact (ζ : ℂ) (hζ : IsPrimitiveRoot ζ 34)
    (t : ℝ) (ht : 0 < t) (ht' : t ≤ 1) :
    ‖watsonPhi ((t:ℂ)*ζ) - watsonPhi ζ‖ ≤ phiRateConstantExact ζ * (1 - t) := by
  have hm := endpointGap34_pos ζ hζ
  have h := norm_watsonTerm_tsum_radial_rate_exact (k := 17) (by decide) hζ (c := 2) (by decide)
    (by decide) (by decide) hm (endpointGap34_le ζ hζ) t ht ht'
  have e : phiRateConstantExact ζ * (1 - t) = (4 * (1 - t)) * (2 * ∑ r ∈ range 17,
      ‖watsonTerm 2 ζ r‖ * (gapW ζ 2 r + ((17:ℕ):ℝ) * gapS ζ 2 r + ((17:ℕ):ℝ) * gapS ζ 2 17 +
        gapW ζ 2 17)) := by
    unfold phiRateConstantExact
    norm_num [watsonPhiTerm, watsonTerm]
    ring
  rw [e]
  exact h

/-- The exact-norm constant is never larger than `phiRateConstant`. -/
theorem phiRateConstantExact_le (ζ : ℂ) (hζ : IsPrimitiveRoot ζ 34) :
    phiRateConstantExact ζ ≤ phiRateConstant ζ := by
  have hm := endpointGap34_pos ζ hζ
  have hmj := endpointGap34_le ζ hζ
  unfold phiRateConstantExact phiRateConstant
  rw [Finset.mul_sum, Finset.mul_sum]
  refine Finset.sum_le_sum (fun r _ => ?_)
  have ha : 0 ≤ ‖watsonPhiTerm ζ r‖ := norm_nonneg _
  have h1 := (le_div_iff₀ hm).mp (gapW_le ζ 2 hm hmj r)
  have h2 := (le_div_iff₀ hm).mp (gapS_le ζ 2 hm hmj r)
  have h3 := (le_div_iff₀ hm).mp (gapW_le ζ 2 hm hmj 17)
  have h4 := (le_div_iff₀ hm).mp (gapS_le ζ 2 hm hmj 17)
  push_cast at h3 h4
  have hX : (gapW ζ 2 r + 17 * gapS ζ 2 r + 17 * gapS ζ 2 17 + gapW ζ 2 17) * endpointGap34 ζ ≤
      ((r:ℝ)^2 + 35 * r + 884) / 2 := by
    nlinarith [h1, h2, h3, h4]
  have h5 := mul_le_mul_of_nonneg_left hX ha
  rw [div_mul_eq_mul_div, le_div_iff₀ hm]
  nlinarith [h5]

open KElimination.QuantumRadial in
/-- Radial rate of the compensated sum at every primitive 34th root, with the constant
`2 * phiRateConstantExact ζ`. -/
theorem radialF_add_radialB_rate_order34_exact (ζ : ℂ) (hζ : IsPrimitiveRoot ζ 34)
    (t : ℝ) (ht : 0 < t) (ht' : t < 1) :
    ‖radialF ((t : ℂ) * ζ) + radialB ((t : ℂ) * ζ) - boundaryValue 17 ζ‖ ≤
      2 * phiRateConstantExact ζ * (1 - t) := by
  have hq : ‖(t : ℂ) * ζ‖ < 1 := by
    simpa [norm_mul, hζ.norm'_eq_one (by decide), abs_of_pos ht] using ht'
  rw [watson_compensated_identity _ hq, ← two_mul_watsonPhi_eq_boundaryValue34 ζ hζ,
    ← mul_sub, norm_mul]
  have h := watsonPhi_radial_rate_exact ζ hζ t ht ht'.le
  have h2 : ‖(2 : ℂ)‖ = 2 := by simp
  rw [h2]
  nlinarith [h]

end MockThetaAnalytic
