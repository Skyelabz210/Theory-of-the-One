import ShadowPentagonal

namespace KElimination.PentagonalBridge

open Finset
open MockThetaAnalytic.Franklin

/-- Generalized pentagonal index with the signed index retained until division. -/
def g (k : ℤ) : ℤ := k * (3 * k - 1) / 2

theorem twice_g (k : ℤ) : 2 * g k = k * (3 * k - 1) := by
  have evenNumerator : (k * (3 * k - 1)) % 2 = 0 := by
    rw [Int.mul_emod]
    have h : (3 * k - 1) % 2 = (3 * (k % 2) - 1) % 2 := by omega
    rw [h]
    have hk : k % 2 = 0 ∨ k % 2 = 1 := by omega
    rcases hk with hk | hk <;> rw [hk] <;> decide
  unfold g
  omega

theorem twice_g_negative (k : ℤ) : 2 * g (-k) = k * (3 * k + 1) := by
  rw [twice_g]
  ring

theorem index_bounds (k : ℤ) (hk : 1 ≤ k) : k ≤ g k ∧ k ≤ g (-k) := by
  have hm : 0 ≤ k * (k - 1) := mul_nonneg (by omega) (by omega)
  constructor
  · nlinarith [twice_g k]
  · nlinarith [twice_g_negative k]

/-- The signed Franklin weight changes on each non-fixed row diagram. -/
theorem flip_negates_sign (p : Rows) (hp : flip p ≠ p) :
    (-1 : ℤ) ^ (flip p).length = -((-1 : ℤ) ^ p.length) := by
  by_cases hr : CanRaise p
  · have hpos : 0 < p.length := by have := hr.2; omega
    have he : p.length - 1 + 1 = p.length := by omega
    simp only [MockThetaAnalytic.Franklin.flip, dif_pos hr]
    change (-1 : ℤ) ^ (p.length - 1) = -((-1 : ℤ) ^ p.length)
    conv_rhs => rw [← he, pow_succ]
    ring
  · by_cases hl : CanLower p
    · simp only [MockThetaAnalytic.Franklin.flip, dif_neg hr, dif_pos hl]
      change (-1 : ℤ) ^ (p.length + 1) = -((-1 : ℤ) ^ p.length)
      simp [pow_succ]
    · exact (hp (by simp [MockThetaAnalytic.Franklin.flip, hr, hl])).elim

def zeroAtNeg (p : ℕ → ℤ) (n : ℤ) : ℤ :=
  if 0 ≤ n then p n.toNat else 0

def pair (p : ℕ → ℤ) (n k : ℕ) : ℤ :=
  zeroAtNeg p ((n : ℤ) - g k) + zeroAtNeg p ((n : ℤ) - g (-(k : ℤ)))

theorem pair_eq_zero_of_lt (p : ℕ → ℤ) {n k : ℕ} (h : n < k) :
    pair p n k = 0 := by
  have ⟨h₁, h₂⟩ := index_bounds (k : ℤ) (by omega)
  simp only [pair, zeroAtNeg,
    show ¬ 0 ≤ (n : ℤ) - g k by omega,
    show ¬ 0 ≤ (n : ℤ) - g (-(k : ℤ)) by omega, if_false, add_zero]

/-- A signed Euler-product coefficient identity implies the normalized recurrence. -/
theorem recurrence_of_coefficient_identity (p : ℕ → ℤ)
    (h : ∀ n, p n + ∑ k ∈ Icc 1 n, (-1 : ℤ) ^ k * pair p n k =
      if n = 0 then 1 else 0) :
    p 0 = 1 ∧ ∀ n, 0 < n →
      p n = ∑ k ∈ Icc 1 n, (-1 : ℤ) ^ (k + 1) * pair p n k := by
  constructor
  · simpa using h 0
  · intro n hn
    have hsum := h n
    simp only [Nat.ne_of_gt hn, if_false] at hsum
    have hsign : ∀ k : ℕ, (-1 : ℤ) ^ (k + 1) * pair p n k =
        -((-1 : ℤ) ^ k * pair p n k) := by
      intro k
      rw [pow_succ]
      ring
    simp_rw [hsign, sum_neg_distrib]
    omega

/-- The initial entry and finite recurrence determine the entire sequence. -/
theorem recurrence_unique (p q : ℕ → ℤ) (h0 : p 0 = q 0)
    (hp : ∀ n, 0 < n → p n = ∑ k ∈ Icc 1 n, (-1 : ℤ) ^ (k + 1) * pair p n k)
    (hq : ∀ n, 0 < n → q n = ∑ k ∈ Icc 1 n, (-1 : ℤ) ^ (k + 1) * pair q n k) :
    p = q := by
  funext n
  induction n using Nat.strong_induction_on with
  | h n ih =>
    by_cases hn : n = 0
    · simpa [hn] using h0
    have hpos : 0 < n := by omega
    rw [hp n hpos, hq n hpos]
    apply sum_congr rfl
    intro k hk
    have hk₁ := (mem_Icc.mp hk).1
    have ⟨h₁, h₂⟩ := index_bounds (k : ℤ) (by omega)
    have same (j : ℤ) (hj : 0 < j) :
        zeroAtNeg p ((n : ℤ) - j) = zeroAtNeg q ((n : ℤ) - j) := by
      by_cases hz : 0 ≤ (n : ℤ) - j
      · simp only [zeroAtNeg, if_pos hz]
        exact ih _ (by omega)
      · simp only [zeroAtNeg, if_neg hz]
    rw [pair, pair, same _ (by omega : 0 < g k), same _ (by omega : 0 < g (-(k : ℤ)))]

theorem first_offsets : (List.range 3).map (fun k =>
    (g (k + 1 : ℕ), g (-((k + 1 : ℕ) : ℤ)))) = [(1, 2), (5, 7), (12, 15)] := by
  decide

end KElimination.PentagonalBridge

#print axioms MockThetaAnalytic.ShadowPentagonal.euler_pentagonal_mod_two
#print axioms KElimination.PentagonalBridge.twice_g
#print axioms KElimination.PentagonalBridge.twice_g_negative
#print axioms KElimination.PentagonalBridge.index_bounds
#print axioms KElimination.PentagonalBridge.flip_negates_sign
#print axioms KElimination.PentagonalBridge.pair_eq_zero_of_lt
#print axioms KElimination.PentagonalBridge.recurrence_of_coefficient_identity
#print axioms KElimination.PentagonalBridge.recurrence_unique
#print axioms KElimination.PentagonalBridge.first_offsets
