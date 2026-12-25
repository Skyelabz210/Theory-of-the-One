import CrankShadowRecurrence
import Mathlib.Data.Int.Interval
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.BigOperators.Group.Finset.Sigma
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Coefficientwise dissection of the two Jacobi sums in the quintuple product.
Degrees are doubled throughout to avoid division by two. -/
namespace CrankQuintuple

def sign (i : ℤ) : ℤ := if i % 2 = 0 then 1 else -1

def energy (c j : ℤ) := (c - 2*j)*(c - 2*j - 1) + 2*j*j
def outer (k : ℤ) := k*(3*k+1)
def inner (s : ℤ) := 2*(3*s*s+s)

private theorem adjacent (j : ℤ) : 0 ≤ j*(j-1) := by
  by_cases h : 0 < j
  · exact mul_nonneg (by omega) (by omega)
  · exact mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega)

private theorem outer_nonneg (k : ℤ) : 0 ≤ outer k := by
  unfold outer
  nlinarith [adjacent (-k), sq_nonneg k]

def indices (d : ℕ) := Finset.Icc (-(d : ℤ)-2) ((d : ℤ)+2)
def js (d : ℕ) (c : ℤ) := (indices d).filter (fun j => energy c j = 2*(d : ℤ))
def ss (d : ℕ) (k : ℤ) := (indices d).filter (fun s => outer k + inner s = 2*(d : ℤ))

theorem mem_js {d : ℕ} {c j : ℤ} : j ∈ js d c ↔ energy c j = 2*(d : ℤ) := by
  simp only [js, indices, Finset.mem_filter, Finset.mem_Icc, and_iff_right_iff_imp]
  intro h
  unfold energy at h
  constructor <;> nlinarith [adjacent (c-2*j), adjacent j, adjacent (-j)]

theorem mem_ss {d : ℕ} {k s : ℤ} : s ∈ ss d k ↔ outer k + inner s = 2*(d : ℤ) := by
  simp only [ss, indices, Finset.mem_filter, Finset.mem_Icc, and_iff_right_iff_imp]
  intro h
  unfold inner at h
  constructor <;> nlinarith [outer_nonneg k, adjacent s, adjacent (-s), sq_nonneg s]

def jacobi (d : ℕ) (c : ℤ) := ∑ j ∈ js d c, sign (c-j)
def pentagonal (d : ℕ) (k : ℤ) := ∑ s ∈ ss d k, sign s

private theorem zero_energy (k j : ℤ) :
    energy (-3*k) j = outer k + inner (j+k) := by unfold energy outer inner; ring
private theorem one_energy (k j : ℤ) :
    energy (3*k+1) j = outer k + inner (k-j) := by unfold energy outer inner; ring
private theorem two_energy (k j : ℤ) :
    energy (3*k+2) (2*k+1-j) = energy (3*k+2) j := by unfold energy; ring

theorem charge_zero (d : ℕ) (k : ℤ) : jacobi d (-3*k) = pentagonal d k := by
  unfold jacobi pentagonal
  apply Finset.sum_bij' (fun j _ => j+k) (fun s _ => s-k)
  · intro j hj; exact mem_ss.mpr ((zero_energy k j) ▸ mem_js.mp hj)
  · intro s hs; apply mem_js.mpr; rw [zero_energy]; simpa using mem_ss.mp hs
  · intros; omega
  · intros; omega
  · intros; unfold sign; split <;> split <;> omega

theorem charge_one (d : ℕ) (k : ℤ) : jacobi d (3*k+1) = -pentagonal d k := by
  unfold jacobi pentagonal
  rw [← Finset.sum_neg_distrib]
  apply Finset.sum_bij' (fun j _ => k-j) (fun s _ => k-s)
  · intro j hj; exact mem_ss.mpr ((one_energy k j) ▸ mem_js.mp hj)
  · intro s hs; apply mem_js.mpr; rw [one_energy]; simpa using mem_ss.mp hs
  · intros; omega
  · intros; omega
  · intros; unfold sign; split <;> split <;> omega

theorem charge_two (d : ℕ) (k : ℤ) : jacobi d (3*k+2) = 0 := by
  suffices h : jacobi d (3*k+2) = -jacobi d (3*k+2) by omega
  unfold jacobi
  rw [← Finset.sum_neg_distrib]
  apply Finset.sum_bij' (fun j _ => 2*k+1-j) (fun j _ => 2*k+1-j)
  · intro j hj; exact mem_js.mpr ((two_energy k j).trans (mem_js.mp hj))
  · intro j hj; exact mem_js.mpr ((two_energy k j).trans (mem_js.mp hj))
  · intros; omega
  · intros; omega
  · intros; unfold sign; split <;> split <;> omega

