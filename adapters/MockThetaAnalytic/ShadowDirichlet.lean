import MockCompletion
import HM02Coefficients
import Mathlib.NumberTheory.LSeries.Basic
import Mathlib.NumberTheory.LegendreSymbol.Basic

/-! The degree-indexed Dirichlet series of the literal third-order differential shadow. -/
noncomputable section
namespace MockThetaAnalytic.ShadowDirichlet

open KElimination.MockThetaShadow KElimination.ShadowConvergence
open MockThetaAnalytic.HM02

/-- The level-six character in its integer residue table, evaluated in ℂ. -/
def chi (n : ℕ) : ℂ := (shadowSign n : ℂ)

/-- Coefficients of ξ₁/₂ H in the integer nome exp(2πiz). -/
def coeff (d : ℕ) : ℂ := 4 * (shadowCoeff d : ℂ)

def zeroCoeff (d : ℕ) : ℂ := if 11 ∣ d then coeff d else 0

/-- Mathlib's multiplicative character on the actual level-six residue ring. -/
def levelSix : MulChar (ZMod 6) ℤ where
  toFun x := shadowSign x.val
  map_one' := by decide
  map_mul' := by decide +revert
  map_nonunit' x hx := by
    have t : ∀ a : Fin 6, ¬a.val.Coprime 6 → shadowSign a.val = 0 := by decide
    apply t ⟨x.val,x.val_lt⟩
    intro hc
    apply hx
    simpa using (ZMod.isUnit_iff_coprime x.val 6).2 hc

theorem chi_is_levelSix (n : ℕ) : chi n = (levelSix (n : ZMod 6) : ℂ) := by
  change (shadowSign n : ℂ) = (shadowSign (n : ZMod 6).val : ℂ)
  simp [ZMod.val_natCast, shadowSign]

theorem chi_mul (a b : ℕ) : chi (a*b) = chi a * chi b := by
  simp only [chi, sign_mul, Int.cast_mul]

theorem coeff_square (n : ℕ) : coeff (n*n) = 4 * chi n * n := by
  simp only [coeff, shadowCoeff_square, shadowWeight, chi, Int.cast_mul, Int.cast_natCast]
  ring

theorem coeff_signed (j : ℤ) :
    coeff ((6*j+1).natAbs * (6*j+1).natAbs) = 4 * ((6*j+1 : ℤ) : ℂ) := by
  rw [coeff, shadowCoeff_square, shadowWeight_signed_lattice]

theorem xi_from_weights (z : ℂ) (hz : 0 < z.im) :
    xiHalf mockCompletion z =
      4 * ∑' n : ℕ, (chi n * n) * integerNome z ^ (n^2) := by
  simpa only [shadowSeries, shadowTerm, shadowWeight, Int.cast_mul, Int.cast_natCast, chi]
    using xiHalf_mockCompletion z hz

theorem degree_zero (n : ℕ) : degreeClass n = 0 ↔ 11 ∣ n := by
  rw [← (five_selections n).1, Fin.ext_iff, Nat.dvd_iff_mod_eq_zero]
  simp [degreeClass, pow_two]

