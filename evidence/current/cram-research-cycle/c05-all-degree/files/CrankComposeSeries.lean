import CrankQuintuple
import CrankJacobiRectangle
import CrankWeightedEuler

namespace CrankCompose
open CrankQuintuple CrankJacobiRectangle KElimination
open scoped BigOperators
variable {R : Type*} [CommRing R]

def width (D : ℕ) := 2*D+2
def box (D : ℕ) := Finset.Icc (-(width D : ℤ)) (width D : ℤ)
def moment (q : R) (D u v : ℕ) (w : ℤ → ℤ) :=
  ∑ m ∈ box D, ((w m * sign m : ℤ) : R)*q^cost u v m
def eval (q : R) (D : ℕ) (f : ℕ → ℤ) :=
  ∑ d ∈ Finset.range (D+1), (f d : R)*q^d

theorem nil_pow {q : R} {D : ℕ} (h : q^(D+1)=0) {n : ℕ} (hn : D<n) : q^n=0 := by
  obtain ⟨k,rfl⟩ := Nat.exists_eq_add_of_le (show D+1 ≤ n by omega)
  rw [pow_add,h,zero_mul]

private theorem indices_sub {d D : ℕ} (h : d ≤ D) : indices d ⊆ box D := by
  intro m hm
  simp only [indices, box, width, Finset.mem_Icc, Nat.cast_add, Nat.cast_mul, Nat.cast_ofNat] at *
  omega

private theorem group_degree {q : R} {D : ℕ} (h : q^(D+1)=0) {α : Type*}
    (S : Finset α) (a : α → ℕ) (w : α → ℤ) :
    (∑ x ∈ S, (w x : R)*q^(a x)) =
    eval q D (fun d => ∑ x ∈ S, if a x=d then w x else 0) := by
  classical
  unfold eval
  simp only [Int.cast_sum, Finset.sum_mul]
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro x _
  simp only [apply_ite (fun z : ℤ => (z:R)), Int.cast_zero, ite_mul, zero_mul]
  by_cases hx : a x ≤ D
  · simp [Finset.mem_range, show a x < D+1 by omega]
  · simp [Finset.mem_range, show ¬a x < D+1 by omega, nil_pow h (show D<a x by omega)]

private def charges (d : ℕ) :=
  ((indices d).image (fun k => -3*k) ∪ (indices d).image (fun k => 3*k+1)) ∪
    (indices d).image (fun k => 3*k+2)

private theorem in_charges {d : ℕ} {c j : ℤ} (h : energy c j = 2*(d:ℤ)) : c ∈ charges d := by
  obtain ⟨k,hk,hr⟩ := covers_charges (mem_js.mpr h)
  simp only [charges, Finset.mem_union, Finset.mem_image]
  rcases hr with h | h | h
  · exact Or.inl (Or.inl ⟨k,hk,h.symm⟩)
  · exact Or.inl (Or.inr ⟨k,hk,h.symm⟩)
  · exact Or.inr ⟨k,hk,h.symm⟩

private theorem sum_charges (d : ℕ) (f : ℤ → ℤ) :
    (∑ c ∈ charges d, f c) =
    ∑ k ∈ indices d, (f (-3*k)+f (3*k+1)+f (3*k+2)) := by
  have hd (a b : ℤ → ℤ) (h : ∀ x y : ℤ, a x ≠ b y) :
      Disjoint ((indices d).image a) ((indices d).image b) := by
    rw [Finset.disjoint_left]; intro z hz hw
    obtain ⟨x,_,rfl⟩ := Finset.mem_image.mp hz
    obtain ⟨y,_,hy⟩ := Finset.mem_image.mp hw
    exact h x y hy.symm
  let a := fun k : ℤ => -3*k
  let b := fun k : ℤ => 3*k+1
  let c := fun k : ℤ => 3*k+2
  change (∑ x ∈ ((indices d).image a ∪ (indices d).image b) ∪ (indices d).image c, f x) = _
  rw [Finset.sum_union (Finset.disjoint_union_left.mpr
    ⟨hd a c (by dsimp [a,c]; intros; omega),hd b c (by dsimp [b,c]; intros; omega)⟩),
    Finset.sum_union (hd a b (by dsimp [a,b]; intros; omega))]
  simp only [Finset.sum_add_distrib]
  rw [Finset.sum_image (f:=f) (by intro x _ y _ (he : a x=a y); dsimp [a] at he; omega),
    Finset.sum_image (f:=f) (by intro x _ y _ (he : b x=b y); dsimp [b] at he; omega),
    Finset.sum_image (f:=f) (by intro x _ y _ (he : c x=c y); dsimp [c] at he; omega)]

