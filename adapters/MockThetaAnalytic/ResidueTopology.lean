import ProfiniteObservations
import Mathlib.Data.Nat.Prime.Basic
import Mathlib.Topology.Instances.Nat
import Mathlib.Topology.Compactness.Compact
import Mathlib.Topology.Separation.Hausdorff

namespace KElimination.ProfiniteObservations.ResidueTopology
open Filter Set Topology
open scoped Topology
variable {F : PeriodFamily}
def coords (x : ResiduePoint F) (m : F.Period) : Fin m.val := ⟨x.residue m,x.bound m⟩
instance : TopologicalSpace (ResiduePoint F) := TopologicalSpace.induced coords inferInstance
theorem embedding : IsEmbedding (coords (F := F)) :=
  Function.Injective.isEmbedding_induced fun x y h => point_ext x y fun m => congrArg Fin.val (congrFun h m)

theorem continuous_coord (m : F.Period) : Continuous (fun x : ResiduePoint F => coords x m) :=
  (continuous_apply m).comp embedding.continuous

theorem cylinder {Y : Type*} [TopologicalSpace Y] (m : F.Period) (f : ℕ → Y) :
    Continuous (ofResidueFunction m f) :=
  (continuous_of_discreteTopology (f := fun i : Fin m.val => f i.val)).comp (continuous_coord m)

theorem clopen (m : F.Period) (s : Set (Fin m.val)) :
    IsClopen {x : ResiduePoint F | coords x m ∈ s} :=
  (isClopen_discrete s).preimage (continuous_coord m)

theorem closed_coords : IsClosed (range (coords (F := F))) := by
  let A := (m : F.Period) → Fin m.val
  have eqn : range (coords (F := F)) =
      {x : A | ∀ m n : F.Period, m.val ∣ n.val → (x n).val % m.val = (x m).val} := by
    ext x
    constructor
    · rintro ⟨y,rfl⟩
      exact y.coherent
    · intro h
      exact ⟨⟨fun m => (x m).val,fun m => (x m).isLt,h⟩,rfl⟩
  rw [eqn]
  simp only [Set.setOf_forall]
  apply isClosed_iInter
  intro m
  apply isClosed_iInter
  intro n
  apply isClosed_iInter
  intro _
  apply isClosed_eq
  · exact (continuous_of_discreteTopology (f := fun i : Fin n.val => i.val % m.val)).comp (continuous_apply n)
  · exact (continuous_of_discreteTopology (f := fun i : Fin m.val => i.val)).comp (continuous_apply m)

instance : T2Space (ResiduePoint F) := embedding.t2Space
instance : CompactSpace (ResiduePoint F) :=
  (show IsClosedEmbedding (coords (F := F)) from ⟨embedding,closed_coords⟩).compactSpace

def stage (n : ℕ) : selectedPrimaryPowers.Period := ⟨selectedPrimary^n,n,rfl⟩

theorem cofinal (m : selectedPrimaryPowers.Period) :
    ∃ n, ∀ j ≥ n, m.val ∣ (stage j).val := by
  obtain ⟨n,h⟩ := m.property
  exact ⟨n,fun j hj => h ▸ pow_dvd_pow _ hj⟩

theorem approx (x : ResiduePoint selectedPrimaryPowers) :
    Tendsto (fun j => intPoint selectedPrimaryPowers (x.residue (stage j) : ℤ)) atTop (𝓝 x) := by
  rw [embedding.tendsto_nhds_iff, tendsto_pi_nhds]
  intro m
  apply tendsto_const_nhds.congr'
  obtain ⟨n,hn⟩ := cofinal m
  filter_upwards [eventually_ge_atTop n] with j hj
  apply Fin.ext
  rw [Function.comp_apply, int_point_of_nat]
  exact (x.coherent m (stage j) (hn j hj)).symm

theorem dense_int : DenseRange (intPoint selectedPrimaryPowers) :=
  fun x => mem_closure_of_tendsto (approx x) (Eventually.of_forall fun _ => ⟨_,rfl⟩)

/-- A sister observation with factor 17 is outside even the divisibility closure. -/
theorem misses_seventeen (n : ℕ) : ¬ 17 ∣ (stage n).val := by
  change ¬ 17 ∣ 30030^n
  exact fun h => (by decide : ¬ 17 ∣ 30030) ((by decide : Nat.Prime 17).dvd_of_dvd_pow h)

theorem selected_compact : CompactSpace (ResiduePoint selectedPrimaryPowers) := inferInstance
theorem selected_hausdorff : T2Space (ResiduePoint selectedPrimaryPowers) := inferInstance

/-- A family may omit both a common refinement and the common divisor. -/
def incomparable : PeriodFamily where
  admits m := m = 6 ∨ m = 10
  positive m h := by rcases h with rfl | rfl <;> decide

private def six : incomparable.Period := ⟨6,Or.inl rfl⟩
private def ten : incomparable.Period := ⟨10,Or.inr rfl⟩
private def mixed : ResiduePoint incomparable where
  residue m := if m.val = 6 then 0 else 1
  bound m := by rcases m.property with h | h <;> simp [h]
  coherent m n hd := by
    rcases m.property with hm | hm <;> rcases n.property with hn | hn <;>
      simp [hm,hn] at hd ⊢

theorem incomparable_not_dense : ¬ DenseRange (intPoint incomparable) := by
  let parity (m : incomparable.Period) := ofResidueFunction (F := incomparable) m (fun i => i%2)
  have closed : IsClosed {x | parity six x = parity ten x} :=
    isClosed_eq (cylinder six _) (cylinder ten _)
  have subset : range (intPoint incomparable) ⊆ {x | parity six x = parity ten x} := by
    rintro _ ⟨z,rfl⟩
    change (z % 6).toNat % 2 = (z % 10).toNat % 2
    omega
  intro h
  have bad := (closure_minimal subset closed) (h mixed)
  exact (by decide : ¬ parity six mixed = parity ten mixed) bad

end KElimination.ProfiniteObservations.ResidueTopology
