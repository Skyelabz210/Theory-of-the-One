import OriginalCoefficientAudit

namespace KElimination.RootPacketAudit

open Lean.Grind ResidueSeries ProfiniteObservations CoupledAnchors OriginalCoefficientAudit

universe u
variable {R : Type u} [CommRing R]

/-- Use each named packet definition, rather than supplying an oracle array. -/
def namedPacket : Original → R → Nat → Nat → Nat → R
  | .f => MockTheta.mockWeightedPacket
  | .phi => MockThetaPhi.phiWeightedPacket
  | .psi => MockThetaPsi.psiWeightedPacket
  | .chi => MockThetaChi.chiWeightedPacket
  | .fifthZero s => MockThetaFifthZero.weightedPacket s
  | .fifthOne s => MockThetaFifthOne.weightedPacket s
  | .seventh s => MockThetaSeventh.weightedPacket s

def namedPolynomial : Original → Nat → R → R
  | .f => MockTheta.mockPolynomial
  | .phi => MockThetaPhi.phiPolynomial
  | .psi => MockThetaPsi.psiPolynomial
  | .chi => MockThetaChi.chiPolynomial
  | .fifthZero s => MockThetaFifthZero.polynomial s
  | .fifthOne s => MockThetaFifthOne.polynomial s
  | .seventh s => MockThetaSeventh.polynomial s

theorem named_packet_is_weighted (s : Original) (t : R) (N M r : Nat) :
    namedPacket s t N M r = weightedPacket (coefficient s) (fun d => t ^ d) N M r := by
  cases s <;> rfl

theorem named_polynomial_coefficients (s : Original) (N : Nat) (q : R) :
    namedPolynomial s N q = sumBelow N (fun d => coefficient s d * q ^ d) := by
  cases s <;> rfl

theorem named_packet_refinement (s : Original) (t : R) (N m P r : Nat)
    (hP : 0 < P) (hdiv : m ∣ P) :
    sumBelow P (fun k => if k % m = r then namedPacket s t N P k else 0) =
      namedPacket s t N m r := by
  simp only [named_packet_is_weighted]
  exact weightedPacket_refinement (coefficient s) (fun d => t ^ d) N m P r hP hdiv

theorem named_coupled_root (s : Original) (t z : R) (N M b : Nat)
    (anchors : List Nat) (r : Int) (hM : 0 < M) (hb : 0 < b)
    (hpos : ∀ a ∈ anchors, 0 < a)
    (hquery : ExactObservation.FiberConstant (anchorObservation M anchors r)
      (affineTarget M b r)) (hz : z ^ b = 1) :
    sumBelow (M * resolution M anchors) (fun k =>
      namedPacket s t N (M * resolution M anchors) k * z ^ k) =
      namedPolynomial s N (t*z) := by
  cases s with
  | f => exact MockTheta.mockTheta_from_coupled_anchors t z N M b anchors r hM hb hpos hquery hz
  | phi => exact MockThetaPhi.phi_from_coupled_anchors t z N M b anchors r hM hb hpos hquery hz
  | psi => exact MockThetaPsi.psi_from_coupled_anchors t z N M b anchors r hM hb hpos hquery hz
  | chi => exact MockThetaChi.chi_from_coupled_anchors t z N M b anchors r hM hb hpos hquery hz
  | fifthZero s => exact MockThetaFifthZero.from_coupled_anchors s t z N M b anchors r hM hb hpos hquery hz
  | fifthOne s => exact MockThetaFifthOne.from_coupled_anchors s t z N M b anchors r hM hb hpos hquery hz
  | seventh s => exact MockThetaSeventh.from_coupled_anchors s t z N M b anchors r hM hb hpos hquery hz

/-- Target phase precision as actual divisibility at the coupled period. -/
theorem query_iff_period (M b : Nat) (anchors : List Nat) (r : Int)
    (hb : 0 < b) (hpos : ∀ a ∈ anchors, 0 < a) :
    ExactObservation.FiberConstant (anchorObservation M anchors r) (affineTarget M b r) ↔
      b ∣ M * resolution M anchors := by
  rw [combined_target_fiber_constant_iff M b anchors r hb hpos]
  exact reduced_target_dvd_iff M b (resolution M anchors) hb

/-- Exact root-facing sum using the smaller b-bucket pushforward. -/
theorem root_via_refined_packets (s : Original) (t z : R) (N b P : Nat)
    (hb : 0 < b) (hP : 0 < P) (hdiv : b ∣ P) (hz : z ^ b = 1) :
    sumBelow P (fun k => namedPacket s t N P k * z ^ k) =
      sumBelow b (fun k => namedPacket s t N b k * z ^ k) ∧
    sumBelow b (fun k => namedPacket s t N b k * z ^ k) = namedPolynomial s N (t*z) := by
  simp only [named_packet_is_weighted, named_polynomial_coefficients]
  have hsmall := finite_root_evaluation (coefficient s) t z N b hb hz
  exact ⟨(finite_root_evaluation_of_dvd (coefficient s) t z N b P hP hdiv hz).trans hsmall.symm,
    hsmall⟩

def extendedAnchors : List Nat := [60061, 4, 121, 60061]

theorem exact_period_controls :
    30030 * resolution 30030 [60061] = 1803631830 ∧
    30030 * resolution 30030 extendedAnchors = 39679900260 ∧
    (¬ 34 ∣ (30030 : Nat)) ∧
    34 ∣ (1803631830 : Nat) ∧ (¬ 68 ∣ (1803631830 : Nat)) ∧
    68 ∣ (39679900260 : Nat) := by decide +kernel

theorem missed_phase_alias :
    anchorObservation 30030 [60061] 0 0 = anchorObservation 30030 [60061] 0 60061 ∧
      affineTarget 30030 68 0 0 ≠ affineTarget 30030 68 0 60061 := by decide

/-- Actual third-order psi, N=3. The two mutants give different integers. -/
theorem dropped_weight_and_bad_period :
    namedPolynomial .psi 3 (-2 : Int) = 2 ∧
    sumBelow 2 (fun r => namedPacket .psi (2 : Int) 3 2 r * (-1 : Int)^r) = 2 ∧
    sumBelow 2 (fun r => namedPacket .psi (1 : Int) 3 2 r * (-1 : Int)^r) = 0 ∧
    sumBelow 1 (fun r => namedPacket .psi (2 : Int) 3 1 r * (-1 : Int)^r) = 6 := by
  decide +kernel

end KElimination.RootPacketAudit

#print axioms KElimination.RootPacketAudit.named_packet_is_weighted
#print axioms KElimination.RootPacketAudit.named_polynomial_coefficients
#print axioms KElimination.RootPacketAudit.named_packet_refinement
#print axioms KElimination.RootPacketAudit.named_coupled_root
#print axioms KElimination.RootPacketAudit.query_iff_period
#print axioms KElimination.RootPacketAudit.root_via_refined_packets
#print axioms KElimination.RootPacketAudit.exact_period_controls
#print axioms KElimination.RootPacketAudit.missed_phase_alias
#print axioms KElimination.RootPacketAudit.dropped_weight_and_bad_period
