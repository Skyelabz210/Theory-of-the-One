import StarLift
import WindingEngine

/-!
# Transduction laws: the adjacent-anchor read, its carry laws, and two star lifts

Reading note: status words in this file say where and how something was
checked. They are not verdicts. Every result stays active.

This module collects, in one place, the statements a 31 Dec 2026 planning
note asked for under "Formalize Transduction". Most of the content was
already proved elsewhere in this library; the theorems below restate it in
the requested shape and add the pieces that were not yet stated:

* `adjacent_anchor_int`: the adjacent-anchor theorem over ℤ. The planning
  note wrote it over ℕ with truncated subtraction; `nat_truncated_form_at_36`
  records the reading X = 36, M = 36 where the ℕ form and the quotient differ,
  which is why the statement here is over ℤ.
* `reading_add`, `reading_mul`: the residue readings commute with + and ×.
* `quotient_add`, `quotient_mul`, `adjacent_read_add`: the winding read K
  commutes with + and × up to the hidden carry, which is read from the
  primary residues alone (`carry_add_bounds`: the additive carry is 0 or 1).
* `read_at_37`, `read_at_73`, `read_at_35`: the 36/37/73 star triple and the
  opposite orientation M − 1 = 35, each as an instance of `star_winding`.
* StarLift v1 / v2 at M = 36 (both tested exactly in
  `evidence/current/transduction-laws-2026-12-31`):
  - v2, the single-rung read (r − s) mod 37, is K mod 37 and steps to 0 when
    K passes from 36 to 37 (`v2_steps_to_zero`, at X = 1332 = 36·37);
  - v1, the lifted read, moves to the rung P₁ = 36·37 = 1332, A₁ = 1333 and
    recovers K = X / 36 from the rung-1 winding and the rung-0 digit
    (`v1_lift_decomposition`, `v1_rung1_exact`).

No fusion of lanes is used anywhere: every read is one shell/anchor pair.
-/

namespace KElimination.TransductionLaws

open IntegerSpecialization KElimination.StarLift KElimination.WindingEngine

/-! ## 1. The adjacent-anchor theorem, over ℤ -/

/-- K ≡ r − s (mod M+1) for every signed X and every M. No magnitude bound. -/
theorem adjacent_anchor_int (X M : Int) :
    (X / M) % (M + 1) = ((X % M) - (X % (M + 1))) % (M + 1) :=
  (positive_adjacent_congruence X (X % M) (X % (M + 1)) M rfl rfl).symm

/-- With truncated ℕ subtraction the same expression reads 0 at X = M = 36,
while the quotient is 1. The ℤ statement above carries the class correctly. -/
theorem nat_truncated_form_at_36 :
    (36 / 36) % 37 = 1 ∧ (36 % 36 - 36 % 37) % 37 = 0 := by decide

/-- The ℤ form at the same point gives the quotient's class. -/
example : ((36 : Int) % 36 - 36 % 37) % 37 = (36 / 36) % 37 := by decide

/-- Exact K in the public window 0 ≤ X < M(M+1). -/
theorem adjacent_anchor_exact (X M : Int) (hM : 0 < M)
    (hlo : 0 ≤ X) (hhi : X < M * (M + 1)) :
    ((X % M) - (X % (M + 1))) % (M + 1) = X / M :=
  adjacent_readout_exact X _ _ M hM rfl rfl hlo hhi

/-! ## 2. Readings commute with + and × -/

theorem reading_add (X Y A : Int) : (X + Y) % A = ((X % A) + (Y % A)) % A :=
  Int.add_emod X Y A

theorem reading_mul (X Y A : Int) : (X * Y) % A = ((X % A) * (Y % A)) % A :=
  Int.mul_emod X Y A

theorem reading_neg (X A : Int) : (-X) % A = (-(X % A)) % A :=
  (negate_residue X A).symm

/-! ## 3. The winding read commutes with + and × up to the hidden carry -/

/-- The additive hidden carry, read from the two primary residues. -/
def addCarry (M rX rY : Int) : Int := (rX + rY) / M