theorem zero_series (u : ℂ) : shadowDegreeBin 0 u = -11 * shadowSeries (u^121) := by
  let F (n : ℕ) : ℂ := if degreeClass n = 0 then shadowTerm u n else 0
  have inj : Function.Injective (fun n : ℕ => 11*n) := fun _ _ h => Nat.eq_of_mul_eq_mul_left (by decide : 0 < 11) h
  have support : Function.support F ⊆ Set.range (fun n : ℕ => 11*n) := by
    intro n hn
    by_contra h
    have hz : ¬ degreeClass n = 0 := fun eq => h (by
      obtain ⟨k,hk⟩ := (degree_zero n).mp eq
      exact ⟨k,hk.symm⟩)
    exact hn (if_neg hz)
  change (∑' n, F n) = _
  rw [← inj.tsum_eq support, shadowSeries, ← tsum_mul_left]
  apply tsum_congr
  intro n
  have hn := (degree_zero (11*n)).2 (Nat.dvd_mul_right 11 n)
  simp only [F, if_pos hn, shadowTerm, weight_mul, Int.cast_mul, mul_pow, ← pow_mul]
  have v : shadowWeight 11 = -11 := by decide
  rw [v]
  push_cast
  ring

theorem xi_zero_series (z : ℂ) (hz : 0 < z.im) :
    xiHalf (project11 0 mockCompletion) z = 4 * (-11 * shadowSeries ((integerNome z)^121)) := by
  have h := xiHalf_project11_mockCompletion 0 z hz
  change xiHalf (project11 0 mockCompletion) z = 4 * shadowDegreeBin 0 (integerNome z) at h
  rw [h, zero_series]

local instance : Fact (Nat.Prime 11) := ⟨by decide⟩

/-- A quadratic twist on the Fourier DEGREE keeps precisely the complementary
coefficients, once the true signed coefficients have already been supplied. -/
theorem degree_twist (d : ℕ) :
    (legendreSym 11 (d : ℤ) : ℂ) * coeff d = coeff d - zeroCoeff d := by
  by_cases h11 : 11 ∣ d
  · have hz : legendreSym 11 (d : ℤ) = 0 := (legendreSym.eq_zero_iff 11 _).2 (by
      exact_mod_cast (ZMod.natCast_eq_zero_iff d 11).2 h11)
    simp [hz, zeroCoeff, h11]
  by_cases hz : shadowCoeff d = 0
  · simp [zeroCoeff, coeff, hz]
  obtain ⟨m, rfl, _⟩ := (shadowCoeff_ne_zero_iff d).mp hz
  have hm : ¬11 ∣ m := fun he => h11 (dvd_mul_of_dvd_left he m)
  have hmod : ((m : ℤ) : ZMod 11) ≠ 0 := by
    exact_mod_cast mt (ZMod.natCast_eq_zero_iff m 11).mp hm
  have ht := legendreSym.sq_one' 11 hmod
  rw [pow_two] at ht
  simp [zeroCoeff, h11, Nat.cast_mul, ht]

private theorem bound_chi (n : ℕ) : ‖chi n‖ ≤ 1 := by
  unfold chi shadowSign
  split <;> (try split) <;> norm_num

private theorem square_term (s : ℂ) (n : ℕ) :
    LSeries.term coeff s (n*n) = 4 * LSeries.term chi (2*s-1) n := by
  by_cases hn : n = 0
  · simp [hn]
  have hn' : (n : ℂ) ≠ 0 := by exact_mod_cast hn
  rw [LSeries.term_of_ne_zero (Nat.mul_ne_zero hn hn), LSeries.term_of_ne_zero hn, coeff_square,
      Nat.cast_mul, ← sq, ← Complex.natCast_cpow_natCast_mul n 2,
      Complex.cpow_sub _ _ hn', Complex.cpow_one]
  push_cast
  simp only [div_eq_mul_inv, mul_inv_rev, inv_inv]
  ring

private theorem square_inj : Function.Injective (fun n : ℕ => n*n) :=
  fun _ _ h => Nat.mul_self_inj.mp h

/-- The full normalized L-series, with actual convergence in Mathlib's HasSum. -/
theorem full_hasSum (s : ℂ) (hs : 1 < s.re) :
    LSeriesHasSum coeff s (4 * LSeries chi (2*s-1)) := by
  have hw : 1 < (2*s-1).re := by simpa using (show 1 < 2*s.re-1 by linarith)
  have hχ := LSeriesSummable_of_bounded_of_one_lt_re (fun n _ => bound_chi n) hw
  apply square_inj.hasSum_iff (f := LSeries.term coeff s) ?_ |>.mp
  · exact (hχ.hasSum.mul_left 4).congr_fun (square_term s)
  · intro d hd
    have hzero : shadowCoeff d = 0 := by
      by_contra hnon
      obtain ⟨n, hn, _⟩ := (shadowCoeff_ne_zero_iff d).mp hnon
      exact hd ⟨n,hn.symm⟩
    simp [LSeries.term_def, coeff, hzero]

private theorem selected_scaled (d : ℕ) : zeroCoeff (121*d) = -11 * coeff d := by
  have h := (five_streams (121*d)).1
  have hdiv : 11 ∣ 121*d := ⟨11*d, by omega⟩
  have hdiv' : 11*11 ∣ 121*d := ⟨d, rfl⟩
  simp [projectCoeff, dilateCoeff, hdiv, hdiv', show 11*11=121 by decide] at h
  simp only [zeroCoeff, if_pos hdiv, coeff, h, Int.cast_mul, Int.cast_neg, Int.cast_ofNat]
  ring

private theorem selected_term (s : ℂ) (d : ℕ) :
    LSeries.term zeroCoeff s (121*d) =
      (-11 / (121 : ℂ)^s) * LSeries.term coeff s d := by
  by_cases h : d = 0
  · simp [h]
  rw [LSeries.term_of_ne_zero (Nat.mul_ne_zero (by decide) h), LSeries.term_of_ne_zero h,
      selected_scaled, Nat.cast_mul, Complex.natCast_mul_natCast_cpow]
  push_cast
  ring

/-- The zero square-degree sector contributes minus 11 to the power 1−2s
times the full series. -/
theorem zero_hasSum (s : ℂ) (hs : 1 < s.re) :
    LSeriesHasSum zeroCoeff s (-((11:ℂ)^(1-2*s)) * (4 * LSeries chi (2*s-1))) := by
  have factor : -((11:ℂ)^(1-2*s)) = -11 / (121:ℂ)^s := by
    rw [Complex.cpow_sub _ _ (by norm_num), Complex.cpow_one]
    have hp := Complex.natCast_cpow_natCast_mul 11 2 s
    norm_num at hp
    rw [hp, neg_div]
  rw [factor]
  have inj : Function.Injective (fun d : ℕ => 121*d) := fun _ _ h => Nat.eq_of_mul_eq_mul_left (by decide : 0 < 121) h
  apply inj.hasSum_iff (f := LSeries.term zeroCoeff s) ?_ |>.mp
  · exact ((full_hasSum s hs).mul_left (-11 / (121:ℂ)^s)).congr_fun (selected_term s)
  · intro d hd
    have h := (five_streams d).1
    have hoff : ¬ 11*11 ∣ d := by
      rintro ⟨j,hj⟩
      exact hd ⟨j,hj.symm⟩
    have hz : projectCoeff 11 d = 0 := by simpa only [dilateCoeff, if_neg hoff, mul_zero] using h
    by_cases h11 : 11 ∣ d
    · simp [projectCoeff, h11] at hz
      simp [LSeries.term_def, zeroCoeff, coeff, h11, hz]
    · simp [LSeries.term_def, zeroCoeff, h11]

theorem complement_hasSum (s : ℂ) (hs : 1 < s.re) :
    LSeriesHasSum (fun d => coeff d - zeroCoeff d) s
      ((1 + (11:ℂ)^(1-2*s)) * (4 * LSeries chi (2*s-1))) := by
  have h := (full_hasSum s hs).sub (zero_hasSum s hs)
  rw [show (1 + (11:ℂ)^(1-2*s)) * (4 * LSeries chi (2*s-1)) =
      4 * LSeries chi (2*s-1) - -((11:ℂ)^(1-2*s)) * (4 * LSeries chi (2*s-1)) by ring]
  apply h.congr_fun
  intro d
  by_cases hd : d = 0
  · simp [hd]
  · simp [hd, sub_div]

/-- In the unchanged primary, the authentic mod-11 lane of a signed root
is sufficient for this selection even when the signed root is negative. -/
theorem signed_lane_zero (m lane : ℤ) (auth : lane = m % 11) :
    degreeClass m.natAbs = 0 ↔ lane = 0 := by
  rw [degree_zero, auth, ← Int.dvd_iff_emod_eq_zero]
  exact (Int.natAbs_dvd_natAbs (a := (11:ℤ)) (b := m))

/-- The three convergent sums for the actual level-six character. -/
theorem three_series (s : ℂ) (hs : 1 < s.re) :
    let D := 4 * LSeries (fun n : ℕ => (levelSix (n : ZMod 6) : ℂ)) (2*s-1)
    LSeriesHasSum coeff s D ∧
      LSeriesHasSum zeroCoeff s (-((11:ℂ)^(1-2*s)) * D) ∧
      LSeriesHasSum (fun d : ℕ => (legendreSym 11 (d : ℤ) : ℂ) * coeff d) s
        ((1 + (11:ℂ)^(1-2*s)) * D) := by
  dsimp only
  rw [← show chi = (fun n : ℕ => (levelSix (n : ZMod 6) : ℂ)) from funext chi_is_levelSix]
  refine ⟨full_hasSum s hs, zero_hasSum s hs, ?_⟩
  simpa only [degree_twist] using complement_hasSum s hs

end MockThetaAnalytic.ShadowDirichlet
