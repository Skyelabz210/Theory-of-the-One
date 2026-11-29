import ResidueCharacters

noncomputable section
namespace KElimination.ProfiniteObservations.ResidueParameters
open ResidueTopology ResidueCharacters

theorem determined (d : ℕ) (f g : ZMod d →+ T) (h : f 1 = g 1) : f = g := by
  ext x
  obtain ⟨z,rfl⟩ := ZMod.intCast_surjective x
  rw [show (z : ZMod d) = z • (1 : ZMod d) by simp, map_zsmul,map_zsmul,h]

theorem killed (d : ℕ) (f : ZMod d →+ T) : d • f 1 = 0 := by
  rw [← map_nsmul]
  simp

def fromValue (d : ℕ) (t : T) (h : d • t = 0) : ZMod d →+ T :=
  ZMod.lift d ⟨zmultiplesHom T t, by simpa using h⟩

theorem fromValue_one (d : ℕ) (t : T) (h : d • t = 0) : fromValue d t h 1 = t := by
  simpa [fromValue] using ZMod.lift_coe d (⟨zmultiplesHom T t, by simpa using h⟩) (1 : ℤ)

theorem stage_zero (f : Q (stage 0) →+ T) : f = 0 := by
  apply determined 1
  simpa using killed 1 f

theorem transition {i j : ℕ} (h : i ≤ j) (f : Q (stage i) →+ T) :
    (f.comp (red (m:=stage i) (n:=stage j) (pow_dvd_pow _ h))) 1 = f 1 := by
  change f (ZMod.castHom (n := selectedPrimary^j) (pow_dvd_pow selectedPrimary h) (Q (stage i)) 1) = _
  rw [map_one]

def generator : G := model (intPoint _ 1)

theorem generator_proj (n : ℕ) : proj (stage n) generator = 1 := by
  change (((1 : ℕ) % (stage n).val : ℕ) : Q (stage n)) = 1
  simp

def evaluate : dual →+ T where
  toFun f := hom f generator
  map_zero' := rfl
  map_add' _ _ := rfl

theorem label (n : ℕ) (f : Q (stage n) →+ T) : evaluate (pull n f) = f 1 := by
  change f (proj _ generator) = _
  rw [generator_proj]

theorem injective : Function.Injective evaluate := by
  intro x y h
  obtain ⟨⟨i,f⟩,rfl⟩ := exhaustive x
  obtain ⟨⟨j,g⟩,rfl⟩ := exhaustive y
  change evaluate (pull i f) = evaluate (pull j g) at h
  rw [label,label] at h
  apply (pull_eq f g).mpr
  refine ⟨max i j,le_max_left ..,le_max_right .., determined _ _ _ ?_⟩
  exact (transition (le_max_left i j) f).trans (h.trans (transition (le_max_right i j) g).symm)

theorem image (t : T) : t ∈ evaluate.range ↔ ∃ n : ℕ, selectedPrimary^n • t = 0 := by
  constructor
  · rintro ⟨x,rfl⟩
    obtain ⟨⟨n,f⟩,rfl⟩ := exhaustive x
    change ∃ j : ℕ, selectedPrimary^j • evaluate (pull n f) = 0
    exact ⟨n,by rw [label]; exact killed _ f⟩
  · rintro ⟨n,h⟩
    exact ⟨pull n (fromValue _ t h), (label ..).trans (fromValue_one ..)⟩

def torsion : AddSubgroup T :=
  evaluate.range.copy {t | ∃ n : ℕ, selectedPrimary^n • t = 0} (Set.ext fun t => (image t).symm)

def parameter : dual ≃+ torsion :=
  AddEquiv.ofBijective (evaluate.codRestrict torsion fun x => (image _).mp ⟨x,rfl⟩)
    ⟨fun _ _ h => injective (congrArg Subtype.val h), fun t => by
      obtain ⟨x,hx⟩ := (image _).mpr t.property
      exact ⟨x,Subtype.ext hx⟩⟩

theorem parameter_apply (x : dual) : (parameter x : T) = hom x generator := rfl

end KElimination.ProfiniteObservations.ResidueParameters
