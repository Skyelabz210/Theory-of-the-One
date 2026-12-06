import ShadowPeriod
import SignedCoefficientAudit

namespace MockThetaAnalytic.ShadowPacketAudit

open KElimination KElimination.MockTheta KElimination.MockThetaShadow
open KElimination.SignedCoefficientAudit KElimination.CoupledAnchors KElimination.IntegerSpecialization
open ShadowReadings ShadowHecke ShadowConvergence

noncomputable section

/-- The radius depends on the public source cutoff, before reading a coefficient. -/
def radius (D : ℕ) : ℤ := 4 * ((24*D+1).sqrt : ℤ)

abbrev Modes (D : ℕ) := Fin (ShadowPeriod.modeCount D)
abbrev Packet (D : ℕ) := Modes D → ℕ → ℤ

def observations {D : ℕ} (a : Modes D → ℤ) : Packet D :=
  fun m p => a m % (p : ℤ)

def trueModes (D : ℕ) (m : Modes D) : ℤ :=
  shadowMode (observe D mockCoeff) m.val

/-- Equality on the entire ordered mode prefix and all admitted lanes. -/
def SamePackets {D : ℕ} (lanes : List ℕ) (a b : Packet D) : Prop :=
  ∀ m p, p ∈ lanes → a m p = b m p

theorem complete_packets_alias_iff {D : ℕ} (lanes : List ℕ) (a b : Modes D → ℤ) :
    SamePackets lanes (observations a) (observations b) ↔
      ∀ m, (anchorLCM lanes : ℤ) ∣ a m - b m := by
  unfold SamePackets
  exact forall_congr' fun m => source_readings_iff lanes (a m) (b m)

theorem true_mode_bound (D : ℕ) (m : Modes D) :
    Closed (-radius D) (radius D) (trueModes D m) := by
  have hm : m.val ≤ (24*D+1).sqrt := by
    have h := m.isLt
    unfold ShadowPeriod.modeCount at h
    omega
  rw [trueModes, ShadowReconstruction.mock_shadowMode_eq_cutoff, if_pos hm]
  have h := shadowWeight_natAbs_le m.val
  unfold radius
  omega

/-- A chosen integer representative is decoded only at the finite boundary. -/
def decode {D : ℕ} (lanes : List ℕ) (q : Modes D → ℤ) (m : Modes D) : ℤ :=
  windowDecode (q m % (anchorLCM lanes : ℤ)) (anchorLCM lanes) (-radius D)

theorem signed_modes_exact {D : ℕ} (lanes : List ℕ) (packet : Packet D)
    (q : Modes D → ℤ) (hwidth : 2 * radius D < (anchorLCM lanes : ℤ))
    (hauth : SamePackets lanes packet (observations (trueModes D)))
    (hrep : SamePackets lanes (observations q) packet) (m : Modes D) :
    decode lanes q m = trueModes D m := by
  unfold decode
  apply decode_bound lanes (-radius D) (radius D) _ _ (by omega) (true_mode_bound D m)
  intro p hp
  exact (hrep m p hp).trans (hauth m p hp)

/-- Fourier sectors use the signed phase label in the actual reconstruction. -/
def decodedSector {D : ℕ} (lanes : List ℕ) (q : Modes D → ℤ)
    (r : Phase) (v : ℂ) : ℂ :=
  ∑ m : Modes D, if phase m.val = r then (decode lanes q m : ℂ) * v^(m.val*m.val) else 0

theorem decoded_sector_eq_reconstruct {D : ℕ} (lanes : List ℕ) (packet : Packet D)
    (q : Modes D → ℤ) (hwidth : 2 * radius D < (anchorLCM lanes : ℤ))
    (hauth : SamePackets lanes packet (observations (trueModes D)))
    (hrep : SamePackets lanes (observations q) packet) (r : Phase) (v : ℂ) :
    decodedSector lanes q r v = ShadowReconstruction.reconstruct (observe D mockCoeff) r v := by
  unfold decodedSector ShadowReconstruction.reconstruct
  rw [← Fin.sum_univ_eq_sum_range]
  exact Finset.sum_congr rfl fun m _ => by
    rw [signed_modes_exact lanes packet q hwidth hauth hrep m, trueModes]

/-- Finite FKTY consumer with its original normalization and weighted sectors. -/
def decodedThetaUpTo {D : ℕ} (lanes : List ℕ) (q : Modes D → ℤ)
    (w : Phase → ℂ) (N : ℕ) (hN : N ≤ ShadowPeriod.modeCount D) (u : ℂ) : ℂ :=
  (∑ m : Fin N, w (phase m.val) * (decode lanes q (Fin.castLE hN m) : ℂ) *
    shadowNome u ^ (m.val ^ 2)) / 2

