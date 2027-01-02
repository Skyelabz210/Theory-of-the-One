import StarLift

/-! The common divisor and inverse certificate are explicit hypotheses.
    The theorem includes divisibility of the signed reading difference. -/
namespace StarLift

abbrev negativeNonunitQuery := KElimination.StarLift.negativeNonunitQuery

theorem negative_nonunit_chart_query (X r chart source M A d inverse k : Int)
    (hsource : X = r + M * k) (hchart : chart = r % A) (hs : source = X % A)
    (hd : d ≠ 0) (hM : d ∣ M) (hA : d ∣ A)
    (hinv : (inverse * (M / d)) % (A / d) = 1 % (A / d)) :
    d ∣ source - chart ∧
      negativeNonunitQuery chart source A d inverse = (-k) % (A / d) :=
  KElimination.StarLift.negative_nonunit_chart_query X r chart source M A d inverse k
    hsource hchart hs hd hM hA hinv

end StarLift
