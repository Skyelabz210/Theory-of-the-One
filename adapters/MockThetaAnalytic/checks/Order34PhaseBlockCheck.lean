import FKTYCuspModes

namespace MockThetaAnalytic

/-- Every full block in the unweighted cusp phase has zero complex sum. -/
theorem fktyCuspPhase_block288 (start : ℕ) :
    ∑ j ∈ Finset.range 288, fktyCuspPhase (start+j) = 0 := by
  rw [show 288 = 144 + 144 by decide, Finset.sum_range_add]
  simp only [show ∀ j : ℕ, start + (144 + j) = (start + j) + 144 by omega,
    fktyCuspPhase_add_144, Finset.sum_neg_distrib, add_neg_cancel]

end MockThetaAnalytic

#print axioms MockThetaAnalytic.fktyCuspPhase_add_144
#print axioms MockThetaAnalytic.fktyCuspPhase_block288