/-- Value and linear coefficient at t=1+ε for the three charge classes.
No truncation hypothesis on the q-degree or charge. -/
theorem first_jet (d : ℕ) (k : ℤ) :
    jacobi d (-3*k) + jacobi d (3*k+1) + jacobi d (3*k+2) = 0 ∧
    (-3*k)*jacobi d (-3*k) + (3*k+1)*jacobi d (3*k+1) +
    (3*k+2)*jacobi d (3*k+2) = -(6*k+1)*pentagonal d k := by
  rw [charge_zero, charge_one, charge_two]
  constructor <;> ring

/-- Every nonempty Jacobi charge occurs in the three-way enumeration with |k| ≤ d+2. -/
theorem covers_charges {d : ℕ} {c j : ℤ} (h : j ∈ js d c) :
    ∃ k ∈ indices d, c = -3*k ∨ c = 3*k+1 ∨ c = 3*k+2 := by
  have he := mem_js.mp h
  unfold energy at he
  have hm : (c-2*j)*(c-2*j-1) ≥ 0 := adjacent _
  have hjp := adjacent j
  have hjm := adjacent (-j)
  have ha := adjacent (c-2*j-1)
  have hb := adjacent (c-2*j+1)
  have h1 : -(d:ℤ)-1 ≤ j ∧ j ≤ (d:ℤ)+1 := by constructor <;> nlinarith
  have h2 : -(2*(d:ℤ)+1) ≤ c-2*j ∧ c-2*j ≤ 2*(d:ℤ)+1 := by
    constructor <;> nlinarith [sq_nonneg j, adjacent (-(c-2*j)), sq_nonneg (c-2*j)]
  have hc : -(3*(d:ℤ)+3) ≤ c ∧ c ≤ 3*(d:ℤ)+3 := by
    constructor <;> nlinarith [sq_nonneg (c-2*j-1), sq_nonneg (c-2*j+1)]
  by_cases hr : c%3 = 0
  · refine ⟨-(c/3), Finset.mem_Icc.mpr ⟨by omega, by omega⟩, Or.inl (by omega)⟩
  · refine ⟨c/3, Finset.mem_Icc.mpr ⟨by omega, by omega⟩, Or.inr ?_⟩
    omega

/-- Sum all three Laurent classes and take the linear coefficient at t=1. -/
theorem total_first_jet (d : ℕ) :
    (∑ k ∈ indices d, ((-3*k)*jacobi d (-3*k) + (3*k+1)*jacobi d (3*k+1) +
      (3*k+2)*jacobi d (3*k+2))) =
    -∑ k ∈ indices d, (6*k+1)*pentagonal d k := by
  rw [← Finset.sum_neg_distrib]
  apply Finset.sum_congr rfl
  intro k _
  rw [(first_jet d k).2, neg_mul]

open KElimination
/-- All supported outer degrees have the exact coefficient of the literal signed unary series. -/
theorem unary_on_outer {d : ℕ} {k : ℤ} (h : outer k = 2*(d:ℤ)) :
    CrankShadowRecurrence.unary d = 6*k+1 := by
  have hsq : 24*d+1 = (6*k+1).natAbs*(6*k+1).natAbs := by
    apply Int.ofNat_inj.mp
    rw [Int.natAbs_mul_self]
    push_cast
    unfold outer at h
    nlinarith
  unfold CrankShadowRecurrence.unary
  rw [hsq, MockThetaShadow.shadowCoeff_square, MockThetaShadow.shadowWeight_signed_lattice]

