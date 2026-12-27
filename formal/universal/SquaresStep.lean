import WindingEngine

/-!
# The squares-table step as the fifth operator

Ramanujan, Collected Papers 18, table of f_2s (sums of 2s squares), equation (147).
The n-th product of a line starts at address n with reading 1, so the reading of the
source at the second address is

    V(2) = k₂ + m * k₁,

with k₁, k₂ the first two coefficients of the line and m the reading of the first
product at the second address (m = 20 for 22 squares, the exponent of f^20(-q)).
That is `r + M * k` of `transduction_lane_iff` with M = m, r = k₂, k = k₁.
Nothing here is new mathematics: each statement is the repo's lane theorem, or its
kernel lemma, at these names.
-/

namespace KElimination.SquaresStep

open IntegerSpecialization ProfiniteObservations WindingEngine

/-- The reading at the second address comes out right on tray `b` from the second
coefficient and a supplied first coefficient `q` exactly when `q` agrees with the
first coefficient modulo the reduced period `b / gcd(m, b)`. -/
theorem coefficient_step_iff (m b : Nat) (hb : 0 < b) (k₂ k₁ q : Int) :
    targetLaneProjection (k₂ % b) q ((m : Int) % b) b = (k₂ + (m : Int) * k₁) % b ↔
      quotientObservation (reducedTargetPeriod m b) q =
        quotientObservation (reducedTargetPeriod m b) k₁ :=
  transduction_lane_iff m b hb k₂ k₁ q

/-- The same condition read the other way: the second coefficient derived as
`V(2) - m * q` is right on tray `b` exactly when `q` agrees with the first
coefficient modulo `b / gcd(m, b)`. -/
theorem derived_coefficient_iff (m b : Nat) (hb : 0 < b) (k₂ k₁ q : Int) :
    ((k₂ + (m : Int) * k₁) - (m : Int) * q) % b = k₂ % b ↔
      quotientObservation (reducedTargetPeriod m b) k₁ =
        quotientObservation (reducedTargetPeriod m b) q := by
  rw [Int.emod_eq_emod_iff_emod_sub_eq_zero, ← Int.dvd_iff_emod_eq_zero,
    quotient_observation_eq_iff]
  have h : (k₂ + (m : Int) * k₁) - (m : Int) * q - k₂ = (m : Int) * (k₁ - q) := by
    grind
  rw [h]
  exact CoupledAnchors.int_reduced_kernel m b (k₁ - q) hb

/-- 22 squares: 50521 f₂₂ = 1109416 f²⁰(-q) f²(q²) - 944768 f²⁶(q²)/f⁴(-q).
The reading at address 2 is 21243552 = -944768 + 20 * 1109416. -/
theorem squares22_reading : (-944768 : Int) + 20 * 1109416 = 21243552 := by decide

/-- 22 squares, any tray `b`, any supplied first coefficient `q`. -/
theorem squares22_step (b : Nat) (hb : 0 < b) (q : Int) :
    ((21243552 : Int) - 20 * q) % b = (-944768 : Int) % b ↔
      quotientObservation (reducedTargetPeriod 20 b) 1109416 =
        quotientObservation (reducedTargetPeriod 20 b) q := by
  have h := derived_coefficient_iff 20 b hb (-944768) 1109416 q
  simpa using h

/-- The printed pair (1103272, -821888) satisfies the step exactly, as integers. -/
theorem squares22_printed_step : (21243552 : Int) - 20 * 1103272 = -821888 := by decide

/-- The printed first coefficient has 2^13 where the true one has 2^11. -/
theorem squares22_printed_first :
    (1103272 : Int) = 22 * 50521 - (2 ^ 13 - 2) ∧ (1109416 : Int) = 22 * 50521 - (2 ^ 11 - 2) := by
  decide

