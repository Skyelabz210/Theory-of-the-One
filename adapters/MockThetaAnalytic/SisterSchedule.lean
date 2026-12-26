import ProfiniteObservations
import Mathlib.Data.Int.GCD
import Mathlib.Data.Nat.GCD.Basic
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Push

/-! Directed sister-tray schedules over one fixed primary.

A schedule lists the source period available at each stage. Every stage
refines the one before it. Coverage of a target is divisibility by a stage
period. A stage built from the primary and a growing list of sister anchors has
the coupled-anchor period, so its coverage is the recoverability criterion for
those readings.

Every statement uses gcd and lcm only. Stripping the part a target shares with
the primary, one gcd at a time, splits it into a part dividing a power of the
primary and a part coprime to the primary. A schedule reads every target
exactly when it reads both kinds. The refined star family of the profinite
bridge paper does. Star sisters alone read exactly the targets whose required
winding period is coprime to the primary. Composite sisters phase-locked to the
primary supply the shared part: a lock at 22 reads 4, 242 and 484, while a
required winding period sharing 3, 5, 7 or 13 with the primary needs that lane
in the lock. -/

namespace KElimination.ProfiniteObservations.SisterSchedule

open CoupledAnchors

/-- Stripping the part shared with the primary, one gcd at a time, splits a
positive target into a part dividing a power of the primary and a part coprime
to the primary. -/
theorem shared_split (P : ℕ) {b : ℕ} (hb : 0 < b) :
    ∃ g c : ℕ, b = g * c ∧ g ∣ P ^ b ∧ Nat.Coprime c P := by
  induction b using Nat.strong_induction_on with
  | _ b ih =>
    by_cases hcop : Nat.Coprime b P
    · exact ⟨1, b, (one_mul b).symm, one_dvd _, hcop⟩
    · have hd0 : 0 < Nat.gcd b P := Nat.gcd_pos_of_pos_left P hb
      have hd1 : 1 < Nat.gcd b P := by
        have : Nat.gcd b P ≠ 1 := hcop
        omega
      have hdb : Nat.gcd b P ∣ b := Nat.gcd_dvd_left b P
      have hlt : b / Nat.gcd b P < b := Nat.div_lt_self hb hd1
      have hpos : 0 < b / Nat.gcd b P := Nat.div_pos (Nat.le_of_dvd hb hdb) hd0
      obtain ⟨g, c, hgc, hg, hc⟩ := ih (b / Nat.gcd b P) hlt hpos
      refine ⟨Nat.gcd b P * g, c, ?_, ?_, hc⟩
      · rw [mul_assoc, ← hgc, Nat.mul_div_cancel' hdb]
      · calc Nat.gcd b P * g ∣ P * P ^ (b / Nat.gcd b P) :=
            mul_dvd_mul (Nat.gcd_dvd_right b P) hg
          _ = P ^ (b / Nat.gcd b P + 1) := (pow_succ' P _).symm
          _ ∣ P ^ b := pow_dvd_pow P (by omega)

/-- Source periods of a directed sequence of observation stages. -/
structure Schedule where
  period : ℕ → ℕ
  positive : ∀ n, 0 < period n
  chain : ∀ n, period n ∣ period (n + 1)

namespace Schedule

variable (S : Schedule)

theorem mono {i j : ℕ} (h : i ≤ j) : S.period i ∣ S.period j := by
  induction h with
  | refl => exact dvd_rfl
  | step _ ih => exact ih.trans (S.chain _)

/-- The admitted periods are the stage periods. No other modulus is added. -/
def family : PeriodFamily where
  admits m := ∃ n, m = S.period n
  positive m h := by
    obtain ⟨n, rfl⟩ := h
    exact S.positive n

def stage (n : ℕ) : S.family.Period := ⟨S.period n, n, rfl⟩

/-- A target is covered when it divides the source period of some stage. -/
def Covers (b : ℕ) : Prop := ∃ n, b ∣ S.period n

theorem covers_one : S.Covers 1 := ⟨0, one_dvd _⟩

theorem covers_of_dvd {a b : ℕ} (h : a ∣ b) (hb : S.Covers b) : S.Covers a := by
  obtain ⟨n, hn⟩ := hb
  exact ⟨n, h.trans hn⟩

/-- Two covered targets are covered together at one later stage. -/
theorem covers_lcm {a b : ℕ} (ha : S.Covers a) (hb : S.Covers b) :
    S.Covers (Nat.lcm a b) := by
  obtain ⟨i, hi⟩ := ha
  obtain ⟨j, hj⟩ := hb
  exact ⟨max i j, Nat.lcm_dvd (hi.trans (S.mono (le_max_left i j)))
    (hj.trans (S.mono (le_max_right i j)))⟩

theorem covers_mul {a b : ℕ} (hab : Nat.Coprime a b) (ha : S.Covers a) (hb : S.Covers b) :
    S.Covers (a * b) := by
  rw [← hab.lcm_eq_mul]
  exact S.covers_lcm ha hb

/-- Every positive target is read at some stage. -/
def Cofinal : Prop := ∀ b : ℕ, 0 < b → S.Covers b

/-- Over a positive primary, a schedule reads every target exactly when it reads
every power of the primary and every target coprime to the primary. -/
theorem cofinal_iff_split {P : ℕ} (hP : 0 < P) :
    S.Cofinal ↔ (∀ e : ℕ, S.Covers (P ^ e)) ∧
      ∀ c : ℕ, 0 < c → Nat.Coprime c P → S.Covers c := by
  constructor
  · intro h
    exact ⟨fun e => h _ (Nat.pow_pos hP), fun c hc _ => h c hc⟩
  · rintro ⟨hpow, hcop⟩ b hb
    obtain ⟨g, c, rfl, hg, hc⟩ := shared_split P hb
    have hc0 : 0 < c := Nat.pos_of_ne_zero fun h => by simp [h] at hb
    exact S.covers_mul ((Nat.Coprime.pow_right _ hc).coprime_dvd_right hg).symm
      (S.covers_of_dvd hg (hpow _)) (hcop c hc0 hc)

/-- The obstruction: a schedule misses some target exactly when it misses a
power of the primary or a target coprime to the primary. -/
theorem not_cofinal_iff_split {P : ℕ} (hP : 0 < P) :
    ¬ S.Cofinal ↔ (∃ e : ℕ, ¬ S.Covers (P ^ e)) ∨
      ∃ c : ℕ, 0 < c ∧ Nat.Coprime c P ∧ ¬ S.Covers c := by
  rw [S.cofinal_iff_split hP, not_and_or]
  simp only [not_forall, exists_prop]

/-- At an uncovered stage, zero and the stage period agree on every reading
taken so far and differ at the target. -/
theorem stage_collision {n b : ℕ} (h : ¬ b ∣ S.period n) :
    (∀ j ≤ n, (S.period n : ℤ) % (S.period j : ℤ) = 0 % (S.period j : ℤ)) ∧
      (S.period n : ℤ) % (b : ℤ) ≠ 0 % (b : ℤ) := by
  constructor
  · intro j hj
    rw [Int.zero_emod]
    exact Int.emod_eq_zero_of_dvd (Int.natCast_dvd_natCast.mpr (S.mono hj))
  · rw [Int.zero_emod]
    intro hz
    exact h (Int.natCast_dvd_natCast.mp (Int.dvd_of_emod_eq_zero hz))

end Schedule

/-- Powers of one positive period. -/
def powerSchedule (M : ℕ) (hM : 0 < M) : Schedule where
  period n := M ^ n
  positive _ := Nat.pow_pos hM
  chain n := pow_dvd_pow M (Nat.le_succ n)

/-- The selected primary-power tower is the power schedule of 30030. -/
theorem power_family :
    (powerSchedule selectedPrimary (by decide)).family = selectedPrimaryPowers := rfl

/-- The power tower reads exactly the targets that divide a power of its own
period. -/
theorem power_covers_iff (M : ℕ) (hM : 0 < M) {b : ℕ} (hb : 0 < b) :
    (powerSchedule M hM).Covers b ↔ b ∣ M ^ b := by
  constructor
  · rintro ⟨n, hn⟩
    obtain ⟨g, c, hgc, hg, hc⟩ := shared_split M hb
    have hcn : c ∣ M ^ n := (Dvd.intro_left g hgc.symm).trans hn
    have hc1 : c = 1 := Nat.Coprime.eq_one_of_dvd (Nat.Coprime.pow_right n hc) hcn
    have hbg : b = g := by rw [hgc, hc1, mul_one]
    exact (dvd_of_eq hbg).trans hg
  · intro h
    exact ⟨b, h⟩

/-- Order 34 is missed by every stage of the selected primary-power tower: 17
is coprime to every power of 30030. -/
theorem power_misses_thirty_four :
    ¬ (powerSchedule selectedPrimary (by decide)).Covers 34 := by
  rintro ⟨n, hn⟩
  have h17 : 17 ∣ selectedPrimary ^ n := (by decide : 17 ∣ 34).trans hn
  have h1 := Nat.Coprime.eq_one_of_dvd
    (Nat.Coprime.pow_right n (by decide : Nat.Coprime 17 selectedPrimary)) h17
  omega

/-- Stage `n` joins the fixed primary with a growing list of sister trays. -/
def ofAnchors (M : ℕ) (hM : 0 < M) (anchors : ℕ → List ℕ)
    (hpos : ∀ n, ∀ a ∈ anchors n, 0 < a)
    (hgrow : ∀ n, ∀ a ∈ anchors n, a ∈ anchors (n + 1)) : Schedule where
  period n := M * resolution M (anchors n)
  positive n := Nat.mul_pos hM (resolution_pos M _ (hpos n))
  chain n := by
    rw [source_period, source_period]
    refine Nat.lcm_dvd (Nat.dvd_lcm_left _ _) ((anchor_lcm_dvd_iff _ _).mpr fun a ha => ?_)
    exact ((anchor_lcm_dvd_iff _ _).mp dvd_rfl a (hgrow n a ha)).trans (Nat.dvd_lcm_right _ _)

section Anchors

variable (M : ℕ) (hM : 0 < M) (anchors : ℕ → List ℕ)
  (hpos : ∀ n, ∀ a ∈ anchors n, 0 < a)
  (hgrow : ∀ n, ∀ a ∈ anchors n, a ∈ anchors (n + 1))

theorem ofAnchors_period (n : ℕ) :
    (ofAnchors M hM anchors hpos hgrow).period n = Nat.lcm M (anchorLCM (anchors n)) :=
  source_period M (anchors n)

theorem anchor_dvd_period {n a : ℕ} (ha : a ∈ anchors n) :
    a ∣ (ofAnchors M hM anchors hpos hgrow).period n := by
  rw [ofAnchors_period]
  exact ((anchor_lcm_dvd_iff _ _).mp dvd_rfl a ha).trans (Nat.dvd_lcm_right _ _)

theorem primary_dvd_period (n : ℕ) : M ∣ (ofAnchors M hM anchors hpos hgrow).period n :=
  Dvd.intro _ rfl

/-- Exact coverage at one stage. On every shell, the stage readings determine
the target residue of every signed source exactly when the target divides the
stage period. -/
theorem stage_reads_iff (n b : ℕ) (hb : 0 < b) (r : ℤ) :
    (∃ answer : ExactObservation.Observed (anchorObservation M (anchors n) r) → ℤ,
      ∀ k, answer (ExactObservation.reading (anchorObservation M (anchors n) r) k) =
        affineTarget M b r k) ↔
      b ∣ (ofAnchors M hM anchors hpos hgrow).period n := by
  rw [combined_target_recoverable_iff M b (anchors n) r hb (hpos n),
    reduced_target_dvd_iff M b _ hb]
  rfl

end Anchors

theorem anchorLCM_coprime (l : List ℕ) (k : ℕ) (h : ∀ a ∈ l, Nat.Coprime a k) :
    Nat.Coprime (anchorLCM l) k := by
  induction l with
  | nil => simp [anchorLCM]
  | cons a rest ih =>
    have ha := h a (by simp)
    have hr := ih fun b hb => h b (by simp [hb])
    exact Nat.Coprime.coprime_dvd_left (Nat.lcm_dvd_mul a (anchorLCM rest))
      (Nat.Coprime.mul_left ha hr)

/-- A unit modulo `h` supplies a positive star coefficient whose anchor is
divisible by `h`. -/
theorem star_coefficient {P h : ℕ} (hh : 1 < h) (hc : Nat.Coprime P h) :
    ∃ c : ℕ, h ∣ (c + 1) * P + 1 := by
  obtain ⟨m, -, hm⟩ := Nat.exists_mul_mod_eq_one_of_coprime hc hh
  obtain ⟨h', rfl⟩ : ∃ h', h = h' + 1 := ⟨h - 1, by omega⟩
  have hdecomp : P * m = (h' + 1) * (P * m / (h' + 1)) + 1 := by
    have := Nat.div_add_mod (P * m) (h' + 1)
    omega
  have hm0 : m ≠ 0 := by
    rintro rfl
    simp at hm
  have hh0 : h' ≠ 0 := by omega
  obtain ⟨c, hc'⟩ : ∃ c, m * h' = c + 1 :=
    ⟨m * h' - 1, by have := Nat.mul_pos (Nat.pos_of_ne_zero hm0) (Nat.pos_of_ne_zero hh0); omega⟩
  refine ⟨c, h' * (P * m / (h' + 1)) + 1, ?_⟩
  rw [← hc']
  calc m * h' * P + 1 = h' * (P * m) + 1 := by ring
    _ = h' * ((h' + 1) * (P * m / (h' + 1)) + 1) + 1 := by rw [← hdecomp]
    _ = (h' + 1) * (h' * (P * m / (h' + 1)) + 1) := by ring

/-! ### The refined star family -/

/-- Refinement readings at `P^(i+1)` and star readings at `(c+1) P^(i+1) + 1`,
for `i, c < n`. -/
def refinedStarAnchors (P n : ℕ) : List ℕ :=
  (List.range n).flatMap fun i =>
    P ^ (i + 1) :: (List.range n).map fun c => (c + 1) * P ^ (i + 1) + 1

theorem mem_refinedStarAnchors {P n a : ℕ} :
    a ∈ refinedStarAnchors P n ↔
      ∃ i < n, a = P ^ (i + 1) ∨ ∃ c < n, a = (c + 1) * P ^ (i + 1) + 1 := by
  simp only [refinedStarAnchors, List.mem_flatMap, List.mem_range, List.mem_cons, List.mem_map]
  constructor
  · rintro ⟨i, hi, h | ⟨c, hc, rfl⟩⟩
    · exact ⟨i, hi, Or.inl h⟩
    · exact ⟨i, hi, Or.inr ⟨c, hc, rfl⟩⟩
  · rintro ⟨i, hi, h | ⟨c, hc, rfl⟩⟩
    · exact ⟨i, hi, Or.inl h⟩
    · exact ⟨i, hi, Or.inr ⟨c, hc, rfl⟩⟩

/-- The refined star schedule of a fixed primary `P`. -/
def refinedStar (P : ℕ) (hP : 0 < P) : Schedule :=
  ofAnchors P hP (refinedStarAnchors P)
    (fun n a ha => by
      obtain ⟨i, _, rfl | ⟨c, _, rfl⟩⟩ := mem_refinedStarAnchors.mp ha
      · exact Nat.pow_pos hP
      · exact Nat.succ_pos _)
    (fun n a ha => by
      obtain ⟨i, hi, h⟩ := mem_refinedStarAnchors.mp ha
      refine mem_refinedStarAnchors.mpr ⟨i, by omega, ?_⟩
      rcases h with h | ⟨c, hc, h⟩
      · exact Or.inl h
      · exact Or.inr ⟨c, by omega, h⟩)

theorem refinedStar_power_dvd (P : ℕ) (hP : 0 < P) {i n : ℕ} (hi : i < n) :
    P ^ (i + 1) ∣ (refinedStar P hP).period n :=
  anchor_dvd_period P hP _ _ _ (mem_refinedStarAnchors.mpr ⟨i, hi, Or.inl rfl⟩)

theorem refinedStar_star_dvd (P : ℕ) (hP : 0 < P) {i c n : ℕ} (hi : i < n) (hc : c < n) :
    (c + 1) * P ^ (i + 1) + 1 ∣ (refinedStar P hP).period n :=
  anchor_dvd_period P hP _ _ _ (mem_refinedStarAnchors.mpr ⟨i, hi, Or.inr ⟨c, hc, rfl⟩⟩)

/-- Theorem 2 of the profinite bridge paper: with refinement readings and
star readings, the fixed primary reads every positive target at some stage.
Refinement readings read the part dividing a power of the primary; one star at
the first level reads the coprime part. -/
theorem refinedStar_cofinal (P : ℕ) (hP : 0 < P) : (refinedStar P hP).Cofinal := by
  rw [Schedule.cofinal_iff_split _ hP]
  refine ⟨fun e => ?_, fun c hc hcP => ?_⟩
  · rcases Nat.eq_zero_or_pos e with rfl | he
    · simpa using Schedule.covers_one _
    · obtain ⟨e', rfl⟩ : ∃ e', e = e' + 1 := ⟨e - 1, by omega⟩
      exact ⟨e' + 1, refinedStar_power_dvd P hP (Nat.lt_succ_self e')⟩
  · rcases Nat.lt_or_ge 1 c with h1 | h1
    · obtain ⟨k, hk⟩ := star_coefficient h1 hcP.symm
      refine ⟨k + 1, hk.trans ?_⟩
      simpa using refinedStar_star_dvd P hP (i := 0) (c := k) (n := k + 1) (Nat.succ_pos k)
        (Nat.lt_succ_self k)
    · obtain rfl : c = 1 := by omega
      exact Schedule.covers_one _

/-- The paper's order-34 example: the star `2 * 30030 + 1 = 60061 = 17 * 3533`
supplies the missing lane at the second stage. -/
theorem refinedStar_reads_thirty_four :
    34 ∣ (refinedStar selectedPrimary (by decide)).period 2 := by
  have h2 : 2 ∣ (refinedStar selectedPrimary (by decide)).period 2 :=
    (by decide : 2 ∣ selectedPrimary ^ (0 + 1)).trans
      (refinedStar_power_dvd selectedPrimary (by decide) (by decide : 0 < 2))
  have h17 : 17 ∣ (refinedStar selectedPrimary (by decide)).period 2 :=
    (by decide : 17 ∣ (1 + 1) * selectedPrimary ^ (0 + 1) + 1).trans
      (refinedStar_star_dvd selectedPrimary (by decide) (by decide : 0 < 2) (by decide : 1 < 2))
  exact Nat.Coprime.mul_dvd_of_dvd_of_dvd (by decide : Nat.Coprime 2 17) h2 h17

/-! ### Stars over a primary held at one precision -/

def fixedStarAnchors (P n : ℕ) : List ℕ := (List.range n).map fun c => (c + 1) * P + 1

theorem mem_fixedStarAnchors {P n a : ℕ} :
    a ∈ fixedStarAnchors P n ↔ ∃ c < n, a = (c + 1) * P + 1 := by
  simp only [fixedStarAnchors, List.mem_map, List.mem_range]
  constructor
  · rintro ⟨c, hc, rfl⟩
    exact ⟨c, hc, rfl⟩
  · rintro ⟨c, hc, rfl⟩
    exact ⟨c, hc, rfl⟩

/-- Every star over `P`, with no refinement of the primary itself. -/
def fixedStar (P : ℕ) (hP : 0 < P) : Schedule :=
  ofAnchors P hP (fixedStarAnchors P)
    (fun n a ha => by
      obtain ⟨c, _, rfl⟩ := mem_fixedStarAnchors.mp ha
      exact Nat.succ_pos _)
    (fun n a ha => by
      obtain ⟨c, hc, h⟩ := mem_fixedStarAnchors.mp ha
      exact mem_fixedStarAnchors.mpr ⟨c, by omega, h⟩)

theorem fixedStar_lcm_coprime (P n : ℕ) :
    Nat.Coprime (anchorLCM (fixedStarAnchors P n)) P := by
  refine anchorLCM_coprime _ _ fun a ha => ?_
  obtain ⟨c, _, rfl⟩ := mem_fixedStarAnchors.mp ha
  rw [Nat.coprime_mul_right_add_left]
  exact Nat.coprime_one_left P

/-- Exact coverage with the primary held fixed: a target is read exactly when
its required winding period is coprime to the primary. -/
theorem fixedStar_covers_iff (P : ℕ) (hP : 0 < P) {b : ℕ} (hb : 0 < b) :
    (fixedStar P hP).Covers b ↔ Nat.Coprime (reducedTargetPeriod P b) P := by
  constructor
  · rintro ⟨n, hn⟩
    have hred : reducedTargetPeriod P b ∣ resolution P (fixedStarAnchors P n) :=
      (reduced_target_dvd_iff P b _ hb).mpr hn
    have hres : resolution P (fixedStarAnchors P n) ∣ anchorLCM (fixedStarAnchors P n) :=
      Nat.div_dvd_of_dvd (Nat.gcd_dvd_right _ _)
    exact Nat.Coprime.coprime_dvd_left (hred.trans hres) (fixedStar_lcm_coprime P n)
  · intro hcop
    rcases Nat.lt_or_ge 1 (reducedTargetPeriod P b) with hh | hh
    · obtain ⟨c, hc⟩ := star_coefficient hh hcop.symm
      refine ⟨c + 1, (reduced_target_dvd_iff P b _ hb).mp ?_⟩
      have hmem : (c + 1) * P + 1 ∈ fixedStarAnchors P (c + 1) :=
        mem_fixedStarAnchors.mpr ⟨c, Nat.lt_succ_self c, rfl⟩
      have hl : reducedTargetPeriod P b ∣ anchorLCM (fixedStarAnchors P (c + 1)) :=
        hc.trans ((anchor_lcm_dvd_iff _ _).mp dvd_rfl _ hmem)
      have hg : Nat.gcd P (anchorLCM (fixedStarAnchors P (c + 1))) = 1 :=
        (fixedStar_lcm_coprime P (c + 1)).symm
      simpa [resolution, hg] using hl
    · have h1 : reducedTargetPeriod P b = 1 := by
        have := reduced_target_period_pos P b hb
        omega
      exact ⟨0, (reduced_target_dvd_iff P b _ hb).mp (h1 ▸ one_dvd _)⟩

/-- With the primary held at 30030, no collection of stars reads a target
modulo 4 or modulo 242. -/
theorem fixedStar_misses :
    ¬ (fixedStar selectedPrimary (by decide)).Covers 4 ∧
      ¬ (fixedStar selectedPrimary (by decide)).Covers 242 := by
  rw [fixedStar_covers_iff _ _ (by decide), fixedStar_covers_iff _ _ (by decide)]
  decide

/-- The same family reads order 34. -/
theorem fixedStar_reads_thirty_four :
    (fixedStar selectedPrimary (by decide)).Covers 34 := by
  rw [fixedStar_covers_iff _ _ (by decide)]
  decide

/-! ### Composite sisters phase-locked to the primary -/

/-- Star sisters at `(c + 1) P + 1` and composite lock sisters at `L ^ (i + 1)`,
for `c, i < n`. A lock sister shares `gcd P L` with the primary. -/
def lockedStarAnchors (P L n : ℕ) : List ℕ :=
  fixedStarAnchors P n ++ (List.range n).map fun i => L ^ (i + 1)

theorem mem_lockedStarAnchors {P L n a : ℕ} :
    a ∈ lockedStarAnchors P L n ↔
      (∃ c < n, a = (c + 1) * P + 1) ∨ ∃ i < n, a = L ^ (i + 1) := by
  simp only [lockedStarAnchors, List.mem_append, mem_fixedStarAnchors, List.mem_map,
    List.mem_range]
  constructor
  · rintro (h | ⟨i, hi, rfl⟩)
    · exact Or.inl h
    · exact Or.inr ⟨i, hi, rfl⟩
  · rintro (h | ⟨i, hi, rfl⟩)
    · exact Or.inl h
    · exact Or.inr ⟨i, hi, rfl⟩

/-- Stars together with composite sisters locked to the primary through `L`. -/
def lockedStar (P L : ℕ) (hP : 0 < P) (hL : 0 < L) : Schedule :=
  ofAnchors P hP (lockedStarAnchors P L)
    (fun n a ha => by
      rcases mem_lockedStarAnchors.mp ha with ⟨c, _, rfl⟩ | ⟨i, _, rfl⟩
      · exact Nat.succ_pos _
      · exact Nat.pow_pos hL)
    (fun n a ha => by
      refine mem_lockedStarAnchors.mpr ?_
      rcases mem_lockedStarAnchors.mp ha with ⟨c, hc, h⟩ | ⟨i, hi, h⟩
      · exact Or.inl ⟨c, by omega, h⟩
      · exact Or.inr ⟨i, by omega, h⟩)

theorem lockedStar_primary_dvd (P L : ℕ) (hP : 0 < P) (hL : 0 < L) (n : ℕ) :
    P ∣ (lockedStar P L hP hL).period n :=
  primary_dvd_period P hP _ _ _ n

theorem lockedStar_lock_dvd (P L : ℕ) (hP : 0 < P) (hL : 0 < L) {i n : ℕ} (hi : i < n) :
    L ^ (i + 1) ∣ (lockedStar P L hP hL).period n :=
  anchor_dvd_period P hP _ _ _ (mem_lockedStarAnchors.mpr (Or.inr ⟨i, hi, rfl⟩))

theorem lockedStar_star_dvd (P L : ℕ) (hP : 0 < P) (hL : 0 < L) {c n : ℕ} (hc : c < n) :
    (c + 1) * P + 1 ∣ (lockedStar P L hP hL).period n :=
  anchor_dvd_period P hP _ _ _ (mem_lockedStarAnchors.mpr (Or.inl ⟨c, hc, rfl⟩))

/-- Locked to every lane, the family reads every positive target. -/
theorem lockedStar_cofinal (P L : ℕ) (hP : 0 < P) (hL : 0 < L) (hPL : P ∣ L) :
    (lockedStar P L hP hL).Cofinal := by
  rw [Schedule.cofinal_iff_split _ hP]
  refine ⟨fun e => ?_, fun c hc hcP => ?_⟩
  · rcases Nat.eq_zero_or_pos e with rfl | he
    · simpa using Schedule.covers_one _
    · obtain ⟨e', rfl⟩ : ∃ e', e = e' + 1 := ⟨e - 1, by omega⟩
      exact ⟨e' + 1, (pow_dvd_pow_of_dvd hPL _).trans
        (lockedStar_lock_dvd P L hP hL (Nat.lt_succ_self e'))⟩
  · rcases Nat.lt_or_ge 1 c with h1 | h1
    · obtain ⟨k, hk⟩ := star_coefficient h1 hcP.symm
      exact ⟨k + 1, hk.trans (lockedStar_star_dvd P L hP hL (Nat.lt_succ_self k))⟩
    · obtain rfl : c = 1 := by omega
      exact Schedule.covers_one _

/-- A required winding period that shares a factor `k > 1` with the primary,
where `k` is coprime to the lock, is read at no stage. -/
theorem lockedStar_misses (P L : ℕ) (hP : 0 < P) (hL : 0 < L) {k b : ℕ} (hk : 1 < k)
    (hkP : k ∣ P) (hkL : Nat.Coprime L k) (hb : 0 < b)
    (hkb : k ∣ reducedTargetPeriod P b) :
    ¬ (lockedStar P L hP hL).Covers b := by
  rintro ⟨n, hn⟩
  have hred : reducedTargetPeriod P b ∣ resolution P (lockedStarAnchors P L n) :=
    (reduced_target_dvd_iff P b _ hb).mpr hn
  have hres : resolution P (lockedStarAnchors P L n) ∣ anchorLCM (lockedStarAnchors P L n) :=
    Nat.div_dvd_of_dvd (Nat.gcd_dvd_right _ _)
  have hcop : Nat.Coprime (anchorLCM (lockedStarAnchors P L n)) k := by
    refine anchorLCM_coprime _ _ fun a ha => ?_
    rcases mem_lockedStarAnchors.mp ha with ⟨c, _, rfl⟩ | ⟨i, _, rfl⟩
    · refine Nat.Coprime.coprime_dvd_right hkP ?_
      rw [Nat.coprime_mul_right_add_left]
      exact Nat.coprime_one_left P
    · exact Nat.Coprime.pow_left _ hkL
  have h1 := Nat.Coprime.eq_one_of_dvd hcop.symm (hkb.trans (hred.trans hres))
  omega

/-- Over 30030 with the lock at 22, sisters phase-locked to lanes 2 and 11, the
second stage reads 4, 242 and 484 through the composite sister 484 and reads 34
through the star 60061. -/
theorem safeBasis_lock_reads :
    4 ∣ (lockedStar selectedPrimary 22 (by decide) (by decide)).period 2 ∧
    242 ∣ (lockedStar selectedPrimary 22 (by decide) (by decide)).period 2 ∧
    484 ∣ (lockedStar selectedPrimary 22 (by decide) (by decide)).period 2 ∧
    34 ∣ (lockedStar selectedPrimary 22 (by decide) (by decide)).period 2 := by
  have h484 : 484 ∣ (lockedStar selectedPrimary 22 (by decide) (by decide)).period 2 :=
    (by decide : 484 ∣ 22 ^ (1 + 1)).trans
      (lockedStar_lock_dvd selectedPrimary 22 (by decide) (by decide) (by decide : 1 < 2))
  have h17 : 17 ∣ (lockedStar selectedPrimary 22 (by decide) (by decide)).period 2 :=
    (by decide : 17 ∣ (1 + 1) * selectedPrimary + 1).trans
      (lockedStar_star_dvd selectedPrimary 22 (by decide) (by decide) (by decide : 1 < 2))
  have h2 : 2 ∣ (lockedStar selectedPrimary 22 (by decide) (by decide)).period 2 :=
    (by decide : 2 ∣ selectedPrimary).trans
      (lockedStar_primary_dvd selectedPrimary 22 (by decide) (by decide) 2)
  exact ⟨(by decide : 4 ∣ 484).trans h484, (by decide : 242 ∣ 484).trans h484, h484,
    Nat.Coprime.mul_dvd_of_dvd_of_dvd (by decide : Nat.Coprime 2 17) h2 h17⟩

/-- The same family reads 9, 25, 49 and 169 at no stage: their required winding
periods 3, 5, 7 and 13 are shared with the primary and coprime to the lock. -/
theorem safeBasis_lock_misses :
    ¬ (lockedStar selectedPrimary 22 (by decide) (by decide)).Covers 9 ∧
    ¬ (lockedStar selectedPrimary 22 (by decide) (by decide)).Covers 25 ∧
    ¬ (lockedStar selectedPrimary 22 (by decide) (by decide)).Covers 49 ∧
    ¬ (lockedStar selectedPrimary 22 (by decide) (by decide)).Covers 169 :=
  ⟨lockedStar_misses _ _ _ _ (k := 3) (by decide) (by decide) (by decide) (by decide) (by decide),
    lockedStar_misses _ _ _ _ (k := 5) (by decide) (by decide) (by decide) (by decide) (by decide),
    lockedStar_misses _ _ _ _ (k := 7) (by decide) (by decide) (by decide) (by decide) (by decide),
    lockedStar_misses _ _ _ _ (k := 13) (by decide) (by decide) (by decide) (by decide)
      (by decide)⟩

end KElimination.ProfiniteObservations.SisterSchedule
