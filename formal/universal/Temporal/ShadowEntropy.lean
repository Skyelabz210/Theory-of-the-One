import Std

/-! Reversible carried steps and quotient-discard fibers. Entropy requires a
    probability model and is not defined or asserted by these theorems. -/
namespace Temporal.ShadowEntropy

/-- The chart is a phase and an integer winding; the source is specification data. -/
def Chart (M : Int) := {s : Int × Int // 0 ≤ s.1 ∧ s.1 < M}

def encode (M : Int) (hM : 0 < M) (x : Int) : Chart M :=
  ⟨(x % M, x / M), Int.emod_nonneg _ (by omega), Int.emod_lt_of_pos _ hM⟩

def decode {M : Int} (s : Chart M) : Int := s.val.1 + M * s.val.2

theorem decode_encode (M : Int) (hM : 0 < M) (x : Int) :
    decode (encode M hM x) = x := Int.emod_add_mul_ediv x M

theorem encode_decode (M : Int) (hM : 0 < M) (s : Chart M) :
    encode M hM (decode s) = s := by
  apply Subtype.ext
  apply Prod.ext
  · change (s.val.1 + M * s.val.2) % M = s.val.1
    rw [Int.add_mul_emod_self_left, Int.emod_eq_of_lt s.property.1 s.property.2]
  · change (s.val.1 + M * s.val.2) / M = s.val.2
    rw [Int.add_mul_ediv_left _ _ (by omega), Int.ediv_eq_zero_of_lt s.property.1 s.property.2]
    simp

def step (M : Int) (hM : 0 < M) (s : Chart M) : Chart M :=
  encode M hM (decode s + 1)

def back (M : Int) (hM : 0 < M) (s : Chart M) : Chart M :=
  encode M hM (decode s - 1)

theorem back_step (M : Int) (hM : 0 < M) (s : Chart M) :
    back M hM (step M hM s) = s := by
  unfold back step
  rw [decode_encode]
  simp only [Int.add_sub_cancel]
  exact encode_decode M hM s

theorem step_back (M : Int) (hM : 0 < M) (s : Chart M) :
    step M hM (back M hM s) = s := by
  unfold back step
  rw [decode_encode]
  simp only [Int.sub_add_cancel]
  exact encode_decode M hM s

/-- Injective and surjective on the full chart, including negative windings. -/
theorem clean_step_bijection (M : Int) (hM : 0 < M) :
    (∀ a b : Chart M, step M hM a = step M hM b → a = b) ∧
    (∀ b : Chart M, ∃ a : Chart M, step M hM a = b) := by
  constructor
  · intro a b h
    have h' := congrArg (back M hM) h
    simpa only [back_step] using h'
  · intro b
    exact ⟨back M hM b, step_back M hM b⟩

/-- A finite winding window maps bijectively onto one phase fiber. -/
def fiberPoint (M : Int) (_hM : 0 < M) (r : Int)
    (hr0 : 0 ≤ r) (hrM : r < M) {L : Nat} (k : Fin L) : Chart M :=
  ⟨(r, k.val), hr0, hrM⟩

theorem fiberPoint_injective (M : Int) (hM : 0 < M) (r : Int)
    (hr0 : 0 ≤ r) (hrM : r < M) {L : Nat} :
    ∀ a b : Fin L, fiberPoint M hM r hr0 hrM a = fiberPoint M hM r hr0 hrM b → a = b := by
  intro a b h
  have heq := congrArg (fun s : Chart M => s.val.2) h
  apply Fin.ext
  exact Int.ofNat.inj heq

theorem fiberPoint_phase (M : Int) (hM : 0 < M) (r : Int)
    (hr0 : 0 ≤ r) (hrM : r < M) {L : Nat} (k : Fin L) :
    (fiberPoint M hM r hr0 hrM k).val.1 = r := rfl

/-- The two points in a window of length at least two are distinct and lose
    their distinction when only the phase is observed. -/
theorem quotient_discard_not_injective (M : Int) (_hM : 0 < M) (r : Int)
    (hr0 : 0 ≤ r) (hrM : r < M) :
    ∃ a b : Chart M, a ≠ b ∧ a.val.1 = b.val.1 := by
  let a : Chart M := ⟨(r, 0), hr0, hrM⟩
  let b : Chart M := ⟨(r, 1), hr0, hrM⟩
  refine ⟨a, b, ?_, rfl⟩
  intro h
  have hh := congrArg (fun s : Chart M => s.val.2) h
  change (0 : Int) = 1 at hh
  omega

/-- Completeness of the finite fiber enumeration. No uniform distribution is assumed. -/
theorem fiberPoint_surjective (M : Int) (hM : 0 < M) (r : Int)
    (hr0 : 0 ≤ r) (hrM : r < M) (L : Nat) (s : Chart M)
    (hphase : s.val.1 = r) (hlo : 0 ≤ s.val.2) (hhi : s.val.2 < L) :
    ∃ k : Fin L, fiberPoint M hM r hr0 hrM k = s := by
  let k : Fin L := ⟨s.val.2.toNat, (Int.toNat_lt hlo).2 hhi⟩
  refine ⟨k, ?_⟩
  apply Subtype.ext
  apply Prod.ext
  · exact hphase.symm
  · exact Int.toNat_of_nonneg hlo

/-- A unit step crosses at most one winding boundary, in either direction. -/
theorem forward_winding (M : Int) (hM : 0 < M) (x : Int) :
    (x + 1) / M = x / M + if x % M = M - 1 then 1 else 0 := by
  have hn : M ≠ 0 := by omega
  have hr0 : 0 ≤ x % M := Int.emod_nonneg x hn
  have hrM : x % M < M := Int.emod_lt_of_pos x hM
  have hx : x + 1 = (x % M + 1) + M * (x / M) := by
    have h := Int.emod_add_mul_ediv x M
    omega
  rw [hx, Int.add_mul_ediv_left _ _ hn]
  by_cases h : x % M = M - 1
  · rw [if_pos h]
    have heq : x % M + 1 = M := by omega
    rw [heq, Int.ediv_self hn]
    omega
  · rw [if_neg h]
    have hz : 0 ≤ x % M + 1 := by omega
    have ht : x % M + 1 < M := by omega
    rw [Int.ediv_eq_zero_of_lt hz ht]
    omega

theorem backward_winding (M : Int) (hM : 0 < M) (x : Int) :
    (x - 1) / M = x / M - if x % M = 0 then 1 else 0 := by
  have hn : M ≠ 0 := by omega
  have hr0 : 0 ≤ x % M := Int.emod_nonneg x hn
  have hrM : x % M < M := Int.emod_lt_of_pos x hM
  have hx : x - 1 = (x % M - 1) + M * (x / M) := by
    have h := Int.emod_add_mul_ediv x M
    omega
  rw [hx, Int.add_mul_ediv_left _ _ hn]
  by_cases h : x % M = 0
  · rw [if_pos h, h]
    have hv : (-1 : Int) / M = -1 := Int.ediv_eq_neg_one_of_neg_of_le (by omega) (by omega)
    simp only [Int.zero_sub, hv]
    omega
  · rw [if_neg h]
    have hz : 0 ≤ x % M - 1 := by omega
    have ht : x % M - 1 < M := by omega
    rw [Int.ediv_eq_zero_of_lt hz ht]
    omega

end Temporal.ShadowEntropy
