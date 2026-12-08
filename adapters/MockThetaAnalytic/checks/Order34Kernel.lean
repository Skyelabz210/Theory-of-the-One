import checks.Order34SharpPrefix
import ShadowPeriod
import Mathlib.Analysis.SpecialFunctions.Gamma.Basic

noncomputable section
namespace MockThetaAnalytic
open Complex MeasureTheory Set Filter
open scoped Topology

/-- Right-side cusp value, obtained by rotating the upper branch. -/
def cuspConstant (d : ℝ) : ℂ := (d:ℂ) ^ ((-(1/2):ℝ):ℂ)
def kernelSlope (d : ℝ) : ℝ := 1/2 * d ^ (-(3/2):ℝ)

theorem kernel_sub_constant_le {s x t : ℝ} (hx : s < x) (ht : 0 < t) :
    ‖fktyVerticalKernel s x t - cuspConstant (x-s)‖ ≤ kernelSlope (x-s) * t := by
  let d := x-s
  let p : ℝ := -(1/2)
  let F (z : ℂ) := z ^ (p:ℂ)
  have hd : 0 < d := sub_pos.mpr hx
  have hD (z : ℂ) (hz : d ≤ z.re) :
      HasDerivAt F ((p:ℂ) * z ^ ((p:ℂ)-1)) z :=
    (Complex.hasStrictDerivAt_cpow_const (mem_slitPlane_iff.mpr (Or.inl (hd.trans_le hz)))).hasDerivAt
  have hB (z : ℂ) (hz : d ≤ z.re) : ‖deriv F z‖ ≤ kernelSlope d := by
    rw [(hD z hz).deriv,norm_mul, show (p:ℂ)-1 = ((-(3/2):ℝ):ℂ) by dsimp [p]; push_cast; ring,
        norm_cpow_real]
    have hp : ‖(p:ℂ)‖ = 1/2 := by norm_num [p]
    rw [hp]
    exact mul_le_mul_of_nonneg_left (Real.rpow_le_rpow_of_nonpos hd
      (hz.trans (re_le_norm z)) (by norm_num)) (by norm_num)
  have he := (convex_halfSpace_ge (𝕜 := ℝ) (f := Complex.re) (.mk Complex.add_re Complex.smul_re) d).norm_image_sub_le_of_norm_deriv_le
    (fun z hz => (hD z hz).differentiableAt) hB
    (x := (d:ℂ)) (y := (d:ℂ)-(t:ℂ)*I) (by change d ≤ (d:ℂ).re; simp) (by change d ≤ ((d:ℂ)-(t:ℂ)*I).re; simp)
  rw [fktyVerticalKernel_eq_rotated _ _ _ ht]
  have heq : (x:ℂ)-((s:ℂ)+(t:ℂ)*I) = (d:ℂ)-(t:ℂ)*I := by dsimp [d]; push_cast; ring
  rw [heq]
  simpa [F,p,d,cuspConstant,sub_sub_cancel_left,norm_mul,Real.norm_eq_abs,abs_of_pos ht] using he

theorem mode_kernel_remainder {s x rate : ℝ} (hx : s < x) (hrate : 0 < rate) :
    (∫ t in Ioi (0:ℝ), ‖(fktyVerticalKernel s x t - cuspConstant (x-s)) *
        (Real.exp (-(rate*t)) : ℂ)‖) ≤ kernelSlope (x-s) / rate^2 := by
  let E (t : ℝ) := Real.exp (-(rate*t))
  have hE : IntegrableOn E (Ioi 0) := by
    simpa [E,neg_mul] using integrableOn_exp_mul_Ioi (neg_lt_zero.mpr hrate) 0
  have hi := (integrableOn_fktyVerticalKernel_mul s x hx.ne _ hE.ofReal).sub
    (hE.ofReal.const_mul (cuspConstant (x-s)))
  have hi' : IntegrableOn (fun t => (fktyVerticalKernel s x t - cuspConstant (x-s)) * (E t:ℂ)) (Ioi 0) := by
    simpa [sub_mul,Pi.sub_def] using hi
  have val : (∫ t in Ioi (0:ℝ), t * E t) = 1/rate^2 := by
    convert Real.integral_rpow_mul_exp_neg_mul_Ioi (a := 2) (by norm_num) hrate using 1 <;>
      norm_num [E,Real.Gamma_add_one,Real.Gamma_one,one_div, inv_pow]
  have hm : IntegrableOn (fun t => t * E t) (Ioi 0) := by
    by_contra h; rw [integral_undef h] at val; exact (by positivity : 0 < 1/rate^2).ne' val.symm
  calc
    _ ≤ ∫ t in Ioi (0:ℝ), kernelSlope (x-s) * (t * E t) := by
      apply integral_mono_ae hi'.norm (hm.const_mul _)
      filter_upwards [ae_restrict_mem (μ := volume) measurableSet_Ioi] with t ht
      change 0 < t at ht
      rw [norm_mul,Complex.norm_real,Real.norm_eq_abs,abs_of_pos (Real.exp_pos _),← mul_assoc]
      exact mul_le_mul_of_nonneg_right (kernel_sub_constant_le hx ht) (Real.exp_pos _).le
    _ = _ := by rw [integral_const_mul,val]; ring

