import FOREvenRoot
import SafeBasisPhase
import Mathlib.Analysis.SpecialFunctions.Complex.CircleAddChar

/-! Schedule stages, their roots of unity and the radial limit.

A stage of a directed sister-tray schedule reads residues modulo its period.
The stage phase sends such a residue to a power of one primitive root of
unity. When the stage period is divisible by an even order `2k`, the
coefficient packets on those residues, paired with a primitive `2k`th root,
converge radially to the boundary value. A cofinal schedule reaches
every even order. Reaching every even order is the same as cofinality. -/

noncomputable section
namespace MockThetaAnalytic.ScheduleRadial

open Complex Filter KElimination.QuantumRadial KElimination.ProfiniteObservations
open KElimination.ProfiniteObservations.SisterSchedule
open KElimination.ProfiniteObservations.ScheduleCharacters
open scoped Topology Real

variable (S : Schedule)

/-! ### What the radial theorems require of a schedule -/

/-- A schedule reaches every even order exactly when it is cofinal. -/
theorem cofinal_iff_covers_even : S.Cofinal ↔ ∀ k : ℕ, 0 < k → S.Covers (2 * k) := by
  constructor
  · intro h k hk
    exact h (2 * k) (by omega)
  · intro h b hb
    exact S.covers_of_dvd (Dvd.intro_left 2 rfl) (h b hb)

/-! ### From one stage to the boundary value -/

/-- A stage whose period is divisible by `2k` supplies packets that converge
radially at any primitive `2k`th root. -/
theorem stage_fPackets_tendsto_boundary {ζ : ℂ} {k n : ℕ} (hk : 0 < k)
    (hζ : IsPrimitiveRoot ζ (2 * k)) (hn : 2 * k ∣ S.period n)
    (r : ℕ → ℝ) (hr : ∀ j, 0 < r j ∧ r j < 1) (hlim : Tendsto r atTop (𝓝[<] (1 : ℝ))) :
    ∃ K : ℕ → ℕ, (∀ j, j ≤ K j) ∧ ∀ N : ℕ → ℕ, (∀ j, K j ≤ N j) →
      Tendsto (fun j => fPacketAtRadius (N j) (S.period n) (r j) ζ -
        (-1 : ℂ) ^ k * radialB ((r j : ℂ) * ζ)) atTop (𝓝 (boundaryValue k ζ)) :=
  fPackets_tendsto_boundary hk hζ (S.positive n) hn r hr hlim

/-- Once an even order is covered, every later stage supplies the packets. -/
theorem covered_fPackets_tendsto_boundary {ζ : ℂ} {k : ℕ} (hk : 0 < k)
    (hζ : IsPrimitiveRoot ζ (2 * k)) (hc : S.Covers (2 * k))
    (r : ℕ → ℝ) (hr : ∀ j, 0 < r j ∧ r j < 1) (hlim : Tendsto r atTop (𝓝[<] (1 : ℝ))) :
    ∃ n : ℕ, ∀ m : ℕ, n ≤ m →
      ∃ K : ℕ → ℕ, (∀ j, j ≤ K j) ∧ ∀ N : ℕ → ℕ, (∀ j, K j ≤ N j) →
        Tendsto (fun j => fPacketAtRadius (N j) (S.period m) (r j) ζ -
          (-1 : ℂ) ^ k * radialB ((r j : ℂ) * ζ)) atTop (𝓝 (boundaryValue k ζ)) := by
  obtain ⟨n, hn⟩ := hc
  exact ⟨n, fun m hm =>
    stage_fPackets_tendsto_boundary S hk hζ (hn.trans (S.mono hm)) r hr hlim⟩

/-- A cofinal schedule reaches the boundary value at every primitive even
root. -/
theorem cofinal_fPackets_tendsto_boundary (hS : S.Cofinal) {ζ : ℂ} {k : ℕ} (hk : 0 < k)
    (hζ : IsPrimitiveRoot ζ (2 * k))
    (r : ℕ → ℝ) (hr : ∀ j, 0 < r j ∧ r j < 1) (hlim : Tendsto r atTop (𝓝[<] (1 : ℝ))) :
    ∃ n : ℕ, ∀ m : ℕ, n ≤ m →
      ∃ K : ℕ → ℕ, (∀ j, j ≤ K j) ∧ ∀ N : ℕ → ℕ, (∀ j, K j ≤ N j) →
        Tendsto (fun j => fPacketAtRadius (N j) (S.period m) (r j) ζ -
          (-1 : ℂ) ^ k * radialB ((r j : ℂ) * ζ)) atTop (𝓝 (boundaryValue k ζ)) :=
  covered_fPackets_tendsto_boundary S hk hζ (hS (2 * k) (by omega)) r hr hlim

