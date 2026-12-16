import MockCompletion
import Gauss22

namespace KElimination.Dirichlet22
open MockThetaAnalytic

/-- The completion projector has the negative of the unary Fourier degree. -/
theorem completion_mask (r : ZMod 11) :
    (∀ z : ℂ, 0 < z.im → xiHalf (project11 r mockCompletion) z = 0) ↔
      chi (r.val : ℤ) = 1 := by
  rw [xiHalf_project11_mockCompletion_eq_zero_iff]
  have h : ∀ a : Fin 11, (a.val ∈ ([1,3,4,5,9] : List Nat) ↔ chi (a.val : ℤ) = 1) := by
    decide +kernel
  exact h ⟨_,r.val_lt⟩

/-- Compose the actual primary lane read with each downstream observable.
The two supplied lanes have an authentic common signed source at every index. -/
theorem routed_experiment (p l : ℤ → ℤ) (auth : ∀ n, p n = n % 2 ∧ l n = n % 11)
    {K : Type*} [Field K] {t : K} (ht : IsPrimitiveRoot t 22) :
    let f := fun n => chi (read22 (p n) (l n))
    let g := fun n => induced (read22 (p n) (l n))
    bernoulliNumerator f 11 = 22 ∧ bernoulliNumerator g 22 = 88 ∧
      packet g t 22 = packet f (t^2) 11 ∧ packet g t 22 ^ 2 = -11 := by
  have hf : (fun n => chi (read22 (p n) (l n))) = chi :=
    funext fun n => (route n _ _ (auth n).1 (auth n).2).1
  have hg : (fun n => induced (read22 (p n) (l n))) = induced :=
    funext fun n => (route n _ _ (auth n).1 (auth n).2).2
  dsimp only
  rw [hf,hg]
  exact ⟨cleared_values.1,cleared_values.2,gauss22_induced ht⟩

end KElimination.Dirichlet22
