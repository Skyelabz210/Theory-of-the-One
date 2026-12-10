import ShadowDirichlet
import Mathlib.NumberTheory.LSeries.MellinEqDirichlet

noncomputable section

namespace MockThetaAnalytic.ShadowMellin

open Complex MeasureTheory Set
open KElimination.MockThetaShadow KElimination.ShadowConvergence
open ShadowDirichlet

/-- Restrict the actual differential shadow and its zero projection to the imaginary ray. -/
def ray (t : ℝ) : ℂ := xiHalf mockCompletion ((t : ℂ)*I)
def zeroRay (t : ℝ) : ℂ := xiHalf (project11 0 mockCompletion) ((t : ℂ)*I)

def rate : ℝ := 2 * Real.pi

private lemma rate_pos : 0 < rate := by unfold rate; positivity

/-- Physical exponential decay at positive Fourier degree d and height t. -/
def mode (d : ℕ) (t : ℝ) : ℂ := (Real.exp (-(rate*d)*t) : ℂ)

private lemma nome_mode (d : ℕ) (t : ℝ) : integerNome ((t : ℂ)*I) ^ d = mode d t := by
  rw [integerNome, ← Complex.exp_nat_mul, mode, Complex.ofReal_exp]
  congr 1
  push_cast
  unfold rate
  push_cast
  ring_nf
  simp [I_sq]

private lemma coeff_off {d : ℕ} (hd : d ∉ Set.range (fun n : ℕ => n*n)) : coeff d = 0 := by
  have hz : shadowCoeff d = 0 := by
    by_contra h
    obtain ⟨m, he, _⟩ := (shadowCoeff_ne_zero_iff d).mp h
    exact hd ⟨m,he.symm⟩
  simp [coeff, hz]

private lemma root_mode (t : ℝ) (n : ℕ) :
    coeff (n*n) * mode (n*n) t = 4 * shadowTerm (integerNome ((t : ℂ)*I)) n := by
  rw [← nome_mode, coeff, shadowCoeff_square, shadowTerm, pow_two]
  ring

theorem ray_expansion {t : ℝ} (ht : 0 < t) :
    HasSum (fun d => coeff d * mode d t) (ray t) := by
  have hi : 0 < ((t : ℂ)*I).im := by simpa
  have inj : Function.Injective (fun n : ℕ => n*n) := fun _ _ h => Nat.mul_self_inj.mp h
  apply inj.hasSum_iff (fun d hd => by simp [coeff_off hd]) |>.mp
  rw [ray, xiHalf_mockCompletion _ hi]
  exact ((shadowTerm_summable _ (norm_integerNome_lt_one _ hi)).hasSum.mul_left 4).congr_fun
    (root_mode t)

theorem zero_expansion {t : ℝ} (ht : 0 < t) :
    HasSum (fun d => zeroCoeff d * mode d t) (zeroRay t) := by
  have hi : 0 < ((t : ℂ)*I).im := by simpa
  have inj : Function.Injective (fun n : ℕ => n*n) := fun _ _ h => Nat.mul_self_inj.mp h
  apply inj.hasSum_iff (fun d hd => by simp [zeroCoeff, coeff_off hd]) |>.mp
  have h := xiHalf_project11_mockCompletion 0 ((t : ℂ)*I) hi
  change zeroRay t = 4 * shadowDegreeBin 0 (integerNome ((t : ℂ)*I)) at h
  rw [h]
  apply ((shadowDegreeBin_summable 0 _ (norm_integerNome_lt_one _ hi)).hasSum.mul_left 4).congr_fun
  intro n
  have he : degreeClass n = 0 ↔ 11 ∣ n*n :=
    (ShadowDirichlet.degree_zero n).trans (HM02.five_selections n).1.symm
  change zeroCoeff (n*n) * mode (n*n) t = 4 * (if degreeClass n = 0 then _ else 0)
  by_cases hd : 11 ∣ n*n <;> simp [zeroCoeff, he, hd, root_mode]

private theorem coeff_zero : coeff 0 = 0 := by
  simpa using ShadowDirichlet.coeff_square 0

private lemma mass_summable {a : ℕ → ℂ} {s v : ℂ} (ha : a 0 = 0)
    (hD : LSeriesHasSum a s v) : Summable (fun d : ℕ => ‖a d‖ / (rate * d)^s.re) := by
  apply ((hD.summable.norm).mul_left (1/rate^s.re)).congr
  intro d
  rw [LSeries.norm_term_eq, Real.mul_rpow rate_pos.le (Nat.cast_nonneg d)]
  by_cases hd : d = 0
  · simp [hd, ha]
  · simp only [if_neg hd]
    ring