/-- With the FKTY phase and scale, the stage packets of a schedule that covers
the reduced denominator tend to the strange value at that rational cusp. -/
theorem covered_fPackets_tendsto_fkty (x : ℚ) {k : ℕ} (hden : x.den = 2 * k)
    (hc : S.Covers (2 * k))
    (r : ℕ → ℝ) (hr : ∀ j, 0 < r j ∧ r j < 1) (hlim : Tendsto r atTop (𝓝[<] (1 : ℝ))) :
    ∃ n : ℕ, ∀ m : ℕ, n ≤ m →
      ∃ K : ℕ → ℕ, (∀ j, j ≤ K j) ∧ ∀ N : ℕ → ℕ, (∀ j, K j ≤ N j) →
        Tendsto (fun j => (fktyScale * integerNome ((x : ℂ) / 24)) *
          (fPacketAtRadius (N j) (S.period m) (r j) (integerNome (-(x : ℂ))) -
            (-1 : ℂ) ^ k * radialB ((r j : ℂ) * integerNome (-(x : ℂ)))))
          atTop (𝓝 (fktyPhi x)) := by
  obtain ⟨n, hn⟩ := hc
  exact ⟨n, fun m hm =>
    normalized_fPackets_tendsto_fkty x hden (S.positive m) (hn.trans (S.mono hm)) r hr hlim⟩

/-! ### The refined star schedule over the Safe Basis -/

/-- The refined star schedule over any positive primary reaches the boundary
value at every primitive even root. -/
theorem refinedStar_fPackets_tendsto_boundary (P : ℕ) (hP : 0 < P) {ζ : ℂ} {k : ℕ}
    (hk : 0 < k) (hζ : IsPrimitiveRoot ζ (2 * k))
    (r : ℕ → ℝ) (hr : ∀ j, 0 < r j ∧ r j < 1) (hlim : Tendsto r atTop (𝓝[<] (1 : ℝ))) :
    ∃ n : ℕ, ∀ m : ℕ, n ≤ m →
      ∃ K : ℕ → ℕ, (∀ j, j ≤ K j) ∧ ∀ N : ℕ → ℕ, (∀ j, K j ≤ N j) →
        Tendsto (fun j => fPacketAtRadius (N j) ((refinedStar P hP).period m) (r j) ζ -
          (-1 : ℂ) ^ k * radialB ((r j : ℂ) * ζ)) atTop (𝓝 (boundaryValue k ζ)) :=
  cofinal_fPackets_tendsto_boundary _ (refinedStar_cofinal P hP) hk hζ r hr hlim

/-- Over the Safe Basis, the refined star schedule reaches the strange value
at every rational cusp with even reduced denominator. -/
theorem safeBasis_refinedStar_tendsto_fkty (x : ℚ) {k : ℕ} (hden : x.den = 2 * k)
    (r : ℕ → ℝ) (hr : ∀ j, 0 < r j ∧ r j < 1) (hlim : Tendsto r atTop (𝓝[<] (1 : ℝ))) :
    ∃ n : ℕ, ∀ m : ℕ, n ≤ m →
      ∃ K : ℕ → ℕ, (∀ j, j ≤ K j) ∧ ∀ N : ℕ → ℕ, (∀ j, K j ≤ N j) →
        Tendsto (fun j => (fktyScale * integerNome ((x : ℂ) / 24)) *
          (fPacketAtRadius (N j) ((refinedStar selectedPrimary (by decide)).period m) (r j)
              (integerNome (-(x : ℂ))) -
            (-1 : ℂ) ^ k * radialB ((r j : ℂ) * integerNome (-(x : ℂ)))))
          atTop (𝓝 (fktyPhi x)) :=
  covered_fPackets_tendsto_fkty _ x hden
    (refinedStar_cofinal selectedPrimary (by decide) (2 * k)
      (by have := x.den_pos; omega)) r hr hlim

