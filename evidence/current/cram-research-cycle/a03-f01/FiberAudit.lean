import ProfiniteObservations

namespace TheoryF01

open KElimination.ExactObservation

def primary (x : Int) : Int := x % 30030

def observation (x : Int) : Int × Int := (primary x, x % 4)

def target (x : Int) : Int := x % 780

/-- A formula on actual overlapping recordings; the subtype in the decoder
statement records that both readings have a common admitted integer source. -/
def project (p : Int × Int) : Int :=
  (p.1 + 30030 * (((p.2 - p.1) / 2) % 2)) % 780

theorem primary_alias :
    primary (0 : Int) = primary 30030 ∧
      target 0 = 0 ∧ target 30030 = 390 ∧ observation 0 ≠ observation 30030 := by
  decide

theorem no_primary_decoder :
    ¬ ∃ answer : Observed primary → Int, ∀ x, answer (reading primary x) = target x := by
  rw [recoverable_iff]
  exact collision_obstructs_query primary target 0 30030 primary_alias.1 (by decide)

theorem project_exact (x : Int) : project (observation x) = target x := by
  let b := x % 30030
  let s := x % 4
  let k := ((s - b) / 2) % 2
  let y := b + 30030 * k
  change y % 780 = x % 780
  have hM : y % 30030 = x % 30030 := by simp [y, b]
  have h4 : y % 4 = x % 4 := by
    change (b + 30030 * k) % 4 = s
    have hparity : (s - b) % 2 = 0 := by
      dsimp only [s, b]
      apply Int.emod_eq_emod_iff_emod_sub_eq_zero.mp
      rw [Int.emod_emod_of_dvd x (show (2 : Int) ∣ 4 from ⟨2, by decide⟩),
        Int.emod_emod_of_dvd x (show (2 : Int) ∣ 30030 from ⟨15015, by decide⟩)]
    have hs : 0 ≤ s ∧ s < 4 :=
      ⟨Int.emod_nonneg x (by decide), Int.emod_lt_of_pos x (by decide)⟩
    unfold k
    omega
  apply Int.emod_eq_emod_iff_emod_sub_eq_zero.mpr
  apply Int.emod_eq_zero_of_dvd
  have h := Int.coe_lcm_dvd
    (Int.dvd_iff_emod_eq_zero.mpr (Int.emod_eq_emod_iff_emod_sub_eq_zero.mp hM))
    (Int.dvd_iff_emod_eq_zero.mpr (Int.emod_eq_emod_iff_emod_sub_eq_zero.mp h4))
  have hp : (Int.lcm 30030 4 : Int) = 60060 := by decide
  rw [hp] at h
  exact Int.dvd_trans (show (780 : Int) ∣ 60060 from ⟨77, by decide⟩) h

theorem sister_decoder :
    ∃ answer : Observed observation → Int, ∀ x, answer (reading observation x) = target x :=
  ⟨fun p => project p.val, project_exact⟩

theorem sister_fiber_constant : FiberConstant observation target :=
  (recoverable_iff observation target).mp sister_decoder

end TheoryF01

#check KElimination.ExactObservation.recoverable_iff
#check KElimination.ExactObservation.refined_observation_suffices
#check KElimination.ExactObservation.collision_obstructs_query
#check KElimination.ProfiniteObservations.combined_target_recoverable_iff
#check TheoryF01.no_primary_decoder
#check TheoryF01.project_exact
#check TheoryF01.sister_decoder
#print axioms KElimination.ExactObservation.recoverable_iff
#print axioms KElimination.ExactObservation.refined_observation_suffices
#print axioms KElimination.ExactObservation.collision_obstructs_query
#print axioms KElimination.ProfiniteObservations.combined_target_recoverable_iff
#print axioms TheoryF01.primary_alias
#print axioms TheoryF01.no_primary_decoder
#print axioms TheoryF01.project_exact
#print axioms TheoryF01.sister_decoder
#print axioms TheoryF01.sister_fiber_constant
