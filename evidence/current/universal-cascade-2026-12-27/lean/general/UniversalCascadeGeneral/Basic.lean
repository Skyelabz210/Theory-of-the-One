/-
  Universal cascade series: general forms of Theorems 5 to 9 (and the q-level core of Theorem 6)
  over formal power series, for every truncation size d and every commutative ring R.
  Matrices are indexed by Fin d; row n and column j stand for the exponents n+1 and j+1 of the paper.
-/
import Mathlib.RingTheory.PowerSeries.Basic
import Mathlib.LinearAlgebra.Matrix.Block

open PowerSeries Matrix Finset

noncomputable section

namespace UniversalCascade

variable {R : Type*} [CommRing R]

/-- Lower-triangular Toeplitz matrix of `a`: entry (n, k) is `[q^(n-k)] a` for `k ≤ n`, else `0`. -/
def toep (d : ℕ) (a : R⟦X⟧) : Matrix (Fin d) (Fin d) R :=
  fun n k => coeff (n : ℕ) (X ^ (k : ℕ) * a)

/-- The basis matrix of the paper, `c_{nj} = [q^n] A t^j`, shifted to `Fin d`. -/
def Lmat (d : ℕ) (A t : R⟦X⟧) : Matrix (Fin d) (Fin d) R :=
  fun n j => coeff ((n : ℕ) + 1) (A * t ^ ((j : ℕ) + 1))

/-- The reversion matrix's inverse, `R_{nj} = [q^n] t^j`. -/
def Rmat (d : ℕ) (t : R⟦X⟧) : Matrix (Fin d) (Fin d) R :=
  fun n j => coeff ((n : ℕ) + 1) (t ^ ((j : ℕ) + 1))