theorem quotient_add (X Y M : Int) (hM : M ≠ 0) :
    (X + Y) / M = X / M + Y / M + addCarry M (X % M) (Y % M) := by
  unfold addCarry
  have hX := Int.emod_add_mul_ediv X M
  have hY := Int.emod_add_mul_ediv Y M
  have h : X + Y = (X % M + Y % M) + (X / M + Y / M) * M := by
    rw [Int.add_mul, Int.mul_comm (X / M), Int.mul_comm (Y / M)]
    omega
  rw [h, Int.add_mul_ediv_right _ _ hM]
  omega

theorem carry_add_bounds (X Y M : Int) (hM : 0 < M) :
    0 ≤ addCarry M (X % M) (Y % M) ∧ addCarry M (X % M) (Y % M) ≤ 1 := by
  unfold addCarry
  have h1 := Int.emod_nonneg X (Int.ne_of_gt hM)
  have h2 := Int.emod_nonneg Y (Int.ne_of_gt hM)
  have h3 := Int.emod_lt_of_pos X hM
  have h4 := Int.emod_lt_of_pos Y hM
  constructor
  · exact Int.ediv_nonneg (by omega) (by omega)
  · have : X % M + Y % M < 2 * M := by omega
    have hlt : (X % M + Y % M) / M < 2 :=
      Int.ediv_lt_of_lt_mul hM (by omega)
    omega

/-- The adjacent read of a sum: add the two reads and the carry. -/
theorem adjacent_read_add (X Y M : Int) (hM : M ≠ 0) :
    ((X + Y) / M) % (M + 1) =
      (X / M + Y / M + addCarry M (X % M) (Y % M)) % (M + 1) := by
  rw [quotient_add X Y M hM]

/-- The multiplicative carry law. Every term on the right is a primary
residue, a winding, or the carry of the residue product. -/
theorem quotient_mul (X Y M : Int) (hM : M ≠ 0) :
    (X * Y) / M = M * (X / M) * (Y / M) + (X % M) * (Y / M) + (Y % M) * (X / M) +
      ((X % M) * (Y % M)) / M := by
  have hX := Int.emod_add_mul_ediv X M
  have hY := Int.emod_add_mul_ediv Y M
  have h : X * Y = (X % M) * (Y % M) +
      (M * (X / M) * (Y / M) + (X % M) * (Y / M) + (Y % M) * (X / M)) * M := by
    generalize X % M = a at hX ⊢
    generalize X / M = k at hX ⊢
    generalize Y % M = b at hY ⊢
    generalize Y / M = l at hY ⊢
    subst hX hY
    grind
  rw [h, Int.add_mul_ediv_right _ _ hM]
  omega

/-! ## 4. The 36 / 37 / 73 star triple and the opposite orientation -/

theorem star_triple_values :
    (37 : Int) = 36 + 1 ∧ (73 : Int) = 2 * 36 + 1 ∧ (13 : Int) * 37 * 73 = 35113 ∧
      (35113 : Int) = 6 * 77 * 76 + 1 ∧ (13 : Int) = 6 * 2 * 1 + 1 ∧
      (37 : Int) = 6 * 3 * 2 + 1 ∧ (73 : Int) = 6 * 4 * 3 + 1 := by decide

/-- c = 1: the adjacent anchor 37. -/
theorem read_at_37 (X : Int) : ((X % 36) - (X % 37)) % 37 = (X / 36) % 37 := by
  simpa using (adjacent_anchor_int X 36).symm

/-- c = 2: the anchor 73 = 2·36 + 1 with public inverse −2. -/
theorem read_at_73 (X : Int) : (((X % 73) - (X % 36)) * (-2)) % 73 = (X / 36) % 73 := by
  have h := star_winding 36 2 1 X (Or.inl rfl)
  rw [query_fused] at h
  simpa using h

/-- The opposite orientation M − 1 = 35, public inverse +1. -/
theorem read_at_35 (X : Int) : ((X % 35) - (X % 36)) % 35 = (X / 36) % 35 := by
  have h := star_winding 36 1 (-1) X (Or.inr rfl)
  rw [query_fused] at h
  simpa using h

/-! ## 5. StarLift v2 (single rung) and v1 (lifted) at M = 36 -/

/-- v2: the single-rung read at (36, 37). -/
def v2Read (X : Int) : Int := ((X % 36) - (X % 37)) % 37