/-- Converse: there are no extra Fourier coefficients away from the outer lattice. -/
theorem unary_support (d : ℕ) :
    CrankShadowRecurrence.unary d ≠ 0 ↔ ∃ k : ℤ, outer k = 2*(d:ℤ) := by
  constructor
  · intro h
    obtain ⟨m, he, hr⟩ := (MockThetaShadow.shadowCoeff_ne_zero_iff _).mp h
    have he' := congrArg (fun x : ℕ => (x:ℤ)) he
    push_cast at he'
    rcases hr with hp | hp
    · refine ⟨(m:ℤ)/6, ?_⟩
      have hz : (m:ℤ) = 6*((m:ℤ)/6)+1 := by omega
      unfold outer
      nlinarith only [he', congrArg (fun x : ℤ => x*x) hz]
    · refine ⟨-(((m:ℤ)+1)/6), ?_⟩
      have hz : (m:ℤ) = 6*(((m:ℤ)+1)/6)-1 := by omega
      unfold outer
      nlinarith only [he', congrArg (fun x : ℤ => x*x) hz]
  · rintro ⟨k,hk⟩
    rw [unary_on_outer hk]
    omega

theorem outer_injective : Function.Injective outer := by
  intro i j h
  have hprod : (i-j)*(3*(i+j)+1) = 0 := by unfold outer at h; nlinarith
  rcases mul_eq_zero.mp hprod with h | h <;> omega

private theorem inner_nonneg (s : ℤ) : 0 ≤ inner s := by
  unfold inner
  nlinarith [adjacent (-s), sq_nonneg s]

private theorem outer_bound {d : ℕ} {k : ℤ} (h : outer k ≤ 2*(d:ℤ)) : k ∈ indices d := by
  unfold outer at h
  apply Finset.mem_Icc.mpr
  constructor <;> nlinarith [adjacent k, adjacent (-k), sq_nonneg k]

/-- The signed residual exponent, in ordinary q-degree. -/
def residualDegree (s : ℤ) := 3*s*s+s

/-- Exact coefficient of the product of the residual signed series and the repository's
literal unary series. Truncated subtraction is used only under the support guard. -/
def unaryConvolution (d : ℕ) : ℤ :=
  ∑ s ∈ indices d, if residualDegree s ≤ (d:ℤ) then
    sign s * CrankShadowRecurrence.unary ((d:ℤ)-residualDegree s).toNat else 0

private theorem sum_at_degree {d n : ℕ} (hn : n ≤ d) :
    (∑ k ∈ indices d, if outer k = 2*(n:ℤ) then 6*k+1 else 0) =
    CrankShadowRecurrence.unary n := by
  by_cases h : ∃ k : ℤ, outer k = 2*(n:ℤ)
  · obtain ⟨k,hk⟩ := h
    rw [unary_on_outer hk]
    rw [Finset.sum_eq_single k]
    · simp [hk]
    · intro j _ hj
      exact if_neg (fun he => hj (outer_injective (he.trans hk.symm)))
    · intro hnot
      exact False.elim (hnot (outer_bound (by rw [hk]; omega)))
  · have hz : CrankShadowRecurrence.unary n = 0 := by
      by_contra he
      exact h ((unary_support n).mp he)
    rw [hz]
    apply Finset.sum_eq_zero
    exact fun k _ => if_neg (fun hk => h ⟨k,hk⟩)

/-- All q-degrees, including holes in the signed square support. -/
theorem pentagonal_unary_convolution (d : ℕ) :
    (∑ k ∈ indices d, (6*k+1)*pentagonal d k) = unaryConvolution d := by
  simp only [pentagonal, ss, Finset.sum_filter, Finset.mul_sum]
  rw [Finset.sum_comm]
  unfold unaryConvolution
  apply Finset.sum_congr rfl
  intro s _
  have hi := inner_nonneg s
  have hi' : inner s = 2*residualDegree s := rfl
  let n := ((d:ℤ)-residualDegree s).toNat
  by_cases hs : residualDegree s ≤ (d:ℤ)
  · rw [if_pos hs, ← sum_at_degree (d:=d) (n:=n) (by dsimp [n]; omega), Finset.mul_sum]
    apply Finset.sum_congr rfl
    intro k _
    have he : outer k + inner s = 2*(d:ℤ) ↔ outer k = 2*(n:ℤ) := by
      dsimp [n]; omega
    by_cases hx : outer k = 2*(n:ℤ)
    · rw [if_pos hx, if_pos (he.mpr hx), mul_comm]
    · simp only [if_neg hx, if_neg (fun hh => hx (he.mp hh)), mul_zero]
  · rw [if_neg hs]
    apply Finset.sum_eq_zero
    intro k _
    have ho := outer_nonneg k
    rw [if_neg (show outer k + inner s ≠ 2*(d:ℤ) by omega), mul_zero]

theorem jacobi_jet_eq_literal_unary (d : ℕ) :
    (∑ k ∈ indices d, ((-3*k)*jacobi d (-3*k) + (3*k+1)*jacobi d (3*k+1) +
      (3*k+2)*jacobi d (3*k+2))) = -unaryConvolution d := by
  rw [total_first_jet, pentagonal_unary_convolution]

end CrankQuintuple
