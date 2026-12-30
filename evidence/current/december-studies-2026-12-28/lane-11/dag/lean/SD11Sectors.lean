/-
Reading note: status words here are check states, not verdicts. Every result stays active.

Lane-11 test DAG node T1. Core Lean only (no Mathlib), every proof by `decide`.
Ties three statements together on the eleven residue classes:
  * SD-11 set {0,1,3,4,5,9} (SAFE_BASIS_MASTER_COMPENDIUM, Shadow Disambiguator),
  * the shadow sector labels phase m = -(m^2) mod 11 and the occupied sectors
    ![0,2,6,7,8,10] in Theory-of-the-One adapters/MockThetaAnalytic/ShadowHecke.lean,
  * the Hecke-at-5 sector map r ↦ 4r (ShadowHecke.sourceFive_eta, factor -6).
Typed-context reading (D4): the set constrains shadow-sector labels; an untyped
K-Elimination winding is not constrained (last theorem).
-/
namespace Lane11.SD11

/-- Residue classes mod 11 as naturals below 11. -/
def sq (m : Nat) : Nat := m * m % 11
/-- ShadowHecke.phase, written on naturals: -(m^2) mod 11. -/
def phase (m : Nat) : Nat := (11 - sq m) % 11
def neg (r : Nat) : Nat := (11 - r) % 11
def x4 (r : Nat) : Nat := 4 * r % 11

def sd11 : List Nat := [0, 1, 3, 4, 5, 9]
/-- Same list as ShadowHecke.occupied. -/
def occupied : List Nat := [0, 2, 6, 7, 8, 10]
def zeroShadow : List Nat := [1, 3, 4, 5, 9]

/-- SD-11 is exactly the set of squares mod 11. -/
theorem sd11_eq_squares :
    ∀ r : Fin 11, (∃ m : Fin 11, sq m.val = r.val) ↔ r.val ∈ sd11 := by decide

/-- The occupied sectors are exactly the values of phase. -/
theorem occupied_eq_phase_range :
    ∀ r : Fin 11, (∃ m : Fin 11, phase m.val = r.val) ↔ r.val ∈ occupied := by decide

/-- Negating the occupied sector labels gives the SD-11 set (the shadow degree classes). -/
theorem neg_occupied_eq_sd11 :
    ∀ r : Fin 11, r.val ∈ occupied ↔ neg r.val ∈ sd11 := by decide

/-- S4 at work: -1 is not a square mod 11 (11 ≡ 3 mod 4), so negation swaps
nonzero squares and nonzero non-squares. -/
theorem minus_one_not_square : ∀ m : Fin 11, sq m.val ≠ 10 := by decide
theorem eleven_mod_four : 11 % 4 = 3 := by decide
theorem neg_swaps_nonzero :
    ∀ r : Fin 11, r.val ≠ 0 → (r.val ∈ sd11 ↔ neg r.val ∉ sd11) := by decide

/-- 4 = 25⁻¹ mod 11, and 25 ≡ 3: ShadowHecke.phase_five (phase (5m) = 3 phase m)
inverts to the sector shift r ↦ 4r used in sourceFive_eta. -/
theorem four_is_inv_25 : 25 * 4 % 11 = 1 ∧ 25 % 11 = 3 ∧ 3 * 4 % 11 = 1 := by decide

/-- ×4 has order exactly 5 on the units. -/
theorem x4_order_five :
    4 ^ 5 % 11 = 1 ∧ ∀ k : Fin 5, k.val ≥ 1 → 4 ^ k.val % 11 ≠ 1 := by decide

/-- ×4 preserves SD-11, the occupied sectors, and the zero-shadow classes. -/
theorem x4_preserves :
    (∀ r : Fin 11, r.val ∈ sd11 → x4 r.val ∈ sd11) ∧
    (∀ r : Fin 11, r.val ∈ occupied → x4 r.val ∈ occupied) ∧
    (∀ r : Fin 11, r.val ∈ zeroShadow → x4 r.val ∈ zeroShadow) := by decide

/-- The two nonzero ×4 orbits, written out. -/
theorem x4_orbit_zero_shadow :
    x4 1 = 4 ∧ x4 4 = 5 ∧ x4 5 = 9 ∧ x4 9 = 3 ∧ x4 3 = 1 := by decide
theorem x4_orbit_occupied :
    x4 2 = 8 ∧ x4 8 = 10 ∧ x4 10 = 7 ∧ x4 7 = 6 ∧ x4 6 = 2 := by decide

/-- The source path 1,4,2,8,5 is not a ×4 orbit (4·4 ≡ 5, not 2). -/
theorem source_path_not_x4 : x4 4 ≠ 2 := by decide

/-- The zero-shadow classes are the complement of the occupied sectors. -/
theorem zero_shadow_complement :
    ∀ r : Fin 11, r.val ∈ zeroShadow ↔ r.val ∉ occupied := by decide

/-- D4 typed-context reading: an untyped K-Elimination winding is not confined
to SD-11. M = 2, A = 11, X = 4: r = 0, s = 4, M⁻¹ ≡ 6, K = 24 mod 11 = 2. -/
theorem untyped_K_unconstrained :
    2 * 6 % 11 = 1 ∧ (4 % 11 + 11 - 4 % 2) * 6 % 11 = 2 ∧ 4 / 2 = 2 ∧ 2 ∉ sd11 := by decide

end Lane11.SD11
