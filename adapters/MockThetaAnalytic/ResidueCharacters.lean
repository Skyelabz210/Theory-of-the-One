import ResidueTopology
import Mathlib.Topology.ContinuousMap.Algebra
import Mathlib.Data.Setoid.Basic
import Mathlib.Analysis.Normed.Group.AddCircle
import Mathlib.Data.ZMod.Basic
import Mathlib.Algebra.Group.Subgroup.Basic

noncomputable section
namespace KElimination.ProfiniteObservations.ResidueCharacters
open Filter Set Topology ResidueTopology
open scoped Topology
abbrev I := selectedPrimaryPowers.Period
abbrev Q (m : I) := ZMod m.val
instance (m : I) : NeZero m.val := ⟨(selectedPrimaryPowers.positive _ m.property).ne'⟩
local instance (m : I) : TopologicalSpace (Q m) := ⊥
local instance (m : I) : DiscreteTopology (Q m) := ⟨rfl⟩
def red {m n : I} (h : m.val ∣ n.val) := (ZMod.castHom h (Q m)).toAddMonoidHom

def compatible : AddSubgroup ((m : I) → Q m) where
  carrier := {x | ∀ m n (h : m.val ∣ n.val), red h (x n) = x m}
  zero_mem' := fun _ _ _ => map_zero _
  add_mem' := fun hx hy m n h => (map_add _ _ _).trans (congrArg₂ (·+·) (hx m n h) (hy m n h))
  neg_mem' := fun hx m n h => (map_neg _ _).trans (congrArg Neg.neg (hx m n h))

abbrev G := ↥compatible

def model : ResiduePoint selectedPrimaryPowers ≃ₜ G where
  toFun x := ⟨fun m => x.residue m, by
    intro m n h
    change ZMod.castHom h (Q m) (x.residue n : ℕ) = _
    rw [map_natCast]
    change _ = (x.residue m : Q m)
    rw [← x.coherent m n h,ZMod.natCast_mod]⟩
  invFun x := ⟨fun m => (x.val m).val,fun m => ZMod.val_lt _,by
    intro m n h
    have e := x.property m n h
    rw [← ZMod.natCast_zmod_val (x.val n)] at e
    change ZMod.castHom h (Q m) _ = _ at e
    rw [map_natCast] at e
    simpa only [ZMod.val_natCast] using congrArg ZMod.val e⟩
  left_inv x := point_ext _ _ fun m => ZMod.val_natCast_of_lt (x.bound m)
  right_inv x := by ext m : 2; exact ZMod.natCast_zmod_val _
  continuous_toFun := by
    apply Continuous.subtype_mk
    exact continuous_pi fun m => cylinder m (fun i => (i : Q m))
  continuous_invFun := by
    apply embedding.continuous_iff.mpr
    apply continuous_pi
    intro m
    exact (continuous_of_discreteTopology (f := fun v : Q m => (⟨v.val,ZMod.val_lt v⟩ : Fin m.val))).comp
      ((continuous_apply m).comp continuous_subtype_val)

def proj (m : I) : G →+ Q m where
  toFun x := x.val m
  map_zero' := rfl
  map_add' _ _ := rfl

theorem onto (m : I) : Function.Surjective (proj m) := by
  intro v
  refine ⟨model (intPoint _ (v.val : ℤ)), ?_⟩
  rw [int_point_of_nat]
  change ((v.val % m.val : ℕ) : Q m) = v
  rw [Nat.mod_eq_of_lt (ZMod.val_lt _),ZMod.natCast_zmod_val]

theorem continuous_proj (m : I) : Continuous (proj m) :=
  (continuous_apply m).comp continuous_subtype_val

