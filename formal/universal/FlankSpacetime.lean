/-!
# Flank operator laws: the corrected statements of two audited reports (29 December 2026)

Standalone core Lean, no Mathlib, pinned like `formal/universal`: `leanprover/lean4:v4.27.0-rc1`.
Everything is stated over `Int` with `%` (the Euclidean remainder), `/` (its quotient) and `∣`.
There are no floats, no `ZMod`, no Garner, no mixed radix and no Fermat inverse: every inverse here is
a multiplier read off by inspection (`M * c = c * M = (c * M - 1) + 1`).

Sources under audit (pasted reports from other agents, graded as claims to test, not as results):
* Report 1, "Profinite Lorentzian Operator Algebra": section 1 (cylinder, Descartes form, light cone),
  patches A (gravity), B (quantum), C (entropy), its stress-test script and its Lean directives.
* Report 2, the exact-arithmetic pass on Tests 1 to 6 and its script `verify_replacement.py`.

What this file proves, section by section (the numbers match `verify_patches.py`):
1. `lower_flank_inverse`, `upper_flank_inverse`, `lower_flank_read`, `upper_flank_read`: report 1's
   `flank_lorentzian_signature` with valid proofs. On the lower flank `c*M - 1` the inverse of `M` is `c`;
   on the upper flank `c*M + 1` it is `-c`; the winding is read by one subtraction times `c`.
2. `arrow_factor_lower`, `arrow_factor_upper`, `arrow_factor_multiple`, `arrow_shear_counterexample`,
   `upper_flank_divides_iff`, `lower_flank_divides_iff`, `arrow_as_written_iff`: report 1's
   `arrow_inter_flank_shear` holds as written exactly when `c = 1` (for `c ≥ 1`, `M ≥ 2`): the upper flank
   `c*M + 1` divides `M^2 - 1` only at `c = 1`, the lower flank `c*M - 1` only at `c = 1` or `c = M`.
   The true statement for every `c` uses the base `B = c*M`: `B^2 - 1` vanishes on both of `B`'s own flanks.
3. `null_coordinates`, `interval`, `midpoint`: inside the window `0 ≤ K ≤ g ≤ M - 2 - K` the flank reads are
   `u = g + K`, `v = g - K` (light-cone coordinates); the interval is `u * v = g^2 - K^2`, not the shell `M`.
4. `wave_law_flank_fields`: every flank field `F(X mod (M - 1)) + H(X mod (M + 1))` obeys
   `φ(X+1) + φ(X-1) = φ(X+M) + φ(X-M)` (report 2, Test 6).
5. `carry_wrap_source`, `carry_wrap_source_safe_basis`: the source of the winding is the carry wrap,
   `(U + U⁻¹ - U^M - U^(-M)) K = [g = M - 1] - [g = 0]`, for every positive shell and every signed `X`.
6. `green_interior`, `green_source`, `green_periodic`, `green_partial`, `green_mean_zero`: the ring Green's function scaled
   by `12 V`, `H(d) = 6 d (V - d) - (V^2 - 1)`, solves `L₋ H = 12 V (δ₀ - 1/V)` with mean zero.
7. `box_flux_line`: the discrete divergence theorem on the line (any field): the sum of the second
   difference over a box is the outward flux through its two boundary edges.
8. `walk_sum`, `walk_inverse_left`, `walk_inverse_right`, `walk_uniform`, `pythagorean_coin`: the Pythagorean coin walk
   (scaled by 5): `5W + 5W⁻¹ = 4 (U + U⁻¹) ⊗ I` and `(5W⁻¹)(5W) = 25` exactly.
9. `no_invariant_circulation_three`, `invariant_circulation_four`, `invariant_circulation_four_exists`:
   the carry current must vanish for `n = 3` (the complement symmetry leaves no circulation) and has
   exactly a one-parameter family at `n = 4`, the cycle `0 → 2 → 3 → 1 → 0`.
10. `congruence_lower`, `congruence_upper`, `printed_upper_form_fails`: report 2's operator congruence with
   the sign corrected, `M (L ∓ c I) ≡ M L - I (mod c M ∓ 1)` on both flanks.
11. `flanks_bezout_of_even`, `flanks_share_two_of_odd`: the two flanks are coprime exactly when `c M` is even.
12. `descartes_reflection`, `descartes_root_null`: the Apollonian reflection preserves the Descartes form
   `(Σk)^2 - 2 Σk^2`, and the root quadruple `(-1, 2, 2, 3)` is a null vector of it.
-/

namespace KElimination.FlankSpacetime

/-! ## 1. The flank inverses and the flank reads -/

