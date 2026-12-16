import PentagonalBridge
import RankSpecializations
import Mathlib.Algebra.BigOperators.Group.Finset.Powerset

namespace KElimination.PartitionEuler
open Finset PartitionCrank11 PentagonalBridge
noncomputable section

def bounded (b : ℕ) (z : ℤ) : ℤ :=
  zeroAtNeg (fun n => ((partitionsAtMost b n).length : ℤ)) z

private theorem strip (b : ℕ) (z : ℤ) :
    bounded (b+1) z - bounded (b+1) (z-(b+1)) = bounded b z := by
  unfold bounded zeroAtNeg
  by_cases hn : 0≤z
  · rw [if_pos hn,if_pos hn]
    dsimp only
    rw [partitionsAtMost]
    by_cases hj : (b+1:ℕ) ≤ z.toNat
    · have h : (z-((b:ℤ)+1)).toNat = z.toNat-(b+1) := by omega
      rw [dif_pos hj,if_pos (by omega),List.length_append,List.length_map,Int.natCast_add,h]
      omega
    · rw [dif_neg hj,if_neg (by omega)]; omega
  · rw [if_neg hn,if_neg hn,if_neg (by omega)]; omega

def sieve (b : ℕ) (f : ℤ → ℤ) (z : ℤ) : ℤ :=
  ∑ s ∈ (Icc 1 b).powerset, (-1:ℤ)^s.card * f (z - ↑(∑ j ∈ s, j))

private theorem sieve_succ (b : ℕ) (f : ℤ → ℤ) (z : ℤ) :
    sieve (b+1) f z = sieve b (fun u => f u - f (u-(b+1))) z := by
  classical
  have eq : Icc 1 (b+1) = insert (b+1) (Icc 1 b) := by ext i; simp; omega
  have hnot : b+1 ∉ Icc 1 b := by simp
  rw [sieve,eq,sum_powerset_insert hnot,sieve,← sum_add_distrib]
  apply sum_congr rfl; intro s hs
  have ha : b+1 ∉ s := fun h => hnot (mem_powerset.mp hs h)
  rw [card_insert_of_notMem ha,sum_insert ha,pow_succ]
  push_cast
  rw [show z - ((b:ℤ)+1+(∑ j ∈ s, (j:ℤ))) = z-(∑ j ∈ s, (j:ℤ))-((b:ℤ)+1) by ring]
  ring

theorem finite_product_cancels (b : ℕ) (z : ℤ) :
    sieve b (bounded b) z = if z=0 then 1 else 0 := by
  induction b with
  | zero =>
    simp [sieve,bounded,zeroAtNeg,partitionsAtMost]
    split_ifs <;> simp_all
    omega
  | succ b ih =>
    rw [sieve_succ,show (fun u => bounded (b+1) u - bounded (b+1) (u-(b+1))) = bounded b
      by funext u; exact strip b u,ih]

def count (n : ℕ) : ℤ := (partitions n).length

private theorem stable (b : ℕ) (z : ℤ) (hz : z ≤ b) :
    bounded b z = zeroAtNeg count z := by
  unfold bounded zeroAtNeg
  split_ifs with h
  · dsimp only
    rw [RankSeries.partition_count_eq_eulerProduct,
        RankSeries.eulerProduct_stable _ _ (by omega)]
    exact (RankSeries.partition_count_eq_eulerProduct z.toNat z.toNat).symm
  · rfl

theorem literal_coefficient_identity (n : ℕ) :
    count n + ∑ k ∈ Icc 1 n, (-1:ℤ)^k * pair count n k = if n=0 then 1 else 0 := by
  have h := MockThetaAnalytic.ShadowPentagonal.signed_subset_transform n (bounded n)
    (by intro j hj; simp [bounded,zeroAtNeg,show ¬0≤j by omega]) flip_negates_sign
  change sieve n (bounded n) n = _ at h
  rw [finite_product_cancels] at h
  have base : bounded n (n:ℤ)=count n := by simp [bounded,zeroAtNeg,count,partitions]
  rw [base] at h
  convert h.symm using 1
  · congr 1
    apply sum_congr rfl; intro k hk
    congr 1
    have hK := (mem_Icc.mp hk).1
    have ⟨hl,hu⟩ := index_bounds (k:ℤ) (by omega)
    unfold pair
    rw [←stable n _ (by omega : (n:ℤ)-g k ≤ n),←stable n _ (by omega : (n:ℤ)-g (-(k:ℤ)) ≤ n)]
    congr 2
    simp only [g,neg_mul, mul_neg]
    congr 2; ring
  · simp

theorem literal_pentagonal_recurrence :
    count 0 = 1 ∧ ∀ n, 0<n → count n =
      ∑ k ∈ Icc 1 n, (-1:ℤ)^(k+1) * pair count n k :=
  recurrence_of_coefficient_identity count literal_coefficient_identity

end
end KElimination.PartitionEuler

#check KElimination.PartitionEuler.literal_pentagonal_recurrence
#print axioms KElimination.PartitionEuler.literal_pentagonal_recurrence

#print axioms KElimination.PartitionEuler.finite_product_cancels
#print axioms KElimination.PartitionEuler.literal_coefficient_identity
