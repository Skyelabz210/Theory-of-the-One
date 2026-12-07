import CrankComposeFinal
import N02Finite

namespace MockThetaAnalytic.N02CrankLive

open KElimination KElimination.MockTheta KElimination.MockThetaShadow
open KElimination.CrankShadowRecurrence KElimination.SignedCoefficientAudit
open KElimination.QuantumRadial ProfiniteObservations
open ShadowPacketAudit ShadowPeriod ShadowReadings

/-- Read the Euler-square convolution of the singleton-corrected ordinary crank
at the original partition degree. Preserve every square-mode label, including zero slots. -/
def crankMode (D : ℕ) (m : Modes D) : ℤ :=
  let square := m.val * m.val
  if square % 24 = 1 then 4 * weighted D (square / 24) else 0

theorem crank_mode_eq_true (D : ℕ) (m : Modes D) :
    crankMode D m = trueModes D m := by
  have hm : m.val ≤ (24*D+1).sqrt := by
    have h := m.isLt
    unfold modeCount at h
    omega
  have hs : m.val*m.val ≤ 24*D+1 := Nat.le_sqrt.mp hm
  rw [trueModes, ShadowReconstruction.mock_shadowMode_eq_cutoff, if_pos hm]
  unfold crankMode
  dsimp only
  split
  next h =>
    have hd : m.val*m.val / 24 ≤ D := by omega
    have hsq : 24*(m.val*m.val / 24)+1 = m.val*m.val := by omega
    rw [← CrankCompose.all_degree_crank_shadow D _ hd, unary, hsq, shadowCoeff_square]
  next h =>
    have hz : shadowCoeff (m.val*m.val) = 0 := by
      by_contra hn
      exact h (shadowCoeff_mod_24 _ hn)
    rw [shadowCoeff_square] at hz
    rw [hz, mul_zero]

theorem crank_packet_authentic (D : ℕ) (lanes : List ℕ) :
    SamePackets lanes (observations (crankMode D)) (observations (trueModes D)) := by
  intro m p _
  simp only [observations, crank_mode_eq_true]

theorem crank_decoded_theta {D : ℕ} (lanes : List ℕ) (q : Modes D → ℤ)
    (hw : 2 * radius D < (CoupledAnchors.anchorLCM lanes : ℤ))
    (hr : SamePackets lanes (observations q) (observations (crankMode D)))
    (w : ShadowHecke.Phase → ℂ) (N : ℕ) (hN : N ≤ modeCount D) (u : ℂ) :
    decodedThetaUpTo lanes q w N hN u = recoveredThetaUpTo (observe D mockCoeff) w N u :=
  decoded_theta_eq_consumer lanes _ q hw (crank_packet_authentic D lanes) hr w N hN u

theorem crank_endpoint_eq (q : Modes 4267 → ℤ)
    (hr : SamePackets safeLanes (observations q) (observations (crankMode 4267)))
    {X : ℤ} {v : SafeBasisCRT.Lanes} {s : ℤ} (hx : Order34Native.SameSource X v s)
    (N10 : ℕ) :
    N02Finite.packetEndpoint q v s N10 =
      recoveredTranslatedBoundary34 (observe 4267 mockCoeff) (Order34Source.observe X) N10 :=
  N02Finite.packet_endpoint_eq _ q (crank_packet_authentic _ _) hr hx N10

theorem crank_endpoint_tail (q : Modes 4267 → ℤ)
    (hr : SamePackets safeLanes (observations q) (observations (crankMode 4267)))
    {X : ℤ} {v : SafeBasisCRT.Lanes} {s : ℤ} (hx : Order34Native.SameSource X v s)
    (N34 N10 : ℕ) (h34 : 17 ≤ N34) (h10 : 5 ≤ N10) :
    ‖N02Finite.packetEndpoint q v s N10 -
      Order34Source.translatedPacketValue (integerNome (1/34)) N34 510510
        Order34Source.exponent34 (Order34Source.observe X)‖ < 4/5 :=
  N02Finite.packet_endpoint_tail_4267 _ q (crank_packet_authentic _ _) hr hx N34 N10 h34 h10

end MockThetaAnalytic.N02CrankLive
