import checks.Order34Prefix

namespace MockThetaAnalytic
open Complex Finset
open KElimination.MockThetaShadow
set_option maxRecDepth 8192
set_option maxHeartbeats 4000000

-- Scaled by 1000. Only candidate centers are input; every inequality is checked.
private def grid : Nat → ℤ × ℤ
  | 0 => (1000, 0)
  | 1 => (966, -259)
  | 2 => (866, -500)
  | 3 => (707, -707)
  | 4 => (500, -866)
  | 5 => (259, -966)
  | 6 => (0, -1000)
  | 7 => (-259, -966)
  | 8 => (-500, -866)
  | 9 => (-707, -707)
  | 10 => (-866, -500)
  | 11 => (-966, -259)
  | 12 => (-1000, 0)
  | 13 => (-966, 259)
  | 14 => (-866, 500)
  | 15 => (-707, 707)
  | 16 => (-500, 866)
  | 17 => (-259, 966)
  | 18 => (0, 1000)
  | 19 => (259, 966)
  | 20 => (500, 866)
  | 21 => (707, 707)
  | 22 => (866, 500)
  | 23 => (966, 259)
  | _ => (0, 0)

private noncomputable def angle (k : ℕ) : ℝ := -(k:ℝ)*Real.pi/12
private noncomputable def root (k : ℕ) := exp ((angle k : ℂ)*I)
private noncomputable def point (p : ℤ × ℤ) : ℂ :=
  ⟨(p.1 : ℝ)/1000, (p.2 : ℝ)/1000⟩

private theorem root_grid (k : Fin 24) : ‖root k - point (grid k)‖ ≤ 2/1000 := by
  have a := Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 2)
  have b := Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 3)
  have c := Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 6)
  have h2 : 1.41421 ≤ Real.sqrt 2 ∧ Real.sqrt 2 ≤ 1.41422 := by
    constructor <;> nlinarith [Real.sqrt_nonneg 2]
  have h3 : 1.73205 ≤ Real.sqrt 3 ∧ Real.sqrt 3 ≤ 1.73206 := by
    constructor <;> nlinarith [Real.sqrt_nonneg 3]
  have h6 : 2.44948 ≤ Real.sqrt 6 ∧ Real.sqrt 6 ≤ 2.44950 := by
    constructor <;> nlinarith [Real.sqrt_nonneg 6]
  have hm : Real.sqrt 2 * Real.sqrt 3 = Real.sqrt 6 := by
    rw [← Real.sqrt_mul (by norm_num)]; norm_num
  apply le_trans (Complex.norm_le_abs_re_add_abs_im _)
  suffices h : |Real.cos (angle k) - ((grid k).1:ℝ)/1000| ≤ 1/1000 ∧
      |Real.sin (angle k) - ((grid k).2:ℝ)/1000| ≤ 1/1000 by
    simp only [root, Complex.sub_re, Complex.sub_im, Complex.exp_ofReal_mul_I_re,
      Complex.exp_ofReal_mul_I_im, point]
    linarith [h.1,h.2]
  fin_cases k <;> first
    | rw [show angle 0 = (0)+(0) by unfold angle; push_cast; ring]
    | rw [show angle 1 = (0)+(-((Real.pi/4 + -(Real.pi/6)))) by unfold angle; push_cast; ring]
    | rw [show angle 2 = (0)+(-(Real.pi/6)) by unfold angle; push_cast; ring]
    | rw [show angle 3 = (0)+(-(Real.pi/4)) by unfold angle; push_cast; ring]
    | rw [show angle 4 = (0)+(-(Real.pi/3)) by unfold angle; push_cast; ring]
    | rw [show angle 5 = (0)+(-((Real.pi/4 + Real.pi/6))) by unfold angle; push_cast; ring]
    | rw [show angle 6 = (0)+(-(Real.pi/2)) by unfold angle; push_cast; ring]
    | rw [show angle 7 = (-(Real.pi))+((Real.pi/4 + Real.pi/6)) by unfold angle; push_cast; ring]
    | rw [show angle 8 = (-(Real.pi))+(Real.pi/3) by unfold angle; push_cast; ring]
    | rw [show angle 9 = (-(Real.pi))+(Real.pi/4) by unfold angle; push_cast; ring]
    | rw [show angle 10 = (-(Real.pi))+(Real.pi/6) by unfold angle; push_cast; ring]
    | rw [show angle 11 = (-(Real.pi))+((Real.pi/4 + -(Real.pi/6))) by unfold angle; push_cast; ring]
    | rw [show angle 12 = (-(Real.pi))+(0) by unfold angle; push_cast; ring]
    | rw [show angle 13 = (-(Real.pi))+(-((Real.pi/4 + -(Real.pi/6)))) by unfold angle; push_cast; ring]
    | rw [show angle 14 = (-(Real.pi))+(-(Real.pi/6)) by unfold angle; push_cast; ring]
    | rw [show angle 15 = (-(Real.pi))+(-(Real.pi/4)) by unfold angle; push_cast; ring]
    | rw [show angle 16 = (-(Real.pi))+(-(Real.pi/3)) by unfold angle; push_cast; ring]
    | rw [show angle 17 = (-(Real.pi))+(-((Real.pi/4 + Real.pi/6))) by unfold angle; push_cast; ring]
    | rw [show angle 18 = (-(Real.pi))+(-(Real.pi/2)) by unfold angle; push_cast; ring]
    | rw [show angle 19 = (-((Real.pi+Real.pi)))+((Real.pi/4 + Real.pi/6)) by unfold angle; push_cast; ring]
    | rw [show angle 20 = (-((Real.pi+Real.pi)))+(Real.pi/3) by unfold angle; push_cast; ring]
    | rw [show angle 21 = (-((Real.pi+Real.pi)))+(Real.pi/4) by unfold angle; push_cast; ring]
    | rw [show angle 22 = (-((Real.pi+Real.pi)))+(Real.pi/6) by unfold angle; push_cast; ring]
    | rw [show angle 23 = (-((Real.pi+Real.pi)))+((Real.pi/4 + -(Real.pi/6))) by unfold angle; push_cast; ring]
  all_goals
    norm_num [grid, Real.cos_add, Real.sin_add, Real.cos_pi_div_six, Real.sin_pi_div_six,
      Real.cos_pi_div_four, Real.sin_pi_div_four, Real.cos_pi_div_three, Real.sin_pi_div_three, abs_le]
  all_goals repeat' constructor
  all_goals nlinarith only [h2.1,h2.2,h3.1,h3.2,h6.1,h6.2,hm]