/-- Integrated residual for one bilateral cusp mode, including its signed phase. -/
def residual (s x a : ℝ) (m : ℕ) : ℂ :=
  2 * fktyCuspPhase m * (m:ℂ) * ∫ t in Ioi (0:ℝ),
    (fktyVerticalKernel s x t - cuspConstant (x-s)) * (Real.exp (-(a*(m:ℝ)^2*t)):ℂ)

theorem norm_residual_le {s x a : ℝ} (hx : s < x) (ha : 0 < a) {m : ℕ} (hm : 0 < m) :
    ‖residual s x a m‖ ≤ (2 * kernelSlope (x-s) / a^2) * (1/(m:ℝ)^3) := by
  have hmr : 0 < (m:ℝ) := by exact_mod_cast hm
  have h := (norm_integral_le_integral_norm _).trans
    (mode_kernel_remainder hx (mul_pos ha (sq_pos_of_pos hmr)))
  rw [residual,norm_mul,norm_mul,norm_mul]
  norm_num only [Complex.norm_ofNat, Complex.norm_natCast]
  calc
    _ ≤ 2 * 1 * (m:ℝ) * (kernelSlope (x-s)/(a*(m:ℝ)^2)^2) := by
      gcongr
      exact norm_fktyCuspPhase_le_one m
    _ = _ := by field_simp

/-- Exact finite comparison with the telescoping inverse-square differences. -/
theorem cube_tail (N n : ℕ) (hN : 0 < N) :
    ∑ j ∈ Finset.range n, 1/((N:ℝ)+j+1)^3 ≤
      1/(2*(N:ℝ)^2) - 1/(2*((N:ℝ)+n)^2) := by
  have h : 0 < (N:ℝ) := by exact_mod_cast hN
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ]
    push_cast
    have hpos : 0 < (N:ℝ)+n := by positivity
    have hd : 1/((N:ℝ)+n+1)^3 ≤ 1/(2*((N:ℝ)+n)^2) - 1/(2*((N:ℝ)+n+1)^2) := by
      field_simp
      nlinarith [sq_nonneg ((N:ℝ)+n)]
    rw [← add_assoc]; linarith

private theorem residual_bound_from {s x a : ℝ} (hx : s < x) (ha : 0 < a) (M n : ℕ) (hM : 0 < M) :
    ‖∑ j ∈ Finset.range n, residual s x a (M+1+j)‖ ≤ kernelSlope (x-s)/(a^2*(M:ℝ)^2) := by
  let C := 2*kernelSlope (x-s)/a^2
  have hC : 0 ≤ C := by dsimp [C,kernelSlope]; positivity [sub_pos.mpr hx]
  calc
    _ ≤ ∑ j ∈ Finset.range n, ‖residual s x a (M+1+j)‖ := norm_sum_le _ _
    _ ≤ ∑ j ∈ Finset.range n, C * (1/((M:ℝ)+j+1)^3) := by
      apply Finset.sum_le_sum
      intro j _
      convert norm_residual_le hx ha (m := M+1+j) (by omega) using 1
      dsimp [C]; push_cast; ring
    _ = C * ∑ j ∈ Finset.range n, 1/((M:ℝ)+j+1)^3 := (Finset.mul_sum ..).symm
    _ ≤ C * (1/(2*(M:ℝ)^2)) := by
      apply mul_le_mul_of_nonneg_left _ hC
      have hh := cube_tail M n hM
      linarith [show 0 ≤ 1/(2*((M:ℝ)+n)^2) by positivity]
    _ = _ := by dsimp [C]; ring