theorem decoded_theta_eq_consumer {D : ℕ} (lanes : List ℕ) (packet : Packet D)
    (q : Modes D → ℤ) (hwidth : 2 * radius D < (anchorLCM lanes : ℤ))
    (hauth : SamePackets lanes packet (observations (trueModes D)))
    (hrep : SamePackets lanes (observations q) packet)
    (w : Phase → ℂ) (N : ℕ) (hN : N ≤ ShadowPeriod.modeCount D) (u : ℂ) :
    decodedThetaUpTo lanes q w N hN u =
      ShadowPeriod.recoveredThetaUpTo (observe D mockCoeff) w N u := by
  unfold decodedThetaUpTo ShadowPeriod.recoveredThetaUpTo
  rw [← Fin.sum_univ_eq_sum_range]
  congr 1
  exact Finset.sum_congr rfl fun m _ => by
    rw [signed_modes_exact lanes packet q hwidth hauth hrep (Fin.castLE hN m), trueModes]
    rfl

theorem n02_width_and_mode_controls :
    ShadowPeriod.modeCount 1617 = 198 ∧ ShadowPeriod.modeCount 4267 = 321 ∧
      2 * radius 1617 < (anchorLCM safeLanes : ℤ) ∧
      2 * radius 4267 < (anchorLCM safeLanes : ℤ) := by
  decide +kernel

theorem first_cutoff_support_control :
    shadowMode (observe 0 mockCoeff) 5 = 0 ∧
    shadowMode (observe 1 mockCoeff) 5 = -20 := by
  rw [ShadowReconstruction.mock_shadowMode_eq_cutoff, ShadowReconstruction.mock_shadowMode_eq_cutoff]
  decide +kernel

theorem finite_fixture_modes :
    (List.finRange (ShadowPeriod.modeCount 15)).map (trueModes 15) =
      [0,4,0,0,0,-20,0,28,0,0,0,-44,0,52,0,0,0,-68,0,76] := by
  have he : trueModes 15 = fun m => 4 * shadowWeight m.val := by
    funext m
    rw [trueModes, ShadowReconstruction.mock_shadowMode_eq_cutoff, if_pos]
    have hm := m.isLt
    unfold ShadowPeriod.modeCount at hm
    omega
  rw [he]
  decide +kernel

theorem missing_signed_weight_control :
    (shadowWeight 11 * 4) % 11 = 0 ∧
    (shadowWeight 11 * 4) % 2 = 0 ∧
    (shadowWeight 11 * 4) % 3 ≠ 0 ∧
    shadowWeight 11 * 4 = -44 := by decide

theorem equality_width_control :
    SameLanes safeLanes (-15015) 15015 ∧ (-15015 : ℤ) ≠ 15015 := by
  constructor
  · have h := alias_at_width safeLanes (-15015)
    have he : -15015 + (anchorLCM safeLanes : ℤ) = 15015 := by decide
    rw [he] at h
    exact fun p hp => (h p hp).symm
  · decide

end

end MockThetaAnalytic.ShadowPacketAudit

#print axioms MockThetaAnalytic.ShadowPacketAudit.complete_packets_alias_iff
#print axioms MockThetaAnalytic.ShadowPacketAudit.true_mode_bound
#print axioms MockThetaAnalytic.ShadowPacketAudit.signed_modes_exact
#print axioms MockThetaAnalytic.ShadowPacketAudit.decoded_sector_eq_reconstruct
#print axioms MockThetaAnalytic.ShadowPacketAudit.decoded_theta_eq_consumer
#print axioms MockThetaAnalytic.ShadowPacketAudit.n02_width_and_mode_controls
#print axioms MockThetaAnalytic.ShadowPacketAudit.first_cutoff_support_control
#print axioms MockThetaAnalytic.ShadowPacketAudit.finite_fixture_modes
#print axioms MockThetaAnalytic.ShadowPacketAudit.missing_signed_weight_control
#print axioms MockThetaAnalytic.ShadowPacketAudit.equality_width_control
#print axioms MockThetaAnalytic.ShadowReconstruction.mock_shadowMode_eq_cutoff
#print axioms MockThetaAnalytic.ShadowReconstruction.mock_reconstruct_xiHalf_uniform
#print axioms MockThetaAnalytic.xiHalf_mockCompletion
