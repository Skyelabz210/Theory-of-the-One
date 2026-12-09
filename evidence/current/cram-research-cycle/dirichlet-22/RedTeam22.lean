import Compare22

namespace KElimination.Dirichlet22

/-- Every column of the finite Fourier transform has a prescribed phase. -/
theorem packet_impulse {R : Type*} [CommRing R] (z : R) {a q : ℕ} (ha : a < q) :
    packet (fun n => if n = (a : ℤ) then 1 else 0) z q = z^a := by
  rw [packet_eq_sum, Finset.sum_eq_single a]
  · simp
  · intro b _ hba
    have hne : (b : ℤ) ≠ (a : ℤ) := by exact_mod_cast hba
    simp [hne]
  · intro h
    exact False.elim (h (Finset.mem_range.mpr ha))

/-- Actual coefficients of third-order f at the first holomorphic term
in each of the five sectors for which the differential shadow vanishes. -/
theorem surviving_coefficients :
    ([1,2,8,3,5] : List ℕ).map (fun n => (KElimination.MockTheta.mockCoeff n : ℤ)) =
      [1,-2,-6,3,3] ∧
    ([1,2,8,3,5] : List ℕ).map (fun n => KElimination.MockThetaShadow.normalizedExponent n) =
      [23,47,191,71,119] ∧
    ([23,47,191,71,119] : List ℤ).map (fun k => k % 11) = [1,3,4,5,9] := by
  decide +kernel

/-- The surviving order-23 monomial is retained by the literal projector. -/
theorem sector_one_monomial (z : ℂ) :
    MockThetaAnalytic.project11 1 (fun w => MockThetaAnalytic.integerNome w ^ (23:ℤ)) z =
      MockThetaAnalytic.integerNome z ^ (23:ℤ) := by
  rw [MockThetaAnalytic.project11_monomial]
  rw [if_pos (by decide : ((23 : ℤ) : ZMod 11) = 1)]

end KElimination.Dirichlet22