/-- On the lower flank `c*M - 1`, `M * c = 1`: the inverse of `M` is `c`, read off `c*M = (c*M - 1) + 1`. -/
theorem lower_flank_inverse (c M : Int) : (M * c) % (c * M - 1) = 1 % (c * M - 1) := by
  have h : M * c = 1 + (c * M - 1) * 1 := by grind
  rw [h, Int.add_mul_emod_self_left]

/-- On the upper flank `c*M + 1`, `M * (-c) = 1`: the inverse of `M` is `-c`. -/
theorem upper_flank_inverse (c M : Int) : (M * (-c)) % (c * M + 1) = 1 % (c * M + 1) := by
  have h : M * (-c) = 1 + (c * M + 1) * (-1) := by grind
  rw [h, Int.add_mul_emod_self_left]

/-- The lower-flank read: for `X = g + M*K` and any reading `s = X mod (c*M - 1)`,
`c * (s - g) ≡ K (mod c*M - 1)`. One subtraction, one multiplication by the construction index. -/
theorem lower_flank_read (c M g K : Int) :
    (c * ((g + M * K) % (c * M - 1) - g)) % (c * M - 1) = K % (c * M - 1) := by
  have hs := Int.emod_def (g + M * K) (c * M - 1)
  rw [hs]
  have h : c * (g + M * K - (c * M - 1) * ((g + M * K) / (c * M - 1)) - g)
      = K + (c * M - 1) * (K - c * ((g + M * K) / (c * M - 1))) := by grind
  rw [h, Int.add_mul_emod_self_left]

/-- The upper-flank read: `c * (g - s) ≡ K (mod c*M + 1)` for `s = X mod (c*M + 1)`. -/
theorem upper_flank_read (c M g K : Int) :
    (c * (g - (g + M * K) % (c * M + 1))) % (c * M + 1) = K % (c * M + 1) := by
  have hs := Int.emod_def (g + M * K) (c * M + 1)
  rw [hs]
  have h : c * (g - (g + M * K - (c * M + 1) * ((g + M * K) / (c * M + 1))))
      = K + (c * M + 1) * (c * ((g + M * K) / (c * M + 1)) - K) := by grind
  rw [h, Int.add_mul_emod_self_left]

/-! ## 2. The arrow factor (report 1's `arrow_inter_flank_shear`, corrected) -/

/-- `B^2 - 1` vanishes on the lower flank `B - 1` of every base `B`. -/
theorem arrow_factor_lower (B : Int) : (B ^ 2 - 1) % (B - 1) = 0 := by
  have h : B ^ 2 - 1 = (B - 1) * (B + 1) := by grind
  rw [h, Int.mul_emod_right]

/-- `B^2 - 1` vanishes on the upper flank `B + 1` of every base `B`. -/
theorem arrow_factor_upper (B : Int) : (B ^ 2 - 1) % (B + 1) = 0 := by
  have h : B ^ 2 - 1 = (B + 1) * (B - 1) := by grind
  rw [h, Int.mul_emod_right]

/-- The corrected form of report 1's theorem for a shell multiple: with the base `B = c*M`,
`(c*M)^2 - 1` vanishes on both flanks `c*M - 1` and `c*M + 1`. -/
theorem arrow_factor_multiple (c M : Int) :
    ((c * M) ^ 2 - 1) % (c * M - 1) = 0 ∧ ((c * M) ^ 2 - 1) % (c * M + 1) = 0 :=
  ⟨arrow_factor_lower (c * M), arrow_factor_upper (c * M)⟩

/-- Report 1's statement as written (`M^2 - 1 = 0` on the flanks of `c*M`) is false at `c = 2`:
at `M = 2` the upper flank is `5` and `2^2 - 1 = 3`. -/
theorem arrow_shear_counterexample : ((2 : Int) ^ 2 - 1) % (2 * 2 + 1) ≠ 0 := by decide

