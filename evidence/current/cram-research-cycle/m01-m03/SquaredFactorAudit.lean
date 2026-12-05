import MockTheta

namespace KElimination.SquaredFactorAudit

open Lean.Grind MockTheta

universe u

variable {R : Type u} [CommRing R]

def mulSquare (j : Nat) (a : Series R) : Series R :=
  mulBinomial j 1 (mulBinomial j 1 a)

def divideSquare (j : Nat) (hj : 0 < j) (a : Series R) : Series R :=
  divideBinomial j hj 1 (divideBinomial j hj 1 a)

theorem square_coefficient (j d : Nat) (a : Series R) :
    mulSquare j a d = a d + 2 * shift j a d + shift (2*j) a d := by
  have h2 : j ≤ d-j ↔ 2*j ≤ d := by omega
  have hs : d-j-j = d-2*j := by omega
  by_cases hj : j ≤ d
  · simp only [mulSquare, mulBinomial, shift, Semiring.one_mul, if_pos hj, h2, hs]
    grind
  · have h2j : ¬ 2*j ≤ d := by omega
    simp only [mulSquare, mulBinomial, shift, Semiring.one_mul, if_neg hj, if_neg h2j]
    grind

theorem multiply_divide (j : Nat) (hj : 0 < j) (a : Series R) :
    mulSquare j (divideSquare j hj a) = a := by
  simp only [mulSquare, divideSquare, mulBinomial_divideBinomial]

theorem divide_multiply (j : Nat) (hj : 0 < j) (a : Series R) :
    divideSquare j hj (mulSquare j a) = a := by
  simp only [mulSquare, divideSquare, divideBinomial_mulBinomial]

theorem unique_reciprocal (j : Nat) (hj : 0 < j) (b : Series R) :
    mulSquare j b = oneSeries ↔ b = divideSquare j hj oneSeries := by
  constructor
  · intro h
    rw [← h, divide_multiply]
  · intro h
    rw [h, multiply_divide]

/-- Coefficient recurrence uses only the two earlier coefficients, with zero
padding embodied in shift. -/
theorem divide_square_recurrence (j : Nat) (hj : 0 < j) (a : Series R) (d : Nat) :
    divideSquare j hj a d =
      a d - 2 * shift j (divideSquare j hj a) d -
        shift (2*j) (divideSquare j hj a) d := by
  have h := congrFun (multiply_divide j hj a) d
  rw [square_coefficient] at h
  grind

theorem square_action_char_two (j : Nat) (a : Series R) (h : (2 : R) = 0) :
    mulSquare j a = mulBinomial (2*j) 1 a := by
  funext d
  rw [square_coefficient, h]
  simp only [Semiring.zero_mul, Semiring.add_zero, mulBinomial, Semiring.one_mul]

theorem square_inverse_char_two (j : Nat) (hj : 0 < j) (a : Series R)
    (h : (2 : R) = 0) : divideSquare j hj a = divideBinomial (2*j) (by omega) 1 a := by
  apply mulBinomial_injective (2*j) (by omega) 1
  rw [← square_action_char_two j (divideSquare j hj a) h,
    multiply_divide, mulBinomial_divideBinomial]

theorem finite_reductions :
    (List.range 8).map (fun d => (divideSquare 1 (by decide) (oneSeries : Series Int) d) % 2)
      = [1,0,1,0,1,0,1,0] ∧
    (List.range 8).map (fun d => (divideSquare 1 (by decide) (oneSeries : Series Int) d) % 6)
      = [1,4,3,2,5,0,1,4] ∧
    (List.range 7).map (fun d => (divideSquare 2 (by decide) (oneSeries : Series Int) d) % 6)
      = [1,0,4,0,3,0,2] := by
  decide +kernel

end KElimination.SquaredFactorAudit

#print axioms KElimination.SquaredFactorAudit.square_coefficient
#print axioms KElimination.SquaredFactorAudit.multiply_divide
#print axioms KElimination.SquaredFactorAudit.divide_multiply
#print axioms KElimination.SquaredFactorAudit.unique_reciprocal
#print axioms KElimination.SquaredFactorAudit.divide_square_recurrence
#print axioms KElimination.SquaredFactorAudit.square_inverse_char_two
#print axioms KElimination.SquaredFactorAudit.finite_reductions
#print axioms KElimination.MockTheta.denominatorAction_inverse
#print axioms KElimination.MockTheta.inverseSquaredPochhammer_unique
