import ResidueSeries
import StarLift

/-!
# Stirling numbers of the second kind: two classical representations and
# their exact residue transport

Reading note: status words in this file are not verdicts. Every result stays
active.

Classical layer (sections 1–4), no CRAM meaning attached:

* `S n k`   — Stirling numbers of the second kind by the counting recurrence
              `S(n+1,k+1) = (k+1) S(n,k+1) + S(n,k)`.
* `h r k`   — the complete homogeneous symmetric polynomial `h_r(1,…,k)`,
              by its own recurrence `h_{r+1}(1..k+1) = (k+1) h_r(1..k+1) + h_{r+1}(1..k)`.
* `hp r k`  — the coefficient of `x^r` in the finite product `∏_{j=1}^{k} (1 - j x)⁻¹`,
              built factor by factor as a Cauchy product with a geometric series.
* `sel r k` — the literal sum, over weakly ordered selections of `r` integers
              from `{1,…,k}`, of their products (the statement in the problem).
* `D n k`   — the finite-difference sum `Σ_{j=0}^{k} (-1)^{k-j} C(k,j) j^n` over `Int`.

Main classical theorems:

* `S_eq_h`        : `S (r+k) k = h r k`           (i.e. `S(n,k) = h_{n-k}(1..k)`)
* `hp_eq_h`, `sel_eq_h` : the product coefficient and the literal selection sum
                    are the same numbers.
* `factorial_mul_S_eq_D` : `k! * S(n,k) = D(n,k)` over `Int` (the finite-difference
                    formula with `1/k!` stated as an exact multiplication, no division).
* `S_eq_D_ediv`   : `S(n,k) = D(n,k) / k!` where the division is exact
                    (`D % k! = 0` is proved, nothing is truncated).

Residue-transport layer (section 5), each statement about one modulus at a time
(no lane is combined with another):

* `hMod_eq`       : running the `h` recurrence with every step reduced mod `m`
                    returns `h r k % m` for every positive or zero `m`. Ring operations
                    only: addition and multiplication by the public constants `j`.
* `fd_lane_unit`  : for an anchor `A` with a public inverse certificate
                    `(inv * k!) % A = 1 % A`, `(D % A * inv) % A = S % A`.
* `fd_lane_shared`: if `p ∣ k!` then `D % p = 0` for every `n` — the finite-difference
                    route's reading in that lane carries no information about `S mod p`.
* `stirling_star_winding` : StarLift's adjacent query applied to the Stirling source
                    returns the winding class `(S / M) % (M+1)` from the two readings
                    `S % M` and `S % (M+1)`.
-/

namespace KElimination.Stirling

open KElimination.ResidueSeries

/-! ## 1. The three Nat-valued objects -/

/-- Stirling numbers of the second kind, by the counting recurrence. -/
def S : Nat → Nat → Nat
  | 0, 0 => 1
  | 0, _ + 1 => 0
  | _ + 1, 0 => 0
  | n + 1, k + 1 => (k + 1) * S n (k + 1) + S n k

/-- `h r k = h_r(1,…,k)`, by the recurrence obtained from the generating function. -/
def h : Nat → Nat → Nat
  | 0, _ => 1
  | _ + 1, 0 => 0
  | r + 1, k + 1 => (k + 1) * h r (k + 1) + h (r + 1) k

theorem h_zero_left (k : Nat) : h 0 k = 1 := by
  cases k <;> simp [h]

theorem h_succ_zero (r : Nat) : h (r + 1) 0 = 0 := by
  simp [h]

theorem h_succ_succ (r k : Nat) :
    h (r + 1) (k + 1) = (k + 1) * h r (k + 1) + h (r + 1) k := by
  simp [h]

/-- `S n k = 0` when `k > n`. -/
theorem S_above : ∀ n k : Nat, n < k → S n k = 0
  | 0, 0, h => absurd h (by omega)
  | 0, _ + 1, _ => by simp [S]
  | _ + 1, 0, h => absurd h (by omega)
  | n + 1, k + 1, hlt => by
      simp only [S]
      rw [S_above n (k + 1) (by omega), S_above n k (by omega)]; simp

theorem S_diag : ∀ k : Nat, S k k = 1
  | 0 => rfl
  | k + 1 => by
      simp only [S]
      rw [S_above k (k + 1) (by omega), S_diag k]; simp

