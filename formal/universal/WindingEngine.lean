import ProfiniteObservations
import IntegerSpecialization

/-!
# Transduction on a fixed primary tray

The fifth operator transports a source signature to finite target lanes.
Its inputs are target-sized readings of the base point and winding evidence.
The signed integer in the correctness theorem specifies the source. It is
absent from the operator's state.
-/

namespace KElimination.WindingEngine

open IntegerSpecialization ProfiniteObservations

/-- The public inverse certificate for both orientations of a unit star. -/
theorem star_inverse (M c sign : Int) (hs : sign = 1 ∨ sign = -1) :
    ((-sign * c) * M) % (c * M + sign) = 1 % (c * M + sign) := by
  rw [Int.emod_eq_emod_iff_emod_sub_eq_zero, ← Int.dvd_iff_emod_eq_zero]
  refine ⟨-sign, ?_⟩
  rcases hs with rfl | rfl <;> grind

/-- The two observed readings recover the signed source winding modulo a
general star anchor; the multiplier specializes to ±1 for adjacent anchors. -/
theorem star_winding (M c sign X : Int) (hs : sign = 1 ∨ sign = -1) :
    query (X % M) (X % (c * M + sign)) (c * M + sign) (-sign * c) =
      (X / M) % (c * M + sign) :=
  query_of_decomposition X _ _ _ _ _ _ (Int.emod_add_mul_ediv X M).symm rfl
    (star_inverse M c sign hs)

/-- The exact amount of winding information a single target can observe.
The supplied representative may differ from the source winding. -/
theorem transduction_lane_iff (M b : Nat) (hb : 0 < b) (r k q : Int) :
    targetLaneProjection (r % b) q ((M : Int) % b) b = (r + (M : Int) * k) % b ↔
      quotientObservation (reducedTargetPeriod M b) q =
        quotientObservation (reducedTargetPeriod M b) k := by
  rw [target_lane_projection_eq r _ q M _ b rfl rfl,
    target_projection_of_decomposition (r + (M : Int) * q) r q M b rfl,
    Int.emod_eq_emod_iff_emod_sub_eq_zero, ← Int.dvd_iff_emod_eq_zero,
    quotient_observation_eq_iff]
  have h : r + (M : Int) * q - (r + (M : Int) * k) = (M : Int) * (q - k) := by
    grind
  rw [h]
  exact CoupledAnchors.int_reduced_kernel M b (q - k) hb

/-- Each target requests its own evidence. The list preserves target order,
including repeated moduli. No earlier target is an input to a later target. -/
def transduceTray (M : Nat) (targets : List Nat) (baseView liftView : Nat → Int) : List Int :=
  targets.map fun b => targetLaneProjection (baseView b) (liftView b) ((M : Int) % b) b

/-- A transduced tray is the signature of its signed source exactly when each
requested winding view is correct at that lane's reduced target period.
The base views must come from the same Euclidean representative. -/
theorem transduction_signature_iff (M : Nat) (targets : List Nat) (X : Int)
    (baseView liftView : Nat → Int) (hpos : ∀ b ∈ targets, 0 < b)
    (hbase : ∀ b ∈ targets, baseView b = (X % M) % b) :
    transduceTray M targets baseView liftView = targets.map (fun b : Nat => X % (b : Int)) ↔
      ∀ b ∈ targets, quotientObservation (reducedTargetPeriod M b) (liftView b) =
        quotientObservation (reducedTargetPeriod M b) (X / M) := by
  have dec : X % M + (M : Int) * (X / M) = X := Int.emod_add_mul_ediv _ _
  simp only [transduceTray, List.map_inj_left]
  have lane (b : Nat) (hb : b ∈ targets) :
      targetLaneProjection (baseView b) (liftView b) ((M : Int) % b) b = X % b ↔
        quotientObservation (reducedTargetPeriod M b) (liftView b) =
          quotientObservation (reducedTargetPeriod M b) (X / M) := by
    rw [hbase b hb]
    simpa only [dec] using transduction_lane_iff M b (hpos b hb) (X % M) (X / M) (liftView b)
  exact ⟨fun h b hb => (lane b hb).mp (h b hb), fun h b hb => (lane b hb).mpr (h b hb)⟩

