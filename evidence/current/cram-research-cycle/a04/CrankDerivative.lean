import FORRadialProducts
import QuantumRadial
import Mathlib.Analysis.Calculus.Deriv.ZPow
import Mathlib.Analysis.Calculus.SmoothSeries
import Mathlib.Analysis.Complex.Convex

noncomputable section

open Complex Filter MockThetaAnalytic
open scoped Topology

namespace TheoryC05

def term (a : ℤ → ℂ) (k : ℤ) (z : ℂ) : ℂ :=
  (z ^ (-3*k) - z ^ (3*k+1)) * a k

def termDerivative (a : ℤ → ℂ) (k : ℤ) (z : ℂ) : ℂ :=
  (((-3*k : ℤ) : ℂ) * z ^ (-3*k-1) -
    ((3*k+1 : ℤ) : ℂ) * z ^ (3*k)) * a k

theorem hasDerivAt_term (a : ℤ → ℂ) (k : ℤ) (z : ℂ) (hz : z ≠ 0) :
    HasDerivAt (term a k) (termDerivative a k z) z := by
  have h₁ := hasDerivAt_zpow (-3*k) z (Or.inl hz)
  have h₂ := hasDerivAt_zpow (3*k+1) z (Or.inl hz)
  have hindex : 3*k+1-1 = 3*k := by omega
  unfold term termDerivative
  simpa only [hindex] using (h₁.sub h₂).mul_const (a k)

theorem termDerivative_one (a : ℤ → ℂ) (k : ℤ) :
    termDerivative a k 1 = -((6 : ℂ) * k + 1) * a k := by
  simp only [termDerivative, one_zpow, mul_one]
  push_cast
  ring

/-- The analytic derivative step for the factored bilateral identity, given
its local equality and a summable derivative majorant. No finite cutoff is used. -/
theorem derivative_bridge (a : ℤ → ℂ) (G : ℂ → ℂ) (bound : ℤ → ℝ)
    (hG : DifferentiableAt ℂ G 1)
    (hbound : Summable bound)
    (hmajor : ∀ k z, z ∈ Metric.ball (1 : ℂ) (1/2 : ℝ) →
      ‖termDerivative a k z‖ ≤ bound k)
    (hQP : (fun z => ∑' k, term a k z) =ᶠ[𝓝 (1 : ℂ)] (fun z => (1-z)*G z)) :
    (∑' k : ℤ, (6 * (k : ℂ) + 1) * a k) = G 1 := by
  have hmem : (1 : ℂ) ∈ Metric.ball (1 : ℂ) (1/2 : ℝ) :=
    Metric.mem_ball_self (by norm_num)
  have hzero : Summable (fun k : ℤ => term a k 1) := by
    simpa only [term, one_zpow, sub_self, zero_mul] using
      (summable_zero : Summable (fun _ : ℤ => (0 : ℂ)))
  have hs : HasDerivAt (fun z => ∑' k, term a k z)
      (∑' k, termDerivative a k 1) 1 := by
    refine hasDerivAt_tsum_of_isPreconnected hbound Metric.isOpen_ball
      (convex_ball (1 : ℂ) _).isPreconnected (fun k z hz => ?_)
      hmajor hmem hzero hmem
    apply hasDerivAt_term
    rintro rfl
    norm_num [Metric.mem_ball, dist_zero_left] at hz
  have ht : HasDerivAt (fun z : ℂ => (1-z)*G z) (-G 1) 1 := by
    simpa using (((hasDerivAt_id (1 : ℂ)).const_sub 1).mul hG.hasDerivAt)
  have hd := (hs.congr_of_eventuallyEq hQP.symm).unique ht
  simpa only [termDerivative_one, neg_mul, tsum_neg, neg_inj] using hd

/-- Actual signed-crank product at the specialization w = -1. -/
theorem signed_crank_product (q : ℂ) (hq : ‖q‖ < 1) :
    radialEulerProduct q ^ 2 * radialB q =
      radialEulerProduct q ^ 3 / radialPlusProduct q ^ 2 := by
  rw [radialB_eq_pochhammers hq]
  ring

end TheoryC05

#check TheoryC05.derivative_bridge
#check TheoryC05.signed_crank_product
#print axioms TheoryC05.hasDerivAt_term
#print axioms TheoryC05.derivative_bridge
#print axioms TheoryC05.signed_crank_product
#print axioms KElimination.QuantumRadial.crankEuler_degree_one
