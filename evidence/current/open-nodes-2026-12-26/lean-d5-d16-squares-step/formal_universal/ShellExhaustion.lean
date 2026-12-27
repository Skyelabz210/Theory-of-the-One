/-!
# The shell of 36 on lane 37, by exhaustion over the 37 residues

Source: `ramanujan_solo_on_cram_report.md`, section 6.13 (the star lift at 36/37, the weight on
its own shell) and node D16.

## In plain words

Lane 37 reads a number by its residue 0, 1, …, 36. The statement of the shell is: going up by
36 in the exponent changes no reading. For every residue `d` and every exponent `r ≥ 1`,

    d^(r + 36) = d^r        on lane 37.

Ramanujan's weight `r` in Table I of Collected Papers 18 enters the divisor sums
`σ_r(n) = Σ_{d ∣ n} d^r = Φ(0, r)(n)` only through these powers, so on lane 37 the weight is an
address on a shell of 36 with the lane as its star anchor (36/37): `Φ(0, r + 36)` and `Φ(0, r)`
read alike at every address `n`. The same statement holds on lane `l` exactly when `l - 1`
divides 36, which for the primes up to 37 is the list 2, 3, 5, 7, 13, 19, 37 of the report and
fails on 11, 17, 23, 29, 31.

The statement needs `r ≥ 1`. At `r = 0` it holds for the 36 residues `d ≠ 0` and fails at `d = 0`
(`0^36 = 0` while `0^0 = 1`); both are theorems below. The shell is exactly 36: no shorter
`m` works on lane 37.

## What the proof uses

* `decide` over the residues of the lane: the full table of 37 residues × 36 exponents
  (1332 cells) for lane 37, and the same finite check for the other lanes named;
* one induction on `r ≥ 1`, whose step multiplies both sides by `d` (reduction modulo `l`
  respects products, `Nat.mul_mod`);
* nothing else. No Fermat's little theorem (no order of a unit group, no `d^(p-1) = 1`, no
  `pow_mod_prime`), no prime-ness of 37 as a hypothesis, no Garner, no mixed radix, no
  `native_decide`, no floating point. The base case `d^37 = d` on lane 37 is checked residue by
  residue, not derived from a theorem about primes.

Every value is an exact natural number or integer; the only reduction is `% 37`.
-/

namespace KElimination.ShellExhaustion

/-- The step that turns one row of a table into every exponent, written for `r + 1`: if on lane
`l` the power `1 + m` reads like the power `1` for every residue `d < l` (a finite check), then
`d^(r + 1 + m)` reads like `d^(r + 1)` for every `d` and every `r`. The induction on `r`
multiplies both sides by `d`. -/
theorem shell_succ_of_base (l m : Nat) (hl : 0 < l)
    (base : ∀ d, d < l → d ^ (1 + m) % l = d % l) (d : Nat) :
    ∀ r : Nat, d ^ (r + 1 + m) % l = d ^ (r + 1) % l := by
  intro r
  induction r with
  | zero =>
    have h := base (d % l) (Nat.mod_lt d hl)
    rw [Nat.mod_mod] at h
    calc d ^ (0 + 1 + m) % l = (d % l) ^ (1 + m) % l := by
          rw [Nat.zero_add, Nat.pow_mod d (1 + m) l]
      _ = d % l := h
      _ = d ^ (0 + 1) % l := by rw [Nat.zero_add, Nat.pow_one]
  | succ r ih =>
    rw [show r + 1 + 1 + m = (r + 1 + m) + 1 by omega, Nat.pow_succ, Nat.pow_succ d (r + 1),
      Nat.mul_mod, ih, ← Nat.mul_mod]

/-- The same, for every exponent `r ≥ 1`. -/
theorem shell_of_base (l m : Nat) (hl : 0 < l)
    (base : ∀ d, d < l → d ^ (1 + m) % l = d % l) (d r : Nat) (hr : 1 ≤ r) :
    d ^ (r + m) % l = d ^ r % l := by
  obtain ⟨r', rfl⟩ : ∃ r', r = r' + 1 := ⟨r - 1, by omega⟩
  exact shell_succ_of_base l m hl base d r'

