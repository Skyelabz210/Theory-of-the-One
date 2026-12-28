import FifthOrderSeries
import Stirling

/-!
# The lock of lane `l` and the split `24 = (24 - l) + l`, from the lane's power map

Source: `ramanujan_solo_on_cram_report.md`, sections 6.1 and 6.2 and node D5.

## Statements, in plain words

Words used. A *series* is a sequence of integer coefficients; the *address* `d` is the index of a
coefficient. A series *reads 0 on lane `l`* at `d` when `l` divides its coefficient at `d`.

**The lane's power map** (Ramanujan's own `(1 - x)^25 = 1 - x^25 + 5 J`, `f(x)^25 = f(x^25) + 5 J`,
Collected Papers 25, 30). On lane `l` the `l`-th power of a sum of signed monomials is the sum of
the `l`-th powers of its monomials: `(Σ ε x^e)^l = Σ ε^l x^(l e)` modulo `l`, coefficient by
coefficient. Section 2 proves it for every list of signed monomials with integer signs, and
section 5 for the Euler product `Π (1 - x^(c j))`.

**The lock (6.1).** If a series `s` lives on squares for an affine key `α d + β` (each of its
monomials `x^e` has `α e + β` a perfect square), then `s^(l+1)` reads 0 on lane `l` at every
address `d` whose key `α d + β` is a non-residue of `l` (a number that is no square modulo `l`).
Reason, as in the report: `s^(l+1) = s · s^l` and `s^l = s(x^l)` on lane `l`, and a series on
squares times its own dilation by `l` only reaches addresses whose key is a square on the lane.
His three series: `φ = Σ_{t ∈ Z} x^(t²)` (key `d`), `ψ = Σ_{t ≥ 0} x^(t(t+1)/2)` (key `8d + 1`),
and the pentagonal series `Σ_{t ∈ Z} (-1)^t x^(t(3t-1)/2)` (key `24d + 1`), the sum side of
Euler's pentagonal number theorem for `f = Π (1 - x^n)`. Each is proved for every truncation.

**The split (6.2).** On lane `l`, `f^24 = f^(24 - l) · f(x^l)` coefficient by coefficient, and in
general `f^k = f^(k - l) · f(x^l)` for `l ≤ k`, for every precision `N` of the Euler product.

## What the proof uses

* the binomial expansion of `(A + B)^n` for two commuting additive operators (section 1);
* `l ∣ C(l, k)` for `0 < k < l`, from the package's own absorption identity
  `Stirling.C_absorb` and Euclid's lemma for the prime `l` (a divisor argument on `l`, the same
  `IsPrime` as `HM02Coefficients`); this is not Fermat's little theorem, and the proof never
  needs `a^l = a` for a coefficient `a`: the signs stay as `ε^l` in the dilated series;
* the repo's own operators `MockTheta.shift` and `MockTheta.mulBinomial` (multiplication by the
  monomial `x^j` and by `1 + u x^j`) and `FifthOrderSeries.mulProduct`;
* exact integers only: no floating point, no Garner, no mixed radix, no `native_decide`.

## What is not proved here

That the Euler product `Π (1 - x^n)` equals the pentagonal series is Euler's pentagonal number
theorem. The repo proves it in its Mathlib package (`adapters/MockThetaAnalytic`), not in this
Lake package; section 6 states the lock for the pentagonal series, which is the form in which
`f` lives on squares, and section 5 states the split for the product.
-/

namespace KElimination.LaneLock

open KElimination.MockTheta

/-- Integer series: the coefficient at each address. -/
abbrev Seq := Series Int

/-! ## 0. Exact integers: finite sums, primes, divisibility -/

/-- Finite sum of integers over the indices below `N`. -/
def isum : Nat → (Nat → Int) → Int
  | 0, _ => 0
  | n + 1, f => isum n f + f n

theorem isum_congr (N : Nat) (f g : Nat → Int) (h : ∀ i, i < N → f i = g i) :
    isum N f = isum N g := by
  induction N with
  | zero => rfl
  | succ N ih =>
    simp only [isum]
    rw [ih (fun i hi => h i (by omega)), h N (by omega)]

theorem isum_add (N : Nat) (f g : Nat → Int) :
    isum N (fun i => f i + g i) = isum N f + isum N g := by
  induction N with
  | zero => rfl
  | succ N ih =>
    simp only [isum]
    rw [ih]
    omega

/-- The first term split off. -/
theorem isum_shift (N : Nat) (f : Nat → Int) :
    isum (N + 1) f = f 0 + isum N (fun i => f (i + 1)) := by
  induction N with
  | zero => simp [isum]
  | succ N ih =>
    show isum (N + 1) f + f (N + 1) = f 0 + (isum N (fun i => f (i + 1)) + f (N + 1))
    rw [ih]
    omega

/-- A sum of multiples of `l` is a multiple of `l`. -/
theorem isum_dvd (l : Int) (N : Nat) (f : Nat → Int) (h : ∀ i, i < N → l ∣ f i) :
    l ∣ isum N f := by
  induction N with
  | zero => exact Int.dvd_zero l
  | succ N ih =>
    show l ∣ isum N f + f N
    exact Int.dvd_add (ih (fun i hi => h i (by omega))) (h N (by omega))

/-- The usual divisor definition of a prime, using only Lean core arithmetic (the same
definition as `HM02Coefficients.IsPrime`). -/
def IsPrime (p : Nat) : Prop := 1 < p ∧ ∀ q, q ∣ p → q = 1 ∨ q = p

theorem choose_self (n : Nat) : Stirling.C n n = 1 := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [Stirling.C_succ_succ, ih, Stirling.C_above n (n + 1) (by omega)]

/-- `l ∣ C(l, k)` for `0 < k < l`, from the package's absorption identity
`(k) C(l, k) = l C(l - 1, k - 1)` and Euclid's lemma: `l` is prime, so `l ∣ k C(l, k)` and
`l ∤ k` give `l ∣ C(l, k)`. -/
theorem choose_prime_dvd (l k : Nat) (hl : IsPrime l) (h0 : 0 < k) (hk : k < l) :
    l ∣ Stirling.C l k := by
  obtain ⟨n, rfl⟩ : ∃ n, l = n + 1 := ⟨l - 1, by have := hl.1; omega⟩
  obtain ⟨j, rfl⟩ : ∃ j, k = j + 1 := ⟨k - 1, by omega⟩
  have habs := Stirling.C_absorb n j
  have hdiv : (n + 1) ∣ (j + 1) * Stirling.C (n + 1) (j + 1) := ⟨Stirling.C n j, habs⟩
  have hcop : Nat.Coprime (n + 1) (j + 1) := by
    have hg : Nat.gcd (n + 1) (j + 1) ∣ n + 1 := Nat.gcd_dvd_left _ _
    rcases hl.2 _ hg with h | h
    · exact h
    · exfalso
      have : Nat.gcd (n + 1) (j + 1) ≤ j + 1 := Nat.le_of_dvd (by omega) (Nat.gcd_dvd_right _ _)
      omega
  exact hcop.dvd_of_dvd_mul_left hdiv