/-- v2 is K mod 37 for every signed X. -/
theorem v2_is_class (X : Int) : v2Read X = (X / 36) % 37 := read_at_37 X

/-- v2 reads 36 at the last point of the rung-0 window and 0 at the next,
where K steps from 36 to 37. -/
theorem v2_steps_to_zero :
    v2Read 1331 = 36 ∧ (1331 : Int) / 36 = 36 ∧
      v2Read 1332 = 0 ∧ (1332 : Int) / 36 = 37 := by decide

/-- v1 lifts the pair to P₁ = 36·37 = 1332, A₁ = 1333. K at rung 0 is the
rung-1 winding times 37 plus the rung-0 digit read inside P₁. -/
theorem v1_lift_decomposition (X : Int) :
    X / 36 = 37 * (X / 1332) + (X % 1332) / 36 := by
  have h := Int.emod_add_mul_ediv X 1332
  have h2 : X = (X % 1332) + (37 * (X / 1332)) * 36 := by omega
  have h3 := Int.add_mul_ediv_right (X % 1332) (37 * (X / 1332)) (show (36 : Int) ≠ 0 by decide)
  rw [← h2] at h3
  omega

/-- The rung-1 winding is exact from its own adjacent pair in its window. -/
theorem v1_rung1_exact (X : Int) (hlo : 0 ≤ X) (hhi : X < 1332 * 1333) :
    ((X % 1332) - (X % 1333)) % 1333 = X / 1332 :=
  adjacent_anchor_exact X 1332 (by decide) hlo hhi

/-- The rung-0 digit inside P₁ is itself an exact adjacent read at (36, 37),
because X mod 1332 lies in the rung-0 window. The rung-0 residues it uses are
transduced from the rung-1 shell reading: (X mod 1332) mod 36 = X mod 36 and
(X mod 1332) mod 37 = X mod 37. -/
theorem v1_rung0_digit (X : Int) :
    (((X % 1332) % 36) - ((X % 1332) % 37)) % 37 = (X % 1332) / 36 ∧
      (X % 1332) % 36 = X % 36 ∧ (X % 1332) % 37 = X % 37 := by
  refine ⟨adjacent_anchor_exact (X % 1332) 36 (by decide)
      (Int.emod_nonneg X (by decide)) (Int.emod_lt_of_pos X (by decide)), ?_, ?_⟩
  · exact Int.emod_emod_of_dvd X (by decide)
  · exact Int.emod_emod_of_dvd X (by decide)

/-- At X = 1332, where v2 reads 0, v1 reads K = 37. -/
theorem v1_at_1332 :
    37 * ((((1332 : Int) % 1332) - (1332 % 1333)) % 1333) +
      ((((1332 : Int) % 1332) % 36 - ((1332 : Int) % 1332) % 37) % 37) = 37 := by decide

end KElimination.TransductionLaws

#print axioms KElimination.TransductionLaws.adjacent_anchor_int
#print axioms KElimination.TransductionLaws.nat_truncated_form_at_36
#print axioms KElimination.TransductionLaws.adjacent_anchor_exact
#print axioms KElimination.TransductionLaws.reading_add
#print axioms KElimination.TransductionLaws.reading_mul
#print axioms KElimination.TransductionLaws.reading_neg
#print axioms KElimination.TransductionLaws.quotient_add
#print axioms KElimination.TransductionLaws.carry_add_bounds
#print axioms KElimination.TransductionLaws.adjacent_read_add
#print axioms KElimination.TransductionLaws.quotient_mul
#print axioms KElimination.TransductionLaws.star_triple_values
#print axioms KElimination.TransductionLaws.read_at_37
#print axioms KElimination.TransductionLaws.read_at_73
#print axioms KElimination.TransductionLaws.read_at_35
#print axioms KElimination.TransductionLaws.v2_is_class
#print axioms KElimination.TransductionLaws.v2_steps_to_zero
#print axioms KElimination.TransductionLaws.v1_lift_decomposition
#print axioms KElimination.TransductionLaws.v1_rung1_exact
#print axioms KElimination.TransductionLaws.v1_rung0_digit
#print axioms KElimination.TransductionLaws.v1_at_1332
