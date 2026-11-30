import checks.Order34PhaseBlockCheck

set_option maxRecDepth 4096
set_option maxHeartbeats 2000000
namespace MockThetaAnalytic
open Finset Filter Topology

noncomputable def phasePrefix (n : ℕ) := ∑ j ∈ range n, fktyCuspPhase (321+j)

theorem phasePrefix_add288 (n : ℕ) : phasePrefix (n+288) = phasePrefix n := by
  simp only [phasePrefix, sum_range_add, ← Nat.add_assoc, fktyCuspPhase_block288, add_zero]

theorem phasePrefix_mod (n : ℕ) : phasePrefix n = phasePrefix (n % 288) := by
  induction n using Nat.strong_induction_on with
  | h n ih =>
    by_cases hn : n < 288
    · rw [Nat.mod_eq_of_lt hn]
    · have he : n = (n-288)+288 := by omega
      calc
        phasePrefix n = phasePrefix (n-288) := by conv_lhs => rw [he, phasePrefix_add288]
        _ = phasePrefix ((n-288)%288) := ih _ (by omega)
        _ = _ := congrArg phasePrefix (by omega)

def supportCount (s n : ℕ) := ∑ j ∈ range n,
  if (s+j)%6 = 1 ∨ (s+j)%6 = 5 then 1 else 0

private theorem count_short : ∀ s : Fin 6, supportCount s 144 = 48 := by decide

private theorem short_norm (s n : ℕ) (hn : n ≤ 144) :
    ‖∑ j ∈ range n, fktyCuspPhase (s+j)‖ ≤ 48 := by
  let w (j : ℕ) : ℕ := if (s%6+j)%6 = 1 ∨ (s%6+j)%6 = 5 then 1 else 0
  have h (j : ℕ) : ‖fktyCuspPhase (s+j)‖ ≤ (w j : ℝ) := by
    have he : (s%6+j)%6 = (s+j)%6 := by omega
    simp only [w, he]
    split_ifs with h
    · simpa using norm_fktyCuspPhase_le_one (s+j)
    · simp [fktyCuspPhase, KElimination.MockThetaShadow.shadowSign, not_or.mp h |>.1,
        not_or.mp h |>.2]
  calc
    _ ≤ ∑ j ∈ range n, ‖fktyCuspPhase (s+j)‖ := norm_sum_le _ _
    _ ≤ ∑ j ∈ range n, (w j : ℝ) := sum_le_sum fun j _ => h j
    _ = ((∑ j ∈ range n, w j : ℕ) : ℝ) := by simp
    _ ≤ ((∑ j ∈ range 144, w j : ℕ) : ℝ) := by
      exact_mod_cast sum_le_sum_of_subset_of_nonneg (range_mono hn) (fun _ _ _ => Nat.zero_le _)
    _ = 48 := by exact_mod_cast count_short ⟨s%6, by omega⟩

theorem phasePrefix_le48 (n : ℕ) : ‖phasePrefix n‖ ≤ 48 := by
  rw [phasePrefix_mod]
  let r := n%288
  change ‖phasePrefix r‖ ≤ 48
  by_cases h : r ≤ 144
  · exact short_norm 321 r h
  · have hr : r < 288 := Nat.mod_lt _ (by decide)
    have hz := fktyCuspPhase_block288 321
    rw [show 288 = r+(288-r) by omega, sum_range_add] at hz
    simp only [← Nat.add_assoc] at hz
    change phasePrefix r + _ = 0 at hz
    rw [eq_neg_of_add_eq_zero_left hz, norm_neg]
    exact short_norm _ _ (by omega)

theorem finite_abel_prefix {z : ℕ → ℂ} {B : ℝ}
    (hz : ∀ k, ‖∑ j ∈ range k, z j‖ ≤ B)
    (f : ℕ → ℝ) (hf : Antitone f) (hp : ∀ j, 0 ≤ f j) (n : ℕ) :
    ‖∑ j ∈ range n, f j • z j‖ ≤ f 0 * B := by
  cases n with
  | zero => simpa using mul_nonneg (hp 0) (le_trans (norm_nonneg _) (hz 0))
  | succ n =>
    rw [sum_range_by_parts]
    simp only [Nat.succ_sub_one]
    calc
      _ ≤ ‖f n • (∑ j ∈ range (n+1), z j)‖ +
          ‖∑ j ∈ range n, (f (j+1)-f j) • (∑ k ∈ range (j+1), z k)‖ := norm_sub_le _ _
      _ ≤ f n * B + ∑ j ∈ range n, (f j-f (j+1))*B := by
        apply add_le_add
        · rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (hp _)]
          exact mul_le_mul_of_nonneg_left (hz _) (hp _)
        · apply le_trans (norm_sum_le _ _)
          apply sum_le_sum
          intro j _
          rw [norm_smul, Real.norm_eq_abs, abs_of_nonpos (sub_nonpos.mpr (hf (Nat.le_succ j))), neg_sub]
          exact mul_le_mul_of_nonneg_left (hz _) (sub_nonneg.mpr (hf (Nat.le_succ j)))
      _ = _ := by rw [← sum_mul, sum_range_sub']; ring

theorem phase_abel321 {B : ℝ} (h : ∀ r < 288, ‖phasePrefix r‖ ≤ B) :
    ∃ L : ℂ, Tendsto (fun n => ∑ j ∈ range n,
        (1 / (321+(j:ℝ))) • fktyCuspPhase (321+j)) atTop (𝓝 L) ∧ ‖L‖ ≤ B/321 := by
  let f (j : ℕ) : ℝ := 1 / (321+(j:ℝ))
  have hm : Antitone f := fun i j hij => by
    dsimp [f]
    apply one_div_le_one_div_of_le (by positivity)
    have hcast : (i : ℝ) ≤ (j : ℝ) := by exact_mod_cast hij
    linarith
  have hp : ∀ j, 0 ≤ f j := fun j => by dsimp [f]; positivity
  have hb : ∀ k, ‖phasePrefix k‖ ≤ B := fun k => phasePrefix_mod k ▸ h _ (Nat.mod_lt _ (by decide))
  have ht : Tendsto f atTop (𝓝 0) := by
    simpa [f, Function.comp_def, Nat.cast_add, add_comm, one_div] using
      ((tendsto_one_div_atTop_nhds_zero_nat (𝕜 := ℝ)).comp (tendsto_add_atTop_nat 321))
  have hc := hm.cauchySeq_series_mul_of_tendsto_zero_of_bounded (z := fun j => fktyCuspPhase (321+j)) ht hb
  obtain ⟨L, hL⟩ := cauchySeq_tendsto_of_complete hc
  refine ⟨L, hL, le_of_tendsto hL.norm (Filter.Eventually.of_forall fun n => ?_)⟩
  simpa [f, div_eq_mul_inv, mul_comm] using finite_abel_prefix (z := fun j => fktyCuspPhase (321+j)) hb f hm hp n

end MockThetaAnalytic

#print axioms MockThetaAnalytic.phasePrefix_mod
#print axioms MockThetaAnalytic.phasePrefix_le48
#print axioms MockThetaAnalytic.finite_abel_prefix
#print axioms MockThetaAnalytic.phase_abel321
