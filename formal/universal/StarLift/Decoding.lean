import StarLift.Adjacent

/-! Exact decoding depends on a public finite window containing the winding. -/
namespace StarLift

abbrev decodeNegative := KElimination.StarLift.decodeNegative

theorem negative_decode_exact (k A lo : Int)
    (hlower : lo ≤ k) (hupper : k < lo + A) :
    decodeNegative ((-k) % A) A lo = k :=
  KElimination.StarLift.negative_decode_exact k A lo hlower hupper

theorem positive_adjacent_exact_source_window (X main source M : Int)
    (hM : 0 < M) (hm : main = X % M) (hs : source = X % (M + 1))
    (hlower : 0 ≤ X) (hupper : X < M * (M + 1)) :
    positiveAdjacent main source M = X / M :=
  KElimination.StarLift.positive_adjacent_exact_source_window X main source M hM hm hs hlower hupper

end StarLift
