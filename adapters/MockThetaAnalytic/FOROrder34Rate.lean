import FOROrder34
import FORPhiRate

/-! Explicit rate for the compensated radial limit of the actual third-order f at primitive
34th roots. The compensated sum `radialF + radialB` equals `2 φ(-q)` inside the disc, and the
endpoint value is `2 φ(ζ)`, so the rate of `φ` transfers with the factor two. -/

noncomputable section
namespace MockThetaAnalytic
open Complex Filter KElimination.QuantumRadial
open scoped Topology

/-- The FOR boundary value at a primitive 34th root is twice the endpoint value of φ. -/
theorem two_mul_watsonPhi_eq_boundaryValue34 (ζ : ℂ) (hζ : IsPrimitiveRoot ζ 34) :
    2 * watsonPhi ζ = boundaryValue 17 ζ := by
  rw [watsonPhi_eq_two_mul_sum ζ hζ, ← mul_assoc]
  norm_num
  exact watsonPhi_head34 ζ hζ

/-- Radial rate of the compensated sum at every primitive 34th root, with the explicit constant
`2 * phiRateConstant ζ`. -/
theorem radialF_add_radialB_rate_order34 (ζ : ℂ) (hζ : IsPrimitiveRoot ζ 34)
    (t : ℝ) (ht : 0 < t) (ht' : t < 1) :
    ‖radialF ((t : ℂ) * ζ) + radialB ((t : ℂ) * ζ) - boundaryValue 17 ζ‖ ≤
      2 * phiRateConstant ζ * (1 - t) := by
  have hq : ‖(t : ℂ) * ζ‖ < 1 := by
    simpa [norm_mul, hζ.norm'_eq_one (by decide), abs_of_pos ht] using ht'
  rw [watson_compensated_identity _ hq, ← two_mul_watsonPhi_eq_boundaryValue34 ζ hζ,
    ← mul_sub, norm_mul]
  have h := watsonPhi_radial_rate ζ hζ t ht ht'.le
  have h2 : ‖(2 : ℂ)‖ = 2 := by simp
  rw [h2]
  nlinarith [h]

end MockThetaAnalytic
