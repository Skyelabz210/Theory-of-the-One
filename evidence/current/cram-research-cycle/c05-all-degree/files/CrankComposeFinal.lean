import CrankComposeJet

namespace CrankCompose
open CrankJacobiRectangle CrankQuintuple KElimination
open KElimination.CrankShadowRecurrence KElimination.CrankParityProduct
open scoped BigOperators
variable {R : Type*} [CommRing R]

/-- The denominator-cleared quintuple identity at every nilpotent precision. -/
theorem unary_product {q : R} {D : ℕ} (hq : q^(D+1)=0) :
    (lane q (width D) 2 2)^2 * eval q D unary = (lane q (width D) 1 1)^5 := by
  let W := width D
  let E := lane q W 1 1
  let B := lane q W 2 2
  let O := lane q W 1 2
  have hD : D ≤ W := by dsimp [W,width]; omega
  have hEB : E=O*B := (lane_stable hq (u:=1) (g:=1) (by decide) (by decide) hD
    (show W ≤ 2*W by omega)).symm.trans (lane_twice q W)
  have unitB : IsUnit B := by
    have hn : IsNilpotent (q^2) := ⟨D+1,by rw [←pow_mul, Nat.mul_comm, pow_mul,hq,zero_pow (by decide)]⟩
    change IsUnit (lane q W 2 2)
    rw [←euler_lane q 2 W hn]; exact Units.isUnit _
  have h := evaluated_dissection hq
  rw [linear_J hq,scalar_K hq,scalar_J hq,zero_mul,add_zero,scalar_residual hq] at h
  change (-E^3)*(B*O^2) = -(B*eval q D unary) at h
  have ev : eval q D unary = E^3*O^2 := by
    apply unitB.mul_left_inj.mp
    linear_combination h
  change B^2*eval q D unary = E^5
  rw [ev,hEB]; ring

open scoped Fin.CommRing

private theorem core_product {L : ℕ} [NeZero L] (q : Fin L) (n : ℕ) :
    prod (minusP q) n = lane q n 1 1 := by
  induction n with
  | zero => simp [prod,lane]
  | succ n ih =>
    rw [prod,ih,lane_succ]
    simp [minusP, Nat.add_comm]

private theorem core_ev {L : ℕ} [NeZero L] (q : Fin L) (f : ℕ → ℤ) (n : ℕ) :
    ev q f n = ∑ i ∈ Finset.range n, (f i : Fin L)*q^i := by
  induction n generalizing f with
  | zero => simp [ev]
  | succ n ih =>
    rw [ev,ih,Finset.sum_range_succ', Finset.mul_sum]
    simp only [pow_zero,mul_one]
    rw [add_comm]
    congr 1
    apply Finset.sum_congr rfl
    intro i _
    rw [pow_succ]; ring

/-- The two series use the actual repo definitions at every sufficient cutoff. -/
theorem all_degree_crank_shadow (J n : ℕ) (hn : n ≤ J) : unary n = weighted J n := by
  apply (KElimination.CrankWeightedEuler.all_degree_iff_unary_product.mpr ?_) J n hn
  intro D L _ q hq
  rw [core_product,core_product,core_ev]
  have h := unary_product hq
  have hw : D+1 ≤ width D := by unfold width; omega
  rw [lane_stable hq (u:=1) (g:=1) (by decide) (by decide) (show D ≤ D+1 by omega) hw,
      lane_stable hq (u:=2) (g:=2) (by decide) (by decide) (show D ≤ D+1 by omega) hw] at h
  have he : lane (q*q) (D+1) 1 1 = lane q (D+1) 2 2 := by
    unfold lane; apply Finset.prod_congr rfl; intro i _
    rw [← pow_two, ← pow_mul, show 2*(1+1*i)=2+2*i by omega]
  rw [he]; exact h

/-- Integer formulation showing the ordinary partition crank and its singleton term. -/
theorem ordinary_crank_signed_square (J n : ℕ) (hn : n ≤ J) :
    eulerSquare J (fun d => ((PartitionCrank11.partitions d).map
      (fun p => if PartitionCrank11.crank p % 2 = 0 then (1:ℤ) else -1)).sum -
      (if d=1 then 2 else 0)) n = MockThetaShadow.shadowCoeff (24*n+1) := by
  exact (all_degree_crank_shadow J n hn).symm

end CrankCompose