theorem finite_residual_bound {s x a : ℝ} (hx : s < x) (ha : 0 < a) (n : ℕ) :
    ‖∑ j ∈ Finset.range n, residual s x a (321+j)‖ ≤ kernelSlope (x-s)/(a^2*320^2) :=
  residual_bound_from hx ha 320 n (by decide)

private theorem tail_constants_le (M B : ℝ) (hM : 0 < M) (hB : 0 ≤ B) :
    (2*B/(ShadowPeriod.gaussianRate * Real.sqrt (5/408) * (M+1)) +
      kernelSlope (5/408)/(ShadowPeriod.gaussianRate^2*M^2)) / Real.sqrt 12 ≤
    (2*B/((261/1000)*(11/100)*(M+1)) +
      (1/(2*(5/408)*(11/100)))/((261/1000)^2*M^2)) /(346/100) := by
  let d : ℝ := 5/408
  have hd : 0 < d := by norm_num [d]
  have hr : (261/1000:ℝ) ≤ ShadowPeriod.gaussianRate := by
    unfold ShadowPeriod.gaussianRate; linarith [Real.pi_gt_d2]
  have hs : (11/100:ℝ) ≤ Real.sqrt d := by
    apply Real.le_sqrt_of_sq_le; norm_num [d]
  have hv : (346/100:ℝ) ≤ Real.sqrt 12 := by
    apply Real.le_sqrt_of_sq_le; norm_num
  have slope : kernelSlope d = 1/(2*d*Real.sqrt d) := by
    rw [kernelSlope,Real.rpow_neg hd.le,show (3/2:ℝ) = 1+1/2 by norm_num,
      Real.rpow_add hd, Real.rpow_one, ← Real.sqrt_eq_rpow]; ring
  change (2*B/(ShadowPeriod.gaussianRate * Real.sqrt d * (M+1)) +
      kernelSlope d/(ShadowPeriod.gaussianRate^2*M^2)) / Real.sqrt 12 ≤ _
  rw [slope]
  dsimp only [d] at *
  gcongr

theorem order34_tail_constants :
    (2*12/(ShadowPeriod.gaussianRate * Real.sqrt (5/408) * 321) +
      kernelSlope (5/408)/(ShadowPeriod.gaussianRate^2*320^2)) / Real.sqrt 12 < 4/5 := by
  rw [← show (320 : ℝ) + 1 = 321 by norm_num]
  exact (tail_constants_le 320 12 (by norm_num) (by norm_num)).trans_lt (by norm_num)

open ShadowPeriod ShadowReadings KElimination.MockTheta

private def kernelMode (s x a : ℝ) (m : ℕ) : ℂ :=
  ∫ t in Ioi (0:ℝ), fktyVerticalKernel s x t *
    (2 * fktyCuspPhase m * (gaussianMode a m t : ℂ))

private theorem recovered_eq_modes (D : ℕ) :
    recoveredPeriod (observe D mockCoeff) (fun _ => 1) (-1/34) =
    ∑ m ∈ Finset.range (modeCount D), kernelMode (-1/24) (-1/34) gaussianRate m := by
  have ha : 0 < gaussianRate := by unfold gaussianRate; positivity
  unfold recoveredPeriod
  change (∫ t in Ioi (0:ℝ), fktyVerticalKernel (-1/24) (-1/34) t * _) = _
  unfold kernelMode
  rw [← integral_finset_sum]
  · apply setIntegral_congr_fun measurableSet_Ioi
    intro t _
    dsimp only
    rw [recoveredTheta, recoveredThetaUpTo_ray _ _ _ _ le_rfl]
    simp only [one_mul, Finset.mul_sum]
    apply Finset.sum_congr rfl; intro m _; ring
  · intro m _
    apply integrableOn_fktyVerticalKernel_mul _ _ (by norm_num)
    exact (integrableOn_gaussianMode _ ha m).ofReal.const_mul _

