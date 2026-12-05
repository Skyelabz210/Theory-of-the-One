import UniversalLift

/-! Four Dresden carrier classes as an integer specialization of CRAM.
The chart and source signs must use the same epoch. The signed source and winding
occur in specifications only; the phase query takes just two signs. -/
namespace KElimination.DresdenLifts

open UniversalLift

def stride : AddMap Int Int where
  apply k := 65 * k
  map_add _ _ := by omega

def sign : AddMap Int (Fin 20) where
  apply x := ⟨(x % 20).toNat, by omega⟩
  map_add a b := by
    apply Fin.ext
    change ((a + b) % 20).toNat = ((a % 20).toNat + (b % 20).toNat) % 20
    rw [Int.add_emod]
    omega

/-- Forward displacement in day-sign order, reduced to 0 through 19. -/
def gap (chart source : Fin 20) : Int :=
  (query id chart source).val

theorem gap_correct (x r k : Int) (hx : x = r + 65 * k) :
    gap (sign.apply r) (sign.apply x) = 5 * (k % 4) := by
  have h := phase_difference stride sign x r k hx
  unfold gap query
  dsimp only [id]
  rw [h]
  change (((65 * k) % 20).toNat : Int) = 5 * (k % 4)
  omega

/-- Recover the carrier on compatible sign pairs. An off-stride gap has no carrier. -/
def carrier? (chart source : Fin 20) : Option Int :=
  let d := gap chart source
  if d % 5 = 0 then some (d / 5) else none

theorem carrier_correct (x r k : Int) (hx : x = r + 65 * k) :
    carrier? (sign.apply r) (sign.apply x) = some (k % 4) := by
  simp [carrier?, gap_correct x r k hx]

/-- First sign Eb, following sign Ben. -/
theorem f25_eb_ben (x r k : Int) (hx : x = r + 65 * k) :
    gap (sign.apply r) (sign.apply x) = 0 ↔ k % 4 = 0 := by
  rw [gap_correct x r k hx]
  omega

/-- First sign Caban, following sign Etznab. -/
theorem f26_caban_etznab (x r k : Int) (hx : x = r + 65 * k) :
    gap (sign.apply r) (sign.apply x) = 5 ↔ k % 4 = 1 := by
  rw [gap_correct x r k hx]
  omega

/-- First sign Ik, following sign Akbal. -/
theorem f27_ik_akbal (x r k : Int) (hx : x = r + 65 * k) :
    gap (sign.apply r) (sign.apply x) = 10 ↔ k % 4 = 2 := by
  rw [gap_correct x r k hx]
  omega

/-- First sign Manik, following sign Lamat. -/
theorem f28_manik_lamat (x r k : Int) (hx : x = r + 65 * k) :
    gap (sign.apply r) (sign.apply x) = 15 ↔ k % 4 = 3 := by
  rw [gap_correct x r k hx]
  omega

/-- Read both transcribed columns against Eb (12) and Ben (13), respectively.
These literal ranks are fixture inputs; the kernel checks the decoder outputs. -/
theorem transcribed_pairs :
    [(12,13), (17,18), (2,3), (7,8)].map
      (fun (p : Fin 20 × Fin 20) => (carrier? 12 p.1, carrier? 13 p.2)) =
      [(some 0, some 0), (some 1, some 1), (some 2, some 2), (some 3, some 3)] := by
  decide

end KElimination.DresdenLifts

#print axioms KElimination.DresdenLifts.gap_correct
#print axioms KElimination.DresdenLifts.carrier_correct
#print axioms KElimination.DresdenLifts.f25_eb_ben
#print axioms KElimination.DresdenLifts.f26_caban_etznab
#print axioms KElimination.DresdenLifts.f27_ik_akbal
#print axioms KElimination.DresdenLifts.f28_manik_lamat
#print axioms KElimination.DresdenLifts.transcribed_pairs