/-- So the printed second coefficient is right on tray `b` exactly when
`b / gcd(20, b)` divides 6144 = 2^13 - 2^11. -/
theorem squares22_printed_second_right_iff (b : Nat) (hb : 0 < b) :
    (-821888 : Int) % b = (-944768 : Int) % b ↔
      ((reducedTargetPeriod 20 b : Nat) : Int) ∣ (6144 : Int) := by
  have h := squares22_step b hb 1103272
  rw [quotient_observation_eq_iff] at h
  have e : (21243552 : Int) - 20 * 1103272 = -821888 := by decide
  rw [e] at h
  have e2 : (1109416 : Int) - 1103272 = 6144 := by decide
  rw [e2] at h
  exact h

/-- Lanes 2, 3 and 5 read the printed second coefficient right; lanes 7, 11 and 13 do not. -/
theorem squares22_printed_second_on_safe_basis :
    (-821888 : Int) % 2 = (-944768 : Int) % 2 ∧ (-821888 : Int) % 3 = (-944768 : Int) % 3 ∧
    (-821888 : Int) % 5 = (-944768 : Int) % 5 ∧ (-821888 : Int) % 7 ≠ (-944768 : Int) % 7 ∧
    (-821888 : Int) % 11 ≠ (-944768 : Int) % 11 ∧ (-821888 : Int) % 13 ≠ (-944768 : Int) % 13 := by
  decide

/-- The printed first coefficient is right on lanes 2 and 3 and not on lane 5:
on lane 5 the reduced period is 1, so the second coefficient asks nothing of the first. -/
theorem squares22_printed_first_on_safe_basis :
    (1103272 : Int) % 2 = (1109416 : Int) % 2 ∧ (1103272 : Int) % 3 = (1109416 : Int) % 3 ∧
    (1103272 : Int) % 5 ≠ (1109416 : Int) % 5 ∧ reducedTargetPeriod 20 5 = 1 ∧
    reducedTargetPeriod 20 2 = 1 := by
  decide

/-- The star read of the same step.  On the tray next to the multiplier, `m + 1`, the
multiplier reads -1, so the first coefficient is the second coefficient minus the reading
at address 2: one subtraction, the inverse -1 by inspection. -/
theorem star_read_of_step (m : Nat) (k₂ k₁ : Int) :
    (k₂ - (k₂ + (m : Int) * k₁)) % ((m : Int) + 1) = k₁ % ((m : Int) + 1) := by
  rw [Int.emod_eq_emod_iff_emod_sub_eq_zero, ← Int.dvd_iff_emod_eq_zero]
  refine ⟨-k₁, ?_⟩
  grind

/-- 30 squares: 199360981 f₃₀ = 5980796664 f³⁶(-q)/f⁶(q²) - 42401497344 f¹²(-q) f¹⁸(q²) + ⋯.
The multiplier is 36, the exponent of f³⁶(-q), and its star anchor is 37. -/
theorem squares30_reading : (-42401497344 : Int) + 36 * 5980796664 = 172907182560 := by decide

/-- The 36/37 star read in the 30-squares line. -/
theorem squares30_star_read_36_37 :
    ((-42401497344 : Int) - 172907182560) % 37 = (5980796664 : Int) % 37 := by
  have h := star_read_of_step 36 (-42401497344) 5980796664
  have e : (-42401497344 : Int) + ((36 : Nat) : Int) * 5980796664 = 172907182560 := by decide
  rw [e] at h
  exact h

end KElimination.SquaresStep

#print axioms KElimination.SquaresStep.coefficient_step_iff
#print axioms KElimination.SquaresStep.derived_coefficient_iff
#print axioms KElimination.SquaresStep.squares22_reading
#print axioms KElimination.SquaresStep.squares22_step
#print axioms KElimination.SquaresStep.squares22_printed_step
#print axioms KElimination.SquaresStep.squares22_printed_first
#print axioms KElimination.SquaresStep.squares22_printed_second_right_iff
#print axioms KElimination.SquaresStep.squares22_printed_second_on_safe_basis
#print axioms KElimination.SquaresStep.squares22_printed_first_on_safe_basis
#print axioms KElimination.SquaresStep.star_read_of_step
#print axioms KElimination.SquaresStep.squares30_reading
#print axioms KElimination.SquaresStep.squares30_star_read_36_37