private theorem kernelMode_split {s x a : ℝ} (hx : s < x) (ha : 0 < a) {m : ℕ} (hm : 0 < m) :
    kernelMode s x a m = (2*cuspConstant (x-s)/(a:ℂ)) * ((1/(m:ℝ)) • fktyCuspPhase m) +
      residual s x a m := by
  let rate := a*(m:ℝ)^2
  let E (t : ℝ) := Real.exp (-(rate*t))
  have hmr : 0 < (m:ℝ) := by exact_mod_cast hm
  have hr : 0 < rate := mul_pos ha (sq_pos_of_pos hmr)
  have hE : IntegrableOn E (Ioi 0) := by simpa [E,neg_mul] using integrableOn_exp_mul_Ioi (neg_lt_zero.mpr hr) 0
  have val : (∫ t in Ioi (0:ℝ), (E t:ℂ)) = (1/(rate:ℂ)) := by
    rw [integral_complex_ofReal (f := E)]
    simp only [E,← neg_mul, integral_exp_mul_Ioi (neg_lt_zero.mpr hr)]
    push_cast; simp
  let K := fktyVerticalKernel s x
  let C := cuspConstant (x-s)
  let A := 2*fktyCuspPhase m*(m:ℂ)
  have he : kernelMode s x a m = A*∫ t in Ioi (0:ℝ), K t*(E t:ℂ) := by
    rw [← integral_const_mul]
    apply setIntegral_congr_fun measurableSet_Ioi; intro t _
    simp only [K,E,rate,A,gaussianMode,ofReal_mul,Complex.ofReal_natCast,neg_mul]; ring
  have hi := integrableOn_fktyVerticalKernel_mul s x hx.ne _ hE.ofReal
  have hj := hE.ofReal.const_mul C
  have hs : (∫ t in Ioi (0:ℝ), (K t-C)*(E t:ℂ)) =
      (∫ t in Ioi (0:ℝ), K t*(E t:ℂ)) - C*(1/(rate:ℂ)) := by
    simp only [sub_mul]
    calc
      _ = _ - (∫ t in Ioi (0:ℝ), C*(E t:ℂ)) := integral_sub hi hj
      _ = _ := by rw [integral_const_mul,val]; rfl
  rw [he]
  change _ = _ + A*(∫ t in Ioi (0:ℝ), (K t-C)*(E t:ℂ))
  rw [hs,Complex.real_smul]
  dsimp [A,C,rate]
  push_cast
  field_simp [ha.ne',show (m:ℂ) ≠ 0 by exact_mod_cast hm.ne']
  ring

private def periodAllowance (M : ℕ) (B : ℝ) : ℝ :=
  2*B/(gaussianRate * Real.sqrt (5/408) * ((M:ℝ)+1)) +
      kernelSlope (5/408)/(gaussianRate^2*(M:ℝ)^2)

private theorem finite_mode_tail (M : ℕ) (hM : 0 < M) (B : ℝ)
    (hprefix : ∀ n, ‖∑ j ∈ Finset.range n, fktyCuspPhase (M+1+j)‖ ≤ B) (n : ℕ) :
    ‖∑ j ∈ Finset.range n, kernelMode (-1/24) (-1/34) gaussianRate (M+1+j)‖ ≤ periodAllowance M B := by
  let a := gaussianRate
  let d : ℝ := 5/408
  have hd : 0 < d := by norm_num [d]
  have ha : 0 < a := by dsimp [a,gaussianRate]; positivity
  have sep : (-1/34:ℝ) - (-1/24) = d := by norm_num [d]
  let f (j : ℕ) : ℝ := 1/((M:ℝ)+1+(j:ℝ))
  have hm : Antitone f := fun i j hij => by
    dsimp [f]; apply one_div_le_one_div_of_le (by positivity)
    have hh : (i:ℝ) ≤ j := by exact_mod_cast hij
    linarith
  have hab := finite_abel_prefix (z := fun j => fktyCuspPhase (M+1+j)) hprefix f hm
    (fun _ => by dsimp [f]; positivity) n
  have hs (j : ℕ) : kernelMode (-1/24) (-1/34) a (M+1+j) =
      (2*cuspConstant d/(a:ℂ))*(f j • fktyCuspPhase (M+1+j)) + residual (-1/24) (-1/34) a (M+1+j) := by
    rw [kernelMode_split (by norm_num) ha (by omega),sep]; simp [f, Nat.cast_add]
  change ‖∑ j ∈ Finset.range n, kernelMode _ _ a _‖ ≤ _
  simp_rw [hs]
  rw [Finset.sum_add_distrib,← Finset.mul_sum]
  have hc : ‖cuspConstant d‖ = 1/Real.sqrt d := by
    rw [cuspConstant,Complex.norm_cpow_real,Complex.norm_real,Real.norm_eq_abs,abs_of_pos hd,
      Real.rpow_neg hd.le, ← Real.sqrt_eq_rpow,one_div]
  have res := residual_bound_from (s := -1/24) (x := -1/34) (by norm_num) ha M n hM
  rw [sep] at res
  apply (norm_add_le _ _).trans
  unfold periodAllowance
  apply add_le_add _ res
  rw [norm_mul,norm_div,norm_mul,hc,Complex.norm_real,Real.norm_eq_abs,abs_of_pos ha]
  norm_num only [Complex.norm_ofNat]
  calc
    _ ≤ (2*(1/Real.sqrt d)/a) * (f 0 * B) := by gcongr
    _ = _ := by
      dsimp [f,d,a]
      push_cast
      simp only [add_zero, div_eq_mul_inv, mul_inv_rev]
      ring