/-- Compose the observed nonunit winding query with the fifth operator.
The inverse is public. The only source-dependent inputs used by the expression
are the target and anchor views of the shell, and the source's sister reading. -/
theorem transduction_from_sister (M A b : Nat) (hA : 0 < A) (hb : 0 < b) (X u : Int)
    (hinv : (u * ((M / M.gcd A : Nat) : Int)) % ((A / M.gcd A : Nat) : Int) =
      1 % ((A / M.gcd A : Nat) : Int))
    (hcover : reducedTargetPeriod M b ∣ A / M.gcd A) :
    targetLaneProjection ((X % M) % b)
      (nonunitQuery ((X % M) % A) (X % A) A (M.gcd A) u) ((M : Int) % b) b = X % b := by
  have hd := Nat.gcd_pos_of_pos_right M hA
  have hperiod := (reduced_target_dvd_iff _ _ _ hb).mp hcover
  apply nonunit_chart_target_lane_transport X (X % M) _ _ (X / M) _ M A (M.gcd A) u _ b
    (Int.emod_add_mul_ediv X M).symm rfl rfl rfl rfl
  · omega
  · exact Int.ofNat_dvd.mpr (Nat.gcd_dvd_left M A)
  · exact Int.ofNat_dvd.mpr (Nat.gcd_dvd_right M A)
  · exact hinv
  · simpa only [Int.natCast_mul, Int.natCast_ediv] using Int.ofNat_dvd.mpr hperiod

/-- A constructive observation for any requested reduced precision. Obtaining
a genuine reading at this sister modulus is a separate producer obligation. -/
theorem scaled_sister_resolution (M h : Nat) (hM : 0 < M) :
    CoupledAnchors.resolution M [M * h] = h := by
  simp [CoupledAnchors.resolution, CoupledAnchors.anchorLCM, hM]

/-- For every positive target, the unbroken six-lane primary admits a
sufficient same-source sister observation, including shared-prime powers. -/
theorem selected_target_accessible (b : Nat) (hb : 0 < b) (r : Int) :
    let h := reducedTargetPeriod selectedPrimary b
    ∃ answer : ExactObservation.Observed (anchorObservation selectedPrimary [selectedPrimary * h] r) → Int,
      ∀ k, answer (ExactObservation.reading (anchorObservation selectedPrimary [selectedPrimary * h] r) k) =
        affineTarget selectedPrimary b r k := by
  dsimp only
  apply (combined_target_recoverable_iff _ _ _ _ hb ?_).mpr
  · rw [scaled_sister_resolution _ _ (by decide : 0 < selectedPrimary)]
    exact Nat.dvd_refl _
  · intro a ha
    obtain rfl := List.mem_singleton.mp ha
    exact Nat.mul_pos (by decide : 0 < selectedPrimary) (reduced_target_period_pos _ _ hb)

/-- Heterogeneous updates preserve every compatible input pair precisely when
both induce the same update on their shared quotient. Lane arguments are
canonicalized before the respective updates. -/
theorem phase_lock_updates_iff (A B : Nat) (left right : Int → Int) :
    let d : Int := Nat.gcd A B
    (∀ x y : Int, x % d = y % d → left (x % A) % d = right (y % B) % d) ↔
      ∃ shared : Int → Int, (∀ x : Int, left (x % A) % d = shared (x % d)) ∧
        (∀ y : Int, right (y % B) % d = shared (y % d)) := by
  dsimp only
  let d : Int := Nat.gcd A B
  constructor
  · intro h
    refine ⟨fun t => right (t % B) % d, ?_, ?_⟩
    · intro x
      exact h x (x % d) (Int.emod_emod x d).symm
    · intro y
      exact (h y y rfl).symm.trans (h y (y % d) (Int.emod_emod y d).symm)
  · rintro ⟨shared, hl, hr⟩ x y hxy
    rw [hl, hr, hxy]

end KElimination.WindingEngine

#print axioms KElimination.WindingEngine.star_inverse
#print axioms KElimination.WindingEngine.star_winding
#print axioms KElimination.WindingEngine.transduction_lane_iff
#print axioms KElimination.WindingEngine.transduction_signature_iff
#print axioms KElimination.WindingEngine.transduction_from_sister
#print axioms KElimination.WindingEngine.scaled_sister_resolution
#print axioms KElimination.WindingEngine.selected_target_accessible
#print axioms KElimination.WindingEngine.phase_lock_updates_iff