/-- The unnormalized exponential Mellin transfer with the actual scale 2π. -/
private lemma transfer {a : ℕ → ℂ} {F : ℝ → ℂ} {s v : ℂ} (ha : a 0 = 0)
    (hs : 0 < s.re) (hf : ∀ t, 0 < t → HasSum (fun d => a d * mode d t) (F t))
    (hD : LSeriesHasSum a s v) :
    mellin F s = (Gamma s / (rate : ℂ)^s) * v := by
  have h0 : s ≠ 0 := fun h => by simp [h] at hs
  have hb := mass_summable ha hD
  have hM := hasSum_mellin (a := a) (p := fun d : ℕ => rate*d)
    (fun d => by by_cases hd : d = 0
                 · exact Or.inl (hd ▸ ha)
                 · exact Or.inr (mul_pos rate_pos (Nat.cast_pos.mpr (Nat.pos_of_ne_zero hd))))
    hs hf hb
  apply hM.unique
  apply (hD.mul_left (Gamma s / (rate : ℂ)^s)).congr_fun
  intro d
  rw [LSeries.term_of_ne_zero' h0, Complex.ofReal_mul,
    Complex.mul_cpow_ofReal_nonneg rate_pos.le (Nat.cast_nonneg d)]
  push_cast
  ring

/-- The normalized Mellin functional on the integer nome. -/
def normalized (F : ℝ → ℂ) (s : ℂ) : ℂ :=
  (rate : ℂ)^s / Gamma s * mellin F s