theorem kernel_basis (U : Set G) (hU : U ∈ 𝓝 0) :
    ∃ n, (proj (stage n)).ker.carrier ⊆ U := by
  classical
  by_contra! hn
  choose x hx hu using fun n => Set.not_subset.mp (hn n)
  have ht : Tendsto x atTop (𝓝 0) := by
    rw [tendsto_subtype_rng, tendsto_pi_nhds]
    intro m
    apply tendsto_const_nhds.congr'
    obtain ⟨n,hm⟩ := cofinal m
    filter_upwards [eventually_ge_atTop n] with j hj
    have h := (x j).property m (stage j) (hm j hj)
    have hz : (x j).val (stage j) = 0 := hx j
    simpa [hz] using h
  exact (show ∀ᶠ n in atTop, x n ∈ U from ht hU).exists.elim fun n hn' => hu n hn'

abbrev T := AddCircle (1 : ℝ)

theorem small (v : T) (h : ∀ n : ℕ, ‖n • v‖ < 1/4) : v = 0 := by
  obtain ⟨x⟩ := v
  change ∀ n : ℕ, ‖n • (↑x : T)‖ < 1/4 at h
  change (↑x : T) = 0
  let r : ℝ := x - (round x : ℝ)
  have same : (↑r : T) = (↑x : T) := by
    have hz : ((↑(round x) : ℝ) : T) = 0 :=
      (AddCircle.coe_eq_zero_iff (1:ℝ)).mpr ⟨round x,by simp⟩
    exact (AddCircle.coe_sub (1:ℝ) _ _).trans (by rw [hz,sub_zero])
  have hr : |r| < 1/4 := by
    have e := h 1
    simpa [AddCircle.norm_eq,r] using e
  by_contra hv
  have hp : 0 < |r| := abs_pos.mpr fun he => hv (by rw [← same, he]; rfl)
  obtain ⟨N,hN⟩ := exists_nat_gt ((1/4:ℝ)/|r|)
  have ex : ∃ n : ℕ, (1/4:ℝ) ≤ n*|r| := ⟨N,(div_lt_iff₀ hp).mp hN |>.le⟩
  classical
  let n := Nat.find ex
  have lower : (1/4:ℝ) ≤ n*|r| := Nat.find_spec ex
  have upper : (n:ℝ)*|r| ≤ 1/2 := by
    cases hn : n with
    | zero => simp
    | succ j =>
      have hj : ¬ (1/4:ℝ) ≤ j*|r| := Nat.find_min ex (show j < n by omega)
      push_cast
      linarith
  have he : ‖(↑((n:ℝ)*r) : T)‖ = |(n:ℝ)*r| :=
    (AddCircle.norm_coe_eq_abs_iff 1 one_ne_zero).mpr (by simpa [abs_mul] using upper)
  have hs := h n
  rw [← same, ← AddCircle.coe_nsmul, nsmul_eq_mul, he, abs_mul, abs_of_nonneg (Nat.cast_nonneg n)] at hs
  linarith

theorem factor (χ : G →+ T) (hc : Continuous χ) :
    ∃ (n : ℕ) (ψ : Q (stage n) →+ T), χ = ψ.comp (proj (stage n)) := by
  obtain ⟨n,hn⟩ := kernel_basis {x | ‖χ x‖ < 1/4}
    (by apply (isOpen_lt hc.norm continuous_const).mem_nhds; simp)
  have hk : (proj (stage n)).ker ≤ χ.ker := by
    intro x hx
    apply small
    intro j
    rw [← map_nsmul]
    exact hn ((proj (stage n)).ker.nsmul_mem hx j)
  exact ⟨n,_,((proj (stage n)).liftOfRightInverse_comp _ (Function.rightInverse_surjInv (onto _))
    ⟨χ,hk⟩).symm⟩

theorem common {i j : ℕ} (f : Q (stage i) →+ T) (g : Q (stage j) →+ T) :
    f.comp (proj (stage i)) = g.comp (proj (stage j)) ↔
      ∃ (k : ℕ) (hi : i ≤ k) (hj : j ≤ k), f.comp (red (m:=stage i) (n:=stage k) (pow_dvd_pow _ hi)) =
        g.comp (red (m:=stage j) (n:=stage k) (pow_dvd_pow _ hj)) := by
  constructor
  · intro h
    refine ⟨max i j,le_max_left ..,le_max_right ..,?_⟩
    ext v
    obtain ⟨x,rfl⟩ := onto _ v
    change f (red _ (x.val _)) = g (red _ (x.val _))
    rw [x.property,x.property]
    exact DFunLike.congr_fun h x
  · rintro ⟨k,hi,hj,h⟩
    ext x
    have e := DFunLike.congr_fun h (x.val (stage k))
    change f (red _ (x.val _)) = g (red _ (x.val _)) at e
    rw [x.property,x.property] at e
    exact e

