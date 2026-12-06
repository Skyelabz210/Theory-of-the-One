import Std

namespace CRAM.PrimeObservable

/-- The normalized dyadic tie always gains one bit, and the increment 2
attains exactly this bit. The hypotheses say both leading coefficients are units. -/
theorem dyadic_tie_sharp (a u : Int) (ha : a % 2 = 1) (hu : u % 2 = 1) :
    (∀ x : Int, (x * (a + u * x)) % 2 = 0) ∧
      (2 * (a + u * 2)) % 4 = 2 := by
  constructor
  · intro x
    rw [Int.mul_emod x (a + u * x), Int.add_emod a (u * x),
      Int.mul_emod u x, ha, hu, Int.one_mul]
    have h0 : 0 ≤ x % 2 := Int.emod_nonneg _ (by decide)
    have h2 : x % 2 < 2 := Int.emod_lt_of_pos _ (by decide)
    have hx : x % 2 = 0 ∨ x % 2 = 1 := by omega
    rcases hx with h | h <;> rw [h] <;> decide
  · have h : (a + u * 2) % 2 = 1 := by
      rw [Int.add_emod a (u * 2), Int.mul_emod u 2, ha, hu]
      decide
    have hh := Int.mul_emod_mul_of_pos (a + u * 2) 2 (by decide : (0:Int) < 2)
    simpa [h] using hh

/-- At an odd-modulus tie, one of the two unit increments 1 and -1
attains the unraised exponent; the modulus need not be prime. -/
theorem odd_tie_sharp (p a u : Int) (hp : 1 < p) (hodd : p % 2 = 1)
    (hu : u % p ≠ 0) :
    (a + u) % p ≠ 0 ∨ (a - u) % p ≠ 0 := by
  rcases Int.decEq ((a + u) % p) 0 with h₁ | h₁
  · exact Or.inl h₁
  · right
    intro h₂
    have hx : (2 * u) % p = 0 := by
      have h : (a + u) - (a - u) = 2 * u := by omega
      rw [← h, Int.sub_emod, h₁, h₂, Int.sub_self, Int.zero_emod]
    have hp0 : 0 < p := by omega
    have h0 : 0 ≤ u % p := Int.emod_nonneg _ (by omega)
    have hlt : u % p < p := Int.emod_lt_of_pos _ hp0
    have hd : (2 * (u % p)) % p = 0 := by
      rw [Int.mul_emod 2 (u % p), Int.emod_emod]
      rw [Int.mul_emod 2 u] at hx
      exact hx
    rcases Int.decLt (2 * (u % p)) p with hsmall | hsmall
    · have hrem : 0 ≤ 2 * (u % p) - p ∧ 2 * (u % p) - p < p := by omega
      have hr : (2 * (u % p)) % p = 2 * (u % p) - p := by
        calc
          _ = ((2 * (u % p) - p) + p) % p := by congr 1 <;> omega
          _ = (2 * (u % p) - p) % p := by simp
          _ = _ := Int.emod_eq_of_lt hrem.1 hrem.2
      rw [hr] at hd
      omega
    · rw [Int.emod_eq_of_lt (by omega) hsmall] at hd
      omega

end CRAM.PrimeObservable

#print axioms CRAM.PrimeObservable.dyadic_tie_sharp
#print axioms CRAM.PrimeObservable.odd_tie_sharp
