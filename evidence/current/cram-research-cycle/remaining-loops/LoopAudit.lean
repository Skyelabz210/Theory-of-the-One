import CrankCharacter11
import WindingEngine
import StarLift
import RankSpecializations

namespace KElimination.LoopAudit
open CoupledAnchors
/-- An interval of one full source period admits at most one observed source. -/
theorem source_window (ls : List Nat) (x y lo : Int)
    (hx : lo ≤ x ∧ x < lo + anchorLCM ls) (hy : lo ≤ y ∧ y < lo + anchorLCM ls)
    (h : ∀ a ∈ ls, x % a = y % a) : x=y := by
  have hd := (source_readings_iff ls x y).mp h
  have he : (x-lo) % (anchorLCM ls : Int) = (y-lo) % (anchorLCM ls : Int) := by
    apply Int.emod_eq_emod_iff_emod_sub_eq_zero.mpr
    rw [show x-lo-(y-lo)=x-y by omega]
    exact Int.emod_eq_zero_of_dvd hd
  rw [Int.emod_eq_of_lt (by omega) (by omega),Int.emod_eq_of_lt (by omega) (by omega)] at he
  omega

theorem first_source_alias (ls : List Nat) (x : Int) :
    ∀ a ∈ ls, (x+(anchorLCM ls : Int)) % a = x % a := by
  apply (source_readings_iff ls _ _).mpr
  rw [show x + (anchorLCM ls : Int) - x = (anchorLCM ls : Int) by omega]
  exact Int.dvd_refl _

theorem signed_window_controls :
    anchorLCM [30030,4,121] = 660660 ∧ resolution 30030 [4,121] = 22 ∧
    anchorLCM [77,143] = 1001 ∧ anchorLCM [30030,4,4] = 60060 := by decide +kernel

end KElimination.LoopAudit

#check KElimination.CoupledAnchors.same_affine_readings_iff
#print axioms KElimination.CoupledAnchors.same_affine_readings_iff
#check KElimination.WindingEngine.star_winding
#print axioms KElimination.WindingEngine.star_winding
#check KElimination.WindingEngine.transduction_from_sister
#print axioms KElimination.WindingEngine.transduction_from_sister
#check KElimination.CoupledAnchors.combined_target_iff
#print axioms KElimination.CoupledAnchors.combined_target_iff
#check KElimination.CrankCharacter11.crank_six_vanishes
#print axioms KElimination.CrankCharacter11.crank_six_vanishes
#check KElimination.CrankCharacter11.seventh_crank_from_s8
#print axioms KElimination.CrankCharacter11.seventh_crank_from_s8
#check KElimination.LoopAudit.source_window
#print axioms KElimination.LoopAudit.source_window
#check KElimination.LoopAudit.first_source_alias
#print axioms KElimination.LoopAudit.first_source_alias
#print axioms KElimination.LoopAudit.signed_window_controls

#check KElimination.IntegerSpecialization.nonunit_chart_query
#print axioms KElimination.IntegerSpecialization.nonunit_chart_query
#check KElimination.IntegerSpecialization.query_exact_signed_window
#print axioms KElimination.IntegerSpecialization.query_exact_signed_window
#check KElimination.IntegerSpecialization.query_exact_of_source_window
#print axioms KElimination.IntegerSpecialization.query_exact_of_source_window
#check KElimination.CoupledAnchors.resolution_eq_lcm_reduced
#print axioms KElimination.CoupledAnchors.resolution_eq_lcm_reduced
