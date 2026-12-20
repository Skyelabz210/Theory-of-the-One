import SafeBasisCRT
import ScheduleCharacters
import Mathlib.Algebra.Order.Round

/-! The Safe Basis address as a point of the circle, and the way back.

The phase of an address modulo 30030 is the sum of its six lane phases,
weighted by the public inverses of the complementary lane products. On the
real line the winding is the integer part of the ratio and the shell is its
fractional part, so the circle keeps the shell and forgets the winding. A
circle reading closer than half a grid step to the phase of a residue
determines that residue. The margin is sharp. -/

noncomputable section
namespace KElimination.ProfiniteObservations.SafeBasisPhase

open SafeBasisCRT SisterSchedule ScheduleCharacters
open ResidueCharacters (T)

instance : NeZero selectedPrimary := ⟨by decide⟩

/-- The six lane phases with weights 1, 2, 1, 6, 6, 3. Each weight inverts the
product of the other five lanes in its own lane. -/
def lanePhase : Lanes →+ T where
  toFun v := ZMod.toAddCircle v.1 + 2 • ZMod.toAddCircle v.2.1 + ZMod.toAddCircle v.2.2.1 +
    6 • ZMod.toAddCircle v.2.2.2.1 + 6 • ZMod.toAddCircle v.2.2.2.2.1 +
    3 • ZMod.toAddCircle v.2.2.2.2.2
  map_zero' := by simp
  map_add' x y := by
    simp only [Prod.fst_add, Prod.snd_add, map_add, nsmul_add]
    abel

/-- The inverse certificates for the six weights. -/
theorem lane_weights :
    (1 * (selectedPrimary / 2)) % 2 = 1 ∧ (2 * (selectedPrimary / 3)) % 3 = 1 ∧
    (1 * (selectedPrimary / 5)) % 5 = 1 ∧ (6 * (selectedPrimary / 7)) % 7 = 1 ∧
    (6 * (selectedPrimary / 11)) % 11 = 1 ∧ (3 * (selectedPrimary / 13)) % 13 = 1 := by
  decide

/-- Lane by lane, a signed source has phase `X / 30030` on the circle. -/
theorem lanePhase_signed (x : ℤ) :
    lanePhase ((x : ZMod 2), (x : ZMod 3), (x : ZMod 5), (x : ZMod 7), (x : ZMod 11),
      (x : ZMod 13)) = (((x : ℝ) / 30030 : ℝ) : T) := by
  change ZMod.toAddCircle (x : ZMod 2) + 2 • ZMod.toAddCircle (x : ZMod 3) +
    ZMod.toAddCircle (x : ZMod 5) + 6 • ZMod.toAddCircle (x : ZMod 7) +
    6 • ZMod.toAddCircle (x : ZMod 11) + 3 • ZMod.toAddCircle (x : ZMod 13) = _
  simp only [ZMod.toAddCircle_intCast, ← AddCircle.coe_nsmul, ← AddCircle.coe_add]
  rw [← sub_eq_zero, ← AddCircle.coe_sub, AddCircle.coe_eq_zero_iff]
  refine ⟨3 * x, ?_⟩
  simp only [zsmul_eq_mul, nsmul_eq_mul]
  push_cast
  ring

/-- The lane phases of an address add up to the phase of the address. -/
theorem lanePhase_coordinates (r : ZMod selectedPrimary) :
    lanePhase (coordinates r) = ZMod.toAddCircle r := by
  obtain ⟨x, rfl⟩ := ZMod.intCast_surjective r
  rw [reads_signed, lanePhase_signed, ZMod.toAddCircle_intCast]
  simp [selectedPrimary]

/-- The circle point is a faithful address of the six lanes. -/
theorem lanePhase_injective : Function.Injective lanePhase := by
  intro v w h
  obtain ⟨r, rfl⟩ := coordinates.surjective v
  obtain ⟨s, rfl⟩ := coordinates.surjective w
  rw [lanePhase_coordinates, lanePhase_coordinates] at h
  rw [ZMod.toAddCircle_injective _ h]

