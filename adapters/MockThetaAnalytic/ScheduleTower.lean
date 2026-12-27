import SisterSchedule
import ResidueTopology

/-! Compatible readings over a directed sister-tray schedule.

The space is compact and Hausdorff by the general construction. Ordinary
signed sources are dense, each point has a basis of stage windows, and a
continuous discrete-valued readout uses one stage. For a cofinal
schedule, forgetting the unadmitted coordinates of the tower over all positive
moduli is a homeomorphism. -/

namespace KElimination.ProfiniteObservations.ScheduleTower

open Filter Set Topology ResidueTopology SisterSchedule
open scoped Topology

variable (S : Schedule)

/-- Compatible readings at every stage of the schedule. -/
abbrev X := ResiduePoint S.family

theorem cofinal_stage (m : S.family.Period) :
    ∃ n, ∀ j ≥ n, m.val ∣ (S.stage j).val := by
  obtain ⟨n, h⟩ := m.property
  exact ⟨n, fun j hj => h ▸ S.mono hj⟩

theorem approx (x : X S) :
    Tendsto (fun j => intPoint S.family (x.residue (S.stage j) : ℤ)) atTop (𝓝 x) := by
  rw [embedding.tendsto_nhds_iff, tendsto_pi_nhds]
  intro m
  apply tendsto_const_nhds.congr'
  obtain ⟨n, hn⟩ := cofinal_stage S m
  filter_upwards [eventually_ge_atTop n] with j hj
  apply Fin.ext
  rw [Function.comp_apply, int_point_of_nat]
  exact (x.coherent m (S.stage j) (hn j hj)).symm

/-- Ordinary signed sources are dense among the compatible readings. -/
theorem dense_int : DenseRange (intPoint S.family) :=
  fun x => mem_closure_of_tendsto (approx S x) (Eventually.of_forall fun _ => ⟨_, rfl⟩)

/-- Points that agree with the center at one stage. -/
def window (x : X S) (n : ℕ) : Set (X S) :=
  {y | coords y (S.stage n) = coords x (S.stage n)}

theorem window_clopen (x : X S) (n : ℕ) : IsClopen (window S x n) :=
  clopen (S.stage n) {coords x (S.stage n)}

theorem restrict_eq {m p : S.family.Period} (h : m.val ∣ p.val)
    {x y : X S} (e : coords x p = coords y p) : coords x m = coords y m := by
  apply Fin.ext
  exact (x.coherent m p h).symm.trans
    ((congrArg (fun v : Fin p.val => v.val % m.val) e).trans (y.coherent m p h))

theorem window_basis (x : X S) (U : Set (X S)) :
    U ∈ 𝓝 x ↔ ∃ n, window S x n ⊆ U := by
  constructor
  · intro hU
    classical
    by_contra! hn
    choose y hy hout using fun n => Set.not_subset.mp (hn n)
    have ht : Tendsto y atTop (𝓝 x) := by
      rw [embedding.tendsto_nhds_iff, tendsto_pi_nhds]
      intro m
      apply tendsto_const_nhds.congr'
      obtain ⟨i, hi⟩ := cofinal_stage S m
      filter_upwards [eventually_ge_atTop i] with j hj
      exact (restrict_eq S (hi j hj) (hy j)).symm
    exact (show ∀ᶠ j in atTop, y j ∈ U from ht hU).exists.elim fun j hj => hout j hj
  · rintro ⟨n, hn⟩
    exact mem_of_superset
      ((window_clopen S x n).isOpen.mem_nhds (show x ∈ window S x n from rfl)) hn

