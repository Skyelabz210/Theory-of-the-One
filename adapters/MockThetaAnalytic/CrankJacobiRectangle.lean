import Mathlib.RingTheory.Nilpotent.Basic
import Mathlib.Algebra.Polynomial.Laurent
import Mathlib.Data.Int.Interval
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.LinearCombination

namespace CrankJacobiRectangle
variable {R : Type*} [CommRing R]

private theorem pow_zero_after {q : R} {d n : ℕ} (h : q^(d+1)=0) (hn : d < n) : q^n=0 := by
  obtain ⟨k,hk⟩ := Nat.exists_eq_add_of_le (show d+1 ≤ n by omega)
  rw [hk, pow_add, h, zero_mul]

private theorem nil_factor {q : R} (hn : IsNilpotent q) (n : ℕ) : IsUnit (1-q^(n+1)) := by
  apply IsNilpotent.isUnit_one_sub
  obtain ⟨D,hD⟩ := hn
  refine ⟨D, ?_⟩
  rw [← pow_mul, Nat.mul_comm, pow_mul, hD, zero_pow (Nat.succ_ne_zero _)]

noncomputable def euler {q : R} (hn : IsNilpotent q) : ℕ → Rˣ
  | 0 => 1
  | n+1 => euler hn n * (nil_factor hn n).unit

theorem euler_succ {q : R} (hn : IsNilpotent q) (n : ℕ) :
    (euler hn (n+1) : R) = (euler hn n : R) * (1-q^(n+1)) := by
  simp [euler]

noncomputable def gaussian {q : R} (hn : IsNilpotent q) (l r : ℕ) : Rˣ :=
  euler hn (l+r) / (euler hn l * euler hn r)

theorem gaussian_symm {q : R} (hn : IsNilpotent q) (l r : ℕ) :
    gaussian hn l r = gaussian hn r l := by simp [gaussian, add_comm, mul_comm]

@[simp] theorem gaussian_zero {q : R} (hn : IsNilpotent q) (n : ℕ) :
    gaussian hn 0 n = 1 := by simp [gaussian, euler]
@[simp] theorem gaussian_zero_right {q : R} (hn : IsNilpotent q) (n : ℕ) :
    gaussian hn n 0 = 1 := by rw [gaussian_symm, gaussian_zero]

private theorem cleared {q : R} (hn : IsNilpotent q) (l r : ℕ) :
    (gaussian hn l r : R)*(euler hn l : R)*(euler hn r : R) = (euler hn (l+r) : R) := by
  have h : gaussian hn l r * euler hn l * euler hn r = euler hn (l+r) := by
    simp [gaussian, mul_assoc]
  exact congrArg (fun u : Rˣ => (u:R)) h

theorem gaussian_pascal {q : R} (hn : IsNilpotent q) (l r : ℕ) :
    (gaussian hn (l+1) (r+1) : R) =
      (gaussian hn (l+1) r : R) + q^(r+1) * (gaussian hn l (r+1) : R) := by
  apply (euler hn (r+1)).isUnit.mul_left_inj.mp
  apply (euler hn (l+1)).isUnit.mul_left_inj.mp
  have h1 := cleared hn (l+1) (r+1)
  have h2 := cleared hn (l+1) r
  have h3 := cleared hn l (r+1)
  have top : l+1+(r+1) = (l+r+1)+1 := by omega
  have mid : l+1+r = l+r+1 := by omega
  rw [top, euler_succ hn (l+r+1)] at h1
  rw [mid] at h2
  rw [show l+(r+1) = l+r+1 by omega] at h3
  have power : q^(l+r+1+1) = q^(r+1)*q^(l+1) := by rw [← pow_add]; congr 1; omega
  rw [power] at h1
  linear_combination h1 - (1-q^(r+1))*h2 - q^(r+1)*(1-q^(l+1))*h3 -
    (gaussian hn (l+1) r : R)*(euler hn (l+1) : R)*(euler_succ hn r) -
    q^(r+1)*(gaussian hn l (r+1) : R)*(euler hn (r+1) : R)*(euler_succ hn l)

theorem euler_stable {q : R} {D n : ℕ} (h : q^(D+1)=0) (hn : D ≤ n) :
    euler (show IsNilpotent q from ⟨D+1,h⟩) n = euler ⟨D+1,h⟩ D := by
  induction n, hn using Nat.le_induction with
  | base => rfl
  | succ n hn ih =>
    apply Units.ext
    rw [euler_succ, ih, pow_zero_after h (show D < n+1 by omega), sub_zero, mul_one]