private def index24 (m : ℕ) := (m^2 / 24) % 24
private def cell (m : ℕ) : ℤ × ℤ :=
  let p := grid (index24 m)
  (shadowSign m * p.1, shadowSign m * p.2)
private def totals (start : ℕ) : ℕ → ℤ × ℤ
  | 0 => (0,0)
  | n+1 => totals start n + cell (start+n)

private noncomputable def twist : ℂ := exp (((-Real.pi/288 : ℝ):ℂ)*I)

private theorem mode_error (m : ℕ) (hsquare : shadowSign m ≠ 0 → m^2 % 24 = 1) :
    ‖fktyCuspPhase m - twist * point (cell m)‖ ≤ 2/1000 := by
  have hp : point (cell m) = (shadowSign m : ℂ) * point (grid (index24 m)) := by
    apply Complex.ext <;> simp [point,cell,Complex.mul_re,Complex.mul_im] <;> ring
  rw [hp]
  by_cases hz : shadowSign m = 0
  · norm_num [fktyCuspPhase,hz]
  have hs := hsquare hz
  let u := m^2 / 24 / 24
  have decomp : m^2 = 1 + 24*(index24 m) + 576*u := by
    dsimp [index24,u]; omega
  have d : (m:ℂ)^2 = 1 + 24*(index24 m:ℂ) + 576*(u:ℂ) := by exact_mod_cast decomp
  have arg : -(m:ℂ)^2 * (2 * Real.pi * I) / 576 =
      (((-Real.pi/288 : ℝ):ℂ)*I + ((angle (index24 m):ℂ)*I)) -
        (u:ℂ)*(2*Real.pi*I) := by
    rw [d]; unfold angle; push_cast; ring
  have ht : ‖twist‖ = 1 := Complex.norm_exp_ofReal_mul_I _
  have hsign : ‖(shadowSign m : ℂ)‖ = 1 := by
    unfold shadowSign at hz ⊢
    split_ifs at * <;> simp_all
  rw [fktyCuspPhase,arg,Complex.exp_sub,Complex.exp_add,Complex.exp_nat_mul_two_pi_mul_I,div_one]
  change ‖(shadowSign m : ℂ) * (twist * root (index24 m)) - _‖ ≤ _
  rw [show (shadowSign m : ℂ) * (twist * root (index24 m)) -
      twist * ((shadowSign m : ℂ) * point (grid (index24 m))) =
      twist * (shadowSign m : ℂ) * (root (index24 m) - point (grid (index24 m))) by ring,
      norm_mul,norm_mul,ht,hsign,one_mul,one_mul]
  exact root_grid ⟨index24 m, Nat.mod_lt _ (by decide)⟩