/-- Order 34 is reached at the second stage of the refined star schedule over
the Safe Basis. No stage of the primary-power tower reaches it. -/
theorem safeBasis_refinedStar_order34 {ζ : ℂ} (hζ : IsPrimitiveRoot ζ 34)
    (r : ℕ → ℝ) (hr : ∀ j, 0 < r j ∧ r j < 1) (hlim : Tendsto r atTop (𝓝[<] (1 : ℝ))) :
    (¬ (powerSchedule selectedPrimary (by decide)).Covers 34) ∧
    ∃ K : ℕ → ℕ, (∀ j, j ≤ K j) ∧ ∀ N : ℕ → ℕ, (∀ j, K j ≤ N j) →
      Tendsto (fun j =>
        fPacketAtRadius (N j) ((refinedStar selectedPrimary (by decide)).period 2) (r j) ζ -
          (-1 : ℂ) ^ 17 * radialB ((r j : ℂ) * ζ)) atTop (𝓝 (boundaryValue 17 ζ)) :=
  ⟨power_misses_thirty_four,
    stage_fPackets_tendsto_boundary _ (k := 17) (by decide) hζ refinedStar_reads_thirty_four
      r hr hlim⟩

/-! ### The stage phase as a root of unity -/

/-- The root of unity read by the phase of stage `n`. -/
def stageRoot (n : ℕ) : ℂ := Complex.exp (2 * π * Complex.I / (S.period n : ℂ))

theorem stageRoot_primitive (n : ℕ) : IsPrimitiveRoot (stageRoot S n) (S.period n) :=
  Complex.isPrimitiveRoot_exp _ (S.positive n).ne'

