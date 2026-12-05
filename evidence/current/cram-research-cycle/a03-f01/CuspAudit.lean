import FOREvenRoot

noncomputable section

open Complex Filter MockThetaAnalytic KElimination.QuantumRadial
open scoped Topology

namespace TheoryA03

theorem compensated_at_neg_one :
    Tendsto (fun t : ℝ => radialF (-(t : ℂ)) + radialB (-(t : ℂ)))
      (𝓝[<] (1 : ℝ)) (𝓝 (4 : ℂ)) := by
  have h := radialF_compensated_tendsto_boundary_of_half_power
    (ζ := (-1 : ℂ)) (k := 1) (by norm_num)
  simpa only [pow_one, mul_neg_one, neg_one_mul, sub_neg_eq_add,
    boundaryValue_at_neg_one] using h

theorem compensated_at_i :
    Tendsto (fun t : ℝ => radialF ((t : ℂ) * I) - radialB ((t : ℂ) * I))
      (𝓝[<] (1 : ℝ)) (𝓝 (4 * I)) := by
  have h := radialF_compensated_tendsto_boundary_of_half_power
    (ζ := I) (k := 2) I_sq
  rw [boundaryValue_at_fourth_root I I_sq] at h
  have hsign : (-1 : ℂ)^2 = 1 := by norm_num
  simpa only [hsign, one_mul] using h

/-- Totalized inversion in Lean makes the summands with a zero denominator
vanish at the boundary. This calculation is distinct from the radial limit. -/
theorem totalized_radialF_of_half_power {q : ℂ} {k : ℕ} (hk : 0 < k)
    (hq : q^k = -1) :
    radialF q = ∑ n ∈ Finset.range k, q^(n*n) /
      (∏ j ∈ Finset.range n, (1 + q^(j+1))^2) := by
  unfold radialF
  apply tsum_eq_sum
  intro n hn
  have hj : k - 1 ∈ Finset.range n := by
    simp only [Finset.mem_range] at hn ⊢
    omega
  have hzero : (1 + q ^ ((k - 1) + 1))^2 = 0 := by
    rw [Nat.sub_add_cancel (by omega : 1 ≤ k), hq, add_neg_cancel, zero_pow (by decide)]
  rw [Finset.prod_eq_zero hj hzero, div_zero]

theorem totalized_radialF_at_neg_one : radialF (-1 : ℂ) = 1 := by
  rw [totalized_radialF_of_half_power (k := 1) (by decide) (by norm_num)]
  simp

theorem totalized_radialF_at_i : radialF I = (3 : ℂ) / 2 := by
  rw [totalized_radialF_of_half_power (k := 2) (by decide) I_sq]
  simp only [Finset.sum_range_succ, Finset.sum_range_zero, Finset.prod_range_succ,
    Finset.prod_range_zero, zero_mul, one_mul, pow_zero, div_one, zero_add, pow_one]
  have hden : (1 + I)^2 = 2 * I := by rw [add_sq, I_sq]; ring
  rw [hden]
  field_simp [I_ne_zero]
  ring

end TheoryA03

#print MockThetaAnalytic.radialB
#check MockThetaAnalytic.radialB_eq_pochhammers
#check MockThetaAnalytic.radialPlus_mul_radialB_eq_gauss
#check MockThetaAnalytic.watson_compensated_identity
#check MockThetaAnalytic.watson_compensated_sub_identity
#check MockThetaAnalytic.watsonPhi_radial_limit_of_odd
#check MockThetaAnalytic.watsonPsi_radial_limit_of_even
#check MockThetaAnalytic.watsonFiniteBoundary_eq_boundaryValue
#check MockThetaAnalytic.radialF_compensated_tendsto_boundary_of_half_power
#check TheoryA03.compensated_at_neg_one
#check TheoryA03.compensated_at_i
#check TheoryA03.totalized_radialF_at_neg_one
#check TheoryA03.totalized_radialF_at_i
#print axioms MockThetaAnalytic.radialF_compensated_tendsto_boundary
#print axioms TheoryA03.compensated_at_neg_one
#print axioms TheoryA03.compensated_at_i
#print axioms TheoryA03.totalized_radialF_of_half_power
#print axioms TheoryA03.totalized_radialF_at_neg_one
#print axioms TheoryA03.totalized_radialF_at_i