/-- A continuous discrete-valued readout uses one stage, uniformly in
the input, and can be evaluated on canonical natural sources. -/
theorem finite_readout {Y : Type*} [TopologicalSpace Y] [DiscreteTopology Y] (f : X S → Y) :
    Continuous f ↔ ∃ n, ∀ x : X S,
      f x = f (natPoint S.family (coords x (S.stage n)).val) := by
  constructor
  · intro hf
    classical
    have hloc (x : X S) : ∃ n, window S x n ⊆ f ⁻¹' {f x} :=
      (window_basis S x _).mp ((isOpen_discrete ({f x} : Set Y)).preimage hf |>.mem_nhds rfl)
    choose n hn using hloc
    obtain ⟨s, hs⟩ := isCompact_univ.elim_finite_subcover (fun x : X S => window S x (n x))
      (fun x => (window_clopen S x (n x)).isOpen)
      (fun x _ => mem_iUnion.mpr ⟨x, rfl⟩)
    let N := s.sup n
    refine ⟨N, fun x => ?_⟩
    obtain ⟨z, hz⟩ := mem_iUnion.mp (hs (Set.mem_univ x))
    obtain ⟨hzs, hxz⟩ := mem_iUnion.mp hz
    let y := natPoint S.family (coords x (S.stage N)).val
    have ey : coords y (S.stage N) = coords x (S.stage N) :=
      Fin.ext (Nat.mod_eq_of_lt (coords x (S.stage N)).isLt)
    have e := restrict_eq S (m := S.stage (n z)) (p := S.stage N)
      (S.mono (Finset.le_sup (f := n) hzs)) ey
    have hyz : y ∈ window S z (n z) := e.trans hxz
    exact (show f x = f z from hn z hxz).trans (show f y = f z from hn z hyz).symm
  · rintro ⟨n, hn⟩
    have h := (continuous_of_discreteTopology
      (f := fun v : Fin (S.stage n).val => f (natPoint S.family v.val))).comp
      (continuous_coord (S.stage n))
    exact h.congr fun x => (hn x).symm

/-! ### Comparison with the tower over every positive modulus -/

/-- Readings at every positive modulus. -/
abbrev Full := ResiduePoint positivePeriods

theorem admitted (m : ℕ) (h : S.family.admits m) : positivePeriods.admits m :=
  S.family.positive m h

/-- Keep the readings at the stages of the schedule. -/
def restrict : Full → X S := restrictPoint (admitted S)

theorem restrict_residue (x : Full) (m : S.family.Period) :
    (restrict S x).residue m = x.residue ⟨m.val, admitted S m.val m.property⟩ := rfl

theorem restrict_continuous : Continuous (restrict S) := by
  apply embedding.continuous_iff.mpr
  apply continuous_pi
  intro m
  exact continuous_coord (F := positivePeriods) ⟨m.val, admitted S m.val m.property⟩

theorem restrict_int (z : ℤ) : restrict S (intPoint positivePeriods z) = intPoint S.family z :=
  point_ext _ _ fun _ => rfl

variable {S}

theorem restrict_injective (hc : S.Cofinal) : Function.Injective (restrict S) := by
  intro x y h
  apply point_ext
  intro b
  obtain ⟨n, hn⟩ := hc b.val b.property
  have e := congrArg (fun z : X S => z.residue (S.stage n)) h
  simp only [restrict_residue] at e
  let top : positivePeriods.Period := ⟨(S.stage n).val, admitted S _ (S.stage n).property⟩
  rw [← x.coherent b top hn, ← y.coherent b top hn]
  exact congrArg (· % b.val) e

/-- If some positive modulus is read at no stage, the full tower holds a point
other than zero whose reading at every stage is zero. It is a limit of the
stage periods themselves. -/
theorem restrict_collision {b : ℕ} (hb : 0 < b) (h : ¬ S.Covers b) :
    ∃ z : Full, z ≠ natPoint positivePeriods 0 ∧
      restrict S z = restrict S (natPoint positivePeriods 0) := by
  let a : ℕ → Full := fun n => natPoint positivePeriods (S.period n)
  obtain ⟨z, hz⟩ : ∃ z, MapClusterPt z atTop a := exists_clusterPt_of_compactSpace (map a atTop)
  have freq : ∀ m : positivePeriods.Period, ∃ᶠ n in atTop, (a n).residue m = z.residue m := by
    intro m
    have hopen : ∀ᶠ y in 𝓝 z, coords y m ∈ ({coords z m} : Set (Fin m.val)) :=
      (clopen m {coords z m}).isOpen.mem_nhds rfl
    exact (hz.frequently hopen).mono fun n hn => congrArg Fin.val hn
  refine ⟨z, ?_, ?_⟩
  · intro e
    obtain ⟨n, hn⟩ := (freq ⟨b, hb⟩).exists
    apply h
    refine ⟨n, Nat.dvd_of_mod_eq_zero ?_⟩
    rw [e] at hn
    exact hn.trans (Nat.zero_mod b)
  · apply point_ext
    intro m
    obtain ⟨k, hk⟩ := m.property
    let top : positivePeriods.Period := ⟨m.val, admitted S m.val m.property⟩
    have ev : ∀ᶠ n in atTop, (a n).residue top = 0 := by
      filter_upwards [eventually_ge_atTop k] with n hn
      exact Nat.mod_eq_zero_of_dvd (hk ▸ S.mono hn)
    obtain ⟨n, hn1, hn2⟩ := ((freq top).and_eventually ev).exists
    rw [restrict_residue, restrict_residue]
    exact (hn1.symm.trans hn2).trans (Nat.zero_mod m.val).symm

