import Order34Source

namespace MockThetaAnalytic.DirichletReadout34
open Order34Source

/-- Primitive quadratic coefficient table at modulus 17. -/
def chi (n : ℤ) : ℤ :=
  let a := n % 17
  if a = 0 then 0
  else if a = 1 ∨ a = 2 ∨ a = 4 ∨ a = 8 ∨ a = 9 ∨ a = 13 ∨ a = 15 ∨ a = 16
  then 1 else -1

def induced (n : ℤ) : ℤ := if n % 2 = 0 then 0 else chi n

def chiAt (X : ℤ) : ℤ := chi (exponent34 (observe X))
def inducedAt (X : ℤ) : ℤ := induced (exponent34 (observe X))

theorem route (X : ℤ) : chiAt X = chi X ∧ inducedAt X = induced X := by
  have h := (source_readout X).1
  have h17 : (X % 34) % 17 = X % 17 := by omega
  have h2 : (X % 34) % 2 = X % 2 := by omega
  constructor
  · unfold chiAt
    rw [h]
    simp [chi, h17]
  · unfold inducedAt
    rw [h]
    simp [induced, h2, chi, h17]

theorem phase_is_finer :
    (1 : ℤ) % 30030 = (30031 : ℤ) % 30030 ∧
    chiAt 1 = chiAt 30031 ∧
    exponent34 (observe 1) = 1 ∧ exponent34 (observe 30031) = 9 := by decide

theorem parity_is_necessary :
    (1 : ℤ) % 17 = (18 : ℤ) % 17 ∧
    chiAt 1 = chiAt 18 ∧ inducedAt 1 = 1 ∧ inducedAt 18 = 0 := by decide

def moment (q k : ℕ) (w : ℤ → ℤ) : ℤ :=
  ((List.range q).map fun a => ((a : ℤ) + 1) ^ k * w ((a : ℤ) + 1)).sum

theorem primitive_moments :
    moment 17 0 chi = 0 ∧ moment 17 1 chi = 0 ∧ moment 17 2 chi = 136 := by decide

theorem induced_moments :
    moment 34 0 induced = 0 ∧ moment 34 1 induced = 0 ∧ moment 34 2 induced = -272 := by decide

/-- Bernoulli polynomials at a/q, clearing the denominators: 2q and 12q respectively. -/
def numerator0 (q : ℕ) (w : ℤ → ℤ) : ℤ := q * moment q 0 w - 2 * moment q 1 w
def numeratorNeg1 (q : ℕ) (w : ℤ → ℤ) : ℤ :=
  -6 * moment q 2 w + 6 * q * moment q 1 w - (q : ℤ)^2 * moment q 0 w

theorem bernoulli_numerators :
    numerator0 17 chi = 0 ∧ numerator0 34 induced = 0 ∧
    numeratorNeg1 17 chi = -4 * (12 * 17) ∧
    numeratorNeg1 34 induced = 4 * (12 * 34) := by decide

#print axioms route
#print axioms phase_is_finer
#print axioms parity_is_necessary
#print axioms primitive_moments
#print axioms induced_moments
#print axioms bernoulli_numerators
end MockThetaAnalytic.DirichletReadout34
