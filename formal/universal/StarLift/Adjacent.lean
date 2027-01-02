import StarLift

/-! The adjacent chart from the blueprint, reusing the kernel-checked source
    theorems. Both readings are authentic observations of the same signed X. -/
namespace StarLift

abbrev positiveAdjacent := KElimination.StarLift.positiveAdjacent
abbrev negativeAdjacent := KElimination.StarLift.negativeAdjacent

theorem positive_adjacent_congruence (X main source M : Int)
    (hm : main = X % M) (hs : source = X % (M + 1)) :
    positiveAdjacent main source M = (X / M) % (M + 1) :=
  KElimination.StarLift.positive_adjacent_congruence X main source M hm hs

theorem negative_adjacent_congruence (X main source M : Int)
    (hm : main = X % M) (hs : source = X % (M + 1)) :
    negativeAdjacent main source M = (-(X / M)) % (M + 1) :=
  KElimination.StarLift.negative_adjacent_congruence X main source M hm hs

theorem adjacent_kernel_equal (M k : Int) :
    (M * k) % (M + 1) = 0 ↔ k % (M + 1) = 0 :=
  KElimination.StarLift.adjacent_kernel_equal M k

end StarLift