/-- **The table of lane 37.** Every residue `d` of lane 37 and every exponent `r = 1 … 36`:
`d^(r + 36)` and `d^r` read the same. Exhaustion: 37 × 36 = 1332 cells. -/
theorem lane37_table :
    ∀ d : Fin 37, ∀ r : Fin 36, d.val ^ (r.val + 1 + 36) % 37 = d.val ^ (r.val + 1) % 37 := by
  decide

/-- The row `r = 1` of the table on its own: `d^37` reads like `d` on lane 37, residue by residue. -/
theorem lane37_base : ∀ d, d < 37 → d ^ (1 + 36) % 37 = d % 37 := by
  decide

/-- **D16.** On lane 37, for every natural `d` (whatever its size) and every `r ≥ 1`:
`d^(r + 36) = d^r`. Exhaustion over the 37 residues, then one multiplication step. -/
theorem lane37_shell (d r : Nat) (hr : 1 ≤ r) : d ^ (r + 36) % 37 = d ^ r % 37 :=
  shell_of_base 37 36 (by decide) lane37_base d r hr

/-- Reduction of an integer power modulo 37 may be done on the residue first. -/
theorem int_pow_emod_37 (d : Int) (e : Nat) : d ^ e % 37 = (d % 37) ^ e % 37 := by
  induction e with
  | zero => simp [Int.pow_zero]
  | succ e ih =>
    rw [Int.pow_succ, Int.pow_succ, Int.mul_emod, ih, Int.mul_emod ((d % 37) ^ e), Int.emod_emod]

/-- Every integer power, read on lane 37, is the reading of a natural power of the residue. -/
theorem int_pow_read_37 (d : Int) (e : Nat) :
    d ^ e % 37 = (((d % 37).toNat ^ e % 37 : Nat) : Int) := by
  have hnn : 0 ≤ d % 37 := Int.emod_nonneg d (by decide)
  obtain ⟨k, hk⟩ : ∃ k : Nat, (k : Int) = d % 37 := ⟨(d % 37).toNat, Int.toNat_of_nonneg hnn⟩
  have hkt : (d % 37).toNat = k := by omega
  rw [hkt, int_pow_emod_37, ← hk, ← Int.natCast_pow]
  omega

/-- **D16 over the integers.** For every integer `d` (negative values included) and every
`r ≥ 1`: `d^(r + 36) = d^r` on lane 37. -/
theorem lane37_shell_int (d : Int) (r : Nat) (hr : 1 ≤ r) : d ^ (r + 36) % 37 = d ^ r % 37 := by
  rw [int_pow_read_37, int_pow_read_37, lane37_shell _ r hr]

/-- At `r = 0` the equation fails on the zero residue: `0^36 = 0` but `0^0 = 1`. -/
theorem lane37_shell_fails_at_zero : ¬ ((0 : Nat) ^ (0 + 36) % 37 = (0 : Nat) ^ 0 % 37) := by
  decide

/-- At `r = 0` the equation holds exactly for the 36 nonzero residues of lane 37. -/
theorem lane37_zero_exponent_iff :
    ∀ d : Fin 37, d.val ^ (0 + 36) % 37 = d.val ^ 0 % 37 ↔ d.val ≠ 0 := by
  decide

/-- The shell is exactly 36: for every `m` with `0 < m < 36` the residue 2 breaks
`d^(1 + m) = d^1` on lane 37, so no shorter shell works. -/
theorem lane37_no_shorter_shell :
    ∀ m : Fin 36, 0 < m.val → 2 ^ (1 + m.val) % 37 ≠ 2 ^ 1 % 37 := by
  decide

