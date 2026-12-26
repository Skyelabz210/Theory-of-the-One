import ScheduleTower
import ResidueParameters

/-! Continuous circle characters of a directed sister-tray schedule.

Every continuous additive character of the compatible readings uses one
stage. Evaluation at the integer source 1 identifies the characters
with the circle points killed by some stage period. For a cofinal schedule
these are all points of finite order. The phase of a stage reading is the
character whose parameter is the reciprocal of the stage period. -/

noncomputable section
namespace KElimination.ProfiniteObservations.ScheduleCharacters

open Filter Set Topology ResidueTopology SisterSchedule ScheduleTower
open ResidueCharacters (T small)
open ResidueParameters (determined killed fromValue fromValue_one)
open scoped Topology

abbrev I (S : Schedule) := S.family.Period
abbrev Q {S : Schedule} (m : I S) := ZMod m.val

instance {S : Schedule} (m : I S) : NeZero m.val :=
  ⟨(S.family.positive _ m.property).ne'⟩

local instance {S : Schedule} (m : I S) : TopologicalSpace (Q m) := ⊥
local instance {S : Schedule} (m : I S) : DiscreteTopology (Q m) := ⟨rfl⟩

def red {S : Schedule} {m n : I S} (h : m.val ∣ n.val) :=
  (ZMod.castHom h (Q m)).toAddMonoidHom

variable (S : Schedule)

def compatible : AddSubgroup ((m : I S) → Q m) where
  carrier := {x | ∀ m n (h : m.val ∣ n.val), red h (x n) = x m}
  zero_mem' := fun _ _ _ => map_zero _
  add_mem' := fun hx hy m n h =>
    (map_add _ _ _).trans (congrArg₂ (· + ·) (hx m n h) (hy m n h))
  neg_mem' := fun hx m n h => (map_neg _ _).trans (congrArg Neg.neg (hx m n h))

/-- The compatible readings as a topological additive group. -/
abbrev G := ↥(compatible S)

def model : X S ≃ₜ G S where
  toFun x := ⟨fun m => x.residue m, by
    intro m n h
    change ZMod.castHom h (Q m) (x.residue n : ℕ) = _
    rw [map_natCast]
    change _ = (x.residue m : Q m)
    rw [← x.coherent m n h, ZMod.natCast_mod]⟩
  invFun x := ⟨fun m => (x.val m).val, fun m => ZMod.val_lt _, by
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
    exact (continuous_of_discreteTopology
      (f := fun v : Q m => (⟨v.val, ZMod.val_lt v⟩ : Fin m.val))).comp
      ((continuous_apply m).comp continuous_subtype_val)

variable {S}

def proj (m : I S) : G S →+ Q m where
  toFun x := x.val m
  map_zero' := rfl
  map_add' _ _ := rfl

theorem onto (m : I S) : Function.Surjective (proj m) := by
  intro v
  refine ⟨model S (intPoint _ (v.val : ℤ)), ?_⟩
  rw [int_point_of_nat]
  change ((v.val % m.val : ℕ) : Q m) = v
  rw [Nat.mod_eq_of_lt (ZMod.val_lt _), ZMod.natCast_zmod_val]

theorem continuous_proj (m : I S) : Continuous (proj m) :=
  (continuous_apply m).comp continuous_subtype_val

theorem kernel_basis (U : Set (G S)) (hU : U ∈ 𝓝 0) :
    ∃ n, (proj (S.stage n)).ker.carrier ⊆ U := by
  classical
  by_contra! hn
  choose x hx hu using fun n => Set.not_subset.mp (hn n)
  have ht : Tendsto x atTop (𝓝 0) := by
    rw [tendsto_subtype_rng, tendsto_pi_nhds]
    intro m
    apply tendsto_const_nhds.congr'
    obtain ⟨n, hm⟩ := cofinal_stage S m
    filter_upwards [eventually_ge_atTop n] with j hj
    have h := (x j).property m (S.stage j) (hm j hj)
    have hz : (x j).val (S.stage j) = 0 := hx j
    simpa [hz] using h
  exact (show ∀ᶠ n in atTop, x n ∈ U from ht hU).exists.elim fun n hn' => hu n hn'