/-- Flank by flank, the upper flank `c*M + 1` divides `M^2 - 1` exactly when `c = 1` (`c ≥ 1`, `M ≥ 2`).
Proof: from `M^2 - 1 = (c*M + 1) q` comes `q + 1 = M (M - c q)`, so `q ≥ M - 1`; then `c ≥ 2` would give
`M^2 - 1 ≥ (2M + 1)(M - 1) = 2M^2 - M - 1`, i.e. `M^2 ≤ M`. -/
theorem upper_flank_divides_iff (c M : Int) (hc : 1 ≤ c) (hM : 2 ≤ M) :
    (c * M + 1) ∣ (M ^ 2 - 1) ↔ c = 1 := by
  constructor
  · rintro ⟨q, hq⟩
    have hM2 : M ^ 2 = M * M := by grind
    have ht : q + 1 = M * (M - c * q) := by grind
    have hcM : 0 ≤ c * M := Int.mul_nonneg (by omega) (by omega)
    have hMM : 2 * M ≤ M * M := Int.mul_le_mul_of_nonneg_right hM (by omega)
    have hpos : 1 ≤ M - c * q := by
      by_cases hneg : 1 ≤ M - c * q
      · exact hneg
      exfalso
      have h1 : M * (M - c * q) ≤ M * 0 := Int.mul_le_mul_of_nonneg_left (by omega) (by omega)
      rw [Int.mul_zero] at h1
      have h2 : (c * M + 1) * q ≤ (c * M + 1) * (-1) := Int.mul_le_mul_of_nonneg_left (by omega) (by omega)
      omega
    have h3 : M * 1 ≤ M * (M - c * q) := Int.mul_le_mul_of_nonneg_left hpos (by omega)
    rw [Int.mul_one] at h3
    by_cases hc1 : c = 1
    · exact hc1
    exfalso
    have hc2 : 2 ≤ c := by omega
    have h4 : (c * M + 1) * (M - 1) ≤ (c * M + 1) * q := Int.mul_le_mul_of_nonneg_left (by omega) (by omega)
    have h5 : 2 * M ≤ c * M := Int.mul_le_mul_of_nonneg_right hc2 (by omega)
    have h6 : (2 * M + 1) * (M - 1) ≤ (c * M + 1) * (M - 1) := Int.mul_le_mul_of_nonneg_right (by omega) (by omega)
    have h7 : (2 * M + 1) * (M - 1) = 2 * (M * M) - M - 1 := by grind
    omega
  · rintro rfl
    exact ⟨M - 1, by grind⟩

/-- Flank by flank, the lower flank `c*M - 1` divides `M^2 - 1` exactly when `c = 1` or `c = M`
(`c ≥ 1`, `M ≥ 2`). Proof: from `M^2 - 1 = (c*M - 1) q` comes `q - 1 = M (c q - M)` with `c q - M ≥ 0`;
if it is `0` then `q = 1` and `c = M`; otherwise `q ≥ M + 1`, and `c ≥ 2` would give `M^2 ≤ -M`. -/
theorem lower_flank_divides_iff (c M : Int) (hc : 1 ≤ c) (hM : 2 ≤ M) :
    (c * M - 1) ∣ (M ^ 2 - 1) ↔ c = 1 ∨ c = M := by
  constructor
  · rintro ⟨q, hq⟩
    have hM2 : M ^ 2 = M * M := by grind
    have ht : q - 1 = M * (c * q - M) := by grind
    have hcM : M ≤ c * M := by
      have h := Int.mul_le_mul_of_nonneg_right hc (show (0 : Int) ≤ M by omega)
      rw [Int.one_mul] at h
      exact h
    have hMM : 2 * M ≤ M * M := Int.mul_le_mul_of_nonneg_right hM (by omega)
    have hq1 : 1 ≤ q := by
      by_cases hneg : 1 ≤ q
      · exact hneg
      exfalso
      have h1 : (c * M - 1) * q ≤ (c * M - 1) * 0 := Int.mul_le_mul_of_nonneg_left (by omega) (by omega)
      rw [Int.mul_zero] at h1
      omega
    have ht0 : 0 ≤ c * q - M := by
      by_cases hneg : 0 ≤ c * q - M
      · exact hneg
      exfalso
      have h1 : M * (c * q - M) ≤ M * (-1) := Int.mul_le_mul_of_nonneg_left (by omega) (by omega)
      omega
    rcases Int.lt_or_eq_of_le ht0 with hlt | heq
    · left
      have h3 : M * 1 ≤ M * (c * q - M) := Int.mul_le_mul_of_nonneg_left (by omega) (by omega)
      rw [Int.mul_one] at h3
      have h4 : (c * M - 1) * (M + 1) ≤ (c * M - 1) * q := Int.mul_le_mul_of_nonneg_left (by omega) (by omega)
      have h5 : (c * M - 1) * (M + 1) = c * M * M + c * M - M - 1 := by grind
      by_cases hc1 : c = 1
      · exact hc1
      exfalso
      have hc2 : 2 ≤ c := by omega
      have h6 : 2 * M ≤ c * M := Int.mul_le_mul_of_nonneg_right hc2 (by omega)
      have h7 : 2 * M * M ≤ c * M * M := Int.mul_le_mul_of_nonneg_right h6 (by omega)
      have h8 : 2 * M * M = 2 * (M * M) := by grind
      omega
    · right
      rw [← heq, Int.mul_zero] at ht
      have hq' : q = 1 := by omega
      subst hq'
      have h9 : c * M = M * M := by omega
      exact Int.eq_of_mul_eq_mul_right (by omega) h9
  · rintro (rfl | rfl)
    · exact ⟨M + 1, by grind⟩
    · exact ⟨1, by grind⟩