theorem gaussian_stable {q : R} {D l r : ℕ} (h : q^(D+1)=0) (hl : D ≤ l) (hr : D ≤ r) :
    gaussian (show IsNilpotent q from ⟨D+1,h⟩) l r = (euler ⟨D+1,h⟩ D)⁻¹ := by
  rw [gaussian, euler_stable h (show D ≤ l+r by omega), euler_stable h hl, euler_stable h hr]
  simp [div_eq_mul_inv]

private def tri (z : ℤ) : ℕ := (z*(z-1)/2).toNat

private theorem twice_tri (z : ℤ) : 2*(tri z : ℤ) = z*(z-1) := by
  have h : 0 ≤ z*(z-1) := by
    by_cases hz : 0 < z
    · exact mul_nonneg (by omega) (by omega)
    · exact mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega)
  have ev : z*(z-1)%2 = 0 := by
    rw [Int.mul_emod]
    have : z%2=0 ∨ z%2=1 := by omega
    rcases this with he | he
    · simp [he]
    · have h' : (z-1)%2=0 := by omega
      simp [h']
  unfold tri
  omega

/-- Energy of charge m when the positive/negative initial costs are u and v. -/
def cost (u v : ℕ) (m : ℤ) := u*tri (m+1) + v*tri m

theorem twice_cost (u v : ℕ) (m : ℤ) :
    2*(cost u v m : ℤ) = (u:ℤ)*m*(m+1) + (v:ℤ)*m*(m-1) := by
  unfold cost
  push_cast
  linear_combination (u:ℤ)*(twice_tri (m+1)) + (v:ℤ)*(twice_tri m)

theorem three_jacobi_costs (m : ℤ) : 2*(cost 0 1 m : ℤ) = m*(m-1) ∧
    (cost 1 1 m : ℤ) = m*m ∧ (cost 4 2 m : ℤ) = 3*m*m+m := by
  constructor
  · simpa using twice_cost 0 1 m
  have h1 := twice_cost 1 1 m
  have h2 := twice_cost 4 2 m
  norm_num at h1 h2
  constructor <;> nlinarith

private theorem cost_flip (u v : ℕ) (m : ℤ) : cost v u (-m) = cost u v m := by
  have h : tri (-m+1) = tri m := by
    unfold tri
    rw [show (-m+1)*(-m+1-1)=m*(m-1) by ring]
  have h' : tri (-m) = tri (m+1) := by
    unfold tri
    rw [show (-m)*(-m-1)=(m+1)*(m+1-1) by ring]
  simp only [cost, h, h', add_comm]

private theorem cost_step (u v A : ℕ) (m : ℤ) (hm : m ≤ (A:ℤ)+1) :
    (u+(u+v)*A) + cost u v (m-1) = cost u v m + (u+v)*((A:ℤ)+1-m).toNat := by
  have h1 : (tri (m+1):ℤ) - tri m = m := by nlinarith [twice_tri (m+1), twice_tri m]
  have h2 : (tri m:ℤ) - tri (m-1) = m-1 := by nlinarith [twice_tri (m-1), twice_tri m]
  apply Int.ofNat_inj.mp
  unfold cost
  simp only [sub_add_cancel, Nat.cast_mul, Nat.cast_add, Int.toNat_of_nonneg (show 0 ≤ (A:ℤ)+1-m by omega)]
  linear_combination -(u:ℤ)*h1 - (v:ℤ)*h2

private theorem nil_step {q : R} (hn : IsNilpotent q) {g : ℕ} (hg : 0 < g) :
    IsNilpotent (q^g) := by
  obtain ⟨N,hN⟩ := hn
  exact ⟨N, by rw [← pow_mul, Nat.mul_comm, pow_mul, hN, zero_pow (by omega)]⟩

/-- Closed absolute coefficient of the rectangle with A positive and B negative slots. -/
noncomputable def slot {q : R} (hn : IsNilpotent q) (u v : ℕ) (hg : 0 < u+v)
    (A B : ℕ) (m : ℤ) : R :=
  if -(B:ℤ) ≤ m ∧ m ≤ A then
    q^cost u v m * (gaussian (nil_step hn hg) ((B:ℤ)+m).toNat ((A:ℤ)-m).toNat : R)
  else 0

private theorem gauss_congr {x y : R} (e : x=y) (hx : IsNilpotent x) (hy : IsNilpotent y)
    (a b : ℕ) : gaussian hx a b = gaussian hy a b := by subst y; rfl

theorem slot_flip {q : R} (hn : IsNilpotent q) (u v : ℕ) (hg : 0 < u+v)
    (A B : ℕ) (m : ℤ) :
    slot hn v u (by omega) B A (-m) = slot hn u v hg A B m := by
  unfold slot
  split <;> split
  · rw [cost_flip, gaussian_symm]
    simp only [sub_neg_eq_add, ← sub_eq_add_neg]
    exact congrArg (fun w : Rˣ => q^cost u v m * (w:R)) (gauss_congr (by rw [Nat.add_comm v u]) _ _ _ _)
  · omega
  · omega
  · rfl

theorem slot_step {q : R} (hn : IsNilpotent q) (u v : ℕ) (hg : 0 < u+v)
    (A B : ℕ) (m : ℤ) :
    slot hn u v hg (A+1) B m =
    slot hn u v hg A B m + q^(u+(u+v)*A)*slot hn u v hg A B (m-1) := by
  by_cases lo : -(B:ℤ) ≤ m
  · by_cases hi : m ≤ (A:ℤ)+1
    · have step : q^(u+(u+v)*A)*q^cost u v (m-1) =
          q^cost u v m * q^((u+v)*((A:ℤ)+1-m).toNat) := by
        rw [← pow_add, ← pow_add, cost_step u v A m hi]
      by_cases bottom : m = -(B:ℤ)
      · subst m
        simp [slot, show ¬ (-(B:ℤ) ≤ -(B:ℤ)-1) by omega]; omega
      by_cases top : m = (A:ℤ)+1
      · subst m
        have hh : ¬ ((A:ℤ)+1 ≤ A) := by omega
        simp [slot,hh,show -(B:ℤ) ≤ (A:ℤ)+1 by omega] at ⊢
        simp at step
        exact step.symm
      let l := ((B:ℤ)+m-1).toNat
      let r := ((A:ℤ)-m).toNat
      have hl : ((B:ℤ)+m).toNat = l+1 := by dsimp [l]; omega
      have hr : ((A:ℤ)+1-m).toNat = r+1 := by dsimp [r]; omega
      have hl' : ((B:ℤ)+(m-1)).toNat = l := by dsimp [l]; omega
      have hr' : ((A:ℤ)-(m-1)).toNat = r+1 := by dsimp [r]; omega
      simp only [slot, Nat.cast_add, Nat.cast_one,
        if_pos (show -(B:ℤ) ≤ m ∧ m ≤ (A:ℤ)+1 by omega),
        if_pos (show -(B:ℤ) ≤ m ∧ m ≤ (A:ℤ) by omega),
        if_pos (show -(B:ℤ) ≤ m-1 ∧ m-1 ≤ (A:ℤ) by omega),
        hl, hr, hl', hr', gaussian_pascal, ← pow_mul]
      rw [hr] at step
      rw [mul_add, ← mul_assoc (q^(u+(u+v)*A)), step, mul_assoc]
    · simp only [slot, if_neg (show ¬ (-(B:ℤ) ≤ m ∧ m ≤ ((A+1:ℕ):ℤ)) by omega),
        if_neg (show ¬ (-(B:ℤ) ≤ m ∧ m ≤ (A:ℤ)) by omega),
        if_neg (show ¬ (-(B:ℤ) ≤ m-1 ∧ m-1 ≤ (A:ℤ)) by omega), mul_zero, add_zero]
  · simp only [slot, if_neg (show ¬ (-(B:ℤ) ≤ m ∧ m ≤ ((A+1:ℕ):ℤ)) by omega),
      if_neg (show ¬ (-(B:ℤ) ≤ m ∧ m ≤ (A:ℤ)) by omega),
      if_neg (show ¬ (-(B:ℤ) ≤ m-1 ∧ m-1 ≤ (A:ℤ)) by omega), mul_zero, add_zero]

theorem slot_negative_step {q : R} (hn : IsNilpotent q) (u v : ℕ) (hg : 0 < u+v)
    (A B : ℕ) (m : ℤ) :
    slot hn u v hg A (B+1) m =
    slot hn u v hg A B m + q^(v+(u+v)*B)*slot hn u v hg A B (m+1) := by
  have e := slot_step hn v u (by omega) B A (-m)
  rw [slot_flip, slot_flip, show -m-1 = -(m+1) by omega, slot_flip] at e
  simpa only [Nat.add_comm v u] using e

def parity (R : Type*) [CommRing R] (m : ℤ) : R := if m%2=0 then 1 else -1

private theorem parity_adj (m : ℤ) : parity R (m-1) = -parity R m ∧
    parity R (m+1) = -parity R m := by
  constructor <;> unfold parity <;> split <;> split <;> first | exfalso; omega | simp

/-- Laurent coefficient updates for the B negative-charge binomials. -/
def negativeFactors (q : R) (u v : ℕ) : ℕ → ℤ → R
  | 0, m => if m=0 then 1 else 0
  | B+1, m => negativeFactors q u v B m -
      q^(v+(u+v)*B)*negativeFactors q u v B (m+1)

/-- Append the A positive-charge factors. Both recursions are literal binomial multiplication. -/
def rectangle (q : R) (u v B : ℕ) : ℕ → ℤ → R
  | 0, m => negativeFactors q u v B m
  | A+1, m => rectangle q u v B A m -
      q^(u+(u+v)*A)*rectangle q u v B A (m-1)

private theorem negative_closed {q : R} (hn : IsNilpotent q) (u v : ℕ) (hg : 0 < u+v)
    (B : ℕ) (m : ℤ) :
    negativeFactors q u v B m = parity R m * slot hn u v hg 0 B m := by
  induction B generalizing m with
  | zero =>
    by_cases h : m=0
    · subst m; simp [negativeFactors, slot, cost, tri, parity]
    · simp [negativeFactors, slot, h, show ¬ ((0:ℤ) ≤ m ∧ m ≤ 0) by omega]
  | succ B ih =>
    rw [negativeFactors, ih, ih, slot_negative_step, (parity_adj m (R:=R)).2]; ring

/-- Finite bilateral q-binomial identity at every charge in every nilpotent specialization. -/
theorem rectangle_closed {q : R} (hn : IsNilpotent q) (u v : ℕ) (hg : 0 < u+v)
    (A B : ℕ) (m : ℤ) :
    rectangle q u v B A m = parity R m * slot hn u v hg A B m := by
  induction A generalizing m with
  | zero => exact negative_closed hn u v hg B m
  | succ A ih =>
    rw [rectangle, ih, ih, slot_step, (parity_adj m (R:=R)).1]; ring

private theorem cost_bounds (u v : ℕ) (hg : 0 < u+v) (m : ℤ) :
    -(cost u v m : ℤ)-1 ≤ m ∧ m ≤ (cost u v m : ℤ)+1 := by
  have adj (x : ℤ) : 0 ≤ x*(x-1) := by
    by_cases h : 0 < x
    · exact mul_nonneg (by omega) (by omega)
    · exact mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega)
  have h₁ : -(tri m : ℤ)-1 ≤ m ∧ m ≤ (tri m : ℤ)+1 := by
    constructor <;> nlinarith [twice_tri m, adj (m-1), adj (m+1), adj (m+2)]
  have h₂ : -(tri (m+1) : ℤ)-1 ≤ m ∧ m ≤ (tri (m+1) : ℤ)+1 := by
    constructor <;> nlinarith [twice_tri (m+1), adj (m-1), adj (m+1), adj (m+2)]
  by_cases h : 0 < u
  · have h' : tri (m+1) ≤ cost u v m := by
      unfold cost
      nlinarith only [Nat.mul_le_mul_right (tri (m+1)) (show 1 ≤ u by omega),
        Nat.zero_le (v*tri m)]
    omega
  · have hh : 1 ≤ v := by omega
    have h' : tri m ≤ cost u v m := by
      unfold cost
      nlinarith only [Nat.mul_le_mul_right (tri m) hh, Nat.zero_le (u*tri (m+1))]
    omega

/-- Finite Jacobi triple product at arbitrary precision: multiplying by the Euler factor
cancels the stabilized Gaussian coefficient, including all out-of-support charges. -/
theorem jacobi_coefficient {q : R} {D : ℕ} (h : q^(D+1)=0) (u v : ℕ) (hg : 0 < u+v)
    (A B : ℕ) (hA : 2*D+2 ≤ A) (hB : 2*D+2 ≤ B) (m : ℤ) :
    (euler (nil_step (show IsNilpotent q from ⟨D+1,h⟩) hg) D : R) *
      rectangle q u v B A m = parity R m * q^cost u v m := by
  rw [rectangle_closed (show IsNilpotent q from ⟨D+1,h⟩) u v hg, slot]
  by_cases he : cost u v m ≤ D
  · obtain ⟨lo,hi⟩ := cost_bounds u v hg m
    rw [if_pos (show -(B:ℤ) ≤ m ∧ m ≤ (A:ℤ) by omega)]
    have hstep : (q^(u+v))^(D+1)=0 := by
      rw [← pow_mul, Nat.mul_comm, pow_mul, h, zero_pow (by omega)]
    rw [gaussian_stable hstep (show D ≤ ((B:ℤ)+m).toNat by omega)
      (show D ≤ ((A:ℤ)-m).toNat by omega)]
    let E := euler (nil_step (show IsNilpotent q from ⟨D+1,h⟩) hg) D
    change (E:R) * (parity R m * (q^cost u v m * (↑E⁻¹:R))) = _
    calc
      _ = (parity R m * q^cost u v m) * ((E:R)*(↑E⁻¹:R)) := by ring
      _ = _ := by simp
  · rw [pow_zero_after h (show D < cost u v m by omega)]
    split <;> simp

/-- The paired factors in J and K after first-order specialization. -/
theorem pair_factor (x e : R) (he : e*e=0) :
    (1-(1+e)*x)*(1-(1-e)*x) = (1-x)^2 ∧
    (1-(1+e)^2*x)*(1-(1-e)^2*x) = (1-x)^2 := by
  constructor
  · linear_combination -(x^2)*he
  · linear_combination (e^2*x^2-2*x^2-2*x)*he

def factors (D : ℕ) (f : ℕ → R) := ∏ i ∈ Finset.range D, f i

private theorem pair_factors (D : ℕ) (f g h : ℕ → R) (eq : ∀ i, f i*g i = (h i)^2) :
    factors D f * factors D g = (factors D h)^2 := by
  unfold factors
  rw [← Finset.prod_mul_distrib]
  simp only [eq, pow_two, Finset.prod_mul_distrib]

/-- Finite specialization of J(t;q)K(t;q) at t=1+e. J includes the unique
degree-zero factor 1-t; K carries the two square powers on the odd degrees. -/
theorem product_first_order (q e : R) (he : e*e=0) (D : ℕ) :
    ((1-(1+e)) * factors D (fun i => 1-(1+e)*q^(i+1)) *
       factors D (fun i => 1-(1-e)*q^(i+1)) * factors D (fun i => 1-q^(i+1))) *
    (factors D (fun i => 1-(1+e)^2*q^(2*i+1)) *
       factors D (fun i => 1-(1-e)^2*q^(2*i+1)) * factors D (fun i => 1-q^(2*(i+1)))) =
    -e * (factors D (fun i => 1-q^(i+1)))^3 *
      (factors D (fun i => 1-q^(2*i+1)))^2 * factors D (fun i => 1-q^(2*(i+1))) := by
  rw [mul_assoc (1-(1+e)), pair_factors _ _ _ _ (fun i => (pair_factor (q^(i+1)) e he).1),
    pair_factors _ _ _ _ (fun i => (pair_factor (q^(2*i+1)) e he).2)]
  ring
abbrev Laurent (R : Type*) [CommRing R] := AddMonoidAlgebra R ℤ

private theorem binomial_apply (f : Laurent R) (a : R) (i m : ℤ) :
    ((1 - AddMonoidAlgebra.single i a) * f : Laurent R) m = f m - a * f (m-i) := by
  rw [sub_mul, one_mul]
  change f m - (AddMonoidAlgebra.single i a * f) m = _
  rw [AddMonoidAlgebra.single_mul_apply_aux]
  intro j _
  omega

noncomputable def laurentRectangle (q : R) (u v B A : ℕ) : Laurent R :=
  (∏ a ∈ Finset.range A, (1 - AddMonoidAlgebra.single (1:ℤ) (q^(u+(u+v)*a)) : Laurent R)) *
  (∏ b ∈ Finset.range B, (1 - AddMonoidAlgebra.single (-1:ℤ) (q^(v+(u+v)*b)) : Laurent R))

private theorem negative_apply (q : R) (u v B : ℕ) (m : ℤ) :
    (∏ b ∈ Finset.range B, (1 - AddMonoidAlgebra.single (-1:ℤ) (q^(v+(u+v)*b)) : Laurent R)) m =
    negativeFactors q u v B m := by
  induction B generalizing m with
  | zero =>
    simp only [Finset.range_zero, Finset.prod_empty, AddMonoidAlgebra.one_def, AddMonoidAlgebra.single_apply,
      negativeFactors, eq_comm]
  | succ B ih =>
    rw [Finset.prod_range_succ, mul_comm, binomial_apply, negativeFactors, ih, ih, sub_neg_eq_add]

theorem laurent_rectangle_apply (q : R) (u v B A : ℕ) (m : ℤ) :
    laurentRectangle q u v B A m = rectangle q u v B A m := by
  induction A generalizing m with
  | zero => simpa [laurentRectangle, rectangle] using negative_apply q u v B m
  | succ A ih =>
    rw [laurentRectangle, Finset.prod_range_succ, mul_comm _ (1-_), mul_assoc,
      binomial_apply, rectangle]
    exact congrArg₂ (fun x y => x-q^(u+(u+v)*A)*y) (ih m) (ih (m-1))

/-- The normalized Laurent polynomial, as a sum of monomials, in the truncated q ring. -/
theorem jacobi_laurent {q : R} {D : ℕ} (h : q^(D+1)=0) (u v : ℕ) (hg : 0 < u+v)
    (A B : ℕ) (hA : 2*D+2 ≤ A) (hB : 2*D+2 ≤ B) :
    (AddMonoidAlgebra.single (0:ℤ) (euler (nil_step (show IsNilpotent q from ⟨D+1,h⟩) hg) D : R) : Laurent R) *
      laurentRectangle q u v B A =
    ∑ m ∈ Finset.Icc (-(B:ℤ)) (A:ℤ), AddMonoidAlgebra.single m (parity R m*q^cost u v m) := by
  ext m
  have hsingle (a : R) (f : Laurent R) :
      (AddMonoidAlgebra.single (0:ℤ) a * f : Laurent R) m = a*f m := by
    apply AddMonoidAlgebra.single_mul_apply_aux
    intros; omega
  rw [hsingle, laurent_rectangle_apply, jacobi_coefficient h u v hg A B hA hB m]
  let extract : Laurent R →+ R := ⟨⟨fun f => f m, rfl⟩, fun _ _ => rfl⟩
  change _ = extract _
  rw [map_sum]
  simp only [extract, AddMonoidHom.coe_mk, ZeroHom.coe_mk, AddMonoidAlgebra.single_apply]
  by_cases hm : m ∈ Finset.Icc (-(B:ℤ)) (A:ℤ)
  · simp [hm]
  · have bound := cost_bounds u v hg m
    have hpow := pow_zero_after h (n:=cost u v m) (by
      rw [Finset.mem_Icc] at hm; omega)
    simp [hm,hpow]

/-- The ring homomorphism that substitutes a unit for t gives a finite Jacobi identity. -/
theorem jacobi_evaluate {q : R} {D : ℕ} (h : q^(D+1)=0) (u v : ℕ) (hg : 0 < u+v)
    (A B : ℕ) (hA : 2*D+2 ≤ A) (hB : 2*D+2 ≤ B) (t : Rˣ) :
    (euler (nil_step (show IsNilpotent q from ⟨D+1,h⟩) hg) D : R) *
      ((∏ a ∈ Finset.range A, (1-(q^(u+(u+v)*a))*(t:R))) *
       (∏ b ∈ Finset.range B, (1-(q^(v+(u+v)*b))*(↑t⁻¹:R)))) =
    ∑ m ∈ Finset.Icc (-(B:ℤ)) (A:ℤ), (parity R m*q^cost u v m)*(↑(t^m):R) := by
  have eq := congrArg (LaurentPolynomial.eval₂ (RingHom.id R) t) (jacobi_laurent h u v hg A B hA hB)
  simp only [laurentRectangle, map_mul, map_sub, map_one, map_prod, map_sum,
    LaurentPolynomial.single_eq_C_mul_T, LaurentPolynomial.eval₂_C, LaurentPolynomial.eval₂_T,
    RingHom.id_apply, zpow_zero, zpow_one, zpow_neg_one, Units.val_one, mul_one] at eq
  exact eq

end CrankJacobiRectangle
