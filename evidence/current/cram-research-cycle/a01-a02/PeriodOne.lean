import MockCompletion

noncomputable section

namespace MockThetaAnalytic

open Complex KElimination.MockThetaShadow

theorem integerNome_add_one_a01 (z : ℂ) : integerNome (z + 1) = integerNome z := by
  rw [integerNome, mul_add, mul_one, Complex.exp_add, Complex.exp_two_pi_mul_I, mul_one]
  rfl

theorem normalizedF_add_one_a01 (z : ℂ) :
    normalizedF (z + 1) = normalizedF z := by
  unfold normalizedF
  rw [integerNome_add_one_a01]

theorem nonholomorphicPart_add_one_a01 (z : ℂ) :
    nonholomorphicPart (z + 1) = nonholomorphicPart z := by
  unfold nonholomorphicPart
  apply tsum_congr
  intro m
  let c : ℂ := ((2 * Real.pi * (m : ℝ) ^ 2 : ℝ) : ℂ)
  change (modeAmplitude (shadowSign m : ℝ) m (z + 1).im : ℂ) * exp (-c * I * (z + 1)) =
    (modeAmplitude (shadowSign m : ℝ) m z.im : ℂ) * exp (-c * I * z)
  have harg : -c * I = -((m : ℂ) ^ 2 * (2 * (Real.pi : ℂ) * I)) := by
    dsimp [c]
    push_cast
    ring
  have hnat := Complex.exp_nat_mul (2 * (Real.pi : ℂ) * I) (m ^ 2)
  push_cast at hnat
  have h : exp (-c * I) = 1 := by
    rw [harg, Complex.exp_neg, hnat, Complex.exp_two_pi_mul_I, one_pow, inv_one]
  simp only [Complex.add_im, Complex.one_im, add_zero, mul_add, mul_one,
    Complex.exp_add, h, mul_one]

theorem mockCompletion_add_one_a01 (z : ℂ) :
    mockCompletion (z + 1) = mockCompletion z := by
  simp only [mockCompletion, normalizedF_add_one_a01, nonholomorphicPart_add_one_a01]

end MockThetaAnalytic

#print axioms MockThetaAnalytic.mockCompletion_add_one_a01
