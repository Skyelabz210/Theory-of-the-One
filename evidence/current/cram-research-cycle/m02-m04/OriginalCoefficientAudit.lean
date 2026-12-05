import MockThetaPhi
import MockThetaPsi
import MockThetaChi
import MockThetaFifthZero
import MockThetaFifthOne
import MockThetaSeventh

namespace KElimination.OriginalCoefficientAudit

open Lean.Grind
open ResidueSeries MockTheta

inductive Original where
  | f | phi | psi | chi
  | fifthZero (s : FifthOrderSeries.Family)
  | fifthOne (s : FifthOrderSeries.Family)
  | seventh (s : MockThetaSeventh.Family)

def leading : Original → Nat → Nat
  | .f, n | .phi, n | .psi, n | .chi, n => n*n
  | .fifthZero s, n => MockThetaFifthZero.exponent s n
  | .fifthOne s, n => MockThetaFifthOne.exponent s n
  | .seventh s, n => MockThetaSeventh.exponent s n

universe u

variable {R : Type u} [CommRing R]

def summand : Original → Nat → Nat → R
  | .f => mockSummand
  | .phi => MockThetaPhi.phiSummand
  | .psi => MockThetaPsi.psiSummand
  | .chi => MockThetaChi.chiSummand
  | .fifthZero s => MockThetaFifthZero.summand s
  | .fifthOne s => MockThetaFifthOne.summand s
  | .seventh s => MockThetaSeventh.summand s

/-- Dispatches directly to the pinned coefficients. -/
def coefficient : Original → Nat → R
  | .f => mockCoeff
  | .phi => MockThetaPhi.phiCoeff
  | .psi => MockThetaPsi.psiCoeff
  | .chi => MockThetaChi.chiCoeff
  | .fifthZero s => MockThetaFifthZero.coeff s
  | .fifthOne s => MockThetaFifthOne.coeff s
  | .seventh s => MockThetaSeventh.coeff s

theorem supports (s : Original) (n d : Nat) (h : d < leading s n) :
    (summand s n d : R) = 0 := by
  cases s with
  | f => exact mockSummand_support n d h
  | phi => exact MockThetaPhi.phiSummand_support n d h
  | psi => exact MockThetaPsi.psiSummand_support n d h
  | chi => exact MockThetaChi.chiSummand_support n d h
  | fifthZero s => exact MockThetaFifthZero.summand_support s n d h
  | fifthOne s => exact MockThetaFifthOne.summand_support s n d h
  | seventh s => exact MockThetaSeventh.summand_support s n d h

/-- N counts summands and d counts coefficient degree. -/
theorem prefix_exact (s : Original) (d N : Nat) (h : d < leading s N) :
    sumBelow N (fun n => (summand s n d : R)) = coefficient s d := by
  cases s with
  | f => exact mockCoeff_stable_of_lt_square d N h
  | phi => exact MockThetaPhi.phiCoeff_stable d N h
  | psi => exact MockThetaPsi.psiCoeff_stable d N h
  | chi => exact MockThetaChi.chiCoeff_stable d N h
  | fifthZero s => exact MockThetaFifthZero.coeff_stable s d N h
  | fifthOne s => exact MockThetaFifthOne.coeff_stable s d N h
  | seventh s => exact MockThetaSeventh.coeff_stable s d N h

private theorem mulProduct_constant (start step count : Nat)
    (hs : 0 < start) (u : R) (a : Series R) :
    FifthOrderSeries.mulProduct start step count u a 0 = a 0 := by
  induction count generalizing a with
  | zero => rfl
  | succ k ih =>
    rw [FifthOrderSeries.mulProduct, ih]
    simp [mulBinomial, shift, Semiring.mul_zero, Semiring.add_zero, show ¬ start + step*k ≤ 0 by omega]

private theorem reciprocalProduct_constant (start step count : Nat)
    (hs : 0 < start) (u : R) :
    FifthOrderSeries.reciprocalProduct start step count hs u 0 = 1 := by
  induction count with
  | zero => simp [FifthOrderSeries.reciprocalProduct, oneSeries]
  | succ k ih =>
    rw [FifthOrderSeries.reciprocalProduct, divideBinomial_below _ _ _ _ _ (by omega)]
    exact ih

theorem fifthZero_at_first_degree (s : FifthOrderSeries.Family) (n : Nat) :
    (summand (.fifthZero s) n (leading (.fifthZero s) n) : R) = 1 := by
  change shift (MockThetaFifthZero.exponent s n) (MockThetaFifthZero.factors s n)
    (MockThetaFifthZero.exponent s n) = 1
  simp only [shift, Nat.le_refl, if_true, Nat.sub_self]
  cases s <;> simp [MockThetaFifthZero.factors, mulProduct_constant, reciprocalProduct_constant, oneSeries]

theorem fifthOne_at_first_degree (s : FifthOrderSeries.Family) (n : Nat) :
    (summand (.fifthOne s) n (leading (.fifthOne s) n) : R) = 1 := by
  change shift (MockThetaFifthOne.exponent s n) (MockThetaFifthOne.factors s n)
    (MockThetaFifthOne.exponent s n) = 1
  simp only [shift, Nat.le_refl, if_true, Nat.sub_self]
  cases s <;> simp [MockThetaFifthOne.factors, mulProduct_constant, reciprocalProduct_constant, oneSeries]

def fifthNames : List (String × FifthOrderSeries.Family) :=
  [("f", .f), ("phi", .phi), ("psi", .psi), ("chi", .chi), ("F", .bigF)]

def rows : List (String × Original) :=
  [("f", .f), ("phi", .phi), ("psi", .psi), ("chi", .chi)] ++
  fifthNames.map (fun (name, s) => (name ++ "0", .fifthZero s)) ++
  fifthNames.map (fun (name, s) => (name ++ "1", .fifthOne s)) ++
  [("calF0", .seventh .f0), ("calF1", .seventh .f1), ("calF2", .seventh .f2)]

theorem roster_size : rows.length = 17 := by decide

end KElimination.OriginalCoefficientAudit

#print axioms KElimination.OriginalCoefficientAudit.supports
#print axioms KElimination.OriginalCoefficientAudit.prefix_exact
#print axioms KElimination.OriginalCoefficientAudit.fifthZero_at_first_degree
#print axioms KElimination.OriginalCoefficientAudit.fifthOne_at_first_degree
#print axioms KElimination.OriginalCoefficientAudit.roster_size
#print axioms KElimination.MockThetaPsi.psiSummand_at_square
#print axioms KElimination.MockThetaChi.trinomial_factorization
#print axioms KElimination.MockThetaFifthOne.chi_summand_at_index_zero
#print axioms KElimination.MockThetaFifthOne.bigF_summand_at_index_zero
#print axioms KElimination.MockThetaSeventh.summand_at_leading_degree
#print axioms KElimination.MockThetaSeventh.f1_summand_eq_f2_shift
