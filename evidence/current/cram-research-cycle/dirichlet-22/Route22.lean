import WindingEngine
import MockThetaShadow

namespace KElimination.Dirichlet22
open IntegerSpecialization WindingEngine

/-- Table on canonical residues. Its agreement with the Legendre symbol is proved in Gauss22. -/
def weight (r : Int) : Int :=
  if r = 0 then 0 else if r ∈ ([1,3,4,5,9] : List Int) then 1 else -1

def chi (x : Int) : Int := weight (x % 11)
def induced (x : Int) : Int := if x % 2 = 0 then 0 else chi x

/-- Two primary lane values, in their declared order. -/
def read22 (parity eleven : Int) : Int :=
  targetLaneProjection (eleven % 11) ((parity - eleven % 11) % 2) 11 22

theorem read22_correct (x parity eleven : Int)
    (hp : parity = x % 2) (he : eleven = x % 11) :
    read22 parity eleven = x % 22 := by
  subst parity; subst eleven
  unfold read22 targetLaneProjection
  omega

theorem reduced_period : ProfiniteObservations.reducedTargetPeriod 30030 22 = 1 := by decide

theorem primary_transduction (x q : Int) :
    transduceTray 30030 [22] (fun b => (x % 30030) % b) (fun _ => q) =
    [read22 (x % 2) (x % 11)] := by
  rw [read22_correct x _ _ rfl rfl]
  change [(((x % 30030) % 22) + (30030 % 22) * (q % 22)) % 22] = [x % 22]
  have h : (30030:Int) % 22 = 0 := by decide
  rw [h,Int.zero_mul,Int.add_zero]
  congr 1
  omega

theorem route (x parity eleven : Int) (hp : parity = x % 2) (he : eleven = x % 11) :
    chi (read22 parity eleven) = chi x ∧ induced (read22 parity eleven) = induced x := by
  rw [read22_correct x _ _ hp he]
  have h₁ : x % 22 % 11 = x % 11 := by omega
  have h₂ : x % 22 % 2 = x % 2 := by omega
  simp only [chi,induced,h₁,h₂,true_and]

def moment (w : Int → Int) (q j : Nat) : Int :=
  ((List.range q).map fun (i : Nat) => (((i:Int)+1)^j) * w (i+1)).sum

theorem moments :
    (moment chi 11 0, moment chi 11 1, moment chi 11 2) = (0,-11,-121) ∧
    (moment induced 22 0, moment induced 22 1, moment induced 22 2) = (0,-44,-968) ∧
    chi 2 = -1 ∧ chi (-1) = -1 := by decide +kernel

/-- Numerator with denominator 2q in the first Bernoulli special value. -/
def bernoulliNumerator (w : Int → Int) (q : Nat) : Int :=
  (q:Int) * moment w q 0 - 2 * moment w q 1

theorem cleared_values : bernoulliNumerator chi 11 = 22 ∧
    bernoulliNumerator induced 22 = 88 := by decide +kernel

/-- Restricted observers delete one logical lane for the collision test. -/
theorem omitted_lanes :
    (1:Int) % 15015 = 15016 % 15015 ∧ chi 1 = chi 15016 ∧
    induced 1 = 1 ∧ induced 15016 = 0 ∧
    (5:Int) % 2730 = 2735 % 2730 ∧ induced 5 = 1 ∧ induced 2735 = -1 := by decide +kernel

theorem degree_mask (r : Fin 11) :
    (∃ d : Nat, d % 11 = r.val ∧ MockThetaShadow.shadowCoeff d ≠ 0) ↔
    chi (r.val : Int) ≠ -1 := by
  rw [MockThetaShadow.shadowCoeff_sector_support_iff]
  revert r; decide +kernel

theorem multiplier_control :
    chi 1 = chi 23 ∧ induced 1 = induced 23 ∧
    MockThetaShadow.shadowWeight 1 = 1 ∧ MockThetaShadow.shadowWeight 23 = -23 ∧
    chi 11 = 0 ∧ MockThetaShadow.shadowWeight 11 = -11 := by decide +kernel

end KElimination.Dirichlet22