/-- **Stirling coefficient theorem.** `S(n,k) = h_{n-k}(1,…,k)`, written with
`n = r + k` so no natural subtraction is needed. -/
theorem S_eq_h : ∀ r k : Nat, S (r + k) k = h r k
  | 0, k => by rw [Nat.zero_add, S_diag, h_zero_left]
  | r + 1, 0 => by simp [S, h_succ_zero]
  | r + 1, k + 1 => by
      have e : r + 1 + (k + 1) = (r + 1 + k) + 1 := by omega
      rw [e]
      simp only [S]
      have i1 : S (r + 1 + k) (k + 1) = h r (k + 1) := by
        have := S_eq_h r (k + 1)
        rwa [show r + (k + 1) = r + 1 + k by omega] at this
      have i2 : S (r + 1 + k) k = h (r + 1) k := S_eq_h (r + 1) k
      rw [i1, i2, h_succ_succ]

/-! ## 2. The finite product `∏_{j=1}^{k} (1 - j x)⁻¹` and the literal selection sum -/

/-- Natural-number finite sum over indices strictly below `N` (Nat instance of
`ResidueSeries.sumBelow`, restated so the Nat file needs no algebra class). -/
def natSum : Nat → (Nat → Nat) → Nat
  | 0, _ => 0
  | n + 1, f => natSum n f + f n

theorem natSum_shift (N : Nat) (f : Nat → Nat) :
    natSum (N + 1) f = f 0 + natSum N (fun i => f (i + 1)) := by
  induction N with
  | zero => simp [natSum]
  | succ N ih =>
      show natSum (N + 1) f + f (N + 1) = f 0 + (natSum N (fun i => f (i + 1)) + f (N + 1))
      rw [ih]; omega

theorem natSum_mul_left (N : Nat) (f : Nat → Nat) (c : Nat) :
    natSum N (fun i => c * f i) = c * natSum N f := by
  induction N with
  | zero => simp [natSum]
  | succ N ih => simp only [natSum]; rw [ih, Nat.mul_add]

theorem natSum_congr (N : Nat) (f g : Nat → Nat) (hfg : ∀ i, i < N → f i = g i) :
    natSum N f = natSum N g := by
  induction N with
  | zero => rfl
  | succ N ih =>
      simp only [natSum]
      rw [ih (fun i hi => hfg i (by omega)), hfg N (by omega)]

/-- Coefficient of `x^r` in `∏_{j=1}^{k} (1 - j x)⁻¹`. Multiplying by the factor
`(1 - (k+1) x)⁻¹ = Σ_i (k+1)^i x^i` is the Cauchy product below. -/
def hp : Nat → Nat → Nat
  | r, 0 => if r = 0 then 1 else 0
  | r, k + 1 => natSum (r + 1) (fun i => (k + 1) ^ i * hp (r - i) k)

/-- The product coefficients satisfy the same recurrence as `h`. -/
theorem hp_succ_succ (r k : Nat) :
    hp (r + 1) (k + 1) = (k + 1) * hp r (k + 1) + hp (r + 1) k := by
  show natSum (r + 2) (fun i => (k + 1) ^ i * hp (r + 1 - i) k) =
    (k + 1) * natSum (r + 1) (fun i => (k + 1) ^ i * hp (r - i) k) + hp (r + 1) k
  rw [natSum_shift, ← natSum_mul_left]
  have : natSum (r + 1) (fun i => (k + 1) ^ (i + 1) * hp (r + 1 - (i + 1)) k) =
      natSum (r + 1) (fun i => (k + 1) * ((k + 1) ^ i * hp (r - i) k)) := by
    apply natSum_congr
    intro i _
    rw [show r + 1 - (i + 1) = r - i by omega, Nat.pow_succ]
    rw [Nat.mul_comm ((k + 1) ^ i) (k + 1), Nat.mul_assoc]
  rw [this]
  simp only [Nat.pow_zero, Nat.one_mul, Nat.sub_zero]
  omega

theorem hp_zero_left (k : Nat) : hp 0 k = 1 := by
  induction k with
  | zero => simp [hp]
  | succ k ih => simp [hp, natSum, ih]

theorem hp_succ_zero (r : Nat) : hp (r + 1) 0 = 0 := by
  simp [hp]

