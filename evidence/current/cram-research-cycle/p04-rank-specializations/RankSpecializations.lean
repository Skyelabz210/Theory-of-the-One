import RankProfiles
import PartitionLanes

namespace KElimination.RankSeries

open PartitionCrank11

def slice (d n : Nat) : List Code :=
  if d*d ≤ n then profiles d (n-d*d) else []

def through (n : Nat) : Nat → List Code
  | 0 => []
  | d+1 => through n d ++ slice d n

theorem mem_slice (cs : Code) (d n : Nat) :
    cs ∈ slice d n ↔ cs.length=d ∧ d*d + cost cs=n := by
  by_cases h : d*d ≤ n
  · rw [slice,if_pos h,mem_profiles]; omega
  · simp [slice,h]; omega

theorem mem_through (cs : Code) (n D : Nat) :
    cs ∈ through n D ↔ cs.length<D ∧ cs.length*cs.length+cost cs=n := by
  induction D with
  | zero => simp [through]
  | succ d ih =>
    rw [through,List.mem_append,ih,mem_slice]
    constructor
    · rintro (⟨hd,he⟩|⟨hd,he⟩)
      · exact ⟨by omega,he⟩
      · exact ⟨by omega,hd ▸ he⟩
    · rintro ⟨hb,he⟩
      by_cases hl : cs.length=d
      · exact Or.inr ⟨hl,hl ▸ he⟩
      · exact Or.inl ⟨by omega,he⟩

theorem through_nodup (n D : Nat) : (through n D).Nodup := by
  induction D with
  | zero => simp [through]
  | succ d ih =>
    apply List.nodup_append.mpr
    refine ⟨ih,?_,?_⟩
    · unfold slice; split
      next => exact profiles_nodup _ _
      next => simp
    · intro a ha b hb he
      subst b
      have := ((mem_through _ _ _).mp ha).1
      have := ((mem_slice _ _ _).mp hb).1
      omega

/-- Reindex the actual partition enumerator; every partition appears exactly once. -/
theorem partitions_perm_hooks (n : Nat) :
    (partitions n).Perm ((through n (n+1)).map rows) := by
  apply List.perm_iff_count.mpr
  intro p
  have hn : ((through n (n+1)).map rows).Nodup := (through_nodup n _).map rows
    (fun _ _ h he => h (rows_injective he))
  rw [(partitions_nodup n).count,hn.count]
  suffices h : p ∈ partitions n ↔ p ∈ (through n (n+1)).map rows by simp only [h]
  rw [mem_partitions,List.mem_map]
  constructor
  · rintro ⟨hn,hp⟩
    obtain ⟨cs,rfl⟩ := rows_surjective _ _ hp
    rw [rows_area] at hn
    have := Nat.le_mul_self cs.length
    exact ⟨cs,(mem_through _ _ _).mpr ⟨by omega,hn⟩,rfl⟩
  · rintro ⟨cs,hm,rfl⟩
    have h := ((mem_through _ _ _).mp hm).2
    rw [← rows_area] at h
    refine ⟨h,?_⟩
    have hh := rows_ordered cs
    generalize he : rows cs = p at hh h ⊢
    cases p with
    | nil => trivial
    | cons a t =>
      simp only [List.sum_cons] at h
      exact ⟨hh.1,by omega,hh.2.2⟩

private theorem slice_eval (d n : Nat) :
    total (fun cs => paritySign (excess cs)) (slice d n) = (MockTheta.mockSummand d n : Int) := by
  by_cases h : d*d ≤ n
  · simpa [slice,h,MockTheta.mockSummand,MockTheta.shift] using profiles_series d (n-d*d)
  · simp [slice,h,total,MockTheta.mockSummand,MockTheta.shift]

private theorem through_eval (n D : Nat) :
    total (fun cs => paritySign (excess cs)) (through n D) =
      ResidueSeries.sumBelow D (fun d => (MockTheta.mockSummand d n : Int)) := by
  induction D with
  | zero => rfl
  | succ d ih => rw [through,total_append,ih,slice_eval,ResidueSeries.sumBelow]

/-- Coefficient after applying a weight to the signed Dyson rank. -/
def rankCoefficient (weight : Int → Int) (n : Nat) : Int :=
  total (fun p => weight (rank p)) (partitions n)

theorem rank_at_neg_one_eq_mockCoeff (n : Nat) :
    rankCoefficient paritySign n = (MockTheta.mockCoeff n : Int) := by
  unfold rankCoefficient
  rw [total_perm (partitions_perm_hooks n),total_map]
  simpa only [rows_rank,MockTheta.mockCoeff] using through_eval n (n+1)