/-- Each lane phase is the address phase wound around the circle by the
product of the other five lanes. -/
theorem lane_from_address (x : ℤ) :
    15015 • (((x : ℝ) / 30030 : ℝ) : T) = ZMod.toAddCircle (x : ZMod 2) ∧
    10010 • (((x : ℝ) / 30030 : ℝ) : T) = ZMod.toAddCircle (x : ZMod 3) ∧
    6006 • (((x : ℝ) / 30030 : ℝ) : T) = ZMod.toAddCircle (x : ZMod 5) ∧
    4290 • (((x : ℝ) / 30030 : ℝ) : T) = ZMod.toAddCircle (x : ZMod 7) ∧
    2730 • (((x : ℝ) / 30030 : ℝ) : T) = ZMod.toAddCircle (x : ZMod 11) ∧
    2310 • (((x : ℝ) / 30030 : ℝ) : T) = ZMod.toAddCircle (x : ZMod 13) := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;>
  · rw [ZMod.toAddCircle_intCast, ← AddCircle.coe_nsmul]
    congr 1
    simp only [nsmul_eq_mul]
    push_cast
    ring

/-! ### The real line: winding and shell -/

/-- The winding is the integer part of the ratio. -/
theorem winding_floor (X : ℤ) (M : ℕ) : ⌊(X : ℝ) / (M : ℝ)⌋ = X / (M : ℤ) := by
  rw [Int.floor_div_natCast, Int.floor_intCast]

/-- The shell is the fractional part of the ratio. -/
theorem shell_fract (X : ℤ) (M : ℕ) :
    Int.fract ((X : ℝ) / (M : ℝ)) = ((X % (M : ℤ) : ℤ) : ℝ) / (M : ℝ) :=
  Int.fract_div_intCast_eq_div_intCast_mod

/-- The circle keeps the shell: sources with one shell and any windings have
one phase. -/
theorem phase_forgets_winding (M : ℕ) [NeZero M] (r K : ℤ) :
    ZMod.toAddCircle ((r + (M : ℤ) * K : ℤ) : ZMod M) = ZMod.toAddCircle (r : ZMod M) := by
  simp

/-! ### From a circle reading back to the residue -/

/-- Distinct residues are at least one grid step apart on the circle. -/
theorem phase_separated (N : ℕ) [NeZero N] {r s : ZMod N} (h : r ≠ s) :
    (1 : ℝ) / N ≤ ‖ZMod.toAddCircle r - ZMod.toAddCircle s‖ := by
  rw [← map_sub]
  set u : T := ZMod.toAddCircle (r - s) with hu
  have hne : u ≠ 0 := by
    rw [hu, Ne, ZMod.toAddCircle_eq_zero, sub_eq_zero]
    exact h
  have hkill : N • u = 0 := by
    rw [hu, ← map_nsmul]
    simp
  have hfin : IsOfFinAddOrder u :=
    isOfFinAddOrder_iff_nsmul_eq_zero.mpr ⟨N, NeZero.pos N, hkill⟩
  have hord : addOrderOf u ≤ N :=
    Nat.le_of_dvd (NeZero.pos N) (addOrderOf_dvd_of_nsmul_eq_zero hkill)
  have hle := AddCircle.le_add_order_smul_norm_of_isOfFinAddOrder hfin hne
  have hN : (0 : ℝ) < N := Nat.cast_pos.mpr (NeZero.pos N)
  rw [div_le_iff₀ hN]
  calc (1 : ℝ) ≤ addOrderOf u • ‖u‖ := hle
    _ = (addOrderOf u : ℝ) * ‖u‖ := nsmul_eq_mul _ _
    _ ≤ (N : ℝ) * ‖u‖ :=
      mul_le_mul_of_nonneg_right (Nat.cast_le.mpr hord) (norm_nonneg u)
    _ = ‖u‖ * N := mul_comm _ _

/-- A circle reading closer than half a grid step to the phases of two
residues forces the residues to be equal. -/
theorem phase_readback (N : ℕ) [NeZero N] (θ : T) {r s : ZMod N}
    (hr : ‖ZMod.toAddCircle r - θ‖ < 1 / (2 * N))
    (hs : ‖ZMod.toAddCircle s - θ‖ < 1 / (2 * N)) : r = s := by
  by_contra h
  have hsep := phase_separated N h
  have htri : ‖ZMod.toAddCircle r - ZMod.toAddCircle s‖ ≤
      ‖ZMod.toAddCircle r - θ‖ + ‖ZMod.toAddCircle s - θ‖ := by
    simpa using norm_sub_le (ZMod.toAddCircle r - θ) (ZMod.toAddCircle s - θ)
  have hN : (0 : ℝ) < N := Nat.cast_pos.mpr (NeZero.pos N)
  have hsum : (1 : ℝ) / (2 * N) + 1 / (2 * N) = 1 / N := by
    field_simp
    ring
  linarith