/-- A continuous circle character uses one stage. -/
theorem factor (χ : G S →+ T) (hc : Continuous χ) :
    ∃ (n : ℕ) (ψ : Q (S.stage n) →+ T), χ = ψ.comp (proj (S.stage n)) := by
  obtain ⟨n, hn⟩ := kernel_basis {x | ‖χ x‖ < 1/4}
    (by apply (isOpen_lt hc.norm continuous_const).mem_nhds; simp)
  have hk : (proj (S.stage n)).ker ≤ χ.ker := by
    intro x hx
    apply small
    intro j
    rw [← map_nsmul]
    exact hn ((proj (S.stage n)).ker.nsmul_mem hx j)
  exact ⟨n, _, ((proj (S.stage n)).liftOfRightInverse_comp _
    (Function.rightInverse_surjInv (onto _)) ⟨χ, hk⟩).symm⟩

theorem common {i j : ℕ} (f : Q (S.stage i) →+ T) (g : Q (S.stage j) →+ T) :
    f.comp (proj (S.stage i)) = g.comp (proj (S.stage j)) ↔
      ∃ (k : ℕ) (hi : i ≤ k) (hj : j ≤ k),
        f.comp (red (m := S.stage i) (n := S.stage k) (S.mono hi)) =
        g.comp (red (m := S.stage j) (n := S.stage k) (S.mono hj)) := by
  constructor
  · intro h
    refine ⟨max i j, le_max_left .., le_max_right .., ?_⟩
    ext v
    obtain ⟨x, rfl⟩ := onto _ v
    change f (red _ (x.val _)) = g (red _ (x.val _))
    rw [x.property, x.property]
    exact DFunLike.congr_fun h x
  · rintro ⟨k, hi, hj, h⟩
    ext x
    have e := DFunLike.congr_fun h (x.val (S.stage k))
    change f (red _ (x.val _)) = g (red _ (x.val _)) at e
    rw [x.property, x.property] at e
    exact e

variable (S)

/-- Continuous characters, with the subspace topology of compact-open convergence. -/
def dual : AddSubgroup C(G S, T) where
  carrier := {f | f 0 = 0 ∧ ∀ x y, f (x + y) = f x + f y}
  zero_mem' := by simp
  add_mem' := by
    rintro f g ⟨f0, fa⟩ ⟨g0, ga⟩
    constructor
    · simp [f0, g0]
    · intro x y
      simp only [ContinuousMap.add_apply, fa, ga]
      abel
  neg_mem' := by
    rintro f ⟨h0, ha⟩
    constructor
    · simp [h0]
    · intro x y
      simp [ha, add_comm]

variable {S}

def hom (f : dual S) : G S →+ T where
  toFun := f.val
  map_zero' := f.property.1
  map_add' := f.property.2

def pull (n : ℕ) : (Q (S.stage n) →+ T) →+ dual S where
  toFun f := ⟨⟨f.comp (proj _),
      (continuous_of_discreteTopology (f := (f : Q (S.stage n) → T))).comp (continuous_proj _)⟩,
    (f.comp (proj _)).map_zero, (f.comp (proj _)).map_add⟩
  map_zero' := rfl
  map_add' _ _ := rfl

def realize (s : Σ n, Q (S.stage n) →+ T) : dual S := pull s.1 s.2

theorem exhaustive : Function.Surjective (realize (S := S)) := by
  intro f
  obtain ⟨n, g, hg⟩ := factor (hom f) f.val.continuous
  exact ⟨⟨n, g⟩, Subtype.ext (ContinuousMap.ext fun x => (DFunLike.congr_fun hg x).symm)⟩

theorem pull_eq {i j : ℕ} (f : Q (S.stage i) →+ T) (g : Q (S.stage j) →+ T) :
    pull i f = pull j g ↔ ∃ (k : ℕ) (hi : i ≤ k) (hj : j ≤ k),
      f.comp (red (m := S.stage i) (n := S.stage k) (S.mono hi)) =
      g.comp (red (m := S.stage j) (n := S.stage k) (S.mono hj)) := by
  rw [← common]
  constructor
  · exact congrArg hom
  · intro h
    exact Subtype.ext (ContinuousMap.ext fun x => DFunLike.congr_fun h x)

