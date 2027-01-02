/-!
Candidate for formal/universal/AdjacentClosure.lean beside StarLift and
FlankSpacetime. Core Lean 4.27 syntax. NOT compiler-verified in this environment.
Integer witnesses are specifications only, not persistent machine state.
-/
namespace KElimination.AdjacentClosure

theorem split_forward (P s f p q a b k : Int)
    (hs : P = s * p) (hf : P + 1 = f * q)
    (h : P * a + b = s * f * k) :
    s ∣ b ∧ f ∣ (a - b) := by
  constructor
  · exact ⟨f * k - p * a, by grind⟩
  · exact ⟨q * a - s * k, by grind⟩

theorem split_backward (P s f p q a b i j u v : Int)
    (hs : P = s * p) (hf : P + 1 = f * q)
    (hb : b = s * i) (ha : a - b = f * j)
    (hbez : s * u + f * v = 1) :
    s * f ∣ (P * a + b) := by
  have h1 : P * a + b = s * (p * a + i) := by grind
  have h2 : P * a + b = f * (q * a - j) := by grind
  refine ⟨u * (q * a - j) + v * (p * a + i), ?_⟩
  calc
    P * a + b = (s * u + f * v) * (P * a + b) := by rw [hbez, Int.one_mul]
    _ = s * u * (P * a + b) + f * v * (P * a + b) := by grind
    _ = s * u * (f * (q * a - j)) + f * v * (s * (p * a + i)) := by
      conv_lhs =>
        lhs
        rw [h2]
      conv_lhs =>
        rhs
        rw [h1]
    _ = s * f * (u * (q * a - j) + v * (p * a + i)) := by grind

/-- The adjacent steps are exact modular transport. -/
theorem null_step (P X : Int) :
    (X - (P + 1)) % (P + 1) = X % (P + 1) := by
  have h : X - (P + 1) = X + (P + 1) * (-1) := by grind
  rw [h, Int.add_mul_emod_self_left]

end KElimination.AdjacentClosure