/-! ## 1. The binomial expansion for two commuting additive operators -/

/-- `n` applications of an operator on series, the newest outermost. -/
def iter (A : Seq → Seq) : Nat → Seq → Seq
  | 0, g => g
  | n + 1, g => A (iter A n g)

theorem iter_add (A : Seq → Seq) (m n : Nat) (g : Seq) :
    iter A (m + n) g = iter A m (iter A n g) := by
  induction m with
  | zero => rw [Nat.zero_add]; rfl
  | succ m ih => rw [Nat.succ_add]; exact congrArg A ih

/-- Two series read alike on lane `l`: every coefficient differs by a multiple of `l`. -/
def Cong (l : Nat) (g h : Seq) : Prop := ∀ d, (l : Int) ∣ g d - h d

/-- An additive operator that commutes with integer scalars. -/
structure IsLin (A : Seq → Seq) : Prop where
  add : ∀ g h d, A (fun i => g i + h i) d = A g d + A h d
  smul : ∀ (c : Int) g d, A (fun i => c * g i) d = c * A g d

theorem IsLin.sum {A : Seq → Seq} (hA : IsLin A) (N : Nat) (c : Nat → Int) (h : Nat → Seq)
    (d : Nat) :
    A (fun i => isum N (fun k => c k * h k i)) d = isum N (fun k => c k * A (h k) d) := by
  induction N with
  | zero =>
    have h0 : A (fun _ => (0 : Int)) d = A (fun _ => (0 : Int)) d + A (fun _ => (0 : Int)) d :=
      hA.add (fun _ => 0) (fun _ => 0) d
    show A (fun _ => (0 : Int)) d = 0
    omega
  | succ N ih =>
    have hs : (fun i => isum (N + 1) (fun k => c k * h k i)) =
        (fun i => isum N (fun k => c k * h k i) + c N * h N i) := rfl
    rw [hs, hA.add, ih, hA.smul]
    rfl

theorem comm_iter {A B : Seq → Seq} (hcomm : ∀ g d, A (B g) d = B (A g) d) :
    ∀ (k : Nat) (g : Seq) (d : Nat), B (iter A k g) d = iter A k (B g) d := by
  intro k
  induction k with
  | zero => intro g d; rfl
  | succ k ih =>
    intro g d
    have h1 : B (A (iter A k g)) d = A (B (iter A k g)) d := (hcomm _ d).symm
    have h2 : B (iter A k g) = iter A k (B g) := funext (ih g)
    show B (A (iter A k g)) d = A (iter A k (B g)) d
    rw [h1, h2]