/-- Report 1's `arrow_inter_flank_shear` as written (`M^2 - 1 = 0` on both flanks of the multiple `c*M`,
i.e. both flanks divide `M^2 - 1`) holds exactly when `c = 1`, for every `c ≥ 1` and `M ≥ 2`. -/
theorem arrow_as_written_iff (c M : Int) (hc : 1 ≤ c) (hM : 2 ≤ M) :
    ((c * M - 1) ∣ (M ^ 2 - 1) ∧ (c * M + 1) ∣ (M ^ 2 - 1)) ↔ c = 1 := by
  rw [upper_flank_divides_iff c M hc hM]
  constructor
  · exact fun h => h.2
  · intro h
    exact ⟨(lower_flank_divides_iff c M hc hM).2 (Or.inl h), h⟩

/-! ## 3. The cone: the flank reads are null coordinates -/

/-- Inside the window `0 ≤ K ≤ g` and `g + K ≤ M - 2`, the flank reads of `X = g + M*K` are exactly
`u = g + K` on `M - 1` and `v = g - K` on `M + 1`. -/
theorem null_coordinates (M g K : Int) (hK : 0 ≤ K) (hgK : K ≤ g) (hw : g + K ≤ M - 2) :
    (g + M * K) % (M - 1) = g + K ∧ (g + M * K) % (M + 1) = g - K := by
  constructor
  · have h : g + M * K = (g + K) + (M - 1) * K := by grind
    rw [h, Int.add_mul_emod_self_left]
    exact Int.emod_eq_of_lt (by omega) (by omega)
  · have h : g + M * K = (g - K) + (M + 1) * K := by grind
    rw [h, Int.add_mul_emod_self_left]
    exact Int.emod_eq_of_lt (by omega) (by omega)

/-- The interval is the product of the two null coordinates. -/
theorem interval (g K : Int) : (g + K) * (g - K) = g ^ 2 - K ^ 2 := by grind

/-- The two flanks alone give the phase and the winding back: `u + v = 2g` and `u - v = 2K`. -/
theorem midpoint (g K : Int) : (g + K) + (g - K) = 2 * g ∧ (g + K) - (g - K) = 2 * K := by omega

/-! ## 4. The wave law on flank fields (report 2, Test 6) -/

/-- A field `F + H` with `F` of period `M - 1` and `H` of period `M + 1` obeys the wave law
`φ(X+1) + φ(X-1) = φ(X+M) + φ(X-M)`: the hop in phase equals the hop in winding. -/
theorem wave_law_flank_fields (M : Int) (F H : Int → Int)
    (hF : ∀ X, F (X + (M - 1)) = F X) (hH : ∀ X, H (X + (M + 1)) = H X) (X : Int) :
    (F (X + 1) + H (X + 1)) + (F (X - 1) + H (X - 1))
      = (F (X + M) + H (X + M)) + (F (X - M) + H (X - M)) := by
  have h1 : F (X + M) = F (X + 1) := by
    have e := hF (X + 1)
    rw [show X + 1 + (M - 1) = X + M by omega] at e
    exact e
  have h2 : F (X - 1) = F (X - M) := by
    have e := hF (X - M)
    rw [show X - M + (M - 1) = X - 1 by omega] at e
    exact e
  have h3 : H (X + 1) = H (X - M) := by
    have e := hH (X - M)
    rw [show X - M + (M + 1) = X + 1 by omega] at e
    exact e
  have h4 : H (X + M) = H (X - 1) := by
    have e := hH (X - 1)
    rw [show X - 1 + (M + 1) = X + M by omega] at e
    exact e
  omega

/-! ## 5. The carry wrap is the source of the winding -/

private theorem quot_of {X M q r : Int} (hM : 0 < M) (h : r + M * q = X) (h0 : 0 ≤ r) (h1 : r < M) :
    X / M = q :=
  ((Int.ediv_emod_unique hM).2 ⟨h, h0, h1⟩).1

