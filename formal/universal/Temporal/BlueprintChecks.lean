import StarLift.Adjacent
import StarLift.Nonunit
import StarLift.Decoding
import Temporal.ShadowEntropy
import WindingEngine

/-! Exact blueprint checks with negative controls. These are finite examples
    and consequences of general theorems, not a physical interpretation. -/
namespace Temporal.BlueprintChecks

/-- T28: a composite adjacent-form anchor has the inspection inverse. -/
theorem t28_composite_inverse : ((-4 : Int) * 36) % 145 = 1 := by decide

/-- T29 for every signed source, multiplier and shell. -/
theorem t29_star_winding (M c X : Int) :
    KElimination.IntegerSpecialization.query
      (X % M) (X % (c * M + 1)) (c * M + 1) (-c) =
      (X / M) % (c * M + 1) := by
  simpa using KElimination.WindingEngine.star_winding M c 1 X (Or.inl rfl)

/-- T33 checks authentic same-source readings for the shared divisor 5. -/
theorem t33_resolution (X : Int) :
    5 ∣ X % 365 - (X % 260) % 365 ∧
    StarLift.negativeNonunitQuery ((X % 260) % 365) (X % 365) 365 5 66 =
      (-(X / 260)) % 73 := by
  have h := StarLift.negative_nonunit_chart_query X (X % 260) ((X % 260) % 365)
    (X % 365) 260 365 5 66 (X / 260)
    (Int.emod_add_mul_ediv X 260).symm rfl rfl (by decide) (by decide) (by decide) (by decide)
  exact h

/-- T34: each self-lift rung has the ordinary adjacent inspection inverse. -/
theorem t34_lifted_inverse (P : Int) :
    ((-1 : Int) * (P * (P + 1))) % (P * (P + 1) + 1) =
      1 % (P * (P + 1) + 1) := by
  simpa using KElimination.WindingEngine.star_inverse (P * (P + 1)) 1 1 (Or.inl rfl)

/-- Non-coprime phase lanes can still be injective on a shorter lap:
    their joint period is 60, not the product 240. -/
theorem noncoprime_collision :
    (0 : Int) % 4 = 60 % 4 ∧ (0 : Int) % 6 = 60 % 6 ∧
      (0 : Int) % 10 = 60 % 10 := by decide

/-- A translation is bijective but fails the defining zero law for a ring map. -/
theorem successor_not_ring_hom : (0 : Int) + 1 ≠ 0 := by decide

/-- A unit carry bound does not apply to a step of arbitrary size. -/
theorem arbitrary_step_counterexample : (108 : Int) / 36 - 0 / 36 = 3 := by decide

#print axioms StarLift.positive_adjacent_congruence
#print axioms StarLift.negative_adjacent_congruence
#print axioms StarLift.negative_nonunit_chart_query
#print axioms StarLift.negative_decode_exact
#print axioms Temporal.ShadowEntropy.clean_step_bijection
#print axioms Temporal.ShadowEntropy.fiberPoint_injective
#print axioms Temporal.ShadowEntropy.fiberPoint_surjective
#print axioms Temporal.ShadowEntropy.forward_winding
#print axioms Temporal.ShadowEntropy.backward_winding
#print axioms Temporal.BlueprintChecks.t33_resolution
end Temporal.BlueprintChecks
