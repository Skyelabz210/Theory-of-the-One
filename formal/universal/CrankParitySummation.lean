import Std

/-! Finite q-binomial summation with an explicit last term. No analytic convergence is assumed. -/
namespace KElimination.CrankParitySummation

open Lean.Grind

variable {R : Type} [CommRing R]

def partialSum (h : Nat → R) (x : R) : Nat → R
  | 0 => h 0
  | n+1 => partialSum h x n + h (n+1) * x^(n+1)

def factors (q x : R) : Nat → R
  | 0 => 1
  | n+1 => factors q x n * (1 - x * q^n)

private theorem pow_mul (x y : R) (n : Nat) : (x*y)^n = x^n * y^n := by
  induction n with
  | zero => simp only [Semiring.pow_zero]; grind
  | succ n ih => simp only [Semiring.pow_succ, ih]; grind

theorem finite_remainder (q a x : R) (h : Nat → R) (T : Nat)
    (step : ∀ i < T, (1-q^(i+1))*h (i+1) = (1-a*q^i)*h i) :
    (1-x)*partialSum h x T = (1-a*x)*partialSum h (q*x) T +
      (a*q^T-1)*h T*x^(T+1) := by
  induction T with
  | zero =>
    simp only [partialSum, Semiring.pow_zero, Semiring.pow_succ]
    grind
  | succ i ih =>
    have prev := ih (fun j hj => step j (by omega))
    have next := step i (by omega)
    have times := congrArg (fun z => z * x^(i+1)) next
    simp only [partialSum, pow_mul q x]
    rw [Semiring.pow_succ x (i+1)]
    grind

private theorem partialSum_zero (h : Nat → R) (T : Nat) : partialSum h 0 T = h 0 := by
  induction T with
  | zero => rfl
  | succ i ih => simp only [partialSum, ih, Semiring.pow_succ]; grind

/-- After nilpotent specialization the cutoff contributes no tail, and all factors
may be cleared without invoking any division operation. -/
theorem finite_product (q a x : R) (h : Nat → R) (T : Nat)
    (step : ∀ i < T, (1-q^(i+1))*h (i+1) = (1-a*q^i)*h i)
    (nilX : x^(T+1)=0) (stop : x*q^T=0) :
    factors q x T * partialSum h x T = factors q (a*x) T * h 0 := by
  have iter (n : Nat) :
      factors q x n * partialSum h x T = factors q (a*x) n * partialSum h (x*q^n) T := by
    induction n with
    | zero => simp only [factors, Semiring.pow_zero]; grind
    | succ n ih =>
      have v := finite_remainder q a (x*q^n) h T step
      rw [pow_mul x (q^n), nilX] at v
      have p : q * (x*q^n) = x*q^(n+1) := by rw [Semiring.pow_succ]; grind
      rw [p] at v
      have localStep : (1-x*q^n) * partialSum h (x*q^n) T =
          (1-(a*x)*q^n) * partialSum h (x*q^(n+1)) T := by grind
      calc
        _ = (1-x*q^n) * (factors q x n * partialSum h x T) := by rw [factors]; grind
        _ = factors q (a*x) n * ((1-x*q^n)*partialSum h (x*q^n) T) := by rw [ih]; grind
        _ = _ := by rw [localStep, factors]; grind
  simpa [stop, partialSum_zero] using iter T

end KElimination.CrankParitySummation

#print axioms KElimination.CrankParitySummation.finite_remainder
#print axioms KElimination.CrankParitySummation.finite_product