/-- For every positive shell `M` and every signed `X`, with `K = X / M` and `g = X % M`:
`K(X+1) + K(X-1) - K(X+M) - K(X-M) = [g = M - 1] - [g = 0]`. -/
theorem carry_wrap_source (M X : Int) (hM : 0 < M) :
    (X + 1) / M + (X - 1) / M - (X + M) / M - (X - M) / M
      = (if X % M = M - 1 then 1 else 0) - (if X % M = 0 then 1 else 0) := by
  have hdecomp : X % M + M * (X / M) = X := Int.emod_add_mul_ediv X M
  have h0 : 0 ≤ X % M := Int.emod_nonneg X (by omega)
  have h1 : X % M < M := Int.emod_lt_of_pos X hM
  generalize hq : X / M = q at hdecomp
  generalize hr : X % M = r at hdecomp h0 h1
  have hplus : (X + M) / M = q + 1 :=
    quot_of hM (by rw [Int.mul_add]; omega) h0 h1
  have hminus : (X - M) / M = q - 1 :=
    quot_of hM (by rw [Int.mul_sub]; omega) h0 h1
  rw [hplus, hminus]
  by_cases htop : r = M - 1
  · have hz : ¬ r = 0 ∨ M = 1 := by omega
    have hup : (X + 1) / M = q + 1 := quot_of hM (r := 0) (by rw [Int.mul_add]; omega) (by omega) (by omega)
    rcases hz with hz | hz
    · have hdn : (X - 1) / M = q := quot_of hM (r := r - 1) (by omega) (by omega) (by omega)
      rw [hup, hdn, if_pos htop, if_neg hz]
      omega
    · have hr0 : r = 0 := by omega
      have hdn : (X - 1) / M = q - 1 := quot_of hM (r := M - 1) (by rw [Int.mul_sub]; omega) (by omega) (by omega)
      rw [hup, hdn, if_pos htop, if_pos hr0]
      omega
  · have hup : (X + 1) / M = q := quot_of hM (r := r + 1) (by omega) (by omega) (by omega)
    by_cases hbot : r = 0
    · have hdn : (X - 1) / M = q - 1 := quot_of hM (r := M - 1) (by rw [Int.mul_sub]; omega) (by omega) (by omega)
      rw [hup, hdn, if_neg htop, if_pos hbot]
      omega
    · have hdn : (X - 1) / M = q := quot_of hM (r := r - 1) (by omega) (by omega) (by omega)
      rw [hup, hdn, if_neg htop, if_neg hbot]
      omega

/-- The same law at the Safe Basis shell `M = 30030`, checked by `omega` directly. -/
theorem carry_wrap_source_safe_basis (X : Int) :
    (X + 1) / 30030 + (X - 1) / 30030 - (X + 30030) / 30030 - (X - 30030) / 30030
      = (if X % 30030 = 30029 then 1 else 0) - (if X % 30030 = 0 then 1 else 0) := by
  split <;> split <;> omega

/-! ## 6. The ring Green's function, scaled by `12 V` (integers only) -/

/-- `H V d = 12 V G(d)` with `G(d) = d (V - d)/(2V) - (V^2 - 1)/(12 V)`. -/
def H (V d : Int) : Int := 6 * d * (V - d) - (V ^ 2 - 1)

/-- Away from the source: `H(d+1) + H(d-1) - 2 H(d) = -12`, i.e. `L₋ G = -1/V`. -/
theorem green_interior (V d : Int) : H V (d + 1) + H V (d - 1) - 2 * H V d = -12 := by
  unfold H; grind

/-- At the source, reading the left neighbour periodically as `V - 1`: the value is `12 V - 12`,
i.e. `L₋ G = 1 - 1/V`. -/
theorem green_source (V : Int) : H V 1 + H V (V - 1) - 2 * H V 0 = 12 * V - 12 := by
  unfold H; grind

/-- `H` is periodic: `H V V = H V 0`, so the formula lives on the ring `Z/V`. -/
theorem green_periodic (V : Int) : H V V = H V 0 := by
  unfold H; grind

/-- Sum of the first `n` values of a sequence. -/
def sumTo (f : Nat → Int) : Nat → Int
  | 0 => 0
  | n + 1 => sumTo f n + f n

theorem green_partial (V : Int) (n : Nat) :
    sumTo (fun d => H V d) n = (n : Int) * ((n : Int) - 1) * (3 * V - 2 * (n : Int) + 1) - (n : Int) * (V ^ 2 - 1) := by
  induction n with
  | zero => simp [sumTo]
  | succ n ih =>
    simp only [sumTo]
    rw [ih]
    simp only [H]
    have e : ((n + 1 : Nat) : Int) = (n : Int) + 1 := by omega
    rw [e]
    grind

/-- Mean zero: `Σ_{d < V} H(d) = 0`, so `G` is the mean-zero potential of the source `δ₀ - 1/V`. -/
theorem green_mean_zero (V : Nat) : sumTo (fun d => H V d) V = 0 := by
  rw [green_partial]
  grind

