import ResidueTopology

namespace KElimination.ProfiniteObservations.ResidueReadout
open Filter Set Topology ResidueTopology
open scoped Topology

abbrev X := ResiduePoint selectedPrimaryPowers

/-- Points that agree with the center at the specified primary power. -/
def window (x : X) (n : ℕ) : Set X := {y | coords y (stage n) = coords x (stage n)}

theorem window_clopen (x : X) (n : ℕ) : IsClopen (window x n) :=
  clopen (stage n) {coords x (stage n)}

private theorem restrict_eq {m p : selectedPrimaryPowers.Period} (h : m.val ∣ p.val)
    {x y : X} (e : coords x p = coords y p) : coords x m = coords y m := by
  apply Fin.ext
  exact (x.coherent m p h).symm.trans
    ((congrArg (fun v : Fin p.val => v.val % m.val) e).trans (y.coherent m p h))

/-- A neighborhood at any compatible point contains one power-coordinate fiber. -/
theorem window_basis (x : X) (U : Set X) :
    U ∈ 𝓝 x ↔ ∃ n, window x n ⊆ U := by
  constructor
  · intro hU
    classical
    by_contra! hn
    choose y hy hout using fun n => Set.not_subset.mp (hn n)
    have ht : Tendsto y atTop (𝓝 x) := by
      rw [embedding.tendsto_nhds_iff, tendsto_pi_nhds]
      intro m
      apply tendsto_const_nhds.congr'
      obtain ⟨i, hi⟩ := cofinal m
      filter_upwards [eventually_ge_atTop i] with j hj
      exact (restrict_eq (hi j hj) (hy j)).symm
    exact (show ∀ᶠ j in atTop, y j ∈ U from ht hU).exists.elim fun j hj => hout j hj
  · rintro ⟨n,hn⟩
    exact mem_of_superset ((window_clopen x n).isOpen.mem_nhds (show x ∈ window x n from rfl)) hn

/-- A continuous discrete-valued readout factors through a single finite stage
uniformly in the input. The factor can be evaluated on canonical natural sources. -/
theorem finite_readout {Y : Type*} [TopologicalSpace Y] [DiscreteTopology Y] (f : X → Y) :
    Continuous f ↔ ∃ n, ∀ x : X,
      f x = f (natPoint selectedPrimaryPowers (coords x (stage n)).val) := by
  constructor
  · intro hf
    classical
    have hloc (x : X) : ∃ n, window x n ⊆ f ⁻¹' {f x} :=
      (window_basis x _).mp ((isOpen_discrete ({f x} : Set Y)).preimage hf |>.mem_nhds rfl)
    choose n hn using hloc
    obtain ⟨s,hs⟩ := isCompact_univ.elim_finite_subcover (fun x : X => window x (n x))
      (fun x => (window_clopen x (n x)).isOpen)
      (fun x _ => mem_iUnion.mpr ⟨x,rfl⟩)
    let N := s.sup n
    refine ⟨N,fun x => ?_⟩
    obtain ⟨z,hz⟩ := mem_iUnion.mp (hs (Set.mem_univ x))
    obtain ⟨hzs,hxz⟩ := mem_iUnion.mp hz
    let y := natPoint selectedPrimaryPowers (coords x (stage N)).val
    have ey : coords y (stage N) = coords x (stage N) :=
      Fin.ext (Nat.mod_eq_of_lt (coords x (stage N)).isLt)
    have e := restrict_eq (m := stage (n z)) (p := stage N)
      (pow_dvd_pow selectedPrimary (Finset.le_sup (f := n) hzs)) ey
    have hyz : y ∈ window z (n z) := e.trans hxz
    exact (show f x = f z from hn z hxz).trans (show f y = f z from hn z hyz).symm
  · rintro ⟨n,hn⟩
    have h := (continuous_of_discreteTopology
      (f := fun v : Fin (stage n).val => f (natPoint selectedPrimaryPowers v.val))).comp
      (continuous_coord (stage n))
    exact h.congr fun x => (hn x).symm

/-- Repeating the unchanged S6 reading any finite number of times cannot
recover the second-stage reading, even on genuine common signed sources. -/
theorem repeated_fixed_fails (k : ℕ) :
    ¬ ∃ f : (Fin k → ℕ) → ℕ, ∀ z : ℤ,
      f (fun _ => (intPoint selectedPrimaryPowers z).residue (stage 1)) =
        (intPoint selectedPrimaryPowers z).residue (stage 2) := by
  rintro ⟨f,h⟩
  have h₀ : f (fun _ => 0) = 0 := h 0
  have h₁ : f (fun _ => 0) = 30030 := h 30030
  omega

theorem signed_stage_control :
    (intPoint selectedPrimaryPowers (-1)).residue (stage 2) = 901800899 ∧
    (intPoint selectedPrimaryPowers (-1)).residue (stage 1) = 30029 ∧
    901800899 % 30030 = 30029 := by decide

end KElimination.ProfiniteObservations.ResidueReadout