/-- The explicit decoder on the real line: a real reading within half a grid
step of `X / N` rounds to the signed source itself, shell and winding. -/
theorem round_readback (X : ℤ) (N : ℕ) (hN : 0 < N) (y : ℝ)
    (h : |y - (X : ℝ) / N| < 1 / (2 * N)) : round ((N : ℝ) * y) = X := by
  have hN' : (0 : ℝ) < N := Nat.cast_pos.mpr hN
  have hd : |(N : ℝ) * y - X| < 1 / 2 := by
    have e : (N : ℝ) * y - X = N * (y - X / N) := by
      field_simp
    rw [e, abs_mul, abs_of_pos hN']
    calc (N : ℝ) * |y - X / N| < N * (1 / (2 * N)) := mul_lt_mul_of_pos_left h hN'
      _ = 1 / 2 := by field_simp
  obtain ⟨h1, h2⟩ := abs_lt.mp hd
  have key : (N : ℝ) * y = (X : ℝ) + (N * y - X) := by ring
  have hz : round ((N : ℝ) * y - X) = 0 :=
    round_eq_zero_iff.mpr ⟨by linarith, by linarith⟩
  rw [key, round_intCast_add, hz, add_zero]

/-- At exactly half a grid step two neighbouring sources are equally near. -/
theorem readback_margin_sharp (X : ℤ) (N : ℕ) (hN : 0 < N) :
    |((2 * X + 1 : ℤ) : ℝ) / (2 * N) - (X : ℝ) / N| = 1 / (2 * N) ∧
      |((2 * X + 1 : ℤ) : ℝ) / (2 * N) - ((X + 1 : ℤ) : ℝ) / N| = 1 / (2 * N) := by
  have hN' : (0 : ℝ) < N := Nat.cast_pos.mpr hN
  have hpos : (0 : ℝ) < 1 / (2 * N) := by positivity
  constructor
  · have e : ((2 * X + 1 : ℤ) : ℝ) / (2 * N) - (X : ℝ) / N = 1 / (2 * N) := by
      push_cast
      field_simp
      ring
    rw [e, abs_of_pos hpos]
  · have e : ((2 * X + 1 : ℤ) : ℝ) / (2 * N) - ((X + 1 : ℤ) : ℝ) / N = -(1 / (2 * N)) := by
      push_cast
      field_simp
      ring
    rw [e, abs_neg, abs_of_pos hpos]

/-- A circle reading within `1 / 60060` of the lane phases of two six-lane
signatures forces the signatures to be equal. -/
theorem lanes_readback (θ : T) {v w : Lanes}
    (hv : ‖lanePhase v - θ‖ < 1 / 60060) (hw : ‖lanePhase w - θ‖ < 1 / 60060) : v = w := by
  obtain ⟨r, rfl⟩ := coordinates.surjective v
  obtain ⟨s, rfl⟩ := coordinates.surjective w
  rw [lanePhase_coordinates] at hv hw
  have e : (1 : ℝ) / (2 * (selectedPrimary : ℕ)) = 1 / 60060 := by
    norm_num [selectedPrimary]
  have hrs : r = s :=
    phase_readback selectedPrimary θ (r := r) (s := s) (by rwa [e]) (by rwa [e])
  rw [hrs]

/-- At any stage of a schedule, a circle reading within half a stage step of
the stage phases of two points puts them in the same stage window. -/
theorem stage_readback {S : Schedule} (n : ℕ) (θ : T) {x y : G S}
    (hx : ‖hom (stagePhase S n) x - θ‖ < 1 / (2 * (S.stage n).val))
    (hy : ‖hom (stagePhase S n) y - θ‖ < 1 / (2 * (S.stage n).val)) :
    proj (S.stage n) x = proj (S.stage n) y :=
  phase_readback (S.stage n).val θ hx hy

end KElimination.ProfiniteObservations.SafeBasisPhase