private theorem recovered_period_bound (D₀ M : ℕ) (B : ℝ) (hM : 0 < M)
    (h0 : modeCount D₀ = M+1)
    (hprefix : ∀ n, ‖∑ j ∈ Finset.range n, fktyCuspPhase (M+1+j)‖ ≤ B) :
    ‖recoveredPeriod (observe D₀ mockCoeff) (fun _ => 1) (-1/34) - fktyCuspPeriod (-1/34)‖ ≤
      periodAllowance M B := by
  have ht := (recoveredPeriod_uniform (fun _ => 1) (fun _ => by simp)
    (δ := 5/408) (by norm_num)).tendsto_at (by norm_num : (-1/34 : ℝ) ∈
      {x : ℝ | (5/408 : ℝ) ≤ |-1/24 - x|})
  rw [weightedCuspPeriod_one] at ht
  apply le_of_tendsto (ht.const_sub _).norm
  filter_upwards [eventually_ge_atTop D₀] with D hD
  change ‖recoveredPeriod _ _ _ - recoveredPeriod (observe D mockCoeff) _ _‖ ≤ _
  rw [recovered_eq_modes,recovered_eq_modes]
  have h1 : (M+1) ≤ modeCount D := by
    unfold modeCount
    unfold modeCount at h0
    have := Nat.sqrt_le_sqrt (show 24*D₀+1 ≤ 24*D+1 by omega)
    omega
  rw [h0]
  conv_lhs =>
    rhs
    rw [show modeCount D = (M+1)+(modeCount D-(M+1)) by omega,
      Finset.sum_range_add _ (M+1) (modeCount D-(M+1))]
  simpa only [sub_add_cancel_left, norm_neg] using finite_mode_tail M hM B hprefix (modeCount D-(M+1))

theorem recovered_period_4267 :
    ‖recoveredPeriod (observe 4267 mockCoeff) (fun _ => 1) (-1/34) - fktyCuspPeriod (-1/34)‖ ≤
      periodAllowance 320 12 :=
  recovered_period_bound 4267 320 12 (by decide) (by decide +kernel) phasePrefix_le12

open KElimination.QuantumRadial

private theorem boundary_of_period_bound {D M : ℕ} {B : ℝ}
    (hpD : ‖recoveredPeriod (observe D mockCoeff) (fun _ => 1) (-1/34) - fktyCuspPeriod (-1/34)‖ ≤
      periodAllowance M B) (hc : periodAllowance M B / Real.sqrt 12 < 4/5) :
    ‖recoveredBoundary34 (observe D mockCoeff) - boundaryValue 17 (integerNome (1/34))‖ < 4/5 := by
  have hp : fktyVerticalPeriod fktyTheta (-1/24) (-1/34) = fktyCuspPeriod (-1/34) :=
    by convert (fktyCuspPeriod_rat (-1/34)).symm using 1; norm_num
  have hscale : ‖fktyScale‖ = Real.sqrt 12 := by
    rw [fktyScale, show (1/2 : ℂ) = ((1/2 : ℝ) : ℂ) by push_cast; rfl,
      Complex.norm_cpow_real, norm_mul, Complex.norm_I, mul_one, Real.sqrt_eq_rpow]
    norm_num
  have hroot : ‖integerNome (-1/816)‖ = 1 := by
    norm_num [integerNome, Complex.norm_exp, Complex.mul_re, Complex.mul_im]
  rw [boundary34_from_period_and_ten_unconditional,hp]
  change ‖(_+_)/_ - (_+_)/_‖ < _
  rw [← sub_div,add_sub_add_right_eq_sub,norm_div,norm_mul,hroot,mul_one,hscale]
  exact (div_le_div_of_nonneg_right hpD (Real.sqrt_nonneg _)).trans_lt hc

