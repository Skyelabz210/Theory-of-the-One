import FOREvenRoot
import checks.Order34Kernel

noncomputable section

open Complex Filter MockThetaAnalytic KElimination.QuantumRadial
open scoped Topology

/-- Explicit order-10 input limit, specialized from the general even-root theorem. -/
theorem order10_compensated_positive :
    Tendsto (fun t : ℝ => radialF ((t : ℂ) * integerNome (1/10)) +
      radialB ((t : ℂ) * integerNome (1/10))) (𝓝[<] (1 : ℝ))
      (𝓝 (boundaryValue 5 (integerNome (1/10)))) := by
  have hζ : IsPrimitiveRoot (integerNome (1/10)) (2 * 5) := by
    simpa [integerNome, mul_one_div] using Complex.isPrimitiveRoot_exp 10 (by decide)
  have hsign : (-1 : ℂ)^5 = -1 := by norm_num
  simpa only [hsign, neg_one_mul, sub_neg_eq_add] using
    (radialF_compensated_tendsto_boundary (k := 5) (by decide) hζ)

#check boundaryValue_cyclotomic10
#check boundaryValue_cyclotomic34
#check fktyPhi_neg_one_div_34
#check fktyPhi_neg_one_div_10
#check transportMatrix34_cusps
#check transportMatrix34_multiplier
#check fktyTheta_eq_xiHalf
#check fkty_defect34_eq_period
#check boundary34_from_period_and_ten_unconditional
#check normalizedPacketDefect_eq_period_unconditional
#check radialF_add_radialB_tendsto_order34
#check order10_compensated_positive
#check fPackets34_tendsto_order10_period_unconditional
#check translated_tail_4267
#print axioms boundaryValue_cyclotomic10
#print axioms boundaryValue_cyclotomic34
#print axioms fkty_defect34_eq_period
#print axioms boundary34_from_period_and_ten_unconditional
#print axioms normalizedPacketDefect_eq_period_unconditional
#print axioms radialF_add_radialB_tendsto_order34
#print axioms order10_compensated_positive
#print axioms fPackets34_tendsto_order10_period_unconditional
#print axioms translated_tail_4267