/-- **The binomial expansion.** For commuting additive operators `A`, `B`:
`(A + B)^n g = Σ_k C(n, k) · A^k (B^(n-k) g)`, exactly, in integers. -/
theorem binomial_iter {A B : Seq → Seq} (hA : IsLin A) (hB : IsLin B)
    (hcomm : ∀ g d, A (B g) d = B (A g) d) :
    ∀ (n : Nat) (g : Seq) (d : Nat),
      iter (fun h i => A h i + B h i) n g d =
        isum (n + 1) (fun k => (Stirling.C n k : Int) * iter A k (iter B (n - k) g) d) := by
  intro n
  induction n with
  | zero => intro g d; simp [iter, isum, Stirling.C]
  | succ n ih =>
    intro g d
    have hX : iter (fun h i => A h i + B h i) n g =
        fun i => isum (n + 1) (fun k => (Stirling.C n k : Int) * iter A k (iter B (n - k) g) i) :=
      funext (ih g)
    have hAX : A (iter (fun h i => A h i + B h i) n g) d =
        isum (n + 1) (fun k => (Stirling.C n k : Int) * A (iter A k (iter B (n - k) g)) d) := by
      rw [hX]
      exact hA.sum (n + 1) (fun k => (Stirling.C n k : Int)) (fun k => iter A k (iter B (n - k) g)) d
    have hBX : B (iter (fun h i => A h i + B h i) n g) d =
        isum (n + 1) (fun k => (Stirling.C n k : Int) * B (iter A k (iter B (n - k) g)) d) := by
      rw [hX]
      exact hB.sum (n + 1) (fun k => (Stirling.C n k : Int)) (fun k => iter A k (iter B (n - k) g)) d
    -- the terms of the target
    let F : Nat → Int := fun k => iter A k (iter B (n + 1 - k) g) d
    have e1 : isum (n + 1) (fun k => (Stirling.C n k : Int) * A (iter A k (iter B (n - k) g)) d) =
        isum (n + 1) (fun k => (Stirling.C n k : Int) * F (k + 1)) := by
      apply isum_congr
      intro k _
      have hk : n + 1 - (k + 1) = n - k := by omega
      simp only [F, hk]
      rfl
    have e2 : isum (n + 1) (fun k => (Stirling.C n k : Int) * B (iter A k (iter B (n - k) g)) d) =
        isum (n + 1) (fun k => (Stirling.C n k : Int) * F k) := by
      apply isum_congr
      intro k hk
      have hk' : n + 1 - k = (n - k) + 1 := by omega
      have h3 : B (iter A k (iter B (n - k) g)) d = iter A k (B (iter B (n - k) g)) d :=
        comm_iter hcomm k _ d
      simp only [F, hk']
      rw [h3]
      rfl
    show A (iter (fun h i => A h i + B h i) n g) d + B (iter (fun h i => A h i + B h i) n g) d =
      isum (n + 1 + 1) (fun k => (Stirling.C (n + 1) k : Int) * iter A k (iter B (n + 1 - k) g) d)
    rw [hAX, hBX, e1, e2]
    -- Pascal's rule on the target
    have hT : isum (n + 1 + 1) (fun k => (Stirling.C (n + 1) k : Int) * iter A k (iter B (n + 1 - k) g) d) =
        isum (n + 1 + 1) (fun k => (Stirling.C (n + 1) k : Int) * F k) := rfl
    rw [hT, isum_shift (n + 1)]
    have p1 : isum (n + 1) (fun i => (Stirling.C (n + 1) (i + 1) : Int) * F (i + 1)) =
        isum (n + 1) (fun i => (Stirling.C n i : Int) * F (i + 1)) +
        isum (n + 1) (fun i => (Stirling.C n (i + 1) : Int) * F (i + 1)) := by
      rw [← isum_add]
      apply isum_congr
      intro i _
      rw [Stirling.C_succ_succ]
      push_cast
      grind
    have p2 : isum (n + 1) (fun k => (Stirling.C n k : Int) * F k) =
        F 0 + isum n (fun i => (Stirling.C n (i + 1) : Int) * F (i + 1)) := by
      rw [isum_shift n]
      simp [Stirling.C_zero_right]
    have p3 : isum (n + 1) (fun i => (Stirling.C n (i + 1) : Int) * F (i + 1)) =
        isum n (fun i => (Stirling.C n (i + 1) : Int) * F (i + 1)) := by
      show isum n _ + (Stirling.C n (n + 1) : Int) * F (n + 1) = isum n _
      rw [Stirling.C_above n (n + 1) (by omega)]
      simp
    have p0 : (Stirling.C (n + 1) 0 : Int) * F 0 = F 0 := by simp [Stirling.C_zero_right]
    show _ = (Stirling.C (n + 1) 0 : Int) * F 0 + _
    rw [p0, p1, p2, p3]
    omega

/-- **The power map of a prime lane, for two commuting additive operators.** On lane `l`,
`(A + B)^l = A^l + B^l`, coefficient by coefficient. -/
theorem frobenius_pair {A B : Seq → Seq} (hA : IsLin A) (hB : IsLin B)
    (hcomm : ∀ g d, A (B g) d = B (A g) d) (l : Nat) (hl : IsPrime l) (g : Seq) (d : Nat) :
    (l : Int) ∣ iter (fun h i => A h i + B h i) l g d - (iter A l g d + iter B l g d) := by
  obtain ⟨m, rfl⟩ : ∃ m, l = m + 1 := ⟨l - 1, by have := hl.1; omega⟩
  rw [binomial_iter hA hB hcomm (m + 1) g d, isum_shift (m + 1)]
  have hmid : ((m + 1 : Nat) : Int) ∣ isum m (fun i => (Stirling.C (m + 1) (i + 1) : Int) *
      iter A (i + 1) (iter B (m + 1 - (i + 1)) g) d) := by
    apply isum_dvd
    intro i hi
    have hc := choose_prime_dvd (m + 1) (i + 1) hl (by omega) (by omega)
    exact Int.dvd_mul_of_dvd_left (Int.natCast_dvd_natCast.mpr hc)
  have hlast : isum (m + 1) (fun i => (Stirling.C (m + 1) (i + 1) : Int) *
      iter A (i + 1) (iter B (m + 1 - (i + 1)) g) d) =
      isum m (fun i => (Stirling.C (m + 1) (i + 1) : Int) *
        iter A (i + 1) (iter B (m + 1 - (i + 1)) g) d) + iter A (m + 1) g d := by
    show isum m _ + (Stirling.C (m + 1) (m + 1) : Int) * iter A (m + 1) (iter B (m + 1 - (m + 1)) g) d = _
    rw [choose_self]
    simp [iter]
  have hfirst : (Stirling.C (m + 1) 0 : Int) * iter A 0 (iter B (m + 1 - 0) g) d =
      iter B (m + 1) g d := by
    simp [Stirling.C_zero_right, iter]
  rw [hlast, hfirst]
  have hs : iter B (m + 1) g d + (isum m (fun i => (Stirling.C (m + 1) (i + 1) : Int) *
      iter A (i + 1) (iter B (m + 1 - (i + 1)) g) d) + iter A (m + 1) g d) -
      (iter A (m + 1) g d + iter B (m + 1) g d) =
      isum m (fun i => (Stirling.C (m + 1) (i + 1) : Int) *
        iter A (i + 1) (iter B (m + 1 - (i + 1)) g) d) := by omega
  rw [hs]
  exact hmid

/-! ## 2. Signed monomials, their sums, and the power map of a prime lane -/

/-- The signed monomial `ε x^e` acting on series, through the repo's `MockTheta.shift`
(multiplication by `x^e`). -/
def mono (ε : Int) (e : Nat) (g : Seq) : Seq := fun d => ε * shift e g d

/-- Multiplication by a finite sum of signed monomials `Σ ε_i x^(e_i)`, given as the list of
the pairs `(ε_i, e_i)`. -/
def Op : List (Int × Nat) → Seq → Seq
  | [], _ => fun _ => 0
  | t :: T, g => fun d => mono t.1 t.2 g d + Op T g d

/-- The series `1`. -/
def one : Seq := fun d => if d = 0 then 1 else 0

/-- The repo's `shift` over the integers, spelled out. -/
theorem shift_int (e : Nat) (g : Seq) (d : Nat) :
    shift e g d = if e ≤ d then g (d - e) else 0 := rfl

/-- The repo's `mulBinomial` over the integers, spelled out. -/
theorem mulBinomial_int (j : Nat) (u : Int) (g : Seq) (d : Nat) :
    mulBinomial j u g d = g d + u * (if j ≤ d then g (d - j) else 0) := rfl

theorem Op_cons (t : Int × Nat) (T : List (Int × Nat)) (g : Seq) (d : Nat) :
    Op (t :: T) g d = mono t.1 t.2 g d + Op T g d := rfl

theorem Op_nil (g : Seq) (d : Nat) : Op [] g d = 0 := rfl

/-- The local `one` is the repo's `oneSeries`. -/
theorem one_eq_oneSeries : one = (oneSeries : Series Int) := rfl

/-- Two monomials multiply: `ε x^e · ε' x^e' = ε ε' x^(e + e')`. -/
theorem mono_mono (ε ε' : Int) (e e' : Nat) (g : Seq) (d : Nat) :
    mono ε e (mono ε' e' g) d = mono (ε * ε') (e + e') g d := by
  simp only [mono, shift_int]
  by_cases h1 : e ≤ d
  · by_cases h2 : e' ≤ d - e
    · have h3 : e + e' ≤ d := by omega
      have h4 : d - e - e' = d - (e + e') := by omega
      simp [h1, h2, h3, h4, Int.mul_assoc]
    · have h3 : ¬ (e + e' ≤ d) := by omega
      simp [h1, h2, h3]
  · have h3 : ¬ (e + e' ≤ d) := by omega
    simp [h1, h3]

theorem mono_isLin (ε : Int) (e : Nat) : IsLin (mono ε e) where
  add := by
    intro g h d
    simp only [mono, shift_int]
    by_cases h1 : e ≤ d
    · simp [h1, Int.mul_add]
    · simp [h1]
  smul := by
    intro c g d
    simp only [mono, shift_int]
    by_cases h1 : e ≤ d
    · simp [h1, Int.mul_left_comm]
    · simp [h1]

theorem IsLin.add_op {A B : Seq → Seq} (hA : IsLin A) (hB : IsLin B) :
    IsLin (fun h i => A h i + B h i) where
  add := by
    intro g h d
    show A (fun i => g i + h i) d + B (fun i => g i + h i) d = (A g d + B g d) + (A h d + B h d)
    rw [hA.add, hB.add]
    omega
  smul := by
    intro c g d
    show A (fun i => c * g i) d + B (fun i => c * g i) d = c * (A g d + B g d)
    rw [hA.smul, hB.smul, Int.mul_add]

/-- Multiplication by a sum of monomials is additive and commutes with integer scalars. -/
theorem Op_isLin : ∀ T : List (Int × Nat), IsLin (Op T)
  | [] =>
    { add := by
        intro g h d
        show (0 : Int) = 0 + 0
        omega
      smul := by
        intro c g d
        show (0 : Int) = c * 0
        simp }
  | t :: T => IsLin.add_op (mono_isLin t.1 t.2) (Op_isLin T)

theorem Op_zero : ∀ (T : List (Int × Nat)) (d : Nat), Op T (fun _ => (0 : Int)) d = 0
  | [], _ => rfl
  | t :: T, d => by
    show mono t.1 t.2 (fun _ => (0 : Int)) d + Op T (fun _ => (0 : Int)) d = 0
    rw [Op_zero T d]
    simp [mono, shift_int]

/-- A monomial commutes with any sum of monomials. -/
theorem mono_comm_Op (ε : Int) (e : Nat) : ∀ (T : List (Int × Nat)) (g : Seq) (d : Nat),
    mono ε e (Op T g) d = Op T (mono ε e g) d
  | [], g, d => by
    have h0 : mono ε e (Op [] g) d = 0 := by simp [mono, shift_int, Op]
    rw [h0]
    rfl
  | t :: T, g, d => by
    have hadd := (mono_isLin ε e).add (mono t.1 t.2 g) (Op T g) d
    have h1 : mono ε e (Op (t :: T) g) d =
        mono ε e (mono t.1 t.2 g) d + mono ε e (Op T g) d := hadd
    rw [h1, mono_comm_Op ε e T g d, Op_cons, mono_mono, mono_mono,
      Int.mul_comm ε t.1, Nat.add_comm e t.2]

/-- Two sums of monomials commute: multiplication of series is commutative. -/
theorem Op_comm (T' : List (Int × Nat)) : ∀ (T : List (Int × Nat)) (g : Seq) (d : Nat),
    Op T (Op T' g) d = Op T' (Op T g) d
  | [], g, d => by
    show (0 : Int) = Op T' (fun _ => (0 : Int)) d
    rw [Op_zero]
  | t :: T, g, d => by
    have hadd := (Op_isLin T').add (mono t.1 t.2 g) (Op T g) d
    have h1 : Op T' (Op (t :: T) g) d = Op T' (mono t.1 t.2 g) d + Op T' (Op T g) d := hadd
    rw [h1, Op_cons, mono_comm_Op, Op_comm T' T g d]

/-- `n` applications of one monomial: `(ε x^e)^n = ε^n x^(n e)`, exactly. -/
theorem iter_mono (ε : Int) (e : Nat) : ∀ (n : Nat) (g : Seq) (d : Nat),
    iter (mono ε e) n g d = mono (ε ^ n) (n * e) g d
  | 0, g, d => by
    show g d = mono (ε ^ 0) (0 * e) g d
    simp [mono, shift_int, Int.pow_zero]
  | n + 1, g, d => by
    have ih : iter (mono ε e) n g = mono (ε ^ n) (n * e) g := funext (iter_mono ε e n g)
    have h2 : (n + 1) * e = e + n * e := by
      rw [Nat.add_mul, Nat.one_mul, Nat.add_comm]
    show mono ε e (iter (mono ε e) n g) d = mono (ε ^ (n + 1)) ((n + 1) * e) g d
    rw [ih, mono_mono, h2, Int.pow_succ, Int.mul_comm ε (ε ^ n)]

theorem Cong_mono (l : Nat) (ε : Int) (e : Nat) {g h : Seq} (hgh : Cong l g h) :
    Cong l (mono ε e g) (mono ε e h) := by
  intro d
  simp only [mono, shift_int]
  by_cases h1 : e ≤ d
  · simp only [h1, if_true]
    rw [← Int.mul_sub]
    exact Int.dvd_trans (hgh (d - e)) (Int.dvd_mul_left _ _)
  · simp [h1]

/-- Multiplication by a sum of monomials respects `Cong`. -/
theorem Cong_Op (l : Nat) : ∀ (T : List (Int × Nat)) {g h : Seq}, Cong l g h →
    Cong l (Op T g) (Op T h)
  | [], _, _, _ => by
    intro d
    show (l : Int) ∣ (0 : Int) - 0
    simp
  | t :: T, g, h, hgh => by
    intro d
    have h1 := Cong_mono l t.1 t.2 hgh d
    have h2 := Cong_Op l T hgh d
    have h3 := Int.dvd_add h1 h2
    have e : Op (t :: T) g d - Op (t :: T) h d =
        (mono t.1 t.2 g d - mono t.1 t.2 h d) + (Op T g d - Op T h d) := by
      show (mono t.1 t.2 g d + Op T g d) - (mono t.1 t.2 h d + Op T h d) = _
      omega
    rw [e]
    exact h3

/-- Iterating an operator that respects `Cong` respects `Cong`. -/
theorem Cong_iter {A : Seq → Seq} (l : Nat) (hA : ∀ g h, Cong l g h → Cong l (A g) (A h)) :
    ∀ (n : Nat) (g h : Seq), Cong l g h → Cong l (iter A n g) (iter A n h)
  | 0, _, _, hgh => hgh
  | n + 1, g, h, hgh => hA _ _ (Cong_iter l hA n g h hgh)

/-- The dilation of a list of monomials by `l`: `ε x^e ↦ ε^l x^(l e)`. -/
def dil (l : Nat) (T : List (Int × Nat)) : List (Int × Nat) :=
  T.map (fun t => (t.1 ^ l, l * t.2))

/-- **The power map of the prime lane `l`, for every sum of signed monomials.**
`(Σ ε x^e)^l` and `Σ ε^l x^(l e)` read alike on lane `l`, coefficient by coefficient. The
coefficient `ε^l` is kept as it is: no reading `ε^l = ε` (Fermat) is used. -/
theorem power_map (l : Nat) (hl : IsPrime l) : ∀ (T : List (Int × Nat)) (g : Seq) (d : Nat),
    (l : Int) ∣ iter (Op T) l g d - Op (dil l T) g d
  | [], g, d => by
    obtain ⟨m, hm⟩ : ∃ m, l = m + 1 := ⟨l - 1, by have := hl.1; omega⟩
    subst hm
    have h0 : iter (Op []) (m + 1) g d = 0 := rfl
    have h1 : Op (dil (m + 1) []) g d = 0 := rfl
    rw [h0, h1]
    simp
  | t :: T, g, d => by
    have hfrob := frobenius_pair (mono_isLin t.1 t.2) (Op_isLin T)
      (fun g d => mono_comm_Op t.1 t.2 T g d) l hl g d
    have hfrob' : (l : Int) ∣ iter (Op (t :: T)) l g d -
        (iter (mono t.1 t.2) l g d + iter (Op T) l g d) := hfrob
    have hih := power_map l hl T g d
    have hi : iter (mono t.1 t.2) l g d = mono (t.1 ^ l) (l * t.2) g d :=
      iter_mono t.1 t.2 l g d
    have hdil : Op (dil l (t :: T)) g d = mono (t.1 ^ l) (l * t.2) g d + Op (dil l T) g d := rfl
    rw [hdil]
    rw [hi] at hfrob'
    have hsum := Int.dvd_add hfrob' hih
    have e : iter (Op (t :: T)) l g d - (mono (t.1 ^ l) (l * t.2) g d + Op (dil l T) g d) =
        (iter (Op (t :: T)) l g d - (mono (t.1 ^ l) (l * t.2) g d + iter (Op T) l g d)) +
        (iter (Op T) l g d - Op (dil l T) g d) := by omega
    rw [e]
    exact hsum

/-! ## 3. The lock -/

/-- `k` is no square modulo `l`: its residue is not the residue of any square. -/
def NonResidue (l k : Nat) : Prop := ∀ a, a * a % l ≠ k % l

/-- Two monomials multiply, applied to `1`, to a single address. -/
theorem mono_mono_one_zero (ε ε' : Int) (e e' d : Nat) (hd : d ≠ e + e') :
    mono ε e (mono ε' e' one) d = 0 := by
  rw [mono_mono]
  simp only [mono, shift_int, one]
  by_cases h : e + e' ≤ d
  · have h2 : d - (e + e') ≠ 0 := by omega
    simp [h, h2]
  · simp [h]

theorem mono_Op_one_zero (ε : Int) (e d : Nat) (U : List (Int × Nat))
    (hU : ∀ u ∈ U, mono ε e (mono u.1 u.2 one) d = 0) : mono ε e (Op U one) d = 0 := by
  induction U with
  | nil => simp [mono, shift_int, Op]
  | cons u U ih =>
    have hadd := (mono_isLin ε e).add (mono u.1 u.2 one) (Op U one) d
    have h1 : mono ε e (Op (u :: U) one) d =
        mono ε e (mono u.1 u.2 one) d + mono ε e (Op U one) d := hadd
    have h2 := hU u (List.mem_cons.mpr (Or.inl rfl))
    have h3 := ih (fun u' hu' => hU u' (List.mem_cons.mpr (Or.inr hu')))
    rw [h1]
    omega

/-- The vanishing step of the lock. Let `T` live on squares for the key `α e + β`, and let `U`
have only exponents divisible by `l`. At an address `d` whose key is a non-residue of `l`,
the product `T · U · 1` reads 0: an address `d = e + l k` would have the key
`(α e + β) + l (α k)`, a square on lane `l`. -/
theorem Op_Op_one_zero (l α β : Nat) (U : List (Int × Nat)) (hU : ∀ u ∈ U, l ∣ u.2)
    (d : Nat) (hnr : NonResidue l (α * d + β)) (T : List (Int × Nat))
    (hsq : ∀ t ∈ T, t.1 ≠ 0 → ∃ a, α * t.2 + β = a * a) : Op T (Op U one) d = 0 := by
  induction T with
  | nil => rfl
  | cons t T ih =>
    have h2 := ih (fun t' ht' => hsq t' (List.mem_cons.mpr (Or.inr ht')))
    have h1 : mono t.1 t.2 (Op U one) d = 0 := by
      by_cases h0 : t.1 = 0
      · simp [mono, h0]
      · obtain ⟨a, ha⟩ := hsq t (List.mem_cons.mpr (Or.inl rfl)) h0
        apply mono_Op_one_zero t.1 t.2 d U
        intro u hu
        apply mono_mono_one_zero
        intro hd
        obtain ⟨k, hk⟩ := hU u hu
        apply hnr a
        have hkey : α * d + β = (α * t.2 + β) + l * (α * k) := by
          rw [hd, hk]
          grind
        rw [hkey, ha, Nat.add_mul_mod_self_left]
    show mono t.1 t.2 (Op U one) d + Op T (Op U one) d = 0
    omega

/-- **The lock of lane `l` (report 6.1), for every sum of signed monomials.**
Let `T` be a sum of signed monomials `ε x^e` that lives on squares for the affine key
`α e + β` (every monomial with `ε ≠ 0` has `α e + β` a perfect square). Then at every
address `d` where the key `α d + β` is a non-residue of the prime `l`, the `(l+1)`-th power of
`T` reads 0 on lane `l`: `l` divides the coefficient of `x^d`. No sign condition, no Fermat. -/
theorem lock_of_terms (l : Nat) (hl : IsPrime l) (α β : Nat) (T : List (Int × Nat))
    (hsq : ∀ t ∈ T, t.1 ≠ 0 → ∃ a, α * t.2 + β = a * a) (d : Nat)
    (hnr : NonResidue l (α * d + β)) :
    (l : Int) ∣ iter (Op T) (l + 1) one d := by
  have hU : ∀ u ∈ dil l T, l ∣ u.2 := by
    intro u hu
    obtain ⟨s, _, hs⟩ := List.mem_map.mp hu
    subst hs
    exact Nat.dvd_mul_right l s.2
  have h0 := Op_Op_one_zero l α β (dil l T) hU d hnr T hsq
  have hc := Cong_Op l T (g := iter (Op T) l one) (h := Op (dil l T) one)
    (fun d => power_map l hl T one d) d
  rw [h0] at hc
  show (l : Int) ∣ Op T (iter (Op T) l one) d
  simpa using hc

/-! ## 4. His three series, each for every truncation -/

/-- `φ = Σ_{t ∈ Z} x^(t²)`, truncated at `|t| ≤ N`: the monomials `x^(t²)` for `t = 0..N` and
again for `t = 1..N`. -/
def phiTerms (N : Nat) : List (Int × Nat) :=
  (List.range (N + 1)).map (fun t => ((1 : Int), t * t)) ++
    (List.range N).map (fun t => ((1 : Int), (t + 1) * (t + 1)))

/-- Triangular numbers by recursion, `tri t = t (t + 1) / 2`, with no division. -/
def tri : Nat → Nat
  | 0 => 0
  | t + 1 => tri t + (t + 1)

/-- `ψ = Σ_{t ≥ 0} x^(t (t+1) / 2)`, truncated at `t ≤ N`. -/
def psiTerms (N : Nat) : List (Int × Nat) :=
  (List.range (N + 1)).map (fun t => ((1 : Int), tri t))

/-- The generalised pentagonal exponents `t (3t - 1) / 2`, for `t = s + 1`. -/
def penA : Nat → Nat
  | 0 => 1
  | s + 1 => penA s + (3 * s + 4)

/-- The generalised pentagonal exponents `t (3t + 1) / 2`, for `t = s + 1`. -/
def penB : Nat → Nat
  | 0 => 2
  | s + 1 => penB s + (3 * s + 5)

/-- The sum side of Euler's pentagonal number theorem, `Σ_{t ∈ Z} (-1)^t x^(t (3t - 1) / 2)`,
truncated at `|t| ≤ N`: the constant term, then `(-1)^t x^(t(3t-1)/2)` and
`(-1)^t x^(t(3t+1)/2)` for `t = 1..N`. -/
def pentTerms (N : Nat) : List (Int × Nat) :=
  ((1 : Int), 0) :: ((List.range N).map (fun s => ((-1 : Int) ^ (s + 1), penA s)) ++
    (List.range N).map (fun s => ((-1 : Int) ^ (s + 1), penB s)))

theorem tri_key (t : Nat) : 8 * tri t + 1 = (2 * t + 1) * (2 * t + 1) := by
  induction t with
  | zero => rfl
  | succ t ih =>
    show 8 * (tri t + (t + 1)) + 1 = (2 * (t + 1) + 1) * (2 * (t + 1) + 1)
    grind

theorem penA_key (s : Nat) : 24 * penA s + 1 = (6 * s + 5) * (6 * s + 5) := by
  induction s with
  | zero => rfl
  | succ s ih =>
    show 24 * (penA s + (3 * s + 4)) + 1 = (6 * (s + 1) + 5) * (6 * (s + 1) + 5)
    grind

theorem penB_key (s : Nat) : 24 * penB s + 1 = (6 * s + 7) * (6 * s + 7) := by
  induction s with
  | zero => rfl
  | succ s ih =>
    show 24 * (penB s + (3 * s + 5)) + 1 = (6 * (s + 1) + 7) * (6 * (s + 1) + 7)
    grind

/-- **Lock for `φ`** (key `d`): the `(l+1)`-th power of the theta series reads 0 on lane `l`
at every address that is a non-residue of `l`. -/
theorem lock_phi (l : Nat) (hl : IsPrime l) (N d : Nat) (hnr : NonResidue l d) :
    (l : Int) ∣ iter (Op (phiTerms N)) (l + 1) one d := by
  have hd : 1 * d + 0 = d := by omega
  refine lock_of_terms l hl 1 0 (phiTerms N) ?_ d (by rw [hd]; exact hnr)
  intro t ht _
  simp only [phiTerms, List.mem_append, List.mem_map, List.mem_range] at ht
  rcases ht with ⟨s, _, hs⟩ | ⟨s, _, hs⟩
  · subst hs
    exact ⟨s, by simp⟩
  · subst hs
    exact ⟨s + 1, by simp⟩

/-- **Lock for `ψ`** (key `8 d + 1`). -/
theorem lock_psi (l : Nat) (hl : IsPrime l) (N d : Nat) (hnr : NonResidue l (8 * d + 1)) :
    (l : Int) ∣ iter (Op (psiTerms N)) (l + 1) one d := by
  refine lock_of_terms l hl 8 1 (psiTerms N) ?_ d hnr
  intro t ht _
  simp only [psiTerms, List.mem_map, List.mem_range] at ht
  obtain ⟨s, _, hs⟩ := ht
  subst hs
  exact ⟨2 * s + 1, tri_key s⟩

/-- **Lock for the pentagonal series** (key `24 d + 1`), the series on which
`f = Π (1 - x^n)` lives by Euler's pentagonal number theorem. -/
theorem lock_pent (l : Nat) (hl : IsPrime l) (N d : Nat) (hnr : NonResidue l (24 * d + 1)) :
    (l : Int) ∣ iter (Op (pentTerms N)) (l + 1) one d := by
  refine lock_of_terms l hl 24 1 (pentTerms N) ?_ d hnr
  intro t ht _
  simp only [pentTerms, List.mem_cons, List.mem_append, List.mem_map, List.mem_range] at ht
  rcases ht with hs | ⟨s, _, hs⟩ | ⟨s, _, hs⟩
  · subst hs
    exact ⟨1, rfl⟩
  · subst hs
    exact ⟨6 * s + 5, penA_key s⟩
  · subst hs
    exact ⟨6 * s + 7, penB_key s⟩

/-- Smoke, a check of the model: `φ^4` has the coefficients `8, 24, 32, 24` at `1, 2, 3, 4`
(Jacobi: `r₄(n) = 8 · Σ_{d | n, 4 ∤ d} d`). -/
theorem smoke_phi4_at_1 : iter (Op (phiTerms 2)) 4 one 1 = 8 := by decide

theorem smoke_phi4_at_2 : iter (Op (phiTerms 2)) 4 one 2 = 24 := by decide

theorem smoke_phi4_at_3 : iter (Op (phiTerms 2)) 4 one 3 = 32 := by decide

theorem smoke_phi4_at_4 : iter (Op (phiTerms 2)) 4 one 4 = 24 := by decide

/-! ## 5. The split `k = (k - l) + l` for the Euler product, with the repo's own `mulProduct` -/

open KElimination.FifthOrderSeries

/-- The repo's `mulBinomial` is multiplication by the two-term sum `1 + u x^j`. -/
theorem mulBinomial_eq_Op (j : Nat) (u : Int) (g : Seq) (d : Nat) :
    mulBinomial j u g d = Op [((1 : Int), 0), (u, j)] g d := by
  rw [mulBinomial_int, Op_cons, Op_cons, Op_nil]
  simp [mono, shift_int]

/-- Two binomial factors commute. -/
theorem mulBinomial_comm (j j' : Nat) (u u' : Int) (g : Seq) :
    mulBinomial j u (mulBinomial j' u' g) = mulBinomial j' u' (mulBinomial j u g) := by
  funext d
  have e1 : mulBinomial j' u' g = Op [((1 : Int), 0), (u', j')] g :=
    funext (mulBinomial_eq_Op j' u' g)
  have e2 : mulBinomial j u g = Op [((1 : Int), 0), (u, j)] g :=
    funext (mulBinomial_eq_Op j u g)
  rw [e1, e2, mulBinomial_eq_Op, mulBinomial_eq_Op]
  exact Op_comm _ _ g d

/-- A binomial factor commutes with the repo's finite product `mulProduct`. -/
theorem mulBinomial_mulProduct_comm (c j : Nat) (u v : Int) : ∀ (N : Nat) (g : Seq),
    mulBinomial j v (mulProduct c c N u g) = mulProduct c c N u (mulBinomial j v g)
  | 0, _ => rfl
  | N + 1, g => by
    show mulBinomial j v (mulProduct c c N u (mulBinomial (c + c * N) u g)) =
      mulProduct c c N u (mulBinomial (c + c * N) u (mulBinomial j v g))
    rw [mulBinomial_mulProduct_comm c j u v N (mulBinomial (c + c * N) u g),
      mulBinomial_comm j (c + c * N) v u g]

theorem Cong_mulBinomial (l j : Nat) (u : Int) {g h : Seq} (hgh : Cong l g h) :
    Cong l (mulBinomial j u g) (mulBinomial j u h) := by
  intro d
  have := Cong_Op l [((1 : Int), 0), (u, j)] hgh d
  rw [← mulBinomial_eq_Op, ← mulBinomial_eq_Op] at this
  exact this

/-- The repo's finite product respects `Cong`. -/
theorem Cong_mulProduct (l c : Nat) (u : Int) : ∀ (N : Nat) {g h : Seq}, Cong l g h →
    Cong l (mulProduct c c N u g) (mulProduct c c N u h)
  | 0, _, _, hgh => hgh
  | N + 1, _, _, hgh => Cong_mulProduct l c u N (Cong_mulBinomial l (c + c * N) u hgh)

/-- Powers of a composite of two commuting operators: `(A ∘ B)^n = A^n ∘ B^n`. -/
theorem iter_comp {A B : Seq → Seq} (hcomm : ∀ g d, A (B g) d = B (A g) d) :
    ∀ (n : Nat) (g : Seq) (d : Nat), iter (fun h => A (B h)) n g d = iter A n (iter B n g) d
  | 0, _, _ => rfl
  | n + 1, g, d => by
    have ih : iter (fun h => A (B h)) n g = iter A n (iter B n g) := funext (iter_comp hcomm n g)
    have h1 : B (iter A n (iter B n g)) = iter A n (B (iter B n g)) :=
      funext (fun d => comm_iter hcomm n (iter B n g) d)
    show A (B (iter (fun h => A (B h)) n g)) d = iter A (n + 1) (iter B (n + 1) g) d
    rw [ih, h1]
    rfl

/-- **The power map of the lane for one binomial factor:** `(1 + u x^j)^l` and `1 + u^l x^(l j)`
read alike on lane `l`. -/
theorem mulBinomial_power (l : Nat) (hl : IsPrime l) (j : Nat) (u : Int) (g : Seq) (d : Nat) :
    (l : Int) ∣ iter (mulBinomial j u) l g d - mulBinomial (l * j) (u ^ l) g d := by
  have hf : mulBinomial j u = Op [((1 : Int), 0), (u, j)] :=
    funext (fun g => funext (mulBinomial_eq_Op j u g))
  have h := power_map l hl [((1 : Int), 0), (u, j)] g d
  have e : Op (dil l [((1 : Int), 0), (u, j)]) g d = mulBinomial (l * j) (u ^ l) g d := by
    rw [mulBinomial_eq_Op]
    simp [dil, Op_cons, Op_nil, mono, shift_int, Int.one_pow]
  rw [e] at h
  rw [hf]
  exact h

theorem iter_id_prod (c : Nat) (u : Int) : ∀ (n : Nat) (g : Seq),
    iter (mulProduct c c 0 u) n g = g
  | 0, _ => rfl
  | n + 1, g => iter_id_prod c u n g

/-- **The power map of the lane for the finite product** `Π_{i<N} (1 + u x^(c + c i))`:
its `l`-th power and the dilated product `Π (1 + u^l x^(l c + l c i))` read alike on lane `l`.
With `c = 1` and `u = -1` this is `f^l ≡ f(x^l)` for `f = Π (1 - x^n)`, for every precision `N`.
-/
theorem mulProduct_power (l : Nat) (hl : IsPrime l) (c : Nat) (u : Int) :
    ∀ (N : Nat) (g : Seq) (d : Nat),
      (l : Int) ∣ iter (mulProduct c c N u) l g d - mulProduct (l * c) (l * c) N (u ^ l) g d
  | 0, g, d => by
    rw [iter_id_prod]
    show (l : Int) ∣ g d - g d
    simp
  | N + 1, g, d => by
    have hcomm : ∀ g d, mulProduct c c N u (mulBinomial (c + c * N) u g) d =
        mulBinomial (c + c * N) u (mulProduct c c N u g) d := by
      intro g d
      rw [mulBinomial_mulProduct_comm c (c + c * N) u u N g]
    have hP : iter (mulProduct c c (N + 1) u) l g d =
        iter (mulProduct c c N u) l (iter (mulBinomial (c + c * N) u) l g) d :=
      iter_comp (A := mulProduct c c N u) (B := mulBinomial (c + c * N) u) hcomm l g d
    have hB : Cong l (iter (mulBinomial (c + c * N) u) l g)
        (mulBinomial (l * (c + c * N)) (u ^ l) g) :=
      fun d => mulBinomial_power l hl (c + c * N) u g d
    have hstep1 := Cong_iter (A := mulProduct c c N u) l
      (fun a b hab => Cong_mulProduct l c u N hab) l _ _ hB d
    have hstep2 := mulProduct_power l hl c u N (mulBinomial (l * (c + c * N)) (u ^ l) g) d
    have hidx : l * (c + c * N) = l * c + l * c * N := by grind
    have hZ : mulProduct (l * c) (l * c) (N + 1) (u ^ l) g d =
        mulProduct (l * c) (l * c) N (u ^ l) (mulBinomial (l * (c + c * N)) (u ^ l) g) d := by
      rw [hidx]
      rfl
    rw [hP, hZ]
    have hsum := Int.dvd_add hstep1 hstep2
    have e : ∀ X Y Z : Int, X - Z = (X - Y) + (Y - Z) := by
      intro X Y Z
      omega
    rw [e _ (iter (mulProduct c c N u) l (mulBinomial (l * (c + c * N)) (u ^ l) g) d)]
    exact hsum

/-- **The split (report 6.2), at every precision and every address.** For a prime `l ≤ k`,
`P^k` and `P^(k-l) · P_l` read alike on lane `l`, where `P` is the finite product with
parameters `(c, u)` and `P_l` is its dilation by `l`. -/
theorem euler_split (l : Nat) (hl : IsPrime l) (c N k : Nat) (hk : l ≤ k) (g : Seq) (d : Nat) :
    (l : Int) ∣ iter (mulProduct c c N (-1)) k g d -
      iter (mulProduct c c N (-1)) (k - l) (mulProduct (l * c) (l * c) N ((-1) ^ l) g) d := by
  obtain ⟨m, rfl⟩ : ∃ m, k = m + l := ⟨k - l, by omega⟩
  have hk' : m + l - l = m := by omega
  rw [hk', iter_add]
  have hB : Cong l (iter (mulProduct c c N (-1)) l g)
      (mulProduct (l * c) (l * c) N ((-1) ^ l) g) :=
    fun d => mulProduct_power l hl c (-1) N g d
  exact Cong_iter (A := mulProduct c c N (-1)) l
    (fun a b hab => Cong_mulProduct l c (-1) N hab) m _ _ hB d

theorem neg_one_pow_odd : ∀ (m : Nat), (-1 : Int) ^ (2 * m + 1) = -1
  | 0 => by simp
  | m + 1 => by
    have h : 2 * (m + 1) + 1 = (2 * m + 1) + 1 + 1 := by omega
    rw [h, Int.pow_succ, Int.pow_succ, neg_one_pow_odd m]
    decide

/-- The split for an odd prime lane, in the sign of Euler's product: `(-1)^l = -1`. -/
theorem euler_split_odd (l : Nat) (hl : IsPrime l) (hodd : l % 2 = 1) (N k : Nat)
    (hk : l ≤ k) (g : Seq) (d : Nat) :
    (l : Int) ∣ iter (mulProduct 1 1 N (-1)) k g d -
      iter (mulProduct 1 1 N (-1)) (k - l) (mulProduct l l N (-1) g) d := by
  have h := euler_split l hl 1 N k hk g d
  have hm : l = 2 * (l / 2) + 1 := by omega
  have hpow : (-1 : Int) ^ l = -1 := by
    have h2 := neg_one_pow_odd (l / 2)
    rw [← hm] at h2
    exact h2
  rw [Nat.mul_one, hpow] at h
  exact h

/-- **Tau, split as `24 = (24 - l) + l` (report 6.2).** For every odd prime `l ≤ 24`, every
precision `N` and every address `d`: the coefficient of `x^d` in `f^24` reads the same on
lane `l` as that of `f^(24-l) · f(x^l)`, where `f = Π_{n ≤ N} (1 - x^n)` and
`f(x^l) = Π_{n ≤ N} (1 - x^(l n))`. (`τ(n)` is the coefficient of `x^(n-1)` in `f^24`.) -/
theorem tau_split (l : Nat) (hl : IsPrime l) (hodd : l % 2 = 1) (hle : l ≤ 24) (N d : Nat) :
    (l : Int) ∣ iter (mulProduct 1 1 N (-1)) 24 one d -
      iter (mulProduct 1 1 N (-1)) (24 - l) (mulProduct l l N (-1) one) d :=
  euler_split_odd l hl hodd N 24 hle one d

end KElimination.LaneLock

#print axioms KElimination.LaneLock.isum_congr
#print axioms KElimination.LaneLock.isum_add
#print axioms KElimination.LaneLock.isum_shift
#print axioms KElimination.LaneLock.isum_dvd
#print axioms KElimination.LaneLock.choose_self
#print axioms KElimination.LaneLock.choose_prime_dvd
#print axioms KElimination.LaneLock.iter_add
#print axioms KElimination.LaneLock.IsLin.sum
#print axioms KElimination.LaneLock.comm_iter
#print axioms KElimination.LaneLock.binomial_iter
#print axioms KElimination.LaneLock.frobenius_pair
#print axioms KElimination.LaneLock.shift_int
#print axioms KElimination.LaneLock.mulBinomial_int
#print axioms KElimination.LaneLock.Op_cons
#print axioms KElimination.LaneLock.Op_nil
#print axioms KElimination.LaneLock.one_eq_oneSeries
#print axioms KElimination.LaneLock.mono_mono
#print axioms KElimination.LaneLock.mono_isLin
#print axioms KElimination.LaneLock.IsLin.add_op
#print axioms KElimination.LaneLock.Op_isLin
#print axioms KElimination.LaneLock.Op_zero
#print axioms KElimination.LaneLock.mono_comm_Op
#print axioms KElimination.LaneLock.Op_comm
#print axioms KElimination.LaneLock.iter_mono
#print axioms KElimination.LaneLock.Cong_mono
#print axioms KElimination.LaneLock.Cong_Op
#print axioms KElimination.LaneLock.Cong_iter
#print axioms KElimination.LaneLock.power_map
#print axioms KElimination.LaneLock.mono_mono_one_zero
#print axioms KElimination.LaneLock.mono_Op_one_zero
#print axioms KElimination.LaneLock.Op_Op_one_zero
#print axioms KElimination.LaneLock.lock_of_terms
#print axioms KElimination.LaneLock.tri_key
#print axioms KElimination.LaneLock.penA_key
#print axioms KElimination.LaneLock.penB_key
#print axioms KElimination.LaneLock.lock_phi
#print axioms KElimination.LaneLock.lock_psi
#print axioms KElimination.LaneLock.lock_pent
#print axioms KElimination.LaneLock.smoke_phi4_at_1
#print axioms KElimination.LaneLock.smoke_phi4_at_2
#print axioms KElimination.LaneLock.smoke_phi4_at_3
#print axioms KElimination.LaneLock.smoke_phi4_at_4
#print axioms KElimination.LaneLock.mulBinomial_eq_Op
#print axioms KElimination.LaneLock.mulBinomial_comm
#print axioms KElimination.LaneLock.mulBinomial_mulProduct_comm
#print axioms KElimination.LaneLock.Cong_mulBinomial
#print axioms KElimination.LaneLock.Cong_mulProduct
#print axioms KElimination.LaneLock.iter_comp
#print axioms KElimination.LaneLock.mulBinomial_power
#print axioms KElimination.LaneLock.iter_id_prod
#print axioms KElimination.LaneLock.mulProduct_power
#print axioms KElimination.LaneLock.euler_split
#print axioms KElimination.LaneLock.neg_one_pow_odd
#print axioms KElimination.LaneLock.euler_split_odd
#print axioms KElimination.LaneLock.tau_split