private theorem translated_of_boundary {D : ℕ}
    (hb : ‖recoveredBoundary34 (observe D mockCoeff) - boundaryValue 17 (integerNome (1/34))‖ < 4/5)
    (X : ℤ) (N34 N10 : ℕ) (h34 : 17 ≤ N34) (h10 : 5 ≤ N10) :
    ‖recoveredTranslatedBoundary34 (observe D mockCoeff) (Order34Source.observe X) N10 -
      Order34Source.translatedPacketValue (integerNome (1/34)) N34 510510
        Order34Source.exponent34 (Order34Source.observe X)‖ < 4/5 := by
  have hζ : IsPrimitiveRoot (integerNome (1/34)) 34 := by
    simpa [integerNome,mul_one_div] using Complex.isPrimitiveRoot_exp 34 (by decide)
  have hη : IsPrimitiveRoot (integerNome (1/10)) 10 := by
    simpa [integerNome,mul_one_div] using Complex.isPrimitiveRoot_exp 10 (by decide)
  obtain ⟨p34,p10⟩ := Order34Source.source_packet_endpoints X N34 N10 hζ hη h34 h10
  obtain ⟨e34,e10⟩ := Order34Source.source_phase_shift 0 X hζ hη
  simp only [Order34Source.translate_observe,zero_add,zpow_zero,one_mul] at e34 e10
  rw [recoveredTranslatedBoundary34,p34,p10,e34,e10,
    mul_div_cancel_left₀ _ (zpow_ne_zero X (hη.ne_zero (by decide))),← mul_sub,norm_mul,
    norm_zpow,hζ.norm'_eq_one (by decide),one_zpow,one_mul]
  exact hb

/-- Exact translated truncation at the authentic inclusive degree 4267. -/
theorem translated_tail_4267 (X : ℤ) (N34 N10 : ℕ) (h34 : 17 ≤ N34) (h10 : 5 ≤ N10) :
    ‖recoveredTranslatedBoundary34 (observe 4267 mockCoeff) (Order34Source.observe X) N10 -
      Order34Source.translatedPacketValue (integerNome (1/34)) N34 510510
        Order34Source.exponent34 (Order34Source.observe X)‖ < 4/5 := by
  have hc : periodAllowance 320 12 / Real.sqrt 12 < 4/5 := by
    simpa only [periodAllowance, Nat.cast_ofNat, show (320 : ℝ) + 1 = 321 by norm_num]
      using order34_tail_constants
  exact translated_of_boundary (boundary_of_period_bound recovered_period_4267 hc) X N34 N10 h34 h10

/-- Exact translated truncation at the authentic inclusive degree 1617. -/
theorem translated_tail_1617 (X : ℤ) (N34 N10 : ℕ) (h34 : 17 ≤ N34) (h10 : 5 ≤ N10) :
    ‖recoveredTranslatedBoundary34 (observe 1617 mockCoeff) (Order34Source.observe X) N10 -
      Order34Source.translatedPacketValue (integerNome (1/34)) N34 510510
        Order34Source.exponent34 (Order34Source.observe X)‖ < 4/5 := by
  have hp := recovered_period_bound 1617 197 (36/5) (by decide) (by decide +kernel) phasePrefix198_le
  have hc : periodAllowance 197 (36/5) / Real.sqrt 12 < 4/5 :=
    (tail_constants_le 197 (36/5) (by norm_num) (by norm_num)).trans_lt (by norm_num)
  exact translated_of_boundary (boundary_of_period_bound hp hc) X N34 N10 h34 h10

#print axioms kernel_sub_constant_le
#print axioms mode_kernel_remainder
#print axioms finite_residual_bound
#print axioms order34_tail_constants
#print axioms translated_tail_4267
#print axioms translated_tail_1617

end MockThetaAnalytic