/-- Forgetting the unadmitted coordinates loses nothing exactly when the
schedule is cofinal. -/
theorem restrict_injective_iff : Function.Injective (restrict S) ↔ S.Cofinal := by
  refine ⟨fun hinj b hb => ?_, restrict_injective⟩
  by_contra h
  obtain ⟨z, hne, heq⟩ := restrict_collision hb h
  exact hne (hinj heq)

open Classical in
/-- The first stage that reads a positive modulus. -/
noncomputable def firstStage (hc : S.Cofinal) (b : positivePeriods.Period) : ℕ :=
  Nat.find (hc b.val b.property)

open Classical in
theorem firstStage_spec (hc : S.Cofinal) (b : positivePeriods.Period) :
    b.val ∣ S.period (firstStage hc b) :=
  Nat.find_spec (hc b.val b.property)

/-- Read every positive modulus from the stage that first covers it. -/
noncomputable def extend (hc : S.Cofinal) (z : X S) : Full where
  residue b := z.residue (S.stage (firstStage hc b)) % b.val
  bound b := Nat.mod_lt _ b.property
  coherent m n h := by
    let k := max (firstStage hc m) (firstStage hc n)
    have hm := z.coherent (S.stage (firstStage hc m)) (S.stage k) (S.mono (le_max_left _ _))
    have hn := z.coherent (S.stage (firstStage hc n)) (S.stage k) (S.mono (le_max_right _ _))
    rw [← hm, ← hn]
    change z.residue (S.stage k) % S.period (firstStage hc n) % n.val % m.val =
      z.residue (S.stage k) % S.period (firstStage hc m) % m.val
    rw [Nat.mod_mod_of_dvd _ h, Nat.mod_mod_of_dvd _ (h.trans (firstStage_spec hc n)),
      Nat.mod_mod_of_dvd _ (firstStage_spec hc m)]

theorem restrict_extend (hc : S.Cofinal) (z : X S) : restrict S (extend hc z) = z := by
  apply point_ext
  intro m
  exact z.coherent m (S.stage _) (firstStage_spec hc ⟨m.val, admitted S m.val m.property⟩)

/-- For a cofinal schedule the compatible readings are the readings at every
positive modulus: the two towers are homeomorphic by forgetting coordinates. -/
noncomputable def fullEquiv (hc : S.Cofinal) : Full ≃ₜ X S :=
  Continuous.homeoOfEquivCompactToT2
    (f := Equiv.ofBijective (restrict S)
      ⟨restrict_injective hc, fun z => ⟨extend hc z, restrict_extend hc z⟩⟩)
    (restrict_continuous S)

theorem fullEquiv_apply (hc : S.Cofinal) (x : Full) : fullEquiv hc x = restrict S x := rfl

/-- The refined star schedule of the Safe Basis primary carries every positive
modulus, with the primary unchanged. -/
noncomputable def refinedStarFull :
    Full ≃ₜ X (refinedStar selectedPrimary (by decide)) :=
  fullEquiv (refinedStar_cofinal selectedPrimary (by decide))

end KElimination.ProfiniteObservations.ScheduleTower
