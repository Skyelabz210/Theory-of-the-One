import ProfiniteObservations
import Mathlib.Data.ZMod.Basic

/-! The six primary coordinates give a complete ring chart of one residue
class modulo 30030. This equivalence specifies the primary address space. -/

namespace KElimination.ProfiniteObservations.SafeBasisCRT

abbrev Lanes := ZMod 2 × ZMod 3 × ZMod 5 × ZMod 7 × ZMod 11 × ZMod 13

/-- The fixed primary has exactly one class for each tuple of six residues. -/
def coordinates : ZMod selectedPrimary ≃+* Lanes :=
  (ZMod.chineseRemainder (m := 2) (n := 15015) (by decide)).trans <|
    (RingEquiv.refl _).prodCongr <|
    (ZMod.chineseRemainder (m := 3) (n := 5005) (by decide)).trans <|
    (RingEquiv.refl _).prodCongr <|
    (ZMod.chineseRemainder (m := 5) (n := 1001) (by decide)).trans <|
    (RingEquiv.refl _).prodCongr <|
    (ZMod.chineseRemainder (m := 7) (n := 143) (by decide)).trans <|
    (RingEquiv.refl _).prodCongr <|
    ZMod.chineseRemainder (m := 11) (n := 13) (by decide)

/-- On a signed common source the forward map reads its six usual residues. -/
theorem reads_signed (x : ℤ) :
    coordinates (x : ZMod selectedPrimary) =
      ((x : ZMod 2), (x : ZMod 3), (x : ZMod 5), (x : ZMod 7),
        (x : ZMod 11), (x : ZMod 13)) := by
  rw [map_intCast]
  rfl

theorem unique_address (v : Lanes) : ∃! r : ZMod selectedPrimary, coordinates r = v :=
  coordinates.bijective.existsUnique v

/-- Removing any one primary lane aliases zero and the product of the other
five. The omitted coordinate distinguishes those two signed-source addresses. -/
theorem omitted_lane_collision (p : ℕ) (hp : p ∈ ([2, 3, 5, 7, 11, 13] : List ℕ)) :
    let others := ([2, 3, 5, 7, 11, 13] : List ℕ).erase p
    others.map (fun q => (selectedPrimary / p) % q) = others.map (fun _ => 0) ∧
      (selectedPrimary / p) % p ≠ 0 := by
  simp only [List.mem_cons, List.not_mem_nil, or_false] at hp
  rcases hp with rfl | rfl | rfl | rfl | rfl | rfl <;> decide

end KElimination.ProfiniteObservations.SafeBasisCRT