/-! ## 7. The discrete divergence theorem on the line (any field) -/

/-- For any field `f` and the box `[a, a + n)`, the sum of the second difference over the box equals the
outward flux through its two boundary edges, `(f(a+n) - f(a+n-1)) + (f(a-1) - f(a))`. -/
theorem box_flux_line (f : Int → Int) (a : Int) (n : Nat) :
    sumTo (fun i => f (a + i + 1) + f (a + i - 1) - 2 * f (a + i)) n
      = (f (a + n) - f (a + n - 1)) + (f (a - 1) - f a) := by
  induction n with
  | zero => simp only [sumTo]; simp; omega
  | succ n ih =>
    simp only [sumTo, ih]
    have e1 : a + ((n + 1 : Nat) : Int) = a + (n : Int) + 1 := by omega
    have e3 : a + (n : Int) + 1 - 1 = a + (n : Int) := by omega
    rw [e1, e3]
    omega

/-! ## 8. The Pythagorean coin walk, scaled by 5 -/

/-- `5 W` on the left-moving component: `4 ψ_L(x-1) - 3 ψ_R(x-1)`. -/
def W5L (pL pR : Int → Int) (x : Int) : Int := 4 * pL (x - 1) - 3 * pR (x - 1)
/-- `5 W` on the right-moving component: `3 ψ_L(x+1) + 4 ψ_R(x+1)`. -/
def W5R (pL pR : Int → Int) (x : Int) : Int := 3 * pL (x + 1) + 4 * pR (x + 1)
/-- `5 W⁻¹ = 5 Wᵀ` on the left-moving component. -/
def V5L (pL pR : Int → Int) (x : Int) : Int := 4 * pL (x + 1) + 3 * pR (x - 1)
/-- `5 W⁻¹ = 5 Wᵀ` on the right-moving component. -/
def V5R (pL pR : Int → Int) (x : Int) : Int := -3 * pL (x + 1) + 4 * pR (x - 1)

/-- `5W + 5W⁻¹ = 4 (U + U⁻¹) ⊗ I`: the walk's hop sum is the free hop with weight `4/5`. -/
theorem walk_sum (pL pR : Int → Int) (x : Int) :
    W5L pL pR x + V5L pL pR x = 4 * (pL (x - 1) + pL (x + 1)) ∧
    W5R pL pR x + V5R pL pR x = 4 * (pR (x + 1) + pR (x - 1)) := by
  unfold W5L W5R V5L V5R
  constructor <;> omega

/-- `(5W⁻¹)(5W) = 25`: the walk is exactly orthogonal (unitary over the rationals). -/
theorem walk_inverse_left (pL pR : Int → Int) (x : Int) :
    V5L (W5L pL pR) (W5R pL pR) x = 25 * pL x ∧ V5R (W5L pL pR) (W5R pL pR) x = 25 * pR x := by
  unfold V5L V5R W5L W5R
  simp only [Int.add_sub_cancel, Int.sub_add_cancel]
  constructor <;> omega

/-- `(5W)(5W⁻¹) = 25`. -/
theorem walk_inverse_right (pL pR : Int → Int) (x : Int) :
    W5L (V5L pL pR) (V5R pL pR) x = 25 * pL x ∧ W5R (V5L pL pR) (V5R pL pR) x = 25 * pR x := by
  unfold V5L V5R W5L W5R
  simp only [Int.add_sub_cancel, Int.sub_add_cancel]
  constructor <;> omega

/-- On a uniform field the walk is the rotation with cosine `4/5` and sine `3/5` (tangent `3/4`). -/
theorem walk_uniform (α β x : Int) :
    W5L (fun _ => α) (fun _ => β) x = 4 * α - 3 * β ∧ W5R (fun _ => α) (fun _ => β) x = 3 * α + 4 * β := by
  unfold W5L W5R
  exact ⟨rfl, rfl⟩

theorem pythagorean_coin : (4 : Int) ^ 2 + 3 ^ 2 = 5 ^ 2 := by decide

/-! ## 9. Complement-invariant circulations of the carry chain -/