/-- **Generating-function form.** The coefficient of the finite product equals `h`. -/
theorem hp_eq_h : ∀ r k : Nat, hp r k = h r k
  | 0, k => by rw [hp_zero_left, h_zero_left]
  | r + 1, 0 => by rw [hp_succ_zero, h_succ_zero]
  | r + 1, k + 1 => by
      rw [hp_succ_succ, h_succ_succ, hp_eq_h r (k + 1), hp_eq_h (r + 1) k]

/-- Product and sum of a list of naturals (core Lean keeps `List.prod` in Mathlib). -/
def prodL : List Nat → Nat
  | [] => 1
  | a :: t => a * prodL t

def sumL : List Nat → Nat
  | [] => 0
  | a :: t => a + sumL t

theorem sumL_append (a b : List Nat) : sumL (a ++ b) = sumL a + sumL b := by
  induction a with
  | nil => simp [sumL]
  | cons x t ih => simp [sumL, ih]; omega

/-- All weakly decreasing lists of length `r` with entries in `{1,…,k}`
(head is the largest entry; reversing gives `i₁ ≤ ⋯ ≤ i_r`). The first block
uses the top value `k+1` at least once; the second never uses it. -/
def selections : Nat → Nat → List (List Nat)
  | 0, _ => [[]]
  | _ + 1, 0 => []
  | r + 1, k + 1 => (selections r (k + 1)).map (fun l => (k + 1) :: l) ++ selections (r + 1) k