private lemma normalized_transfer {a : ℕ → ℂ} {F : ℝ → ℂ} {s v : ℂ} (ha : a 0 = 0)
    (hs : 0 < s.re) (hf : ∀ t, 0 < t → HasSum (fun d => a d * mode d t) (F t))
    (hD : LSeriesHasSum a s v) : normalized F s = v := by
  rw [normalized, transfer ha hs hf hD]
  have hg := Gamma_ne_zero_of_re_pos hs
  have hr : (rate : ℂ)^s ≠ 0 := Complex.cpow_ne_zero_iff.mpr (Or.inl (Complex.ofReal_ne_zero.mpr rate_pos.ne'))
  field_simp

theorem three_mellin (s : ℂ) (hs : 1 < s.re) :
    let D := 4 * LSeries (fun n : ℕ => (levelSix (n : ZMod 6) : ℂ)) (2*s-1)
    normalized ray s = D ∧
    normalized zeroRay s = -((11:ℂ)^(1-2*s))*D ∧
    normalized (fun t => ray t - zeroRay t) s = (1+(11:ℂ)^(1-2*s))*D := by
  obtain ⟨h, h0, hc⟩ := three_series s hs
  have hs' : 0 < s.re := by linarith
  refine ⟨normalized_transfer coeff_zero hs' (fun _ ht => ray_expansion ht) h,
    normalized_transfer (by simp [zeroCoeff, coeff_zero]) hs' (fun _ ht => zero_expansion ht) h0, ?_⟩
  simp only [degree_twist] at hc
  apply normalized_transfer (a := fun d => coeff d - zeroCoeff d) (by simp [zeroCoeff]) hs' _ hc
  intro t ht
  exact ((ray_expansion ht).sub (zero_expansion ht)).congr_fun (fun n => sub_mul _ _ _)

/-- Absolute integrability of the weighted expansion on the entire positive ray. -/
private lemma convergent {a : ℕ → ℂ} {F : ℝ → ℂ} {s v : ℂ} (ha : a 0 = 0)
    (hs : 0 < s.re) (hf : ∀ t, 0 < t → HasSum (fun d => a d * mode d t) (F t))
    (hD : LSeriesHasSum a s v) : MellinConvergent F s := by
  let G (d : ℕ) (t : ℝ) : ℂ := (t : ℂ)^(s-1) * (a d * mode d t)
  let μ := volume.restrict (Ioi (0:ℝ))
  have gi (d : ℕ) : Integrable (G d) μ := by
    rcases eq_or_ne d 0 with rfl | hd
    · simp [G, ha]
    have hp : 0 < rate*d := mul_pos rate_pos (Nat.cast_pos.mpr (Nat.pos_of_ne_zero hd))
    have base := Complex.GammaIntegral_convergent hs
    rw [← mul_zero (rate*d), ← integrableOn_Ioi_comp_mul_left_iff _ _ hp] at base
    have ht := (base.const_mul (1 / ((rate*d : ℝ) : ℂ)^(s-1))).const_mul (a d)
    refine IntegrableOn.congr_fun ht (fun t (ht : 0 < t) => ?_) measurableSet_Ioi
    dsimp [G, mode]
    rw [Complex.ofReal_mul (rate*d) t, Complex.mul_cpow_ofReal_nonneg hp.le ht.le]
    have hn : (((rate*d : ℝ) : ℂ)^(s-1)) ≠ 0 :=
      Complex.cpow_ne_zero_iff.mpr (Or.inl (Complex.ofReal_ne_zero.mpr hp.ne'))
    rw [← neg_mul]
    field_simp [hn]
  have gm (d : ℕ) : (∫ t, ‖G d t‖ ∂μ) =
      ‖a d‖ * ((1/(rate*d))^s.re * Real.Gamma s.re) := by
    rcases eq_or_ne d 0 with rfl | hd
    · simp [G,ha]
    have hp : 0 < rate*d := mul_pos rate_pos (Nat.cast_pos.mpr (Nat.pos_of_ne_zero hd))
    rw [← Real.integral_rpow_mul_exp_neg_mul_Ioi hs hp, ← integral_const_mul]
    apply setIntegral_congr_fun measurableSet_Ioi
    intro t ht
    simp only [G, mode, norm_mul, Complex.norm_cpow_eq_rpow_re_of_pos ht,
      Complex.sub_re, Complex.one_re, Complex.norm_real, Real.norm_eq_abs,
      Real.abs_exp, neg_mul]
    ring
  have hmass : Summable (fun d => ∫ t, ‖G d t‖ ∂μ) := by
    apply ((mass_summable ha hD).mul_right (Real.Gamma s.re)).congr
    intro d
    rw [gm, one_div, Real.inv_rpow (mul_nonneg rate_pos.le (Nat.cast_nonneg d))]
    ring
  have hpt : ∀ᵐ t ∂μ, HasSum (fun d => G d t) ((t : ℂ)^(s-1)*F t) := by
    filter_upwards [ae_restrict_mem (μ := volume) measurableSet_Ioi] with t ht
    exact (hf t ht).mul_left _
  change Integrable (fun t : ℝ => (t : ℂ)^(s-1)*F t) μ
  refine ⟨aestronglyMeasurable_of_tendsto_ae (Filter.atTop : Filter (Finset ℕ))
    (fun S => (integrable_finset_sum S (fun d _ => gi d)).1) hpt, ?_⟩
  change (∫⁻ t, ‖(t : ℂ)^(s-1)*F t‖ₑ ∂μ) < ⊤
  calc
    _ ≤ ∫⁻ t, ∑' d, ‖G d t‖ₑ ∂μ := lintegral_mono_ae (hpt.mono (fun t ht =>
      ht.enorm_le_of_bounded ENNReal.summable.hasSum (fun _ => le_rfl)))
    _ = ∑' d, ∫⁻ t, ‖G d t‖ₑ ∂μ := lintegral_tsum (fun d => (gi d).1.enorm)
    _ < ⊤ := by
      simp_rw [← ofReal_integral_norm_eq_lintegral_enorm (gi _)]
      exact hmass.tsum_ofReal_ne_top.lt_top

theorem three_convergent (s : ℂ) (hs : 1 < s.re) :
    MellinConvergent ray s ∧ MellinConvergent zeroRay s ∧
      MellinConvergent (fun t => ray t - zeroRay t) s := by
  have h := full_hasSum s hs
  have h0 := zero_hasSum s hs
  have h₁ := convergent coeff_zero (by linarith : 0 < s.re) (fun _ ht => ray_expansion ht) h
  have h₂ := convergent (by simp [zeroCoeff, coeff_zero]) (by linarith : 0 < s.re)
    (fun _ ht => zero_expansion ht) h0
  exact ⟨h₁,h₂,(hasMellin_sub h₁ h₂).1⟩

/-- Each actual ray integral is absolutely convergent and equals the stated
unnormalized Mellin value. The scale corresponds to Q = exp(2πiz). -/
theorem three_hasMellin (s : ℂ) (hs : 1 < s.re) :
    let D := 4 * LSeries (fun n : ℕ => (levelSix (n : ZMod 6) : ℂ)) (2*s-1)
    let C := Gamma s / (rate : ℂ)^s
    HasMellin ray s (C*D) ∧
    HasMellin zeroRay s (C*(-((11:ℂ)^(1-2*s))*D)) ∧
    HasMellin (fun t => ray t - zeroRay t) s (C*((1+(11:ℂ)^(1-2*s))*D)) := by
  obtain ⟨e, e₀, ec⟩ := three_mellin s hs
  obtain ⟨h, h₀, hc⟩ := three_convergent s hs
  have undo (F : ℝ → ℂ) : mellin F s = (Gamma s / (rate : ℂ)^s) * normalized F s := by
    have hg := Gamma_ne_zero_of_re_pos (by linarith : 0 < s.re)
    have hr : (rate : ℂ)^s ≠ 0 := Complex.cpow_ne_zero_iff.mpr (Or.inl (Complex.ofReal_ne_zero.mpr rate_pos.ne'))
    rw [normalized]
    field_simp
  exact ⟨⟨h, by rw [undo, e]⟩, ⟨h₀, by rw [undo, e₀]⟩, ⟨hc, by rw [undo, ec]⟩⟩

end MockThetaAnalytic.ShadowMellin