variable (S)

theorem discrete_dual : DiscreteTopology (dual S) := by
  letI : CompactSpace (G S) := (model S).compactSpace
  apply discreteTopology_iff_isOpen_singleton.mpr
  intro f
  have ho := ContinuousMap.isOpen_setOf_mapsTo (isCompact_univ (X := G S))
    (isOpen_lt (continuous_norm : Continuous (fun z : T => ‖z‖))
      (continuous_const (y := (1/4 : ℝ))))
  have hh := ho.preimage ((continuous_subtype_val :
    Continuous (Subtype.val : dual S → C(G S, T))).sub (continuous_const (y := f.val)))
  convert hh using 1
  ext g
  change g = f ↔ ∀ x ∈ (Set.univ : Set (G S)), ‖g.val x - f.val x‖ < 1/4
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

/-! ### Parameters at the integer source 1 -/

variable {S}

theorem transition {i j : ℕ} (h : i ≤ j) (f : Q (S.stage i) →+ T) :
    (f.comp (red (m := S.stage i) (n := S.stage j) (S.mono h))) 1 = f 1 := by
  change f (ZMod.castHom (n := S.period j) (S.mono h) (Q (S.stage i)) 1) = _
  rw [map_one]

variable (S)

def generator : G S := model S (intPoint _ 1)

theorem generator_proj (n : ℕ) : proj (S.stage n) (generator S) = 1 := by
  change (((1 : ℕ) % (S.stage n).val : ℕ) : Q (S.stage n)) = 1
  simp

def evaluate : dual S →+ T where
  toFun f := hom f (generator S)
  map_zero' := rfl
  map_add' _ _ := rfl

variable {S}

theorem label (n : ℕ) (f : Q (S.stage n) →+ T) : evaluate S (pull n f) = f 1 := by
  change f (proj _ (generator S)) = _
  rw [generator_proj]

theorem injective : Function.Injective (evaluate S) := by
  intro x y h
  obtain ⟨⟨i, f⟩, rfl⟩ := exhaustive x
  obtain ⟨⟨j, g⟩, rfl⟩ := exhaustive y
  change evaluate S (pull i f) = evaluate S (pull j g) at h
  rw [label, label] at h
  apply (pull_eq f g).mpr
  refine ⟨max i j, le_max_left .., le_max_right .., determined _ _ _ ?_⟩
  exact (transition (le_max_left i j) f).trans
    (h.trans (transition (le_max_right i j) g).symm)

theorem image (t : T) : t ∈ (evaluate S).range ↔ ∃ n : ℕ, S.period n • t = 0 := by
  constructor
  · rintro ⟨x, rfl⟩
    obtain ⟨⟨n, f⟩, rfl⟩ := exhaustive x
    change ∃ j : ℕ, S.period j • evaluate S (pull n f) = 0
    exact ⟨n, by rw [label]; exact killed _ f⟩
  · rintro ⟨n, h⟩
    exact ⟨pull n (fromValue (S.stage n).val t h), (label ..).trans (fromValue_one ..)⟩

variable (S)

/-- The circle points killed by some stage period. -/
def torsion : AddSubgroup T :=
  (evaluate S).range.copy {t | ∃ n : ℕ, S.period n • t = 0}
    (Set.ext fun t => (image t).symm)

theorem mem_torsion (t : T) : t ∈ torsion S ↔ ∃ n : ℕ, S.period n • t = 0 := Iff.rfl

/-- Continuous characters are the circle points killed by a stage period. -/
def parameter : dual S ≃+ torsion S :=
  AddEquiv.ofBijective ((evaluate S).codRestrict (torsion S) fun x => (image _).mp ⟨x, rfl⟩)
    ⟨fun _ _ h => injective (congrArg Subtype.val h), fun t => by
      obtain ⟨x, hx⟩ := (image _).mpr t.property
      exact ⟨x, Subtype.ext hx⟩⟩