private theorem total_ones (l : List α) : total (fun _ => 1) l = (l.length : Int) := by
  induction l <;> simp [total, *] <;> omega

theorem rank_at_one_eq_partition_count (n : Nat) :
    rankCoefficient (fun _ => 1) n = ((partitions n).length : Int) :=
  total_ones _

/-- Coefficients of the finite product of 1/(1-q^j) for 1 ≤ j ≤ b. -/
def eulerProduct : Nat → Nat → Int
  | 0 => MockTheta.oneSeries
  | b+1 => MockTheta.divideBinomial (b+1) (by omega) (-1) (eulerProduct b)

theorem partition_count_eq_eulerProduct (b n : Nat) :
    ((partitionsAtMost b n).length : Int) = eulerProduct b n := by
  cases b with
  | zero => by_cases h : n=0 <;> simp [partitionsAtMost,eulerProduct,MockTheta.oneSeries,h]
  | succ b =>
    by_cases h : b+1 ≤ n
    · rw [partitionsAtMost,dif_pos h,List.length_append,List.length_map,Int.natCast_add,
        partition_count_eq_eulerProduct b n,partition_count_eq_eulerProduct (b+1) (n-(b+1))]
      change _ = MockTheta.divideBinomial (b+1) _ (-1) (eulerProduct b) n
      rw [MockTheta.divideBinomial_at_or_above _ _ _ _ _ h]
      simp [eulerProduct]
    · rw [partitionsAtMost,dif_neg h,partition_count_eq_eulerProduct b n,eulerProduct,
        MockTheta.divideBinomial_below _ _ _ _ _ (by omega)]
termination_by b+n
decreasing_by all_goals omega

theorem eulerProduct_stable (b n : Nat) (h : n ≤ b) : eulerProduct b n = eulerProduct n n := by
  induction b with
  | zero =>
    have h0 : n=0 := by omega
    rw [h0]
  | succ b ih =>
    by_cases he : n=b+1
    · rw [he]
    · rw [eulerProduct,MockTheta.divideBinomial_below _ _ _ _ _ (by omega),ih (by omega)]

theorem rank_at_one_eq_eulerProduct (n : Nat) :
    rankCoefficient (fun _ => 1) n = eulerProduct n n :=
  (rank_at_one_eq_partition_count n).trans (partition_count_eq_eulerProduct n n)

/-- The positive specialization agrees with the existing partition lane on every modulus. -/
theorem rank_at_one_lane (m n : Nat) :
    (rankCoefficient (fun _ => 1) n).toNat % m = PartitionLanes.laneCount m n n := by
  simp [rank_at_one_eq_partition_count,PartitionLanes.lane_coefficient_exact]

/-- Both identities hold as equalities of integer formal coefficient functions. -/
theorem rank_specializations :
    rankCoefficient (fun _ => 1) = (fun n => eulerProduct n n) ∧
    rankCoefficient paritySign = MockTheta.mockCoeff :=
  ⟨funext rank_at_one_eq_eulerProduct, funext rank_at_neg_one_eq_mockCoeff⟩

/-- On the two units of ℤ, signed powers agree with powers of the absolute exponent. -/
theorem signed_unit_specializations :
    rankCoefficient (fun k => (1 : Int)^k.natAbs) = (fun n => eulerProduct n n) ∧
    rankCoefficient (fun k => (-1 : Int)^k.natAbs) = MockTheta.mockCoeff := by
  simpa only [Int.one_pow, ← sign_eq_unit_power] using rank_specializations

/-- A single rank-mod-11 bin at a fixed degree can contain both parity signs. -/
theorem same_degree_rank_alias :
    [8] ∈ partitions 8 ∧ [2,2,1,1,1,1] ∈ partitions 8 ∧
    rank [8] % 11 = rank [2,2,1,1,1,1] % 11 ∧
    paritySign (rank [8]) ≠ paritySign (rank [2,2,1,1,1,1]) := by decide +kernel

theorem rank_controls :
    rank [] = 0 ∧ rankCoefficient paritySign 0 = 1 ∧
    rank [1] = 0 ∧ crank [1] = -1 ∧
    rankCoefficient (fun _ => 1) 2 = 2 ∧ rankCoefficient paritySign 2 = -2 ∧
    rankCoefficient paritySign 3 = 3 ∧ rankCoefficient paritySign 4 = -3 ∧
    paritySign (rank [12]) ≠ paritySign (rank [12] % 11) := by decide +kernel

end KElimination.RankSeries
