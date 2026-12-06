import CoupledAnchors

namespace KElimination.PrimaryFaultDetection

open CoupledAnchors

def primary : List Nat := [2,3,5,7,11,13]
def M : Nat := 30030

inductive Lane where
  | two | three | five | seven | eleven | thirteen
  deriving DecidableEq

def Lane.modulus : Lane → Nat
  | .two => 2
  | .three => 3
  | .five => 5
  | .seven => 7
  | .eleven => 11
  | .thirteen => 13

def Lane.others (i : Lane) : List Nat := primary.erase i.modulus

theorem primary_period : anchorLCM primary = M := by decide

theorem omitted_period (i : Lane) : anchorLCM i.others = M / i.modulus := by
  cases i <;> decide

def checkedPeriod (i : Lane) (A : Nat) : Nat := Nat.lcm (M / i.modulus) A

abbrev InWindow (lo : Int) (width : Nat) (x : Int) : Prop :=
  lo ≤ x ∧ x < lo + (width : Int)

/-- Same clean checker and same readings everywhere except possibly i. -/
def SameChecked (i : Lane) (A : Nat) (x y : Int) : Prop :=
  ∀ a ∈ A :: i.others, x % (a : Int) = y % (a : Int)

theorem checked_fiber (i : Lane) (A : Nat) (x y : Int) :
    SameChecked i A x y ↔ (checkedPeriod i A : Int) ∣ x - y := by
  unfold SameChecked checkedPeriod
  rw [source_readings_iff, anchorLCM, omitted_period, Nat.lcm_comm]

private theorem window_eq_of_divides (P width : Nat) (lo x y : Int)
    (hwidth : width ≤ P) (hx : InWindow lo width x) (hy : InWindow lo width y)
    (h : (P : Int) ∣ x - y) : x = y := by
  have hmod : (x-lo) % (P : Int) = (y-lo) % (P : Int) := by
    apply Int.emod_eq_emod_iff_emod_sub_eq_zero.mpr
    rw [show (x-lo) - (y-lo) = x-y by omega]
    exact Int.emod_eq_zero_of_dvd h
  rw [Int.emod_eq_of_lt (by omega) (by omega),
    Int.emod_eq_of_lt (by omega) (by omega)] at hmod
  omega

private theorem whole_primary_agreement (i : Lane) (x y : Int)
    (hr : ∀ a ∈ i.others, x % (a : Int) = y % (a : Int))
    (hi : x % (i.modulus : Int) = y % (i.modulus : Int)) :
    ∀ a ∈ primary, x % (a : Int) = y % (a : Int) := by
  intro a ha
  cases i <;>
    simp [primary, Lane.others, Lane.modulus] at ha hr hi <;>
    grind

/-- A wrong canonical value at lane i is detectable exactly when it cannot
be the lane-i value of another accepted source in the window. -/
def Detects (i : Lane) (A : Nat) (lo : Int) (width : Nat) : Prop :=
  ∀ x y, InWindow lo width x → InWindow lo width y → SameChecked i A x y →
    x % (i.modulus : Int) = y % (i.modulus : Int)

theorem single_primary_lane_detects_iff (i : Lane) (A width : Nat) (lo : Int)
    (hA : 0 < A) (hwidth : width ≤ M) :
    Detects i A lo width ↔ width ≤ checkedPeriod i A := by
  constructor
  · intro h
    by_cases hp : width ≤ checkedPeriod i A
    · exact hp
    · have hpos : 0 < checkedPeriod i A := by
        unfold checkedPeriod
        exact Nat.lcm_pos (by cases i <;> decide) hA
      let x := lo + (checkedPeriod i A : Int)
      have hx : InWindow lo width x := by dsimp [x]; omega
      have hy : InWindow lo width lo := by omega
      have he : SameChecked i A x lo := by
        apply (checked_fiber i A x lo).mpr
        rw [show x - lo = (checkedPeriod i A : Int) by dsimp [x]; omega]
        exact Int.dvd_refl _
      have hi := h x lo hx hy he
      have ha : ∀ a ∈ primary, x % (a : Int) = lo % (a : Int) :=
        whole_primary_agreement i x lo (fun a hm => he a (List.mem_cons_of_mem _ hm)) hi
      have hd := (source_readings_iff primary x lo).mp ha
      rw [primary_period] at hd
      have heq := window_eq_of_divides M width lo x lo hwidth hx hy hd
      dsimp [x] at heq
      omega
  · intro hp x y hx hy he
    have h := window_eq_of_divides _ _ lo x y hp hx hy ((checked_fiber i A x y).mp he)
    rw [h]

theorem detects_at_boundary (i : Lane) (A : Nat) (lo : Int)
    (hA : 0 < A) (hP : checkedPeriod i A ≤ M) :
    Detects i A lo (checkedPeriod i A) :=
  (single_primary_lane_detects_iff i A _ lo hA hP).mpr (Nat.le_refl _)

theorem first_failing_width (i : Lane) (A : Nat) (lo : Int)
    (hA : 0 < A) (hP : checkedPeriod i A < M) :
    ¬ Detects i A lo (checkedPeriod i A + 1) := by
  rw [single_primary_lane_detects_iff i A _ lo hA (by omega)]
  omega

def packet (x : Int) : List Int := primary.map (fun (m : Nat) => x % (m : Int))

def changedPacket (i : Lane) (x incorrect : Int) : List Int :=
  primary.map (fun m => if m = i.modulus then incorrect else x % (m : Int))