theorem parameter_apply (x : dual S) : (parameter S x : T) = hom x (generator S) := rfl

variable {S}

/-- Over a cofinal schedule the characters are exactly the points of finite
order of the circle: every root of unity, and nothing else. -/
theorem mem_torsion_of_cofinal (hc : S.Cofinal) (t : T) :
    t ∈ torsion S ↔ IsOfFinAddOrder t := by
  rw [mem_torsion, isOfFinAddOrder_iff_nsmul_eq_zero]
  constructor
  · rintro ⟨n, h⟩
    exact ⟨S.period n, S.positive n, h⟩
  · rintro ⟨b, hb, h⟩
    obtain ⟨n, c, hn⟩ := hc b hb
    exact ⟨n, by rw [hn, mul_nsmul, h, nsmul_zero]⟩

/-- A schedule is cofinal exactly when every point of finite order of the
circle is one of its characters. A missed modulus `b` is a missed point
`1 / b`. -/
theorem cofinal_iff_torsion :
    S.Cofinal ↔ ∀ t : T, IsOfFinAddOrder t → t ∈ torsion S := by
  refine ⟨fun hc t ht => (mem_torsion_of_cofinal hc t).mpr ht, fun h b hb => ?_⟩
  have ht : addOrderOf ((((1 : ℝ) / (b : ℝ) : ℝ)) : T) = b := AddCircle.addOrderOf_period_div hb
  have hfin : IsOfFinAddOrder ((((1 : ℝ) / (b : ℝ) : ℝ)) : T) :=
    addOrderOf_pos_iff.mp (by rw [ht]; exact hb)
  obtain ⟨n, hn⟩ := (mem_torsion S _).mp (h _ hfin)
  exact ⟨n, ht ▸ addOrderOf_dvd_of_nsmul_eq_zero hn⟩

/-- A circle point of order 34 is a character of the refined star schedule
and of no stage of the primary-power tower. -/
theorem order_thirty_four (t : T) (ht : addOrderOf t = 34) :
    t ∈ torsion (refinedStar selectedPrimary (by decide)) ∧
      t ∉ torsion (powerSchedule selectedPrimary (by decide)) := by
  constructor
  · rw [mem_torsion_of_cofinal (refinedStar_cofinal _ _)]
    exact addOrderOf_pos_iff.mp (by omega)
  · rintro ⟨n, hn⟩
    have hdvd : 34 ∣ (powerSchedule selectedPrimary (by decide)).period n :=
      ht ▸ addOrderOf_dvd_of_nsmul_eq_zero hn
    exact power_misses_thirty_four ⟨n, hdvd⟩

/-! ### The phase of a stage reading -/

/-- The stage reading as a point of the circle: residue over period. -/
def stagePhase (S : Schedule) (n : ℕ) : dual S :=
  pull n (ZMod.toAddCircle (N := (S.stage n).val))

theorem stagePhase_apply (n : ℕ) (x : G S) :
    hom (stagePhase S n) x = ZMod.toAddCircle (proj (S.stage n) x) := rfl

/-- The stage phase has parameter one over the stage period. -/
theorem stagePhase_parameter (n : ℕ) :
    (parameter S (stagePhase S n) : T) = (((1 : ℝ) / (S.period n : ℝ) : ℝ) : T) := by
  rw [parameter_apply]
  refine (label n (ZMod.toAddCircle (N := (S.stage n).val))).trans ?_
  simpa using ZMod.toAddCircle_intCast (N := (S.stage n).val) 1

/-- Two points have the same stage phase exactly when they agree at that stage. -/
theorem stagePhase_eq_iff (n : ℕ) (x y : G S) :
    hom (stagePhase S n) x = hom (stagePhase S n) y ↔
      proj (S.stage n) x = proj (S.stage n) y := by
  rw [stagePhase_apply, stagePhase_apply, ZMod.toAddCircle_inj]

end KElimination.ProfiniteObservations.ScheduleCharacters
