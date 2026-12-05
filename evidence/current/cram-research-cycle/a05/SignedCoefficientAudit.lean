import OriginalCoefficientAudit
import IntegerSpecialization

namespace KElimination.SignedCoefficientAudit

open Lean.Grind CoupledAnchors OriginalCoefficientAudit IntegerSpecialization

def SameLanes (lanes : List Nat) (x y : Int) : Prop :=
  ∀ m ∈ lanes, x % m = y % m

abbrev Closed (lo hi x : Int) : Prop := lo ≤ x ∧ x ≤ hi

theorem decode_bound (lanes : List Nat) (lo hi x candidate : Int)
    (hwidth : hi-lo < (anchorLCM lanes : Int))
    (hx : Closed lo hi x) (hc : SameLanes lanes candidate x) :
    windowDecode (candidate % (anchorLCM lanes : Int)) (anchorLCM lanes) lo = x := by
  have he : candidate % (anchorLCM lanes : Int) = x % (anchorLCM lanes : Int) := by
    apply Int.emod_eq_emod_iff_emod_sub_eq_zero.mpr
    exact Int.emod_eq_zero_of_dvd ((source_readings_iff lanes candidate x).mp hc)
  rw [he]
  exact window_decode_exact x _ lo hx.1 (by have := hx.2; omega)

theorem signed_unique (lanes : List Nat) (lo hi x candidate : Int)
    (hwidth : hi-lo < (anchorLCM lanes : Int))
    (hx : Closed lo hi x) (hc : Closed lo hi candidate)
    (hread : SameLanes lanes candidate x) : candidate = x := by
  have h := decode_bound lanes lo hi x candidate hwidth hx hread
  rw [window_decode_exact candidate _ lo hc.1 (by have := hc.2; omega)] at h
  exact h

theorem alias_at_width (lanes : List Nat) (lo : Int) :
    SameLanes lanes (lo + (anchorLCM lanes : Int)) lo := by
  apply (source_readings_iff ..).mpr
  have he : lo + (anchorLCM lanes : Int) - lo = anchorLCM lanes := by omega
  rw [he]
  exact Int.dvd_refl _

/-- A closed window is injective exactly below the first alias distance. -/
theorem closed_window_sharp (lanes : List Nat) (lo hi : Int)
    (hpos : ∀ a ∈ lanes, 0 < a) :
    (∀ x y, Closed lo hi x → Closed lo hi y → SameLanes lanes y x → y = x) ↔
      hi-lo < (anchorLCM lanes : Int) := by
  constructor
  · intro h
    by_cases hwidth : hi-lo < (anchorLCM lanes : Int)
    · exact hwidth
    · have hP : 0 < anchorLCM lanes := anchor_lcm_pos lanes hpos
      have hlo : Closed lo hi lo := ⟨by omega, by omega⟩
      have hhi : Closed lo hi (lo + (anchorLCM lanes : Int)) := ⟨by omega, by omega⟩
      have he := h lo _ hlo hhi (alias_at_width lanes lo)
      omega
  · intro hwidth x y hx hy hs
    exact signed_unique lanes lo hi x y hwidth hx hy hs

theorem actual_coefficient_unique (s : Original) (d : Nat) (lanes : List Nat)
    (candidate lo hi : Int) (hwidth : hi-lo < (anchorLCM lanes : Int))
    (hbound : Closed lo hi (coefficient s d)) (hcandidate : Closed lo hi candidate)
    (hauth : SameLanes lanes candidate (coefficient s d)) :
    candidate = coefficient s d :=
  signed_unique lanes lo hi _ candidate hwidth hbound hcandidate hauth

def safeLanes : List Nat := [2,3,5,7,11,13]

/-- Integer-side bound certificate, independent of the residues being decoded. -/
theorem small_prefix_certificate :
    rows.all (fun row => (List.range 9).all
      (fun d => decide (Closed (-64) 64 (coefficient row.2 d)))) = true := by
  decide +kernel

theorem certified_prefix_recovery (row : String × Original) (hr : row ∈ rows)
    (d : Nat) (hd : d < 9) (candidate : Int)
    (hc : Closed (-64) 64 candidate)
    (hauth : SameLanes safeLanes candidate (coefficient row.2 d)) :
    candidate = coefficient row.2 d := by
  have h := List.all_eq_true.mp small_prefix_certificate row hr
  have hcert := List.all_eq_true.mp h d (List.mem_range.mpr hd)
  exact actual_coefficient_unique row.2 d safeLanes candidate (-64) 64
    (by decide) (of_decide_eq_true hcert) hc hauth

theorem signed_fixture :
    (coefficient .f 2 : Int) = -2 ∧ (anchorLCM safeLanes : Int) = 30030 ∧
    windowDecode ((-2 : Int) % anchorLCM safeLanes) (anchorLCM safeLanes) (-64) = -2 ∧
    List.map (fun (m : Nat) => (-15015 : Int) % m) safeLanes =
      List.map (fun (m : Nat) => (15015 : Int) % m) safeLanes := by decide +kernel

end KElimination.SignedCoefficientAudit

#print axioms KElimination.SignedCoefficientAudit.decode_bound
#print axioms KElimination.SignedCoefficientAudit.signed_unique
#print axioms KElimination.SignedCoefficientAudit.alias_at_width
#print axioms KElimination.SignedCoefficientAudit.closed_window_sharp
#print axioms KElimination.SignedCoefficientAudit.actual_coefficient_unique
#print axioms KElimination.SignedCoefficientAudit.small_prefix_certificate
#print axioms KElimination.SignedCoefficientAudit.certified_prefix_recovery
#print axioms KElimination.SignedCoefficientAudit.signed_fixture