/-- Semantic clean-codeword checker, leaving implementation cost separate. -/
def Accepts (A : Nat) (lo : Int) (width : Nat) (observed : List Int) (check : Int) : Prop :=
  ∃ y, InWindow lo width y ∧ packet y = observed ∧ y % (A : Int) = check

private theorem lane_mem (i : Lane) : i.modulus ∈ primary := by
  cases i <;> decide

private theorem primary_mem_split (i : Lane) (a : Nat) :
    a ∈ primary ↔ a = i.modulus ∨ a ∈ i.others := by
  cases i <;> simp [Lane.others, primary, Lane.modulus] <;> omega

private theorem other_lane_differs (i : Lane) {a : Nat} (h : a ∈ i.others) :
    a ≠ i.modulus := by
  cases i <;> simp [Lane.others, primary, Lane.modulus] at h ⊢ <;> omega

theorem detects_iff_rejects (i : Lane) (A width : Nat) (lo : Int) :
    Detects i A lo width ↔
      ∀ x, InWindow lo width x → ∀ v, v ≠ x % (i.modulus : Int) →
        ¬ Accepts A lo width (changedPacket i x v) (x % (A : Int)) := by
  constructor
  · intro h x hx v hv accept
    obtain ⟨y, hy, hw, hc⟩ := accept
    have hm := List.map_inj_left.mp hw
    have hchecked : SameChecked i A x y := by
      intro a ha
      rcases List.mem_cons.mp ha with hA | ha
      · subst a
        exact hc.symm
      · have hp := (primary_mem_split i a).mpr (Or.inr ha)
        simpa only [if_neg (other_lane_differs i ha)] using (hm a hp).symm
    have he : y % (i.modulus : Int) = v := by
      simpa only [if_pos rfl] using hm i.modulus (lane_mem i)
    exact hv (he.symm.trans (h x y hx hy hchecked).symm)
  · intro h x y hx hy hc
    by_cases hi : x % (i.modulus : Int) = y % (i.modulus : Int)
    · exact hi
    · exfalso
      apply h x hx _ (Ne.symm hi)
      refine ⟨y, hy, ?_, (hc A (List.mem_cons_self ..)).symm⟩
      apply List.map_inj_left.mpr
      intro a hp
      rcases (primary_mem_split i a).mp hp with hi | ha
      · subst a
        simp
      · simpa only [if_neg (other_lane_differs i ha)] using
          (hc a (List.mem_cons_of_mem _ ha)).symm

theorem clean_checker_window_iff (i : Lane) (A width : Nat) (lo : Int)
    (hA : 0 < A) (hwidth : width ≤ M) :
    (∀ x, InWindow lo width x → ∀ v, v ≠ x % (i.modulus : Int) →
      ¬ Accepts A lo width (changedPacket i x v) (x % (A : Int))) ↔
      width ≤ Nat.lcm (M / i.modulus) A := by
  rw [← detects_iff_rejects]
  exact single_primary_lane_detects_iff i A width lo hA hwidth

theorem checker121_undetected13 :
    SameChecked .thirteen 121 0 25410 ∧ (0 : Int) % 13 ≠ 25410 % 13 := by
  rw [checked_fiber]
  decide +kernel

theorem checker17_correction_ambiguous :
    (0 : Int) % 17 = 3570 % 17 ∧
    changedPacket .eleven 0 6 = changedPacket .thirteen 3570 0 ∧
    changedPacket .eleven 0 6 ≠ packet 0 ∧
    changedPacket .thirteen 3570 0 ≠ packet 3570 := by
  decide

theorem checker484_correction_ambiguous :
    (0 : Int) % 484 = 7260 % 484 ∧
    changedPacket .seven 0 1 = changedPacket .thirteen 7260 0 ∧
    changedPacket .seven 0 1 ≠ packet 0 ∧
    changedPacket .thirteen 7260 0 ≠ packet 7260 := by
  decide

def lanes : List Lane := [.two, .three, .five, .seven, .eleven, .thirteen]

theorem full_window_periods :
    ([4,17,121,484] : List Nat).map (fun A => lanes.map (fun i => checkedPeriod i A)) =
      [[60060,20020,12012,8580,5460,4620], [255255,170170,102102,72930,46410,39270],
       [165165,110110,66066,47190,330330,25410], [660660,220220,132132,94380,660660,50820]] := by
  decide +kernel

end KElimination.PrimaryFaultDetection

#print axioms KElimination.PrimaryFaultDetection.primary_period
#print axioms KElimination.PrimaryFaultDetection.omitted_period
#print axioms KElimination.PrimaryFaultDetection.checked_fiber
#print axioms KElimination.PrimaryFaultDetection.single_primary_lane_detects_iff
#print axioms KElimination.PrimaryFaultDetection.detects_at_boundary
#print axioms KElimination.PrimaryFaultDetection.first_failing_width
#print axioms KElimination.PrimaryFaultDetection.detects_iff_rejects
#print axioms KElimination.PrimaryFaultDetection.clean_checker_window_iff
#print axioms KElimination.PrimaryFaultDetection.checker121_undetected13
#print axioms KElimination.PrimaryFaultDetection.checker17_correction_ambiguous
#print axioms KElimination.PrimaryFaultDetection.checker484_correction_ambiguous
#print axioms KElimination.PrimaryFaultDetection.full_window_periods