/-- The stage phase of a tower point, read on the unit circle, is the stage
root raised to the stage residue. -/
theorem stagePhase_root (n : ℕ) (x : G S) :
    ((AddCircle.toCircle (hom (stagePhase S n) x) : Circle) : ℂ) =
      stageRoot S n ^ (proj (S.stage n) x).val := by
  rw [stagePhase_apply]
  have h := ZMod.toCircle_apply (N := (S.stage n).val) (proj (S.stage n) x)
  have e : (ZMod.toCircle (N := (S.stage n).val) (proj (S.stage n) x) : Circle) =
      AddCircle.toCircle (ZMod.toAddCircle (proj (S.stage n) x)) := rfl
  rw [← e, h, stageRoot, ← Complex.exp_nat_mul]
  congr 1
  have hp : ((S.period n : ℕ) : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (S.positive n).ne'
  change 2 * (π : ℂ) * Complex.I * ((proj (S.stage n) x).val : ℂ) / ((S.period n : ℕ) : ℂ) = _
  field_simp

/-- Every even order that divides the stage period has a primitive root among
the powers of the stage root. -/
theorem stageRoot_pow_primitive {n k : ℕ} (hk : 0 < k) (h : 2 * k ∣ S.period n) :
    IsPrimitiveRoot (stageRoot S n ^ (S.period n / (2 * k))) (2 * k) := by
  have hpos : 0 < S.period n / (2 * k) :=
    Nat.div_pos (Nat.le_of_dvd (S.positive n) h) (by omega)
  have hp := (stageRoot_primitive S n).pow_of_dvd hpos.ne' (Nat.div_dvd_of_dvd h)
  rwa [Nat.div_div_self h (S.positive n).ne'] at hp

/-- From the stage alone: the packets paired with the stage root raised to
the cofactor converge radially to the boundary value at that root. -/
theorem stageRoot_fPackets_tendsto_boundary {n k : ℕ} (hk : 0 < k)
    (h : 2 * k ∣ S.period n)
    (r : ℕ → ℝ) (hr : ∀ j, 0 < r j ∧ r j < 1) (hlim : Tendsto r atTop (𝓝[<] (1 : ℝ))) :
    ∃ K : ℕ → ℕ, (∀ j, j ≤ K j) ∧ ∀ N : ℕ → ℕ, (∀ j, K j ≤ N j) →
      Tendsto (fun j =>
        fPacketAtRadius (N j) (S.period n) (r j) (stageRoot S n ^ (S.period n / (2 * k))) -
          (-1 : ℂ) ^ k * radialB ((r j : ℂ) * stageRoot S n ^ (S.period n / (2 * k))))
        atTop (𝓝 (boundaryValue k (stageRoot S n ^ (S.period n / (2 * k))))) :=
  stage_fPackets_tendsto_boundary S hk (stageRoot_pow_primitive S hk h) h r hr hlim

/-! ### Back from the boundary value to the lanes -/

section Return

open scoped Polynomial

variable {R A : Type*} [CommRing R] [CommRing A]

/-- The boundary value is a ring expression in the root: it commutes with
every change of coefficients. -/
theorem map_boundaryValue (f : R →+* A) (k : ℕ) (z : R) :
    f (boundaryValue k z) = boundaryValue k (f z) := by
  have hp (n : ℕ) : f (uProduct z n) = uProduct (f z) n := by
    induction n with
    | zero => simp [uProduct]
    | succ n ih => simp [uProduct, ih]
  have hu : f (uPartial k z) = uPartial k (f z) := by
    induction k with
    | zero => simp [uPartial, uPolynomial, KElimination.ResidueSeries.sumBelow]
    | succ k ih =>
      change f (uPartial k z + uProduct z k * z ^ (k + 1)) =
        uPartial k (f z) + uProduct (f z) k * (f z) ^ (k + 1)
      rw [map_add, map_mul, map_pow, ih, hp]
  rw [boundaryValue, boundaryValue, map_mul, hu, map_neg, _root_.map_ofNat]

/-- The boundary value as one polynomial with integer coefficients. -/
def boundaryPolynomial (k : ℕ) : ℤ[X] := boundaryValue k (Polynomial.X : ℤ[X])

/-- In every commutative ring the boundary value is that integer polynomial
evaluated at the root. -/
theorem boundaryPolynomial_eval₂ (k : ℕ) (z : R) :
    (boundaryPolynomial k).eval₂ (Int.castRingHom R) z = boundaryValue k z := by
  have h := map_boundaryValue (Polynomial.eval₂RingHom (Int.castRingHom R) z) k
    (Polynomial.X : ℤ[X])
  simpa [boundaryPolynomial] using h

/-- Reading the integer coefficients in a lane gives the boundary polynomial
over that lane. -/
theorem boundaryPolynomial_lane (p k : ℕ) :
    (boundaryPolynomial k).map (Int.castRingHom (ZMod p)) =
      boundaryValue k (Polynomial.X : (ZMod p)[X]) := by
  have h := map_boundaryValue (Polynomial.mapRingHom (Int.castRingHom (ZMod p))) k
    (Polynomial.X : ℤ[X])
  simpa [boundaryPolynomial] using h

/-- Each integer coefficient of the boundary polynomial has one Safe Basis
address, read lane by lane. -/
theorem boundaryPolynomial_address (k d : ℕ) :
    SafeBasisCRT.coordinates (((boundaryPolynomial k).coeff d : ℤ) : ZMod selectedPrimary) =
      ((((boundaryPolynomial k).coeff d : ℤ) : ZMod 2), (((boundaryPolynomial k).coeff d : ℤ) : ZMod 3),
        (((boundaryPolynomial k).coeff d : ℤ) : ZMod 5), (((boundaryPolynomial k).coeff d : ℤ) : ZMod 7),
        (((boundaryPolynomial k).coeff d : ℤ) : ZMod 11),
        (((boundaryPolynomial k).coeff d : ℤ) : ZMod 13)) :=
  SafeBasisCRT.reads_signed _

/-- The round trip in one statement. On a stage that covers `2k`, the packets
read from residues converge radially to the value of one integer polynomial
at a power of the stage root. -/
theorem stageRoot_fPackets_tendsto_integer {n k : ℕ} (hk : 0 < k)
    (h : 2 * k ∣ S.period n)
    (r : ℕ → ℝ) (hr : ∀ j, 0 < r j ∧ r j < 1) (hlim : Tendsto r atTop (𝓝[<] (1 : ℝ))) :
    ∃ K : ℕ → ℕ, (∀ j, j ≤ K j) ∧ ∀ N : ℕ → ℕ, (∀ j, K j ≤ N j) →
      Tendsto (fun j =>
        fPacketAtRadius (N j) (S.period n) (r j) (stageRoot S n ^ (S.period n / (2 * k))) -
          (-1 : ℂ) ^ k * radialB ((r j : ℂ) * stageRoot S n ^ (S.period n / (2 * k))))
        atTop (𝓝 ((boundaryPolynomial k).eval₂ (Int.castRingHom ℂ)
          (stageRoot S n ^ (S.period n / (2 * k))))) := by
  rw [boundaryPolynomial_eval₂]
  exact stageRoot_fPackets_tendsto_boundary S hk h r hr hlim

end Return

end MockThetaAnalytic.ScheduleRadial