private theorem energy_pair (m j : ℤ) :
    energy (m+2*j) j = 2*((cost 0 1 m + cost 1 1 j : ℕ):ℤ) := by
  have a := (three_jacobi_costs m).1
  have b := (three_jacobi_costs j).2.1
  unfold energy
  push_cast
  nlinarith

private theorem m_bound {m j : ℤ} {d : ℕ} (h : cost 0 1 m+cost 1 1 j=d) : m ∈ indices d := by
  have a := (three_jacobi_costs m).1
  have z (x : ℤ) : 0 ≤ x*(x-1) := by
    by_cases hp : 0 < x
    · exact mul_nonneg (by omega) (by omega)
    · exact mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega)
  have hh : (cost 0 1 m : ℤ) ≤ (d:ℤ) := by omega
  apply Finset.mem_Icc.mpr
  constructor <;> nlinarith [z (m-1), z (m+2)]

private theorem two_signs (m j : ℤ) : sign m * sign j = sign (m+j) := by
  unfold sign
  split <;> split <;> split <;> omega

private theorem pair_degree {D d : ℕ} (hd : d ≤ D) :
    (∑ p ∈ (box D) ×ˢ (box D),
      if cost 0 1 p.1 + cost 1 1 p.2 = d
      then (p.1+2*p.2)*sign p.1*sign p.2 else 0) = -unaryConvolution d := by
  classical
  rw [Finset.sum_product, Finset.sum_comm]
  calc
    _ = ∑ j ∈ box D, ∑ c ∈ charges d,
        if energy c j=2*(d:ℤ) then c*sign (c-j) else 0 := by
      apply Finset.sum_congr rfl
      intro j _
      rw [← Finset.sum_filter, ← Finset.sum_filter]
      apply Finset.sum_bij' (fun m _ => m+2*j) (fun c _ => c-2*j)
      · intro m hm
        have he := (Finset.mem_filter.mp hm).2
        have hE : energy (m+2*j) j=2*(d:ℤ) := by rw [energy_pair,he]
        exact Finset.mem_filter.mpr ⟨in_charges hE,hE⟩
      · intro c hc
        have he := (Finset.mem_filter.mp hc).2
        have hp := energy_pair (c-2*j) j
        rw [sub_add_cancel] at hp
        have hcost : cost 0 1 (c-2*j)+cost 1 1 j=d := by omega
        exact Finset.mem_filter.mpr ⟨indices_sub hd (m_bound hcost),hcost⟩
      · intros; omega
      · intros; omega
      · intro m _; rw [mul_assoc,two_signs,show m+2*j-j=m+j by omega]
    _ = ∑ c ∈ charges d, c*jacobi d c := by
      rw [Finset.sum_comm]
      apply Finset.sum_congr rfl
      intro c _
      rw [← Finset.sum_filter, jacobi, Finset.mul_sum]
      apply Finset.sum_congr _ (fun _ _ => rfl)
      ext j
      rw [Finset.mem_filter, mem_js]
      exact and_iff_right_of_imp (fun he => indices_sub hd ((Finset.mem_filter.mp (mem_js.mpr he)).1))
    _ = _ := by rw [sum_charges]; exact jacobi_jet_eq_literal_unary d