lemma toep_apply (d : ℕ) (a : R⟦X⟧) (n k : Fin d) :
    toep d a n k = if (k : ℕ) ≤ n then coeff ((n : ℕ) - k) a else 0 := by
  simp [toep, coeff_X_pow_mul']

/-- Truncated convolution: for `n < d`, `[q^n](a g) = Σ_{k<d} [q^n](X^k a) [q^k] g`. -/
lemma coeff_mul_eq_sum_fin (d : ℕ) (a g : R⟦X⟧) (n : Fin d) :
    coeff (n : ℕ) (a * g) = ∑ k : Fin d, coeff (n : ℕ) (X ^ (k : ℕ) * a) * coeff (k : ℕ) g := by
  rw [Fin.sum_univ_eq_sum_range (fun k => coeff (n : ℕ) (X ^ k * a) * coeff k g) d]
  have hn : (n : ℕ) + 1 ≤ d := n.isLt
  rw [← Finset.sum_range_add_sum_Ico _ hn]
  have hz : ∑ k ∈ Finset.Ico ((n : ℕ) + 1) d, coeff (n : ℕ) (X ^ k * a) * coeff k g = 0 := by
    refine Finset.sum_eq_zero fun k hk => ?_
    have : ¬ k ≤ (n : ℕ) := by simp at hk; omega
    simp [coeff_X_pow_mul', this]
  rw [hz, add_zero, coeff_mul, Finset.Nat.sum_antidiagonal_eq_sum_range_succ
    (fun i j => coeff i a * coeff j g)]
  rw [← Finset.sum_range_reflect]
  refine Finset.sum_congr rfl fun k hk => ?_
  have hk' : k ≤ (n : ℕ) := by simp at hk; omega
  rw [coeff_X_pow_mul', if_pos hk', Nat.succ_sub_one, Nat.sub_sub_self hk']

/-- Theorem 8, Toeplitz half: `T(a b) = T(a) T(b)` in every size `d`. -/
theorem toep_mul (d : ℕ) (a b : R⟦X⟧) : toep d (a * b) = toep d a * toep d b := by
  ext n i
  simp only [Matrix.mul_apply, toep]
  rw [show X ^ (i : ℕ) * (a * b) = a * (X ^ (i : ℕ) * b) by ring]
  exact coeff_mul_eq_sum_fin d a _ n

theorem toep_one (d : ℕ) : toep d (1 : R⟦X⟧) = 1 := by
  ext n k
  rw [toep_apply, Matrix.one_apply]
  by_cases h : (k : ℕ) ≤ n
  · rw [if_pos h, coeff_one]
    by_cases hnk : n = k
    · subst hnk; simp
    · have : (n : ℕ) - k ≠ 0 := by
        intro h0; apply hnk; ext; omega
      simp [this, hnk]
  · have hnk : n ≠ k := by intro e; apply h; rw [e]
    simp [h, hnk]

/-- Shifted convolution for a series with zero constant term. -/
lemma coeff_succ_mul_eq_sum_fin (d : ℕ) (a g : R⟦X⟧) (hg : constantCoeff g = 0) (n : Fin d) :
    coeff ((n : ℕ) + 1) (a * g) =
      ∑ k : Fin d, coeff ((n : ℕ) + 1) (X ^ ((k : ℕ) + 1) * a) * coeff ((k : ℕ) + 1) g := by
  have h := coeff_mul_eq_sum_fin (d + 1) a g n.succ
  rw [Fin.sum_univ_succ] at h
  simp only [Fin.val_succ, Fin.val_zero, pow_zero, one_mul, coeff_zero_eq_constantCoeff_apply, hg,
    mul_zero, zero_add] at h
  exact h

lemma toep_apply_succ (d : ℕ) (a : R⟦X⟧) (n k : Fin d) :
    toep d a n k = coeff ((n : ℕ) + 1) (X ^ ((k : ℕ) + 1) * a) := by
  rw [toep_apply, coeff_X_pow_mul']
  by_cases h : (k : ℕ) ≤ n
  · rw [if_pos h, if_pos (by omega), Nat.add_sub_add_right]
  · rw [if_neg h, if_neg (by omega)]

/-- Theorem 7 / 8 core: `L_s = T(A^s) · R`, for every `d`, `A`, and `t` with zero constant term. -/
theorem Lmat_eq_toep_mul_Rmat (d : ℕ) (A t : R⟦X⟧) (ht : constantCoeff t = 0) :
    Lmat d A t = toep d A * Rmat d t := by
  ext n j
  simp only [Lmat, Rmat, Matrix.mul_apply, toep_apply_succ]
  exact coeff_succ_mul_eq_sum_fin d A _ (by simp [ht]) n

/-- Theorem 8, transfer law: `L(a b) = T(a) · L(b)`; with `a = A^(s'-s)`, `b = A^s` this is
    `L_{s'} = T_{s'-s} L_s`. -/
theorem Lmat_mul (d : ℕ) (a b t : R⟦X⟧) (ht : constantCoeff t = 0) :
    Lmat d (a * b) t = toep d a * Lmat d b t := by
  rw [Lmat_eq_toep_mul_Rmat d _ t ht, Lmat_eq_toep_mul_Rmat d _ t ht, toep_mul, Matrix.mul_assoc]

/-- The transfer matrices commute: `T(a) T(b) = T(b) T(a)`. -/
theorem toep_comm (d : ℕ) (a b : R⟦X⟧) : toep d a * toep d b = toep d b * toep d a := by
  rw [← toep_mul, ← toep_mul, mul_comm]

lemma coeff_pow_of_X_dvd (t : R⟦X⟧) (ht : constantCoeff t = 0) (j m : ℕ) (hm : m < j) :
    coeff m (t ^ j) = 0 := by
  obtain ⟨u, rfl⟩ := X_dvd_iff.mpr ht
  rw [mul_pow, coeff_X_pow_mul', if_neg (by omega)]

lemma coeff_pow_self (t : R⟦X⟧) (ht : constantCoeff t = 0) (j : ℕ) :
    coeff j (t ^ j) = (coeff 1 t) ^ j := by
  obtain ⟨u, rfl⟩ := X_dvd_iff.mpr ht
  rw [mul_pow, coeff_X_pow_mul', if_pos le_rfl, Nat.sub_self, coeff_zero_eq_constantCoeff_apply,
    map_pow]
  congr 1
  rw [show (1 : ℕ) = 0 + 1 from rfl, coeff_succ_X_mul, coeff_zero_eq_constantCoeff_apply]

/-- `R` is lower unitriangular when `t = q + O(q^2)`. -/
theorem Rmat_lowerTriangular (d : ℕ) (t : R⟦X⟧) (ht : constantCoeff t = 0) :
    (Rmat d t).BlockTriangular OrderDual.toDual := by
  intro n j h
  have h' : (n : ℕ) < j := h
  simp only [Rmat]
  exact coeff_pow_of_X_dvd t ht _ _ (by omega)

theorem Rmat_diag (d : ℕ) (t : R⟦X⟧) (ht : constantCoeff t = 0) (h1 : coeff 1 t = 1) (n : Fin d) :
    Rmat d t n n = 1 := by
  simp [Rmat, coeff_pow_self t ht, h1]

theorem det_Rmat (d : ℕ) (t : R⟦X⟧) (ht : constantCoeff t = 0) (h1 : coeff 1 t = 1) :
    (Rmat d t).det = 1 := by
  rw [Matrix.det_of_lowerTriangular _ (Rmat_lowerTriangular d t ht)]
  simp [Rmat_diag d t ht h1]

theorem toep_lowerTriangular (d : ℕ) (a : R⟦X⟧) : (toep d a).BlockTriangular OrderDual.toDual := by
  intro n k h
  have h' : (n : ℕ) < k := h
  rw [toep_apply, if_neg (by omega)]

theorem det_toep (d : ℕ) (a : R⟦X⟧) : (toep d a).det = (constantCoeff a) ^ d := by
  rw [Matrix.det_of_lowerTriangular _ (toep_lowerTriangular d a)]
  simp [toep_apply, coeff_zero_eq_constantCoeff_apply]

/-- `det L = (constant term of A)^d`; for `A = θ^{2s}` with constant term 1 it is 1. -/
theorem det_Lmat (d : ℕ) (A t : R⟦X⟧) (ht : constantCoeff t = 0) (h1 : coeff 1 t = 1) :
    (Lmat d A t).det = (constantCoeff A) ^ d := by
  rw [Lmat_eq_toep_mul_Rmat d A t ht, Matrix.det_mul, det_toep, det_Rmat d t ht h1, mul_one]

/-- Theorem 5, every `d`: when `A` has constant term 1 and `t = q + O(q^2)`, every target vector
    has exactly one coefficient vector, `L u = v`. With `v = e_1` this is the first column of `L⁻¹`. -/
theorem existsUnique_solution (d : ℕ) (A t : R⟦X⟧) (ht : constantCoeff t = 0) (h1 : coeff 1 t = 1)
    (hA : constantCoeff A = 1) (v : Fin d → R) : ∃! u : Fin d → R, Lmat d A t *ᵥ u = v := by
  have hdet : IsUnit (Lmat d A t).det := by rw [det_Lmat d A t ht h1, hA, one_pow]; exact isUnit_one
  refine ⟨(Lmat d A t)⁻¹ *ᵥ v, ?_, ?_⟩
  · simp [Matrix.mulVec_mulVec, Matrix.mul_nonsing_inv _ hdet]
  · intro u hu
    rw [← hu, Matrix.mulVec_mulVec, Matrix.nonsing_inv_mul _ hdet, Matrix.one_mulVec]

/-- Theorem 6, the q-level core: for `B` with zero constant term and every natural `s`,
    `[q^m] q (1+B)^s = Σ_{i<m} binom(s,i) [q^m] q B^i`; the sum stops at `i = m-1` whatever `s` is. -/
theorem coeff_X_mul_one_add_pow (B : R⟦X⟧) (hB : constantCoeff B = 0) (s m : ℕ) :
    coeff m (X * (1 + B) ^ s) = ∑ i ∈ range m, (s.choose i : R) * coeff m (X * B ^ i) := by
  have hvan : ∀ i, m ≤ i → coeff m (X * B ^ i) = 0 := by
    intro i hi
    rw [show X * B ^ i = X ^ 1 * B ^ i by ring, coeff_X_pow_mul']
    split_ifs with h
    · exact coeff_pow_of_X_dvd B hB i _ (by omega)
    · rfl
  rw [add_comm, add_pow]
  simp only [one_pow, mul_one, Finset.mul_sum, map_sum]
  have e1 : ∀ i, coeff m (X * (B ^ i * (s.choose i : R⟦X⟧))) = (s.choose i : R) * coeff m (X * B ^ i) := by
    intro i
    rw [show X * (B ^ i * (s.choose i : R⟦X⟧)) = X * B ^ i * C (s.choose i : R) by simp; ring,
      coeff_mul_C, mul_comm]
  simp only [e1]
  have hsub1 : range (s + 1) ⊆ range (s + 1 + m) := fun i hi => by
    simp only [Finset.mem_range] at hi ⊢; omega
  have hsub2 : range m ⊆ range (s + 1 + m) := fun i hi => by
    simp only [Finset.mem_range] at hi ⊢; omega
  have z1 : ∀ i ∈ range (s + 1 + m), i ∉ range (s + 1) →
      (s.choose i : R) * coeff m (X * B ^ i) = 0 := by
    intro i _ hi
    have : s < i := by have := Finset.mem_range.not.mp hi; omega
    rw [Nat.choose_eq_zero_of_lt this, Nat.cast_zero, zero_mul]
  have z2 : ∀ i ∈ range (s + 1 + m), i ∉ range m →
      (s.choose i : R) * coeff m (X * B ^ i) = 0 := by
    intro i _ hi
    have : m ≤ i := by have := Finset.mem_range.not.mp hi; omega
    rw [hvan i this, mul_zero]
  rw [Finset.sum_subset hsub1 z1, Finset.sum_subset hsub2 z2]

/-- Theorem 6, leading coefficient: `[q^(i+1)] q B^i = ([q^1] B)^i`; for `B = A^{-1} - 1 = -4q + …`
    this is `(-4)^i`. -/
theorem coeff_X_mul_pow_self (B : R⟦X⟧) (hB : constantCoeff B = 0) (i : ℕ) :
    coeff (i + 1) (X * B ^ i) = (coeff 1 B) ^ i := by
  rw [coeff_succ_X_mul, coeff_pow_self B hB]

/-- Theorem 9: splitting the defect sum at `d`. If `Σ_{j<N} c_j u_j = δ`, the printed part
    `Σ_{j<d} c_j u_j` equals `δ - Σ_{d≤j<N} c_j u_j`. -/
theorem defect_split (c u : ℕ → R) (δ : R) (d N : ℕ) (hdN : d ≤ N)
    (h : ∑ j ∈ range N, c j * u j = δ) :
    ∑ j ∈ range d, c j * u j = δ - ∑ j ∈ Ico d N, c j * u j := by
  rw [← h, ← Finset.sum_range_add_sum_Ico _ hdN, add_sub_cancel_right]

end UniversalCascade

end
