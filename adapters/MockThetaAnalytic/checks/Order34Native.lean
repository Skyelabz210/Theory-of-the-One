import checks.Order34Kernel
import checks.Order34Readout
import SafeBasisCRT

namespace MockThetaAnalytic.Order34Native
open KElimination KElimination.MockTheta KElimination.QuantumRadial KElimination.ResidueSeries
open ProfiniteObservations SafeBasisCRT Order34Readout ShadowReadings ShadowPeriod

/-- The inverse public CRT chart is used only when reading the shell. -/
def shell (v : Lanes) : ℤ := (coordinates.symm v).val

/-- Specification of a joint observation at an externally bound source event.
No test on the residues alone constructs this evidence for a designated source. -/
structure SameSource (X : ℤ) (v : Lanes) (s : ℤ) : Prop where
  primary : v = coordinates (X : ZMod selectedPrimary)
  sister : s = X % 60061

theorem shell_signed {X : ℤ} {v : Lanes} {s : ℤ} (h : SameSource X v s) :
    shell v = X % 30030 := by
  rw [shell, h.primary, RingEquiv.symm_apply_apply]
  letI : NeZero selectedPrimary := ⟨by decide⟩
  exact ZMod.val_intCast X

theorem readout_eq_oracle {X : ℤ} {v : Lanes} {s : ℤ} (h : SameSource X v s) :
    phase34 (shell v) s = Order34Source.exponent34 (Order34Source.observe X) ∧
      phase10 (shell v) = Order34Source.exponent10 (Order34Source.observe X) := by
  rw [shell_signed h, h.sister, (Order34Source.source_readout X).1,
    (Order34Source.source_readout X).2]
  exact phases_signed X

noncomputable section

/-- Shift each genuine order-ten packet using the transduced base exponent. -/
def packet10 (N : ℕ) (p : ℤ) : ℂ :=
  let η := integerNome (1/10)
  (-4) * sumBelow 30030 (fun n => uPacket η N 30030 n * η ^ ((p + n) % 10))

theorem packet10_signed (N : ℕ) (X : ℤ) :
    packet10 N (X % 10) = Order34Source.translatedPacketValue (integerNome (1/10)) N
      30030 Order34Source.exponent10 (Order34Source.observe X) := by
  unfold packet10 Order34Source.translatedPacketValue
  dsimp only
  apply congrArg (fun z : ℂ => (-4) * z)
  apply sumBelow_congr
  intro n _
  dsimp only
  rw [Order34Source.translate_observe, (Order34Source.source_readout _).2, Int.emod_add_emod]

/-- The output phase rotates the numerator before the order-34 scale is divided out. -/
def endpoint {D : ℕ} (reading : Prefix D) (v : Lanes) (s : ℤ) (N10 : ℕ) : ℂ :=
  let p := phase10 (shell v)
  let η := integerNome (1/10)
  integerNome (1/34) ^ phase34 (shell v) s *
    (recoveredPeriod reading (fun _ => 1) (-1/34) +
      (Real.sqrt (17/5) : ℂ) * ((fktyScale * integerNome (-1/240)) * (packet10 N10 p / η^p))) /
    (fktyScale * integerNome (-1/816))

theorem endpoint_eq {D : ℕ} (reading : Prefix D) {X : ℤ} {v : Lanes} {s : ℤ}
    (h : SameSource X v s) (N10 : ℕ) :
    endpoint reading v s N10 = recoveredTranslatedBoundary34 reading (Order34Source.observe X) N10 := by
  have hp := readout_eq_oracle h
  unfold endpoint recoveredTranslatedBoundary34
  dsimp only
  rw [hp.1, hp.2, (Order34Source.source_readout X).2, packet10_signed]
  exact mul_div_assoc _ _ _

theorem translated_tail {X : ℤ} {v : Lanes} {s : ℤ} (h : SameSource X v s)
    (N34 N10 : ℕ) (h34 : 17 ≤ N34) (h10 : 5 ≤ N10) :
    ‖endpoint (observe 4267 mockCoeff) v s N10 -
      Order34Source.translatedPacketValue (integerNome (1/34)) N34 510510
        Order34Source.exponent34 (Order34Source.observe X)‖ < 4/5 := by
  rw [endpoint_eq _ h]
  exact translated_tail_4267 X N34 N10 h34 h10

/-- The shorter authentic prefix has the same analytic radius for every signed source. -/
theorem translated_tail_1617 {X : ℤ} {v : Lanes} {s : ℤ} (h : SameSource X v s)
    (N34 N10 : ℕ) (h34 : 17 ≤ N34) (h10 : 5 ≤ N10) :
    ‖endpoint (observe 1617 mockCoeff) v s N10 -
      Order34Source.translatedPacketValue (integerNome (1/34)) N34 510510
        Order34Source.exponent34 (Order34Source.observe X)‖ < 4/5 := by
  rw [endpoint_eq _ h]
  exact MockThetaAnalytic.translated_tail_1617 X N34 N10 h34 h10

end
end MockThetaAnalytic.Order34Native