/-- Continuous characters, with the subspace topology of compact-open convergence. -/
def dual : AddSubgroup C(G,T) where
  carrier := {f | f 0 = 0 ∧ ∀ x y, f (x+y) = f x + f y}
  zero_mem' := by simp
  add_mem' := by
    rintro f g ⟨f0,fa⟩ ⟨g0,ga⟩
    constructor
    · simp [f0,g0]
    · intro x y
      simp only [ContinuousMap.add_apply,fa,ga]
      abel
  neg_mem' := by
    rintro f ⟨h0,ha⟩
    constructor
    · simp [h0]
    · intro x y
      simp [ha,add_comm]

def hom (f : dual) : G →+ T where
  toFun := f.val
  map_zero' := f.property.1
  map_add' := f.property.2

def pull (n : ℕ) : (Q (stage n) →+ T) →+ dual where
  toFun f := ⟨⟨f.comp (proj _), (continuous_of_discreteTopology (f := (f : Q (stage n) → T))).comp (continuous_proj _)⟩,
    (f.comp (proj _)).map_zero,(f.comp (proj _)).map_add⟩
  map_zero' := rfl
  map_add' _ _ := rfl

def realize (s : Σ n, Q (stage n) →+ T) : dual := pull s.1 s.2

theorem exhaustive : Function.Surjective realize := by
  intro f
  obtain ⟨n,g,hg⟩ := factor (hom f) f.val.continuous
  exact ⟨⟨n,g⟩, Subtype.ext (ContinuousMap.ext fun x => (DFunLike.congr_fun hg x).symm)⟩

theorem pull_eq {i j : ℕ} (f : Q (stage i) →+ T) (g : Q (stage j) →+ T) :
    pull i f = pull j g ↔ ∃ (k : ℕ) (hi : i ≤ k) (hj : j ≤ k),
      f.comp (red (m:=stage i) (n:=stage k) (pow_dvd_pow _ hi)) =
      g.comp (red (m:=stage j) (n:=stage k) (pow_dvd_pow _ hj)) := by
  rw [← common]
  constructor
  · exact congrArg hom
  · intro h
    exact Subtype.ext (ContinuousMap.ext fun x => DFunLike.congr_fun h x)

theorem topological_group : IsTopologicalAddGroup G := inferInstance

/-- The relation of this presentation is common-stage equality by common. -/
def presentation : Quotient (Setoid.ker realize) ≃ dual :=
  Setoid.quotientKerEquivOfSurjective realize exhaustive

theorem discrete_dual : DiscreteTopology dual := by
  letI : CompactSpace G := model.compactSpace
  apply discreteTopology_iff_isOpen_singleton.mpr
  intro f
  have ho := ContinuousMap.isOpen_setOf_mapsTo (isCompact_univ (X := G))
    (isOpen_lt (continuous_norm : Continuous (fun z : T => ‖z‖)) (continuous_const (y := (1/4:ℝ))))
  have hh := ho.preimage ((continuous_subtype_val : Continuous (Subtype.val : dual → C(G,T))).sub (continuous_const (y := f.val)))
  convert hh using 1
  ext g
  change g = f ↔ ∀ x ∈ (Set.univ : Set G), ‖g.val x - f.val x‖ < 1/4
  constructor
  · rintro rfl x _
    norm_num
  · intro h
    apply Subtype.ext
    ext x
    apply sub_eq_zero.mp
    apply small
    intro n
    change ‖n • (hom g x - hom f x)‖ < 1/4
    simpa only [nsmul_sub, map_nsmul] using
      (show ‖hom g (n • x) - hom f (n • x)‖ < 1/4 from h (n • x) trivial)

end KElimination.ProfiniteObservations.ResidueCharacters
