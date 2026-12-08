import Mathlib.Data.Nat.Squarefree
import Mathlib.Data.Nat.GCD.BigOperators
import Mathlib.NumberTheory.LegendreSymbol.Basic
import Mathlib.SetTheory.Cardinal.Finite

/-! The square roots of one in a squarefree residue ring. -/
namespace CRAM.SquarefreeUnity

abbrev Roots (n : ℕ) := {x : ZMod n // x ^ 2 = 1}

noncomputable def rootCount (n : ℕ) : ℕ := Nat.card (Roots n)

def oddPrimeCount (n : ℕ) : ℕ := (n.primeFactors.filter (· ≠ 2)).card

/-- The CRT restricts to the two square-root conditions, in both directions. -/
def rootsCRT {m n : ℕ} (h : m.Coprime n) : Roots (m*n) ≃ Roots m × Roots n :=
  let e := ZMod.chineseRemainder h
  (e.toEquiv.subtypeEquiv (q := fun y => y.1^2 = 1 ∧ y.2^2 = 1) (by
    intro x
    change x^2 = 1 ↔ (e x).1^2 = 1 ∧ (e x).2^2 = 1
    rw [← e.injective.eq_iff, map_pow, map_one, Prod.ext_iff]
    rfl)).trans (Equiv.subtypeProdEquivProd (p := fun x : ZMod m => x^2 = 1)
      (q := fun x : ZMod n => x^2 = 1))

theorem rootCount_mul {m n : ℕ} (h : m.Coprime n) :
    rootCount (m*n) = rootCount m * rootCount n :=
  (Nat.card_congr (rootsCRT h)).trans (Nat.card_prod _ _)

theorem rootCount_one : rootCount 1 = 1 := by
  rw [rootCount, Nat.card_eq_fintype_card]
  decide

theorem rootCount_two : rootCount 2 = 1 := by
  rw [rootCount, Nat.card_eq_fintype_card]
  decide

theorem rootCount_prime {p : ℕ} (hp : p.Prime) :
    rootCount p = if p = 2 then 1 else 2 := by
  split
  next h => exact h ▸ rootCount_two
  next h =>
    letI : Fact p.Prime := ⟨hp⟩
    have c := legendreSym.card_sqrts p h (1 : ℤ)
    rw [legendreSym.at_one] at c
    rw [rootCount, Nat.card_eq_fintype_card, Fintype.card_subtype]
    apply Int.ofNat_inj.mp
    simpa using c

private theorem product_count (s : Finset ℕ) (primes : ∀ p ∈ s, Nat.Prime p) :
    rootCount (∏ p ∈ s, p) = 2 ^ (s.filter (· ≠ 2)).card := by
  induction s using Finset.induction with
  | empty => simp [rootCount_one]
  | @insert p s hps ih =>
    have hp := primes p (Finset.mem_insert_self p s)
    have hs (q) (hq : q ∈ s) := primes q (Finset.mem_insert_of_mem hq)
    have hc : p.Coprime (∏ q ∈ s, q) :=
      Nat.coprime_prod_right_iff.mpr fun q hq =>
        (Nat.coprime_primes hp (hs q hq)).mpr (fun he => hps (he ▸ hq))
    rw [Finset.prod_insert hps, rootCount_mul hc, rootCount_prime hp, ih hs,
      Finset.filter_insert]
    by_cases he : p = 2
    · simp [he]
    · have absent : p ∉ s.filter (· ≠ 2) := fun hm => hps (Finset.mem_filter.mp hm).1
      simp [he, absent, pow_succ, Nat.mul_comm]

/-- Every distinct odd prime divisor contributes exactly one independent binary choice. -/
theorem squarefree_root_count {n : ℕ} (hn : Squarefree n) :
    rootCount n = 2 ^ oddPrimeCount n := by
  unfold oddPrimeCount
  conv_lhs => rw [← Nat.prod_primeFactors_of_squarefree hn]
  exact product_count _ fun _ hp => Nat.prime_of_mem_primeFactors hp

theorem eight_not_squarefree : ¬Squarefree (8 : ℕ) :=
  fun h => Nat.squarefree_iff_prime_squarefree.mp h 2 Nat.prime_two (by decide)

theorem roots_eight (x : ZMod 8) :
    x^2 = 1 ↔ x = 1 ∨ x = 3 ∨ x = 5 ∨ x = 7 := by
  revert x
  decide

theorem repeated_two_control : rootCount 8 = 4 ∧ 2 ^ oddPrimeCount 8 = 1 := by
  constructor
  · rw [rootCount, Nat.card_eq_fintype_card]
    decide
  · have hf : (8 : ℕ).primeFactors = {2} :=
      Nat.primeFactors_prime_pow (by decide : (3:ℕ) ≠ 0) Nat.prime_two
    rw [oddPrimeCount, hf]
    decide

/-- All four possibilities at the 11 × 13 chart used in the unity-twist replay. -/
theorem roots_143 (x : ZMod 143) :
    x^2 = 1 ↔ x = 1 ∨ x = 12 ∨ x = 131 ∨ x = 142 := by
  revert x
  decide +kernel

theorem twelve_changes_tray :
    (12 : ZMod 143)^2 = 1 ∧ (12 : ZMod 145)^2 = -1 ∧ (12 : ZMod 145)^2 ≠ 1 := by
  decide

/-- The six-lane primary has five independent sign choices. -/
theorem safe_basis_count : rootCount 30030 = 32 := by
  let S : Finset ℕ := {2,3,5,7,11,13}
  have hp : ∀ p ∈ S, Nat.Prime p := by
    intro p h
    simp only [S, Finset.mem_insert, Finset.mem_singleton] at h
    rcases h with rfl | rfl | rfl | rfl | rfl | rfl <;> decide
  have hM : (∏ p ∈ S, p) = 30030 := by decide
  rw [← hM, product_count S hp]
  decide

end CRAM.SquarefreeUnity