private theorem point_add (a b : ℤ × ℤ) : point (a+b) = point a + point b := by
  apply Complex.ext <;> simp [point] <;> ring

private theorem prefix_error (start : ℕ)
    (hsquare : ∀ j : Fin 288, shadowSign (start+j.val) ≠ 0 → (start+j.val)^2 % 24 = 1)
    (n : ℕ) (hn : n ≤ 288) :
    ‖(∑ j ∈ range n, fktyCuspPhase (start+j)) - twist * point (totals start n)‖ ≤
      (n:ℝ)*(2/1000) := by
  induction n with
  | zero =>
    have hp0 : point (0,0) = 0 := by apply Complex.ext <;> norm_num [point]
    simp [totals,hp0]
  | succ n ih =>
    have h := mode_error (start+n) (hsquare ⟨n, by omega⟩)
    rw [Finset.sum_range_succ,totals,point_add,mul_add,add_sub_add_comm]
    exact (norm_add_le _ _).trans (by push_cast; linarith [ih (by omega), h])

/-- Every complete block cancels. For a partial block convert the exact integer
grid disk into a complex norm bound, including its root approximation error. -/
private theorem phase_block_bound (start : ℕ) (radius : ℤ) (hr : 0 ≤ radius)
    (hdisk : ∀ r : Fin 288, (totals start r).1^2 + (totals start r).2^2 ≤ radius^2)
    (hsquare : ∀ j : Fin 288, shadowSign (start+j.val) ≠ 0 → (start+j.val)^2 % 24 = 1)
    (n : ℕ) :
    ‖∑ j ∈ range n, fktyCuspPhase (start+j)‖ ≤ (radius:ℝ)/1000 + 288*(2/1000) := by
  induction n using Nat.strong_induction_on with
  | h n ih =>
    by_cases hn : n < 288
    · have hd : ((totals start n).1:ℝ)^2 + ((totals start n).2:ℝ)^2 ≤ (radius:ℝ)^2 := by
        exact_mod_cast hdisk ⟨n,hn⟩
      have hc : ‖point (totals start n)‖ ≤ (radius:ℝ)/1000 := by
        apply (sq_le_sq₀ (norm_nonneg _) (show 0 ≤ (radius:ℝ)/1000 by positivity)).mp
        rw [Complex.sq_norm]
        change ((totals start n).1:ℝ)/1000 * (((totals start n).1:ℝ)/1000) +
          ((totals start n).2:ℝ)/1000 * (((totals start n).2:ℝ)/1000) ≤ _
        nlinarith only [hd]
      have ht : ‖twist‖ = 1 := Complex.norm_exp_ofReal_mul_I _
      have h := norm_add_le ((∑ j ∈ range n, fktyCuspPhase (start+j)) -
        twist * point (totals start n)) (twist * point (totals start n))
      rw [sub_add_cancel,norm_mul,ht,one_mul] at h
      have hn' : (n:ℝ) ≤ 288 := by exact_mod_cast hn.le
      linarith [prefix_error start hsquare n hn.le]
    · have he : n = (n-288) + 288 := by omega
      conv_lhs => rw [he, Finset.sum_range_add]
      simp only [← Nat.add_assoc, fktyCuspPhase_block288, add_zero]
      exact ih (n-288) (by omega)

theorem phasePrefix_le12 (n : ℕ) : ‖phasePrefix n‖ ≤ 12 :=
  (phase_block_bound 321 11400 (by decide) (by decide) (by decide) n).trans (by norm_num)

/-- The first omitted slot for degree 1617 is 198. -/
theorem phasePrefix198_le (n : ℕ) :
    ‖∑ j ∈ range n, fktyCuspPhase (198+j)‖ ≤ 36/5 :=
  (phase_block_bound 198 6620 (by decide) (by decide) (by decide) n).trans (by norm_num)

theorem phase_abel321_le12 :
    ∃ L : ℂ, Filter.Tendsto (fun n => ∑ j ∈ range n,
        (1 / (321+(j:ℝ))) • fktyCuspPhase (321+j)) Filter.atTop (nhds L) ∧ ‖L‖ ≤ 12/321 :=
  phase_abel321 (fun r _ => phasePrefix_le12 r)

#print axioms phasePrefix_le12
#print axioms phasePrefix198_le
#print axioms phase_abel321_le12
end MockThetaAnalytic