/-- `n = 3`: an antisymmetric, divergence-free current invariant under `i ↦ 2 - i` is zero.
So the carry current of three summands vanishes in every base. -/
theorem no_invariant_circulation_three (J : Fin 3 → Fin 3 → Int)
    (anti : ∀ i j, J i j = -J j i) (div : ∀ i, J i 0 + J i 1 + J i 2 = 0)
    (inv : ∀ i j, J (Fin.rev i) (Fin.rev j) = J i j) : ∀ i j, J i j = 0 := by
  have r0 : Fin.rev (0 : Fin 3) = 2 := by decide
  have r1 : Fin.rev (1 : Fin 3) = 1 := by decide
  have r2 : Fin.rev (2 : Fin 3) = 0 := by decide
  have i01 := inv 0 1
  have i02 := inv 0 2
  rw [r0, r1] at i01
  rw [r0, r2] at i02
  have a00 := anti 0 0; have a11 := anti 1 1; have a22 := anti 2 2
  have a01 := anti 0 1; have a02 := anti 0 2; have a12 := anti 1 2
  have d0 := div 0; have d1 := div 1; have d2 := div 2
  intro i j
  match i, j with
  | 0, 0 => omega | 0, 1 => omega | 0, 2 => omega
  | 1, 0 => omega | 1, 1 => omega | 1, 2 => omega
  | 2, 0 => omega | 2, 1 => omega | 2, 2 => omega

/-- `n = 4`: such a current is a multiple of the single cycle `0 → 2 → 3 → 1 → 0`:
`J₀₂ = J₂₃ = J₃₁ = J₁₀ = t` and `J₀₃ = J₁₂ = 0`, with `t = -J₀₁`. -/
theorem invariant_circulation_four (J : Fin 4 → Fin 4 → Int)
    (anti : ∀ i j, J i j = -J j i) (div : ∀ i, J i 0 + J i 1 + J i 2 + J i 3 = 0)
    (inv : ∀ i j, J (Fin.rev i) (Fin.rev j) = J i j) :
    J 0 3 = 0 ∧ J 1 2 = 0 ∧ J 0 2 = -J 0 1 ∧ J 2 3 = -J 0 1 ∧ J 3 1 = -J 0 1 := by
  have r0 : Fin.rev (0 : Fin 4) = 3 := by decide
  have r1 : Fin.rev (1 : Fin 4) = 2 := by decide
  have r2 : Fin.rev (2 : Fin 4) = 1 := by decide
  have r3 : Fin.rev (3 : Fin 4) = 0 := by decide
  have i03 := inv 0 3; rw [r0, r3] at i03
  have i12 := inv 1 2; rw [r1, r2] at i12
  have i01 := inv 0 1; rw [r0, r1] at i01
  have i02 := inv 0 2; rw [r0, r2] at i02
  have a00 := anti 0 0; have a11 := anti 1 1; have a22 := anti 2 2; have a33 := anti 3 3
  have a01 := anti 0 1; have a02 := anti 0 2; have a03 := anti 0 3
  have a12 := anti 1 2; have a13 := anti 1 3; have a23 := anti 2 3
  have d0 := div 0; have d1 := div 1; have d2 := div 2; have d3 := div 3
  omega

/-- The cycle exists: the current with `J₀₂ = J₂₃ = J₃₁ = J₁₀ = 1` (and their negatives) satisfies all
three conditions, so at `n = 4` the invariant circulations form a line, not a point. -/
def cycle4 : Fin 4 → Fin 4 → Int
  | 0, 2 => 1 | 2, 0 => -1 | 2, 3 => 1 | 3, 2 => -1
  | 3, 1 => 1 | 1, 3 => -1 | 1, 0 => 1 | 0, 1 => -1
  | _, _ => 0

theorem invariant_circulation_four_exists :
    (∀ i j, cycle4 i j = -cycle4 j i) ∧ (∀ i, cycle4 i 0 + cycle4 i 1 + cycle4 i 2 + cycle4 i 3 = 0) ∧
    (∀ i j, cycle4 (Fin.rev i) (Fin.rev j) = cycle4 i j) ∧ cycle4 0 2 ≠ 0 := by
  decide

/-! ## 10. Report 2's operator congruence, with the sign corrected -/

/-- Entrywise, `M (L - c I) ≡ M L - I (mod c M - 1)`: here `l` is an entry of `L` and `d` of `I`. -/
theorem congruence_lower (c M l d : Int) : (c * M - 1) ∣ (M * (l - c * d) - (M * l - d)) :=
  ⟨-d, by grind⟩

/-- Entrywise, `M (L + c I) ≡ M L - I (mod c M + 1)`: the sign of `I` is minus on both flanks. -/
theorem congruence_upper (c M l d : Int) : (c * M + 1) ∣ (M * (l + c * d) - (M * l - d)) :=
  ⟨d, by grind⟩

/-- The printed upper-flank form `M (L + c I) ≡ M L + I` fails on a diagonal entry (`c = 1`, `M = 36`). -/
theorem printed_upper_form_fails : (36 * (0 + 1 * 1) - (36 * 0 + 1) : Int) % (1 * 36 + 1) ≠ 0 := by decide

