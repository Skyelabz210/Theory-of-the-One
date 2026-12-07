import CrankComposeProducts

namespace CrankCompose
open CrankJacobiRectangle CrankQuintuple KElimination TrivSqZeroExt
open scoped BigOperators
variable {R : Type*} [CommRing R]

private def slope (m : ℤ) : (DualNumber R)ˣ where
  val := (1,(m:R))
  inv := (1,-(m:R))
  val_inv := by apply TrivSqZeroExt.ext <;> simp
  inv_val := by apply TrivSqZeroExt.ext <;> simp

private theorem slope_nat (n : ℕ) : (slope (R:=R) 1)^n = slope (n:ℤ) := by
  induction n with
  | zero => apply Units.ext; apply TrivSqZeroExt.ext <;> simp [slope]
  | succ n ih =>
    rw [pow_succ,ih]
    apply Units.ext; apply TrivSqZeroExt.ext <;> simp [slope,add_comm]

private theorem slope_pow (m : ℤ) : (slope (R:=R) 1)^m = slope m := by
  cases m with
  | ofNat n => exact (zpow_natCast _ _).trans (slope_nat n)
  | negSucc n =>
    rw [zpow_negSucc, slope_nat]
    apply Units.ext; apply TrivSqZeroExt.ext <;> simp [slope]

private theorem fst_prod {α : Type*} (s : Finset α) (f : α → DualNumber R) :
    (∏ i ∈ s, f i).fst = ∏ i ∈ s, (f i).fst :=
  map_prod (TrivSqZeroExt.fstHom R R R).toMonoidHom _ _

private theorem fst_lane (x : DualNumber R) (N u g : ℕ) :
    (lane x N u g).fst = lane x.fst N u g := by simp [lane,fst_prod]

private theorem parity_inl (m : ℤ) :
    parity (DualNumber R) m = inlHom R R (sign m : R) := by
  unfold parity sign
  split <;> simp

/-- At t=1+ε the unique factor of q-degree zero contributes -ε.
Taking the second coordinate extracts the signed first moment. -/
theorem linear_J {q : R} {D : ℕ} (h : q^(D+1)=0) :
    moment q D 0 1 id = -(lane q (width D) 1 1)^3 := by
  let x : DualNumber R := inlHom R R q
  let t := slope (R:=R) 1
  have hx : x^(D+1)=0 := by
    change ((inlHom R R) q)^(D+1)=0
    rw [← map_pow,h,map_zero]
  have hx₀ : x.fst=q := rfl
  have hw : 2*D+2 ≤ width D := le_rfl
  let W := width D
  have hW : x^W=0 := nil_pow hx (by dsimp [W,width]; omega)
  have eq := jacobi_evaluate hx 0 1 (by decide) _ _ hw hw t
  rw [euler_lane, ← lane_stable hx (u:=1) (g:=1) (by decide) (by decide)
      (le_refl D) (show D ≤ width D by unfold width; omega)] at eq
  change lane x W 1 1 * ((∏ a ∈ Finset.range W, (1-x^(0+(0+1)*a)*(t: DualNumber R))) *
      (∏ b ∈ Finset.range W, (1-x^(1+(0+1)*b)*(↑t⁻¹: DualNumber R)))) =
      ∑ m ∈ box D, parity (DualNumber R) m * x^cost 0 1 m * (↑(t^m): DualNumber R) at eq
  simp only [Nat.zero_add, Nat.one_mul] at eq
  let F := fun i : ℕ => 1-x^i*(t: DualNumber R)
  have peel : (∏ i ∈ Finset.range W, F i) =
      (1-(t: DualNumber R)) * ∏ i ∈ Finset.range W, F (i+1) := by
    have top := Finset.prod_range_succ F W
    have bot := Finset.prod_range_succ' F W
    have z : F W=1 := by dsimp [F]; rw [hW]; simp
    rw [z,mul_one] at top
    rw [←top,bot,mul_comm]
    simp [F]
  rw [show (∏ i ∈ Finset.range W, (1-x^i*(t: DualNumber R))) = ∏ i ∈ Finset.range W, F i by rfl,
    peel] at eq
  have eq' := congrArg TrivSqZeroExt.snd eq
  have lhs (a b c : DualNumber R) :
      (a*((1-(t:DualNumber R))*b*c)).snd = -(a.fst*b.fst*c.fst) := by
    simp [t,slope]; ring
  rw [lhs, fst_lane, fst_prod, fst_prod, hx₀, TrivSqZeroExt.snd_sum] at eq'
  have rp (m : ℤ) :
      (parity (DualNumber R) m * x^cost 0 1 m * (↑(t^m): DualNumber R)).snd =
      ((m*sign m:ℤ):R)*q^cost 0 1 m := by
    rw [show t^m=slope m from slope_pow m, parity_inl]
    unfold x
    rw [← map_pow, ← map_mul]
    simp [slope]; ring
  simp only [rp] at eq'
  simp [F,t,slope,hx₀, Nat.add_comm 1] at eq'
  unfold moment
  simp only [id_eq,Int.cast_mul]
  rw [←eq']
  unfold W lane
  simp only [one_mul,Nat.add_comm 1]
  ring

end CrankCompose
