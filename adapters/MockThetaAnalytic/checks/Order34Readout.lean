import WindingEngine

/-! Signed, executable phase queries at the fixed primary and the declared sisters.
The caller supplies a canonical six-lane shell observation and bound sister readings. -/

namespace KElimination.Order34Readout
open IntegerSpecialization WindingEngine ProfiniteObservations

def starClass (r s : Int) : Int := query r s 60061 (-2)

def q17 (r s : Int) : Int := starClass r s % 17

def phase34 (r s : Int) : Int :=
  targetLaneProjection (r % 34) (q17 r s) (30030 % 34) 34

def phase10 (r : Int) : Int :=
  targetLaneProjection (r % 10) 0 (30030 % 10) 10

theorem star_signed (X : Int) :
    starClass (X % 30030) (X % 60061) = (X / 30030) % 60061 :=
  star_winding 30030 2 1 X (Or.inl rfl)

theorem q17_signed (X : Int) :
    q17 (X % 30030) (X % 60061) = (X / 30030) % 17 := by
  unfold q17
  rw [star_signed]
  omega

theorem phases_signed (X : Int) :
    phase34 (X % 30030) (X % 60061) = X % 34 ∧ phase10 (X % 30030) = X % 10 := by
  constructor
  · unfold phase34
    have h := (transduction_lane_iff 30030 34 (by decide) (X % 30030) (X / 30030)
      (q17 (X % 30030) (X % 60061))).mpr
      (by change _ % 17 = _ % 17; rw [q17_signed, Int.emod_emod])
    exact h.trans (congrArg (fun n : Int => n % 34) (Int.emod_add_mul_ediv X 30030))
  · unfold phase10 targetLaneProjection
    omega

def mixedTargets : List Nat := [34, 7066, 4, 34, 10]

/-- Lift evidence is requested by the ordered tray only at its four declared moduli. -/
def mixed (r star sister4 : Int) : List Int :=
  transduceTray 30030 mixedTargets (fun b => r % b) fun b =>
    if b = 34 then q17 r star
    else if b = 7066 then starClass r star % 3533
    else if b = 4 then nonunitQuery (r % 4) sister4 4 2 1
    else 0

theorem mixed_signed (X : Int) :
    mixed (X % 30030) (X % 60061) (X % 4) =
      mixedTargets.map (fun b : Nat => X % (b : Int)) := by
  have h := phases_signed X
  have h4 := transduction_from_sister 30030 4 4 (by decide) (by decide) X 1
    (by decide) (by decide)
  have h7066 := (transduction_lane_iff 30030 7066 (by decide)
    (X % 30030) (X / 30030) (starClass (X % 30030) (X % 60061) % 3533)).mpr
    (by change _ % 3533 = _ % 3533; rw [star_signed]; omega)
  have eq7066 := h7066.trans (congrArg (fun n : Int => n % 7066) (Int.emod_add_mul_ediv X 30030))
  change [phase34 _ _, _, _, phase34 _ _, phase10 _] = [_, _, _, _, _]
  have join {x y : Int} {xs ys : List Int} (he : x = y) (ht : xs = ys) : x :: xs = y :: ys := by
    rw [he, ht]
  exact join h.1 (join eq7066 (join h4 (join h.1 (join h.2 rfl))))

end KElimination.Order34Readout
