import Stirling

/-!
# Stirling, prime-power sister variant (scoped exception)

Reading note: status words in this file are not verdicts. Every result stays active.

Scope: Acid authorised prime-power sister trays for this variant only (a
mathematics-challenge write-up, 2026-12-13). The main `Stirling` module keeps
the standing rule and does not use them.

The finite-difference reading `D = k! · S` carries `S mod p` into a lane `p ≤ k`
once a sister tray deep enough in `p` is read. Two forms:

* `floor_drop_fact`   : sister `k!·b`:  `(D mod k!b) / k! = S mod b` (exact division).
* `floor_drop_minimal`: write `k! = d·u` with `d = p^{v_p(k!)}` and `u` a unit mod `p`
                        (public inverse `inv`). Sister `d·p = p^{v_p(k!)+1}`:
                        `((D mod dp) / d) · inv ≡ S (mod p)`.
* `sister_authenticity`: the sister reading is divisible by `d` (the shared-factor check).
* `shallow_sister_blind`: one power less (`d` itself) reads 0 for every `n`.
-/

namespace KElimination.Stirling.PrimePower

open KElimination.Stirling

/-- `D` is the cast of the natural number `k! · S(n,k)`. -/
theorem D_eq_cast (n k : Nat) : D n k = ((fact k * S n k : Nat) : Int) := by
  rw [← factorial_mul_S_eq_D]; push_cast; rfl

/-- Floor drop through the sister `k!·b`: exact division, zero remainder. -/
theorem floor_drop_fact (n k b : Nat) :
    (fact k * S n k) % (fact k * b) / fact k = S n k % b := by
  rw [Nat.mul_mod_mul_left, Nat.mul_div_cancel_left _ (fact_pos k)]

/-- Minimal sister `p^{v+1}`: split `k! = d·u`, divide the sister reading exactly by
`d`, then multiply by the public inverse of the unit part `u`. -/
theorem floor_drop_minimal (n k d u p inv : Nat) (hf : fact k = d * u) (hd : 0 < d)
    (hinv : (inv * u) % p = 1 % p) :
    ((fact k * S n k) % (d * p) / d * inv) % p = S n k % p := by
  rw [hf, Nat.mul_assoc, Nat.mul_mod_mul_left, Nat.mul_div_cancel_left _ hd]
  rw [Nat.mul_mod, Nat.mod_mod, ← Nat.mul_mod]
  rw [show u * S n k * inv = S n k * (inv * u) by
    rw [Nat.mul_comm u, Nat.mul_assoc, Nat.mul_comm u inv]]
  rw [Nat.mul_mod, hinv, ← Nat.mul_mod, Nat.mul_one]

/-- The shared-factor authenticity check on the sister reading. -/
theorem sister_authenticity (n k d p : Nat) (hdk : d ∣ fact k) :
    (fact k * S n k) % (d * p) % d = 0 := by
  rw [Nat.mod_mod_of_dvd _ (Nat.dvd_mul_right d p)]
  exact Nat.mod_eq_zero_of_dvd (Nat.dvd_trans hdk (Nat.dvd_mul_right _ _))

/-- One power less is blind: the reading at `d ∣ k!` is zero for every `n`. -/
theorem shallow_sister_blind (n k d : Nat) (hdk : d ∣ fact k) :
    (fact k * S n k) % d = 0 :=
  Nat.mod_eq_zero_of_dvd (Nat.dvd_trans hdk (Nat.dvd_mul_right _ _))

end KElimination.Stirling.PrimePower

#print axioms KElimination.Stirling.PrimePower.D_eq_cast
#print axioms KElimination.Stirling.PrimePower.floor_drop_fact
#print axioms KElimination.Stirling.PrimePower.floor_drop_minimal
#print axioms KElimination.Stirling.PrimePower.sister_authenticity
#print axioms KElimination.Stirling.PrimePower.shallow_sister_blind