/-- The literal sum of products over all selections (the problem's expression). -/
def sel (r k : Nat) : Nat := sumL ((selections r k).map prodL)

theorem sel_zero_left (k : Nat) : sel 0 k = 1 := by
  cases k <;> simp [sel, selections, sumL, prodL]

theorem sel_succ_zero (r : Nat) : sel (r + 1) 0 = 0 := by
  simp [sel, selections, sumL]

theorem prod_cons_sum (c : Nat) (L : List (List Nat)) :
    sumL ((L.map (fun l => c :: l)).map prodL) = c * sumL (L.map prodL) := by
  induction L with
  | nil => simp [sumL]
  | cons l L ih => simp only [List.map_cons, sumL, prodL] at ih ⊢; rw [ih, Nat.mul_add]

theorem sel_succ_succ (r k : Nat) :
    sel (r + 1) (k + 1) = (k + 1) * sel r (k + 1) + sel (r + 1) k := by
  simp only [sel, selections, List.map_append, sumL_append]
  rw [prod_cons_sum]

theorem sel_eq_h : ∀ r k : Nat, sel r k = h r k
  | 0, k => by rw [sel_zero_left, h_zero_left]
  | r + 1, 0 => by rw [sel_succ_zero, h_succ_zero]
  | r + 1, k + 1 => by
      rw [sel_succ_succ, h_succ_succ, sel_eq_h r (k + 1), sel_eq_h (r + 1) k]

/-- Every listed selection has the declared shape: length `r`, entries in
`{1,…,k}`, weakly decreasing. -/
theorem selections_shape : ∀ (r k : Nat) (l : List Nat), l ∈ selections r k →
    l.length = r ∧ (∀ x ∈ l, 1 ≤ x ∧ x ≤ k) ∧ l.Pairwise (· ≥ ·)
  | 0, k, l, hl => by
      cases k <;> simp [selections] at hl <;> subst hl <;> simp
  | r + 1, 0, l, hl => by simp [selections] at hl
  | r + 1, k + 1, l, hl => by
      simp only [selections, List.mem_append, List.mem_map] at hl
      rcases hl with ⟨t, ht, rfl⟩ | hl
      · obtain ⟨hlen, hrange, hpw⟩ := selections_shape r (k + 1) t ht
        refine ⟨by simp [hlen], ?_, ?_⟩
        · intro x hx
          simp only [List.mem_cons] at hx
          rcases hx with rfl | hx
          · omega
          · exact hrange x hx
        · refine List.Pairwise.cons ?_ hpw
          intro x hx; exact (hrange x hx).2
      · obtain ⟨hlen, hrange, hpw⟩ := selections_shape (r + 1) k l hl
        exact ⟨hlen, fun x hx => ⟨(hrange x hx).1, by have := (hrange x hx).2; omega⟩, hpw⟩

/-- Every list of the declared shape is listed. -/
theorem selections_complete : ∀ (r k : Nat) (l : List Nat),
    l.length = r → (∀ x ∈ l, 1 ≤ x ∧ x ≤ k) → l.Pairwise (· ≥ ·) → l ∈ selections r k
  | 0, k, l, hlen, _, _ => by
      have : l = [] := List.eq_nil_of_length_eq_zero hlen
      subst this; cases k <;> simp [selections]
  | r + 1, 0, l, hlen, hrange, _ => by
      cases l with
      | nil => simp at hlen
      | cons a t => have := hrange a (by simp); omega
  | r + 1, k + 1, l, hlen, hrange, hpw => by
      simp only [selections, List.mem_append, List.mem_map]
      cases l with
      | nil => simp at hlen
      | cons a t =>
          by_cases ha : a = k + 1
          · subst ha
            left
            refine ⟨t, selections_complete r (k + 1) t (by simpa using hlen)
              (fun x hx => hrange x (by simp [hx])) (List.Pairwise.of_cons hpw), rfl⟩
          · right
            apply selections_complete (r + 1) k (a :: t) hlen
            · intro x hx
              have hxr := hrange x hx
              refine ⟨hxr.1, ?_⟩
              have hak : a ≤ k := by have := hrange a (by simp); omega
              simp only [List.mem_cons] at hx
              rcases hx with rfl | hx
              · exact hak
              · have := (List.pairwise_cons.mp hpw).1 x hx; omega
            · exact hpw

/-- Each selection appears once. -/
theorem selections_nodup : ∀ r k : Nat, (selections r k).Nodup
  | 0, k => by cases k <;> simp [selections]
  | r + 1, 0 => by simp [selections]
  | r + 1, k + 1 => by
      simp only [selections]
      rw [List.nodup_append]
      refine ⟨?_, selections_nodup (r + 1) k, ?_⟩
      · exact List.Pairwise.map (fun l => (k + 1) :: l)
          (fun a b hab hc => hab (by simpa using hc)) (selections_nodup r (k + 1))
      · intro x hx y hy hxy
        subst hxy
        simp only [List.mem_map] at hx
        obtain ⟨t, _, rfl⟩ := hx
        have := (selections_shape (r + 1) k _ hy).2.1 (k + 1) (by simp)
        omega

/-! ## 3. Finite differences over `Int` -/

/-- Binomial coefficients by Pascal's rule (core Lean has no `Nat.choose`). -/
def C : Nat → Nat → Nat
  | _, 0 => 1
  | 0, _ + 1 => 0
  | n + 1, k + 1 => C n k + C n (k + 1)

theorem C_zero_right (n : Nat) : C n 0 = 1 := by cases n <;> rfl

theorem C_succ_succ (n k : Nat) : C (n + 1) (k + 1) = C n k + C n (k + 1) := rfl

theorem C_above : ∀ n k : Nat, n < k → C n k = 0
  | 0, 0, h => absurd h (by omega)
  | 0, _ + 1, _ => rfl
  | _ + 1, 0, h => absurd h (by omega)
  | n + 1, k + 1, h => by rw [C_succ_succ, C_above n k (by omega), C_above n (k + 1) (by omega)]

theorem C_one : ∀ n : Nat, C n 1 = n
  | 0 => rfl
  | n + 1 => by rw [C_succ_succ, C_zero_right, C_one n]; omega

/-- Absorption: `(j+1) C(n+1, j+1) = (n+1) C(n, j)`. -/
theorem C_absorb : ∀ n j : Nat, (j + 1) * C (n + 1) (j + 1) = (n + 1) * C n j
  | 0, 0 => by simp [C]
  | 0, j + 1 => by simp [C]
  | n + 1, 0 => by rw [C_one, C_zero_right]; omega
  | n + 1, j + 1 => by
      have h1 := C_absorb n j
      have h2 := C_absorb n (j + 1)
      rw [C_succ_succ n j] at h1
      rw [C_succ_succ n (j + 1)] at h2
      rw [C_succ_succ (n + 1) (j + 1), C_succ_succ n j, C_succ_succ n (j + 1)]
      grind

/-- The alternating weight `(-1)^m` as an `Int`. -/
def sgn (m : Nat) : Int := (-1) ^ m

theorem sgn_succ (m : Nat) : sgn (m + 1) = - sgn m := by
  simp [sgn, Int.pow_succ]

/-- `Δ^k f (0) = Σ_{j=0}^{k} (-1)^{k-j} C(k,j) f(j)`. -/
def fd (k : Nat) (f : Nat → Int) : Int :=
  sumBelow (k + 1) (fun j => sgn (k - j) * (C k j : Int) * f j)

theorem sumBelow_shift (N : Nat) (f : Nat → Int) :
    sumBelow (N + 1) f = f 0 + sumBelow N (fun i => f (i + 1)) := by
  induction N with
  | zero => simp [sumBelow]
  | succ N ih =>
      rw [sumBelow_succ, ih, sumBelow_succ]
      grind

theorem sumBelow_sub (N : Nat) (f g : Nat → Int) :
    sumBelow N (fun n => f n - g n) = sumBelow N f - sumBelow N g := by
  induction N with
  | zero => simp [sumBelow]
  | succ N ih => rw [sumBelow_succ, sumBelow_succ, sumBelow_succ, ih]; grind

theorem sumBelow_congr_int (N : Nat) (f g : Nat → Int) (hfg : ∀ i, i < N → f i = g i) :
    sumBelow N f = sumBelow N g := sumBelow_congr N f g hfg

theorem sumBelow_mul_left_int (N : Nat) (f : Nat → Int) (c : Int) :
    sumBelow N (fun n => c * f n) = c * sumBelow N f := sumBelow_mul_left N f c

/-- The forward-difference step (Pascal): `Δ^{k+1} f(0) = Δ^k (f ∘ succ)(0) - Δ^k f(0)`. -/
theorem fd_succ (k : Nat) (f : Nat → Int) :
    fd (k + 1) f = fd k (fun j => f (j + 1)) - fd k f := by
  unfold fd
  rw [sumBelow_shift]
  -- split C(k+1, i+1) = C(k,i) + C(k,i+1)
  have hsplit : sumBelow (k + 1) (fun i => sgn (k + 1 - (i + 1)) * (C (k + 1) (i + 1) : Int) * f (i + 1)) =
      sumBelow (k + 1) (fun i => sgn (k - i) * (C k i : Int) * f (i + 1)) +
      sumBelow (k + 1) (fun i => sgn (k - i) * (C k (i + 1) : Int) * f (i + 1)) := by
    rw [← sumBelow_add]
    apply sumBelow_congr
    intro i _
    rw [show k + 1 - (i + 1) = k - i by omega, C_succ_succ]
    push_cast
    grind
  rw [hsplit]
  -- the second block is `-(fd k f - (-1)^k f 0)`
  have hsecond : sumBelow (k + 1) (fun i => sgn (k - i) * (C k (i + 1) : Int) * f (i + 1)) =
      sgn k * f 0 - sumBelow (k + 1) (fun j => sgn (k - j) * (C k j : Int) * f j) := by
    have hfull := sumBelow_shift k (fun j => sgn (k - j) * (C k j : Int) * f j)
    simp only [Nat.sub_zero, C_zero_right] at hfull
    rw [hfull]
    -- extend the shifted sum by its zero top term C(k, k+1) = 0
    have htop : sumBelow (k + 1) (fun i => sgn (k - i) * (C k (i + 1) : Int) * f (i + 1)) =
        sumBelow k (fun i => sgn (k - i) * (C k (i + 1) : Int) * f (i + 1)) := by
      apply sumBelow_extend_one
      rw [C_above k (k + 1) (by omega)]
      simp
    rw [htop]
    have hneg : sumBelow k (fun i => sgn (k - i) * (C k (i + 1) : Int) * f (i + 1)) =
        - sumBelow k (fun i => sgn (k - (i + 1)) * (C k (i + 1) : Int) * f (i + 1)) := by
      rw [← Int.neg_one_mul, ← sumBelow_mul_left]
      apply sumBelow_congr
      intro i hi
      rw [show k - i = (k - (i + 1)) + 1 by omega, sgn_succ]
      grind
    rw [hneg]
    grind
  rw [hsecond]
  rw [show k + 1 - 0 = k + 1 by omega, C_zero_right, sgn_succ]
  grind

/-- `D(n,k) = Σ_{j=0}^{k} (-1)^{k-j} C(k,j) j^n`. -/
def D (n k : Nat) : Int := fd k (fun j => (j : Int) ^ n)

/-- Absorption step: `D(n+1,k+1) = (k+1) · Δ^k[(j+1)^n](0)`. -/
theorem D_succ_succ_absorb (n k : Nat) :
    D (n + 1) (k + 1) = ((k : Int) + 1) * fd k (fun j => ((j : Int) + 1) ^ n) := by
  unfold D fd
  rw [sumBelow_shift]
  have h0 : sgn (k + 1 - 0) * (C (k + 1) 0 : Int) * ((0 : Nat) : Int) ^ (n + 1) = 0 := by
    simp [Int.pow_succ]
  rw [h0, Int.zero_add, ← sumBelow_mul_left]
  apply sumBelow_congr
  intro i _
  rw [show k + 1 - (i + 1) = k - i by omega]
  have hab := C_absorb k i
  have hab' : ((i : Int) + 1) * (C (k + 1) (i + 1) : Int) = ((k : Int) + 1) * (C k i : Int) := by
    exact_mod_cast hab
  push_cast
  rw [Int.pow_succ]
  grind

/-- **Finite-difference recurrence.** `D(n+1,k+1) = (k+1) (D(n,k+1) + D(n,k))`. -/
theorem D_succ_succ (n k : Nat) :
    D (n + 1) (k + 1) = ((k : Int) + 1) * (D n (k + 1) + D n k) := by
  rw [D_succ_succ_absorb]
  congr 1
  have := fd_succ k (fun j => (j : Int) ^ n)
  unfold D
  rw [show (fun j : Nat => ((j : Int) + 1) ^ n) = (fun j : Nat => (((j + 1 : Nat)) : Int) ^ n) by
    funext j; push_cast; rfl]
  rw [this]
  grind

theorem D_zero_zero : D 0 0 = 1 := by simp [D, fd, sumBelow, sgn, C]

theorem D_zero_succ (k : Nat) : D 0 (k + 1) = 0 := by
  unfold D
  rw [fd_succ]
  simp

theorem D_succ_zero (n : Nat) : D (n + 1) 0 = 0 := by
  simp [D, fd, sumBelow, sgn, C, Int.pow_succ]

/-- `k!` (core Lean has `Nat.factorial` only in Mathlib). -/
def fact : Nat → Nat
  | 0 => 1
  | k + 1 => (k + 1) * fact k

theorem fact_pos : ∀ k, 0 < fact k
  | 0 => by decide
  | k + 1 => Nat.mul_pos (Nat.succ_pos k) (fact_pos k)

/-- **Independent representation theorem.** `k! · S(n,k) = Σ_j (-1)^{k-j} C(k,j) j^n`. -/
theorem factorial_mul_S_eq_D : ∀ n k : Nat, (fact k : Int) * (S n k : Int) = D n k
  | 0, 0 => by simp [fact, S, D_zero_zero]
  | 0, k + 1 => by simp [S, D_zero_succ]
  | n + 1, 0 => by simp [S, D_succ_zero]
  | n + 1, k + 1 => by
      rw [D_succ_succ, ← factorial_mul_S_eq_D n (k + 1), ← factorial_mul_S_eq_D n k]
      simp only [S, fact]
      push_cast
      grind

/-- The division by `k!` is exact: the remainder is zero, nothing is truncated. -/
theorem D_emod_fact (n k : Nat) : D n k % (fact k : Int) = 0 := by
  rw [← factorial_mul_S_eq_D]
  exact Int.mul_emod_right _ _

theorem S_eq_D_ediv (n k : Nat) : (S n k : Int) = D n k / (fact k : Int) := by
  rw [← factorial_mul_S_eq_D]
  have hpos : (fact k : Int) ≠ 0 := by have := fact_pos k; omega
  rw [Int.mul_ediv_cancel_left _ hpos]

/-- The two classical representations, stated together for `n = r + k`. -/
theorem two_representations (r k : Nat) :
    S (r + k) k = h r k ∧ S (r + k) k = sel r k ∧ S (r + k) k = hp r k ∧
      (fact k : Int) * (S (r + k) k : Int) = D (r + k) k :=
  ⟨S_eq_h r k, by rw [sel_eq_h, S_eq_h], by rw [hp_eq_h, S_eq_h],
    factorial_mul_S_eq_D (r + k) k⟩

/-! ## 4. Residue transport, one modulus at a time -/

/-- The `h` recurrence run with every step reduced modulo `m`. Only addition and
multiplication by the public constants `k+1` occur; there is no division. -/
def hMod (m : Nat) : Nat → Nat → Nat
  | 0, _ => 1 % m
  | _ + 1, 0 => 0
  | r + 1, k + 1 => ((k + 1) * hMod m r (k + 1) + hMod m (r + 1) k) % m

theorem hMod_eq (m : Nat) : ∀ r k : Nat, hMod m r k = h r k % m
  | 0, k => by cases k <;> simp [hMod, h]
  | r + 1, 0 => by simp [hMod, h]
  | r + 1, k + 1 => by
      have e1 : hMod m (r + 1) (k + 1) = ((k + 1) * hMod m r (k + 1) + hMod m (r + 1) k) % m := by
        simp [hMod]
      rw [e1, hMod_eq m r (k + 1), hMod_eq m (r + 1) k, h_succ_succ]
      rw [Nat.add_mod, Nat.mul_mod, Nat.mod_mod, ← Nat.mul_mod, Nat.mod_mod, ← Nat.add_mod]

/-- Route H in a lane: the in-lane recurrence returns `S(n,k) mod m` for every
modulus, including the parking lanes 2 and 5 and lanes dividing `k!`. -/
theorem routeH_lane (m r k : Nat) : hMod m r k = S (r + k) k % m := by
  rw [hMod_eq, S_eq_h]

/-- Route FD in a coprime anchor: a public inverse certificate for `k!` modulo `A`
turns the finite-difference reading into the Stirling reading. -/
theorem fd_lane_unit (n k : Nat) (A inv : Int)
    (hinv : (inv * (fact k : Int)) % A = 1 % A) :
    ((D n k % A) * inv) % A = (S n k : Int) % A := by
  rw [← factorial_mul_S_eq_D]
  have e : (fact k : Int) * (S n k : Int) * inv = (S n k : Int) * (inv * (fact k : Int)) := by
    grind
  calc ((fact k : Int) * (S n k : Int) % A * inv) % A
      = ((fact k : Int) * (S n k : Int) * inv) % A := by
        rw [Int.mul_emod ((fact k : Int) * (S n k : Int) % A),
          Int.emod_emod_of_dvd _ (Int.dvd_refl A), ← Int.mul_emod]
    _ = ((S n k : Int) * (inv * (fact k : Int))) % A := by rw [e]
    _ = (S n k : Int) % A := by
        rw [Int.mul_emod, hinv, ← Int.mul_emod, Int.mul_one]

/-- Route FD in a lane sharing a factor with `k!`: the reading is zero for every
`n`, so `D mod p` does not determine `S mod p` there. -/
theorem fd_lane_shared (n k : Nat) (p : Int) (hp : p ∣ (fact k : Int)) :
    D n k % p = 0 := by
  rw [← factorial_mul_S_eq_D]
  exact Int.emod_eq_zero_of_dvd (Int.dvd_trans hp (Int.dvd_mul_right _ _))

/-- `p ∣ k!` whenever `1 ≤ p ≤ k`. -/
theorem dvd_fact : ∀ (k p : Nat), 1 ≤ p → p ≤ k → p ∣ fact k
  | 0, p, h1, h2 => absurd h2 (by omega)
  | k + 1, p, h1, h2 => by
      by_cases hp : p = k + 1
      · subst hp; exact Nat.dvd_mul_right _ _
      · exact Nat.dvd_trans (dvd_fact k p h1 (by omega)) (Nat.dvd_mul_left _ _)

/-- **Winding from adjacent-modulus evidence.** With the shell reading
`main = S mod M` and the star sister `source = S mod (M+1)`, StarLift's query
returns the Euclidean winding class `(S / M) mod (M+1)`; no range is needed for
the class. -/
theorem stirling_star_winding (n k : Nat) (M main source : Int)
    (hm : main = (S n k : Int) % M) (hs : source = (S n k : Int) % (M + 1)) :
    StarLift.positiveAdjacent main source M = ((S n k : Int) / M) % (M + 1) :=
  StarLift.positive_adjacent_congruence _ main source M hm hs

/-- Inside the source window `0 ≤ S < M(M+1)` the class is the integer winding. -/
theorem stirling_star_winding_exact (n k : Nat) (M main source : Int) (hM : 0 < M)
    (hm : main = (S n k : Int) % M) (hs : source = (S n k : Int) % (M + 1))
    (hupper : (S n k : Int) < M * (M + 1)) :
    StarLift.positiveAdjacent main source M = (S n k : Int) / M :=
  StarLift.positive_adjacent_exact_source_window _ main source M hM hm hs
    (by omega) hupper

/-- The `k!` quotient read through a star anchor `A = c·k! + ε`: the public
inverse of `k!` is `-ε c`, so no runtime inversion is used. -/
theorem fd_star_anchor (n k : Nat) (c ε : Int) (hε : ε * ε = 1) :
    ((D n k % (c * (fact k : Int) + ε)) * (-ε * c)) % (c * (fact k : Int) + ε) =
      (S n k : Int) % (c * (fact k : Int) + ε) := by
  apply fd_lane_unit
  have : -ε * c * (fact k : Int) = 1 - ε * (c * (fact k : Int) + ε) := by grind
  rw [this, Int.sub_emod, Int.mul_emod_left, Int.sub_zero, Int.emod_emod_of_dvd _ (Int.dvd_refl _)]

end KElimination.Stirling

#print axioms KElimination.Stirling.S_eq_h
#print axioms KElimination.Stirling.hp_eq_h
#print axioms KElimination.Stirling.sel_eq_h
#print axioms KElimination.Stirling.selections_shape
#print axioms KElimination.Stirling.selections_complete
#print axioms KElimination.Stirling.selections_nodup
#print axioms KElimination.Stirling.fd_succ
#print axioms KElimination.Stirling.D_succ_succ
#print axioms KElimination.Stirling.factorial_mul_S_eq_D
#print axioms KElimination.Stirling.D_emod_fact
#print axioms KElimination.Stirling.S_eq_D_ediv
#print axioms KElimination.Stirling.two_representations
#print axioms KElimination.Stirling.hMod_eq
#print axioms KElimination.Stirling.routeH_lane
#print axioms KElimination.Stirling.fd_lane_unit
#print axioms KElimination.Stirling.fd_lane_shared
#print axioms KElimination.Stirling.dvd_fact
#print axioms KElimination.Stirling.stirling_star_winding
#print axioms KElimination.Stirling.stirling_star_winding_exact
#print axioms KElimination.Stirling.fd_star_anchor
#print axioms KElimination.Stirling.h_zero_left
#print axioms KElimination.Stirling.h_succ_zero
#print axioms KElimination.Stirling.h_succ_succ
#print axioms KElimination.Stirling.S_above
#print axioms KElimination.Stirling.S_diag
#print axioms KElimination.Stirling.natSum_shift
#print axioms KElimination.Stirling.natSum_mul_left
#print axioms KElimination.Stirling.natSum_congr
#print axioms KElimination.Stirling.hp_succ_succ
#print axioms KElimination.Stirling.hp_zero_left
#print axioms KElimination.Stirling.hp_succ_zero
#print axioms KElimination.Stirling.sumL_append
#print axioms KElimination.Stirling.sel_zero_left
#print axioms KElimination.Stirling.sel_succ_zero
#print axioms KElimination.Stirling.prod_cons_sum
#print axioms KElimination.Stirling.sel_succ_succ
#print axioms KElimination.Stirling.C_zero_right
#print axioms KElimination.Stirling.C_succ_succ
#print axioms KElimination.Stirling.C_above
#print axioms KElimination.Stirling.C_one
#print axioms KElimination.Stirling.C_absorb
#print axioms KElimination.Stirling.sgn_succ
#print axioms KElimination.Stirling.sumBelow_shift
#print axioms KElimination.Stirling.sumBelow_sub
#print axioms KElimination.Stirling.sumBelow_congr_int
#print axioms KElimination.Stirling.sumBelow_mul_left_int
#print axioms KElimination.Stirling.D_succ_succ_absorb
#print axioms KElimination.Stirling.D_zero_zero
#print axioms KElimination.Stirling.D_zero_succ
#print axioms KElimination.Stirling.D_succ_zero
#print axioms KElimination.Stirling.fact_pos