private theorem convolution_degree {d D : ℕ} (hd : d ≤ D) :
    (∑ p ∈ (box D) ×ˢ (Finset.range (D+1)),
      if cost 4 2 p.1+p.2=d then sign p.1*CrankShadowRecurrence.unary p.2 else 0) =
    unaryConvolution d := by
  rw [Finset.sum_product]
  dsimp only
  unfold unaryConvolution
  rw [Finset.sum_subset (indices_sub hd) (f:=fun s =>
    if residualDegree s ≤ (d:ℤ) then sign s*CrankShadowRecurrence.unary ((d:ℤ)-residualDegree s).toNat else 0)]
  · apply Finset.sum_congr rfl
    intro s _
    have hs : (cost 4 2 s:ℤ)=residualDegree s := (three_jacobi_costs s).2.2
    by_cases he : cost 4 2 s ≤ d
    · rw [if_pos (show residualDegree s ≤ (d:ℤ) by omega)]
      rw [Finset.sum_eq_single (d-cost 4 2 s)]
      · rw [if_pos (show cost 4 2 s+(d-cost 4 2 s)=d by omega)]
        congr 2; omega
      · intro n _ hn; exact if_neg (by omega)
      · intro hn; rw [Finset.mem_range] at hn; omega
    · rw [if_neg (show ¬residualDegree s ≤ (d:ℤ) by omega)]
      apply Finset.sum_eq_zero; intro n _; exact if_neg (by omega)
  · intro s _ hn
    apply if_neg
    intro h
    apply hn
    apply Finset.mem_Icc.mpr
    unfold residualDegree at h
    constructor <;> nlinarith [sq_nonneg (s+1), sq_nonneg (s-1), sq_nonneg s]

private theorem eval_congr {R : Type*} [CommRing R] (q : R) (D : ℕ) (f g : ℕ → ℤ)
    (h : ∀ d ≤ D, f d = g d) : eval q D f = eval q D g := by
  unfold eval; apply Finset.sum_congr rfl; intro d hd
  rw [h d (by simpa only [Finset.mem_range, Nat.lt_succ_iff] using hd)]

theorem evaluated_dissection {q : R} {D : ℕ} (hq : q^(D+1)=0) :
    moment q D 0 1 id * moment q D 1 1 (fun _ => 1) +
    moment q D 0 1 (fun _ => 1) * moment q D 1 1 (fun j => 2*j) =
    -(moment q D 4 2 (fun _ => 1) * eval q D CrankShadowRecurrence.unary) := by
  let S := box D ×ˢ box D
  let a := fun p : ℤ × ℤ => cost 0 1 p.1+cost 1 1 p.2
  let w := fun p : ℤ × ℤ => (p.1+2*p.2)*sign p.1*sign p.2
  let V := box D ×ˢ Finset.range (D+1)
  let b := fun p : ℤ × ℕ => cost 4 2 p.1+p.2
  let v := fun p : ℤ × ℕ => sign p.1*CrankShadowRecurrence.unary p.2
  have lhs : moment q D 0 1 id * moment q D 1 1 (fun _ => 1) +
      moment q D 0 1 (fun _ => 1) * moment q D 1 1 (fun j => 2*j) =
      ∑ p ∈ S, (w p : R)*q^(a p) := by
    simp only [moment, S, w, a, Finset.sum_product, Finset.sum_mul, Finset.mul_sum,
      ← Finset.sum_add_distrib, id_eq, one_mul, Int.cast_mul, Int.cast_add, pow_add]
    conv_lhs => rw [Finset.sum_comm]
    apply Finset.sum_congr rfl; intro m _
    apply Finset.sum_congr rfl; intro j _
    ring
  have rhs : moment q D 4 2 (fun _ => 1) * eval q D CrankShadowRecurrence.unary =
      ∑ p ∈ V, (v p : R)*q^(b p) := by
    simp only [moment, eval, V, v, b, Finset.sum_product, Finset.sum_mul, Finset.mul_sum,
      one_mul, Int.cast_mul, pow_add]
    conv_lhs => rw [Finset.sum_comm]
    apply Finset.sum_congr rfl; intro m _
    apply Finset.sum_congr rfl; intro j _
    ring
  rw [lhs,rhs,group_degree hq,group_degree hq,
    eval_congr q D _ (fun d => -unaryConvolution d) (fun _ hd => pair_degree hd),
    eval_congr q D _ unaryConvolution (fun _ hd => convolution_degree hd)]
  simp only [eval, Int.cast_neg, neg_mul, Finset.sum_neg_distrib]

end CrankCompose