/-- The divisor power sum `σ_r(n) = Σ_{d ∣ n} d^r` over the divisors `1 ≤ d ≤ n`.
For Ramanujan's `Φ(0, r)` this is the coefficient at address `n`. -/
def sigma (r n : Nat) : Nat :=
  (((List.range (n + 1)).filter (fun d => 0 < d ∧ d ∣ n)).map (fun d => d ^ r)).sum

/-- Termwise equal readings give equal readings of the sum. -/
theorem sum_read_congr (l : Nat) (L : List Nat) (f g : Nat → Nat)
    (h : ∀ d, d ∈ L → f d % l = g d % l) : (L.map f).sum % l = (L.map g).sum % l := by
  induction L with
  | nil => rfl
  | cons a t ih =>
    simp only [List.map_cons, List.sum_cons]
    rw [Nat.add_mod, h a (List.mem_cons_self ..), ih (fun d hd => h d (List.mem_cons_of_mem a hd)),
      ← Nat.add_mod]

/-- **The weight of Table I on lane 37.** `Φ(0, r + 36)(n) = Φ(0, r)(n)` on lane 37 at every
address `n`, for every weight `r ≥ 1`. -/
theorem sigma_shell_lane37 (r n : Nat) (hr : 1 ≤ r) : sigma (r + 36) n % 37 = sigma r n % 37 :=
  sum_read_congr 37 _ _ _ (fun d _ => lane37_shell d r hr)

/-- The lanes of the report's table in 6.13, for the primes up to 37: the shell of 36 is complete
on lane `l` exactly when `l - 1` divides 36 (the seven lanes 2, 3, 5, 7, 13, 19, 37), at the base
row `r = 1`, which by `shell_of_base` is every `r ≥ 1`. -/
theorem shell36_lane_iff :
    ∀ l, l ∈ [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37] →
      ((∀ d, d < l → d ^ (1 + 36) % l = d % l) ↔ (l - 1) ∣ 36) := by
  decide

/-- On each of the five other lanes of the table, 11, 17, 23, 29, 31, the shell of 36 fails for
every one of the 36 exponents `r = 1 … 36`; the residue 2 is the witness. -/
theorem shell36_incomplete_lanes :
    ∀ l, l ∈ [11, 17, 23, 29, 31] → ∀ r : Fin 36,
      2 ^ (r.val + 1 + 36) % l ≠ 2 ^ (r.val + 1) % l := by
  decide

/-- On each of the seven complete lanes the table is full: every residue, every `r = 1 … 36`. -/
theorem shell36_complete_lanes :
    ∀ l, l ∈ [2, 3, 5, 7, 13, 19, 37] → ∀ d, d < l → ∀ r : Fin 36,
      d ^ (r.val + 1 + 36) % l = d ^ (r.val + 1) % l := by
  decide

end KElimination.ShellExhaustion

#print axioms KElimination.ShellExhaustion.shell_succ_of_base
#print axioms KElimination.ShellExhaustion.shell_of_base
#print axioms KElimination.ShellExhaustion.lane37_table
#print axioms KElimination.ShellExhaustion.lane37_base
#print axioms KElimination.ShellExhaustion.lane37_shell
#print axioms KElimination.ShellExhaustion.int_pow_emod_37
#print axioms KElimination.ShellExhaustion.int_pow_read_37
#print axioms KElimination.ShellExhaustion.lane37_shell_int
#print axioms KElimination.ShellExhaustion.lane37_shell_fails_at_zero
#print axioms KElimination.ShellExhaustion.lane37_zero_exponent_iff
#print axioms KElimination.ShellExhaustion.lane37_no_shorter_shell
#print axioms KElimination.ShellExhaustion.sum_read_congr
#print axioms KElimination.ShellExhaustion.sigma_shell_lane37
#print axioms KElimination.ShellExhaustion.shell36_lane_iff
#print axioms KElimination.ShellExhaustion.shell36_incomplete_lanes
#print axioms KElimination.ShellExhaustion.shell36_complete_lanes
