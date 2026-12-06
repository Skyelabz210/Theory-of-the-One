import ShadowPacketAudit
import checks.Order34Native

namespace MockThetaAnalytic.N02Finite

open Complex MeasureTheory Set
open KElimination KElimination.MockTheta KElimination.QuantumRadial ProfiniteObservations
open KElimination.SignedCoefficientAudit ShadowPacketAudit ShadowPeriod ShadowReadings

noncomputable section

def packetPeriod (q : Modes 4267 → ℤ) : ℂ :=
  ∫ t in Ioi (0 : ℝ), fktyVerticalKernel (-1/24) (-1/34) t *
    decodedThetaUpTo safeLanes q (fun _ => 1) (modeCount 4267) le_rfl (cuspRay t)

theorem packet_period_eq (packet : Packet 4267) (q : Modes 4267 → ℤ)
    (hauth : SamePackets safeLanes packet (observations (trueModes 4267)))
    (hrep : SamePackets safeLanes (observations q) packet) :
    packetPeriod q = recoveredPeriod (observe 4267 mockCoeff) (fun _ => 1) (-1/34) := by
  unfold packetPeriod recoveredPeriod recoveredTheta
  apply setIntegral_congr_fun measurableSet_Ioi
  intro t _
  exact congrArg (fun value => fktyVerticalKernel (-1/24) (-1/34) t * value)
    (decoded_theta_eq_consumer safeLanes packet q n02_width_and_mode_controls.2.2.2
      hauth hrep (fun _ => 1) (modeCount 4267) le_rfl (cuspRay t))

/-- The native signed order-34 endpoint with the decoded packet period. -/
def packetEndpoint (q : Modes 4267 → ℤ) (v : SafeBasisCRT.Lanes) (s : ℤ) (N10 : ℕ) : ℂ :=
  let p := Order34Readout.phase10 (Order34Native.shell v)
  let η := integerNome (1/10)
  integerNome (1/34) ^ Order34Readout.phase34 (Order34Native.shell v) s *
    (packetPeriod q +
      (Real.sqrt (17/5) : ℂ) * ((fktyScale * integerNome (-1/240)) *
        (Order34Native.packet10 N10 p / η^p))) /
    (fktyScale * integerNome (-1/816))

theorem packet_endpoint_eq (packet : Packet 4267) (q : Modes 4267 → ℤ)
    (hauth : SamePackets safeLanes packet (observations (trueModes 4267)))
    (hrep : SamePackets safeLanes (observations q) packet) {X : ℤ}
    {v : SafeBasisCRT.Lanes} {s : ℤ} (hsource : Order34Native.SameSource X v s) (N10 : ℕ) :
    packetEndpoint q v s N10 =
      recoveredTranslatedBoundary34 (observe 4267 mockCoeff) (Order34Source.observe X) N10 := by
  rw [← Order34Native.endpoint_eq _ hsource]
  unfold packetEndpoint Order34Native.endpoint
  rw [packet_period_eq packet q hauth hrep]

theorem packet_endpoint_tail_4267 (packet : Packet 4267) (q : Modes 4267 → ℤ)
    (hauth : SamePackets safeLanes packet (observations (trueModes 4267)))
    (hrep : SamePackets safeLanes (observations q) packet) {X : ℤ}
    {v : SafeBasisCRT.Lanes} {s : ℤ} (hsource : Order34Native.SameSource X v s)
    (N34 N10 : ℕ) (h34 : 17 ≤ N34) (h10 : 5 ≤ N10) :
    ‖packetEndpoint q v s N10 -
      Order34Source.translatedPacketValue (integerNome (1/34)) N34 510510
        Order34Source.exponent34 (Order34Source.observe X)‖ < 4/5 := by
  rw [packet_endpoint_eq packet q hauth hrep hsource]
  exact translated_tail_4267 X N34 N10 h34 h10

end
end MockThetaAnalytic.N02Finite

#print axioms MockThetaAnalytic.ShadowPacketAudit.decoded_theta_eq_consumer
#print axioms MockThetaAnalytic.translated_tail_4267
#print axioms MockThetaAnalytic.N02Finite.packet_period_eq
#print axioms MockThetaAnalytic.N02Finite.packet_endpoint_eq
#print axioms MockThetaAnalytic.N02Finite.packet_endpoint_tail_4267
