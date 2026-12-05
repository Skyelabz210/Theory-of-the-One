import CoupledAnchors
import PartitionLanes

namespace KElimination.PartitionRecovery

open CoupledAnchors

def readings (lanes : List Nat) (x : Nat) : List Nat :=
  lanes.map (fun m => x % m)

private theorem readings_equal_iff (lanes : List Nat) (x y : Nat) :
    readings lanes x = readings lanes y ↔ ∀ a ∈ lanes, x % a = y % a := by
  induction lanes with
  | nil => simp [readings]
  | cons a as ih =>
    change (x % a :: readings as x = y % a :: readings as y) ↔ _
    simp [ih]

/-- The exact collision relation for same-count readings, also for shared factors. -/
theorem readings_iff_period (lanes : List Nat) (x y : Nat) :
    readings lanes x = readings lanes y ↔ x % anchorLCM lanes = y % anchorLCM lanes := by
  rw [readings_equal_iff]
  have castMod (m : Nat) :
      (x % m = y % m) ↔ ((x : Int) % m = (y : Int) % m) := by
    omega
  rw [castMod]
  calc
    (∀ a ∈ lanes, x % a = y % a) ↔
        (∀ a ∈ lanes, (x : Int) % a = (y : Int) % a) :=
      forall_congr' (fun a => forall_congr' (fun _ => castMod a))
    _ ↔ (anchorLCM lanes : Int) ∣ (x : Int) - y := source_readings_iff lanes x y
    _ ↔ (x : Int) % anchorLCM lanes = (y : Int) % anchorLCM lanes := by
      rw [Int.emod_eq_emod_iff_emod_sub_eq_zero, Int.dvd_iff_emod_eq_zero]

/-- The authenticated packet identifies one and only one number in [0, period). -/
theorem unique_bounded_recovery (lanes : List Nat) (x : Nat)
    (hpos : ∀ a ∈ lanes, 0 < a) :
    ∃ r, r < anchorLCM lanes ∧ readings lanes r = readings lanes x ∧
      ∀ y, y < anchorLCM lanes → readings lanes y = readings lanes x → y = r := by
  refine ⟨x % anchorLCM lanes, Nat.mod_lt _ (anchor_lcm_pos lanes hpos), ?_, ?_⟩
  · exact (readings_iff_period lanes _ _).mpr (Nat.mod_mod _ _)
  · intro y hy he
    have hmod := (readings_iff_period lanes _ _).mp he
    simpa only [Nat.mod_eq_of_lt hy] using hmod

theorem computed_partition_packet_recovers (lanes : List Nat) (n : Nat)
    (h : (PartitionCrank11.partitions n).length < anchorLCM lanes) :
    ∀ y < anchorLCM lanes,
      readings lanes y = lanes.map (fun m => PartitionLanes.laneCount m n n) →
        y = (PartitionCrank11.partitions n).length := by
  intro y hy he
  rw [PartitionLanes.ordered_packet_exact] at he
  have he' := (readings_iff_period lanes y (PartitionCrank11.partitions n).length).mp he
  simpa only [Nat.mod_eq_of_lt hy, Nat.mod_eq_of_lt h] using he'

/-- The period is the least positive reading alias of zero. -/
theorem first_alias (lanes : List Nat) (hpos : ∀ a ∈ lanes, 0 < a) :
    0 < anchorLCM lanes ∧ readings lanes (anchorLCM lanes) = readings lanes 0 ∧
      ∀ y, 0 < y → readings lanes y = readings lanes 0 → anchorLCM lanes ≤ y := by
  refine ⟨anchor_lcm_pos lanes hpos, (readings_iff_period lanes _ _).mpr (by simp), ?_⟩
  intro y hy he
  have hmod := (readings_iff_period lanes _ _).mp he
  exact Nat.le_of_dvd hy (Nat.dvd_of_mod_eq_zero (by simpa using hmod))

def laneProduct : List Nat → Nat
  | [] => 1
  | a :: as => a * laneProduct as

private theorem coprime_product (a : Nat) (lanes : List Nat)
    (h : ∀ m ∈ lanes, Nat.Coprime a m) : Nat.Coprime a (laneProduct lanes) := by
  induction lanes with
  | nil => simp [Nat.Coprime, laneProduct]
  | cons m ms ih =>
    exact (Nat.coprime_mul_iff_right).mpr
      ⟨h m (by simp), ih (fun b hb => h b (by simp [hb]))⟩

/-- Independent coprime lanes have product period. -/
theorem pairwise_period (lanes : List Nat) (h : lanes.Pairwise Nat.Coprime) :
    anchorLCM lanes = laneProduct lanes := by
  induction lanes with
  | nil => rfl
  | cons a as ih =>
    have ⟨ha, ht⟩ := List.pairwise_cons.mp h
    rw [anchorLCM, ih ht, laneProduct]
    exact Nat.lcm_eq_mul_iff.mpr (Or.inr (Or.inr (coprime_product a as ha)))

def overlap : List Nat := [2,3,5,7,11,13,4,121]

theorem named_periods :
    anchorLCM PartitionLanes.safeBasis = 30030 ∧
    anchorLCM [6,35,143] = 30030 ∧
    anchorLCM overlap = 660660 := by
  decide

theorem true_period_alias_controls :
    readings PartitionLanes.safeBasis 31185 = readings PartitionLanes.safeBasis 1155 ∧
    readings overlap 715220 = readings overlap 54560 ∧
    readings overlap 31185 ≠ readings overlap 1155 := by
  decide

end KElimination.PartitionRecovery

#print axioms KElimination.PartitionRecovery.readings_iff_period
#print axioms KElimination.PartitionRecovery.unique_bounded_recovery
#print axioms KElimination.PartitionRecovery.computed_partition_packet_recovers
#print axioms KElimination.PartitionRecovery.first_alias
#print axioms KElimination.PartitionRecovery.pairwise_period
#print axioms KElimination.PartitionRecovery.named_periods
#print axioms KElimination.PartitionRecovery.true_period_alias_controls
