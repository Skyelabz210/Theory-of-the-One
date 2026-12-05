import Std

namespace CRAM.Fluid.Reciprocal

def polyRecip (b d : Int) : Nat → Int
  | 0 => 1
  | k + 1 => b * polyRecip b d k + (-d) ^ (k + 1)

theorem polyRecip_identity (b d : Int) (m : Nat) :
    (b + d) * polyRecip b d m = b ^ (m + 1) - (-d) ^ (m + 1) := by
  induction m with
  | zero => simp [polyRecip, Int.pow_succ] <;> omega
  | succ m ih =>
    change (b + d) * (b * polyRecip b d m + (-d) ^ (m + 1)) =
      b ^ ((m + 1) + 1) - (-d) ^ ((m + 1) + 1)
    calc
      _ = b * ((b + d) * polyRecip b d m) + (b + d) * (-d) ^ (m + 1) := by
        rw [Int.mul_add]
        congr 1
        ac_rfl
      _ = b * (b ^ (m + 1) - (-d) ^ (m + 1)) + (b + d) * (-d) ^ (m + 1) := by rw [ih]
      _ = _ := by
        rw [Int.pow_succ b (m + 1), Int.pow_succ (-d) (m + 1)]
        grind

theorem kelim_parking_readout (n D inv p : Int)
    (hinv : (D * inv) % p = 1 % p) :
    ((n - n % D) * inv) % p = (n / D) % p := by
  have hdiv : n - n % D = D * (n / D) := by
    have h := Int.mul_ediv_add_emod n D
    omega
  calc
    _ = ((n / D) * (D * inv)) % p := by rw [hdiv]; congr 1 <;> ac_rfl
    _ = (((n / D) % p) * ((D * inv) % p)) % p := Int.mul_emod _ _ _
    _ = (((n / D) % p) * (1 % p)) % p := by rw [hinv]
    _ = ((n / D) * 1) % p := (Int.mul_emod _ _ _).symm
    _ = _ := by simp

theorem kelim_lane_parking_readout (n D inv p : Int)
    (hinv : (D * inv) % p = 1 % p) :
    ((n % p - n % D) * inv) % p = (n / D) % p := by
  have hsub : (n % p - n % D) % p = (n - n % D) % p := by
    calc
      _ = (n % p % p - n % D % p) % p := Int.sub_emod _ _ _
      _ = (n % p - n % D % p) % p := by rw [Int.emod_emod]
      _ = _ := (Int.sub_emod _ _ _).symm
  calc
    _ = (((n % p - n % D) % p) * (inv % p)) % p := Int.mul_emod _ _ _
    _ = (((n - n % D) % p) * (inv % p)) % p := by rw [hsub]
    _ = ((n - n % D) * inv) % p := (Int.mul_emod _ _ _).symm
    _ = _ := kelim_parking_readout n D inv p hinv

theorem reciprocal_error_numerator (b d a : Int) (m : Nat) :
    (b + d) * (a * polyRecip b d m) - a * b ^ (m + 1) =
      -(a * (-d) ^ (m + 1)) := by
  calc
    _ = a * ((b + d) * polyRecip b d m) - a * b ^ (m + 1) := by
      congr 1 <;> ac_rfl
    _ = _ := by rw [polyRecip_identity]; grind

theorem half_up_rounding_error (n D : Int) (hD : 0 < D) :
    -(D : Int) ≤ 2 * (D * ((n + D / 2) / D) - n) ∧
    2 * (D * ((n + D / 2) / D) - n) ≤ D := by
  have h := Int.mul_ediv_add_emod (n + D / 2) D
  have hn := Int.emod_nonneg (n + D / 2) (by omega : D ≠ 0)
  have ht := Int.emod_lt_of_pos (n + D / 2) hD
  omega

end CRAM.Fluid.Reciprocal
#print axioms CRAM.Fluid.Reciprocal.polyRecip_identity
#print axioms CRAM.Fluid.Reciprocal.kelim_parking_readout
#print axioms CRAM.Fluid.Reciprocal.kelim_lane_parking_readout
#print axioms CRAM.Fluid.Reciprocal.reciprocal_error_numerator
#print axioms CRAM.Fluid.Reciprocal.half_up_rounding_error
