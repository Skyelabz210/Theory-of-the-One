import QuantumRadial

namespace KElimination.CrankRankAudit

open PartitionCrank11

def class11 (stat : List Nat → Int) (p : List Nat) : Nat :=
  (stat p % 11).toNat

def byCrank : List (List Nat) :=
  [[5,1], [3,2,1], [2,2,2], [3,3], [4,2], [1,1,1,1,1,1],
   [6], [2,1,1,1,1], [3,1,1,1], [2,2,1,1], [4,1,1]]

def inverseCrank (r : Nat) : List Nat := byCrank[r]?.getD []

theorem inverseCrank_spec : ∀ r : Fin 11,
    inverseCrank r.val ∈ partitions 6 ∧ class11 crank (inverseCrank r.val) = r.val := by
  decide +kernel

private theorem lookup_all :
    (partitions 6).all (fun p => decide (inverseCrank (class11 crank p) = p)) = true := by
  decide +kernel

theorem inverseCrank_of_mem (p : List Nat) (hp : p ∈ partitions 6) :
    inverseCrank (class11 crank p) = p :=
  of_decide_eq_true (List.all_eq_true.mp lookup_all p hp)

theorem exact_crank_fiber (r : Fin 11) :
    ∃ p, p ∈ partitions 6 ∧ class11 crank p = r.val ∧
      ∀ q, q ∈ partitions 6 → class11 crank q = r.val → q = p := by
  refine ⟨inverseCrank r.val, (inverseCrank_spec r).1, (inverseCrank_spec r).2, ?_⟩
  intro q hq hclass
  rw [← hclass, inverseCrank_of_mem q hq]

theorem rank_six_holes : ∀ r : Fin 11,
    countClass rank (partitions 6) r.val = 0 ↔ r.val = 4 ∨ r.val = 7 := by
  decide +kernel

theorem rank_six_nonflat_control :
    countClass rank (partitions 6) 0 = 1 ∧ countClass rank (partitions 6) 1 = 2 := by
  decide +kernel

theorem crank_five_nonflat_control :
    countClass crank (partitions 5) 5 = 1 ∧ countClass crank (partitions 5) 2 = 0 := by
  decide +kernel

theorem ordinary_singleton_control :
    partitions 1 = [[1]] ∧ rank [1] = 0 ∧ crank [1] = -1 ∧ class11 crank [1] = 10 := by
  decide +kernel

end KElimination.CrankRankAudit

#print axioms KElimination.PartitionCrank11.mem_partitions
#print axioms KElimination.PartitionCrank11.partitions_nodup
#print axioms KElimination.PartitionCrank11.crank_six_uniform
#print axioms KElimination.PartitionCrank11.rank_histogram_six
#print axioms KElimination.CrankRankAudit.exact_crank_fiber
#print axioms KElimination.CrankRankAudit.rank_six_holes
#print axioms KElimination.CrankRankAudit.rank_six_nonflat_control
#print axioms KElimination.CrankRankAudit.crank_five_nonflat_control
#print axioms KElimination.CrankRankAudit.ordinary_singleton_control
#print axioms KElimination.QuantumRadial.crankEuler_degree_one
#print axioms KElimination.QuantumRadial.crankEuler_minus_ordinary_degree_one
