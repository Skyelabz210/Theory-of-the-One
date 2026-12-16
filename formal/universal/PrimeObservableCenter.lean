import Std

namespace CRAM.PrimeObservable

/-- Divide an integer center plus an aligned public background exactly. -/
theorem center_background_div
    (p b d : Int) (r e : Nat) (hp : 0 < p) (hre : r ≤ e) (hd : p ^ r ∣ d) :
    (b * p ^ e + d) / p ^ r = d / p ^ r + b * p ^ (e - r) := by
  have he : e = r + (e - r) := by omega
  have hsplit : p ^ e = p ^ r * p ^ (e - r) := by
    calc
      p ^ e = p ^ (r + (e - r)) := congrArg (fun n : Nat => p ^ n) he
      _ = _ := Int.pow_add p r (e - r)
  have hcenter : d = p ^ r * (d / p ^ r) := by
    rw [Int.mul_comm, Int.ediv_mul_cancel hd]
  have hsum : b * p ^ e + d = p ^ r * (d / p ^ r + b * p ^ (e - r)) := by
    calc
      _ = b * (p ^ r * p ^ (e - r)) + p ^ r * (d / p ^ r) := by
        rw [hsplit]
        exact congrArg (fun x : Int => b * (p ^ r * p ^ (e - r)) + x) hcenter
      _ = _ := by
        rw [Int.mul_add]
        rw [Int.add_comm]
        congr 1
        ac_rfl
  rw [hsum, Int.mul_ediv_cancel_left _ (Int.ne_of_gt (Int.pow_pos hp))]

/-- Reduce the already normalized quotient terms in the same signed chart. -/
theorem center_background_reduced
    (p b d : Int) (K r e : Nat) (hp : 0 < p) (hre : r ≤ e) (hd : p ^ r ∣ d) :
    ((b * p ^ e + d) / p ^ r) % p ^ K =
      ((d / p ^ r) % p ^ K + (b * p ^ (e - r)) % p ^ K) % p ^ K := by
  rw [center_background_div p b d r e hp hre hd]
  exact Int.add_emod _ _ _

/-- Phase at depth r + K determines the canonical normalized K-digit lift. -/
theorem normalized_chart_from_phase (p x : Int) (r K : Nat)
    (hp : 0 < p) (hx : p ^ r ∣ x) :
    (x % p ^ (r + K)) / p ^ r = (x / p ^ r) % p ^ K := by
  have hp' : 0 < p ^ r := Int.pow_pos hp
  have heq : x = p ^ r * (x / p ^ r) := by
    rw [Int.mul_comm, Int.ediv_mul_cancel hx]
  calc
    _ = ((p ^ r * (x / p ^ r)) % (p ^ r * p ^ K)) / p ^ r := by
      rw [Int.pow_add]
      exact congrArg (fun z : Int => (z % (p ^ r * p ^ K)) / p ^ r) heq
    _ = (p ^ r * ((x / p ^ r) % p ^ K)) / p ^ r := by rw [Int.mul_emod_mul_of_pos _ _ hp']
    _ = _ := Int.mul_ediv_cancel_left _ (Int.ne_of_gt hp')

/-- Exactly the source-phase precision criterion for divisible inputs;
    the reverse direction proves necessity as well as sufficiency. -/
theorem normalized_chart_alias_iff (p x y : Int) (r K : Nat)
    (hp : 0 < p) (hx : p ^ r ∣ x) (hy : p ^ r ∣ y) :
    (x / p ^ r) % p ^ K = (y / p ^ r) % p ^ K ↔ p ^ (r + K) ∣ x - y := by
  have hx' : x % p ^ (r + K) =
      p ^ r * ((x / p ^ r) % p ^ K) := by
    calc
      _ = (p ^ r * (x / p ^ r)) % (p ^ r * p ^ K) := by
        rw [Int.pow_add]
        exact congrArg (fun z : Int => z % (p ^ r * p ^ K))
          (by rw [Int.mul_comm, Int.ediv_mul_cancel hx])
      _ = _ := Int.mul_emod_mul_of_pos _ _ (Int.pow_pos hp)
  have hy' : y % p ^ (r + K) =
      p ^ r * ((y / p ^ r) % p ^ K) := by
    calc
      _ = (p ^ r * (y / p ^ r)) % (p ^ r * p ^ K) := by
        rw [Int.pow_add]
        exact congrArg (fun z : Int => z % (p ^ r * p ^ K))
          (by rw [Int.mul_comm, Int.ediv_mul_cancel hy])
      _ = _ := Int.mul_emod_mul_of_pos _ _ (Int.pow_pos hp)
  rw [Int.dvd_iff_emod_eq_zero, ← Int.emod_eq_emod_iff_emod_sub_eq_zero]
  constructor
  · intro h
    rw [hx', hy', h]
  · intro h
    have h' := congrArg (fun z : Int => z / p ^ r) h
    simpa only [normalized_chart_from_phase p x r K hp hx,
      normalized_chart_from_phase p y r K hp hy] using h'

end CRAM.PrimeObservable

#print axioms CRAM.PrimeObservable.center_background_div
#print axioms CRAM.PrimeObservable.center_background_reduced
#print axioms CRAM.PrimeObservable.normalized_chart_from_phase
#print axioms CRAM.PrimeObservable.normalized_chart_alias_iff
