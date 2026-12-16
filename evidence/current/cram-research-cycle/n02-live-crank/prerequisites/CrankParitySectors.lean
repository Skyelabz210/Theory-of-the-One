import PartitionCrank11
import MockTheta

/-! Coefficientwise dissection of the literal signed ordinary crank by its number of ones. -/
namespace KElimination.CrankParitySectors

open PartitionCrank11 MockTheta

def paritySign (v : Int) : Int := if v % 2 = 0 then 1 else -1

private theorem parity_succ (v : Int) : paritySign (v+1) = -paritySign v := by
  unfold paritySign
  split <;> split <;> omega

def total (w : List Nat → Int) (ps : List (List Nat)) : Int := (ps.map w).sum

def byOnes (t : Nat) (p : List Nat) : Int :=
  if p.count 1 = t then paritySign (crank p) else 0

def sector (t bound n : Nat) : Int := total (byOnes t) (partitionsAtMost bound n)

def signOfPart (t j : Nat) : Int := if j > t then -1 else 1

private theorem with_part (t j : Nat) (ht : 0 < t) (hj : 1 < j) (p : List Nat) :
    byOnes t (j :: p) = signOfPart t j * byOnes t p := by
  have hj' : j ≠ 1 := by omega
  have hc : (j :: p).count 1 = p.count 1 := by simp [hj']
  by_cases he : p.count 1 = t
  · simp only [byOnes, hc, he, if_true, crank]
    simp only [if_neg (by omega : t ≠ 0)]
    by_cases h : j > t
    · simp [signOfPart, h]
      have eq : ((p.countP (fun x => decide (t < x)) : Int) + 1 - t) =
          ((p.countP (fun x => decide (t < x)) : Int) - t) + 1 := by omega
      rw [eq, parity_succ]
    · simp [signOfPart, h]
  · simp [byOnes, hc, he]

private theorem one_bound (n : Nat) : partitionsAtMost 1 n = [List.replicate n 1] := by
  induction n with
  | zero => simp [partitionsAtMost]
  | succ n ih =>
    rw [partitionsAtMost]
    simp [partitionsAtMost.eq_def 0, ih, List.replicate_succ]

private theorem count_big_ones (n t : Nat) (ht : 0 < t) :
    (List.replicate n 1).countP (fun x => decide (t < x)) = 0 := by
  induction n with
  | zero => rfl
  | succ n ih => simp [List.replicate_succ, ih, show ¬t < 1 by omega]

theorem sector_base (t n : Nat) (ht : 0 < t) :
    sector t 1 n = if n = t then paritySign (-(t : Int)) else 0 := by
  simp [sector, total, one_bound, byOnes, crank]
  split <;> rename_i h
  · subst n
    simp [show t ≠ 0 by omega, count_big_ones t t ht]
  · rfl

private theorem total_head (w v : List Nat → Int) (j : Nat) (a : Int)
    (law : ∀ p, w (j::p) = a * v p) (ps : List (List Nat)) :
    total w (ps.map (List.cons j)) = a * total v ps := by
  induction ps with
  | nil => simp [total]
  | cons p ps ih =>
    simp only [List.map_cons, total, List.sum_cons] at *
    rw [law, ih, Int.mul_add]

private theorem total_append (w : List Nat → Int) (xs ys : List (List Nat)) :
    total w (xs ++ ys) = total w xs + total w ys := by
  induction xs with
  | nil => simp [total]
  | cons x xs ih =>
    simp only [List.cons_append, total, List.map_cons, List.sum_cons] at *
    rw [ih, Int.add_assoc]

theorem sector_step (t j n : Nat) (ht : 0 < t) :
    sector t (j+2) n = sector t (j+1) n +
      (if j+2 ≤ n then signOfPart t (j+2) * sector t (j+2) (n-(j+2)) else 0) := by
  unfold sector
  rw [partitionsAtMost.eq_def (j+2) n]
  dsimp only
  split
  · rw [total_append, total_head _ _ _ _ (with_part t (j+2) ht (by omega))]
  · rw [Int.add_zero]

/-- Coefficient action of each geometric factor, using the existing binomial divider. -/
theorem sector_divide (t j : Nat) (ht : 0 < t) :
    sector t (j+2) = divideBinomial (j+2) (by omega) (-(signOfPart t (j+2))) (sector t (j+1)) := by
  funext n
  induction n using Nat.strongRecOn with
  | ind n ih =>
    rw [sector_step t j n ht, divideBinomial]
    by_cases h : j+2 ≤ n
    · simp only [h, if_true]
      rw [ih (n-(j+2)) (by omega), Int.neg_mul, Int.sub_neg]
    · simp [h]

/-- Count partitions with no ones, without the crank sign. -/
def clean (p : List Nat) : Int := if p.count 1 = 0 then 1 else 0

def cleanCount (bound n : Nat) : Int := total clean (partitionsAtMost bound n)

private theorem lift_plain (j : Nat) (hj : 1 < j) (p : List Nat) :
    clean (j :: p) = clean p := by
  simp [clean, show j ≠ 1 by omega]

private theorem max_sign (j : Nat) (hj : 1 < j) (p : List Nat) :
    byOnes 0 (j :: p) = paritySign j * clean p := by
  simp [byOnes, clean, crank, show j ≠ 1 by omega]
  split <;> simp_all

theorem zero_base (n : Nat) :
    sector 0 1 n = (if n=0 then 1 else 0) ∧
    cleanCount 1 n = (if n=0 then 1 else 0) := by
  cases n <;> simp [sector, cleanCount, total, byOnes, clean, one_bound, paritySign, crank]

theorem clean_step (j n : Nat) :
    cleanCount (j+2) n = cleanCount (j+1) n +
      (if j+2 ≤ n then cleanCount (j+2) (n-(j+2)) else 0) := by
  unfold cleanCount
  rw [partitionsAtMost.eq_def (j+2) n]
  dsimp only
  split
  · rw [total_append, total_head clean clean (j+2) 1 (fun p => by
      rw [lift_plain _ (by omega), Int.one_mul])]
    simp
  · simp

/-- In the zero-ones sector, the first copy of the largest part sets the sign once. -/
theorem zero_step (j n : Nat) :
    sector 0 (j+2) n = sector 0 (j+1) n +
      (if j+2 ≤ n then paritySign (j+2 : Nat) * cleanCount (j+2) (n-(j+2)) else 0) := by
  unfold sector cleanCount
  rw [partitionsAtMost.eq_def (j+2) n]
  dsimp only
  split
  · rw [total_append, total_head _ _ _ _ (max_sign (j+2) (by omega))]
  · simp

def ordinary (n : Nat) : Int := total (fun p => paritySign (crank p)) (partitions n)
def corrected (n : Nat) : Int := ordinary n - (if n=1 then 2 else 0)

private theorem count_le_sum (p : List Nat) : p.count 1 ≤ p.sum := by
  induction p with
  | nil => simp
  | cons j p ih =>
    by_cases h : j=1
    · subst j
      simp only [List.count_cons_self, List.sum_cons]
      omega
    · simpa [h] using (show p.count 1 ≤ j + p.sum by omega)

private theorem accumulate (p : List Nat) (n : Nat) :
    (((List.range (n+1)).map (fun t => byOnes t p)).sum) =
      (if p.count 1 ≤ n then paritySign (crank p) else 0) := by
  induction n with
  | zero => simp [byOnes]
  | succ n ih =>
    rw [List.range_succ, List.map_append]
    have snoc (xs : List Int) (x : Int) : (xs ++ [x]).sum = xs.sum + x := by
      induction xs with
      | nil => simp
      | cons v xs ih => simp [ih, Int.add_assoc]
    rw [List.map_singleton, snoc, ih]
    unfold byOnes
    split <;> split <;> split <;> omega

private theorem map_sum_add (xs : List Nat) (f g : Nat → Int) :
    (xs.map (fun j => f j + g j)).sum = (xs.map f).sum + (xs.map g).sum := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    simp only [List.map_cons, List.sum_cons, ih]
    omega

private theorem reconstruct (ps : List (List Nat)) (n : Nat)
    (h : ∀ p ∈ ps, p.count 1 ≤ n) :
    total (fun p => paritySign (crank p)) ps =
      ((List.range (n+1)).map (fun t => total (byOnes t) ps)).sum := by
  induction ps with
  | nil =>
    have z (xs : List Nat) : (xs.map (fun _ => (0:Int))).sum = 0 := by
      induction xs with
      | nil => rfl
      | cons x xs ih => simp [ih]
    simp [total, z]
  | cons p ps ih =>
    have hp := h p (by simp)
    have hr := ih (fun v hv => h v (by simp [hv]))
    simp only [total, List.map_cons, List.sum_cons] at *
    rw [map_sum_add, accumulate, if_pos hp, hr]

/-- Literal ordinary partition statistic, decomposed at every degree. -/
theorem ordinary_eq_sectors (n : Nat) :
    ordinary n = ((List.range (n+1)).map (fun t => sector t n n)).sum := by
  apply reconstruct
  intro p hp
  have hs := ((mem_partitions n p).mp hp).1
  exact hs ▸ count_le_sum p

theorem corrected_one : ordinary 1 = -1 ∧ corrected 1 = -3 := by
  simp [corrected, ordinary, partitions, one_bound, total, crank, paritySign]

private theorem cap_stable (d b : Nat) (h : d ≤ b) : partitionsAtMost b d = partitions d := by
  induction b with
  | zero =>
    have : d=0 := by omega
    subst d; rfl
  | succ b ih =>
    by_cases e : d=b+1
    · subst d; rfl
    · rw [partitionsAtMost]
      simp only [dif_neg (by omega : ¬ b+1 ≤ d)]
      exact ih (by omega)

theorem ordinary_at_cap (b d : Nat) (h : d ≤ b) :
    ordinary d = ((List.range (b+1)).map (fun t => sector t b d)).sum := by
  unfold ordinary sector
  rw [cap_stable d b h]
  apply reconstruct
  intro p hp
  have hs := ((mem_partitions d p).mp hp).1
  have le := count_le_sum p
  omega

theorem clean_base (n : Nat) : cleanCount 1 n = oneSeries n := (zero_base n).2

end KElimination.CrankParitySectors

#print axioms KElimination.CrankParitySectors.sector_base
#print axioms KElimination.CrankParitySectors.sector_step
#print axioms KElimination.CrankParitySectors.sector_divide
#print axioms KElimination.CrankParitySectors.zero_base
#print axioms KElimination.CrankParitySectors.clean_step
#print axioms KElimination.CrankParitySectors.zero_step
#print axioms KElimination.CrankParitySectors.ordinary_eq_sectors
#print axioms KElimination.CrankParitySectors.corrected_one
#print axioms KElimination.CrankParitySectors.ordinary_at_cap
#print axioms KElimination.CrankParitySectors.clean_base