/-! ## 11. When the two flanks are one tray -/

/-- If `c M = 2 t` is even, `(1 - t)(c M + 1) + t (c M - 1) = 1`: a Bézout certificate, the flanks are
coprime and together form the one tray `c^2 M^2 - 1`. -/
theorem flanks_bezout_of_even (c M t : Int) (h : c * M = 2 * t) :
    (1 - t) * (c * M + 1) + t * (c * M - 1) = 1 := by
  generalize c * M = N at *
  subst h
  grind

/-- If `c M` is odd, both flanks are even: they share the factor 2. -/
theorem flanks_share_two_of_odd (c M t : Int) (h : c * M = 2 * t + 1) :
    (c * M - 1) = 2 * t ∧ (c * M + 1) = 2 * (t + 1) := by
  generalize c * M = N at *
  omega

/-! ## 12. The Descartes form and the Apollonian reflection (n = 2) -/

/-- `Q(k) = (Σ k)^2 - 2 Σ k^2` on four curvatures. -/
def descartes (k1 k2 k3 k4 : Int) : Int := (k1 + k2 + k3 + k4) ^ 2 - 2 * (k1 ^ 2 + k2 ^ 2 + k3 ^ 2 + k4 ^ 2)

/-- The Apollonian reflection `k₁ ↦ 2 (k₂ + k₃ + k₄) - k₁` preserves the Descartes form. -/
theorem descartes_reflection (k1 k2 k3 k4 : Int) :
    descartes (2 * (k2 + k3 + k4) - k1) k2 k3 k4 = descartes k1 k2 k3 k4 := by
  unfold descartes; grind

/-- The root quadruple `(-1, 2, 2, 3)` lies on the light cone of the Descartes form. -/
theorem descartes_root_null : descartes (-1) 2 2 3 = 0 := by decide

end KElimination.FlankSpacetime

#print axioms KElimination.FlankSpacetime.lower_flank_inverse
#print axioms KElimination.FlankSpacetime.upper_flank_inverse
#print axioms KElimination.FlankSpacetime.lower_flank_read
#print axioms KElimination.FlankSpacetime.upper_flank_read
#print axioms KElimination.FlankSpacetime.arrow_factor_lower
#print axioms KElimination.FlankSpacetime.arrow_factor_upper
#print axioms KElimination.FlankSpacetime.arrow_factor_multiple
#print axioms KElimination.FlankSpacetime.arrow_shear_counterexample
#print axioms KElimination.FlankSpacetime.upper_flank_divides_iff
#print axioms KElimination.FlankSpacetime.lower_flank_divides_iff
#print axioms KElimination.FlankSpacetime.arrow_as_written_iff
#print axioms KElimination.FlankSpacetime.null_coordinates
#print axioms KElimination.FlankSpacetime.interval
#print axioms KElimination.FlankSpacetime.midpoint
#print axioms KElimination.FlankSpacetime.wave_law_flank_fields
#print axioms KElimination.FlankSpacetime.carry_wrap_source
#print axioms KElimination.FlankSpacetime.carry_wrap_source_safe_basis
#print axioms KElimination.FlankSpacetime.green_interior
#print axioms KElimination.FlankSpacetime.green_source
#print axioms KElimination.FlankSpacetime.green_periodic
#print axioms KElimination.FlankSpacetime.green_partial
#print axioms KElimination.FlankSpacetime.green_mean_zero
#print axioms KElimination.FlankSpacetime.box_flux_line
#print axioms KElimination.FlankSpacetime.walk_sum
#print axioms KElimination.FlankSpacetime.walk_inverse_left
#print axioms KElimination.FlankSpacetime.walk_inverse_right
#print axioms KElimination.FlankSpacetime.walk_uniform
#print axioms KElimination.FlankSpacetime.pythagorean_coin
#print axioms KElimination.FlankSpacetime.no_invariant_circulation_three
#print axioms KElimination.FlankSpacetime.invariant_circulation_four
#print axioms KElimination.FlankSpacetime.invariant_circulation_four_exists
#print axioms KElimination.FlankSpacetime.congruence_lower
#print axioms KElimination.FlankSpacetime.congruence_upper
#print axioms KElimination.FlankSpacetime.printed_upper_form_fails
#print axioms KElimination.FlankSpacetime.flanks_bezout_of_even
#print axioms KElimination.FlankSpacetime.flanks_share_two_of_odd
#print axioms KElimination.FlankSpacetime.descartes_reflection
#print axioms KElimination.FlankSpacetime.descartes_root_null
