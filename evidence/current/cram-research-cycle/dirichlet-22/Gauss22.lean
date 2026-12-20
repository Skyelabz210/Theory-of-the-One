import Route22
import Mathlib.RingTheory.RootsOfUnity.PrimitiveRoots
import Mathlib.Tactic.NormNum.LegendreSymbol
import Mathlib.Tactic.IntervalCases
import Mathlib.Tactic.Ring

namespace KElimination.Dirichlet22

instance : Fact (Nat.Prime 11) := ⟨by decide⟩

theorem chi_eq_legendre (x : ℤ) : chi x = legendreSym 11 x := by
  rw [legendreSym.mod 11 x]
  unfold chi
  have hlo := Int.emod_nonneg x (by decide : (11:ℤ) ≠ 0)
  have hhi := Int.emod_lt_of_pos x (by decide : (0:ℤ) < 11)
  generalize x % 11 = a at *
  interval_cases a <;> norm_num [weight, List.mem_cons]

theorem primitive_mul (a b : ℤ) : chi (a*b) = chi a * chi b := by
  simp only [chi_eq_legendre, legendreSym.mul]

theorem induced_mul (a b : ℤ) : induced (a*b) = induced a * induced b := by
  unfold induced
  rw [primitive_mul,Int.mul_emod a b 2]
  have ha : a%2=0 ∨ a%2=1 := by omega
  have hb : b%2=0 ∨ b%2=1 := by omega
  rcases ha with h|h <;> rcases hb with k|k <;> simp [h,k]

theorem delete_even_terms (n : ℤ) :
    induced n = chi n - (if n % 2 = 0 then chi 2 * chi (n/2) else 0) := by
  by_cases h : n % 2 = 0
  · have hn : 2*(n/2) = n := by omega
    rw [induced,if_pos h,if_pos h,← primitive_mul,hn,sub_self]
  · simp [induced,h]

theorem odd_characters (n : ℤ) : chi (-n) = -chi n ∧ induced (-n) = -induced n := by
  have hc : chi (-1) = -1 := by decide
  have hi : induced (-1) = -1 := by decide
  rw [show -n = -1*n by ring,primitive_mul,induced_mul,hc,hi]
  simp

section
variable {R : Type*} [CommRing R]

/-- Positive exponential convention: the a-th coefficient multiplies z^a. -/
def packet (w : ℤ → ℤ) (z : R) : ℕ → R
  | 0 => 0
  | n+1 => packet w z n + (w n : R)*z^n

theorem packet_eq_sum (w : ℤ → ℤ) (z : R) (q : ℕ) :
    packet w z q = ∑ a ∈ Finset.range q, (w a : R)*z^a := by
  induction q with
  | zero => simp [packet]
  | succ q ih => rw [packet,Finset.sum_range_succ,ih]

def phi11 (z : R) : R := 1 + z + z^2 + z^3 + z^4 + z^5 + z^6 + z^7 + z^8 + z^9 + z^10

private theorem packet11 (z : R) : packet chi z 11 = z - z^2 + z^3 + z^4 + z^5 - z^6 - z^7 - z^8 + z^9 - z^10 := by
  norm_num [packet,chi,weight,List.mem_cons]
  ring

private theorem packet22 (z : R) : packet induced z 22 = z + z^3 + z^5 - z^7 + z^9 - z^13 + z^15 - z^17 - z^19 - z^21 := by
  norm_num [packet,induced,chi,weight,List.mem_cons]
  ring

/-- Exact polynomial division certificate, valid before choosing a root. -/
theorem gauss_square_certificate (z : R) : packet chi z 11 ^ 2 + 11 =
    phi11 z * (11 - 11*z + z^2 - 3*z^3 + 5*z^4 - 3*z^5 + z^6 - 3*z^7 + 5*z^8 - 3*z^9 + z^10) := by rw [packet11]; unfold phi11; ring

theorem induction_certificate (z : R) : packet induced z 22 - packet chi (z^2) 11 =
    phi11 (-z) * (z + 2*z^4 + 2*z^5 - 2*z^7 - 2*z^8 - z^11) := by rw [packet22,packet11]; unfold phi11; ring
theorem even_frequency_certificate (z : R) : packet induced z 22 - packet chi z 11 =
    phi11 z * (z^2 - z^3 - z^4 + z^5 + z^6 - z^7 + z^8 - z^9 + z^10 - z^11) := by rw [packet22,packet11]; unfold phi11; ring
end

section
variable {K : Type*} [Field K]

private theorem phi11_zero {z : K} (hz : IsPrimitiveRoot z 11) : phi11 z = 0 := by
  have hh : (z-1)*phi11 z = 0 := calc
    _ = z^11-1 := by unfold phi11; ring
    _ = 0 := by rw [hz.pow_eq_one,sub_self]
  exact (mul_eq_zero.mp hh).resolve_left (sub_ne_zero.mpr (hz.ne_one (by decide)))

theorem gauss11_squared {z : K} (hz : IsPrimitiveRoot z 11) :
    packet chi z 11 ^ 2 = -11 := by
  have h := gauss_square_certificate z
  rw [phi11_zero hz,zero_mul] at h
  exact eq_neg_of_add_eq_zero_left h

theorem gauss22_induced {t : K} (ht : IsPrimitiveRoot t 22) :
    packet induced t 22 = packet chi (t^2) 11 ∧ packet induced t 22 ^ 2 = -11 := by
  have hz : IsPrimitiveRoot (t^2) 11 := ht.pow (by decide) (by decide)
  have hh : IsPrimitiveRoot (t^11) 2 := ht.pow (by decide) (by decide)
  have hne : t+1 ≠ 0 := by
    intro h
    have hm : t = -1 := eq_neg_of_add_eq_zero_left h
    exact (ht.pow_ne_one_of_pos_of_lt (l:=2) (by decide) (by decide)) (by rw [hm]; ring)
  have hprod : (t+1)*phi11 (-t) = 0 := calc
    _ = t^11+1 := by unfold phi11; ring
    _ = 0 := by rw [hh.eq_neg_one_of_two_right,neg_add_cancel]
  have h := induction_certificate t
  rw [(mul_eq_zero.mp hprod).resolve_left hne,zero_mul] at h
  exact ⟨sub_eq_zero.mp h, (sub_eq_zero.mp h) ▸ gauss11_squared hz⟩
/-- At the even frequency two, the induced packet survives. The result
uses the same order-eleven root as the primitive packet at frequency one. -/
theorem even_frequency {t : K} (ht : IsPrimitiveRoot t 22) :
    packet induced (t^2) 22 = packet chi (t^2) 11 ∧ induced 2 = 0 := by
  have hz : IsPrimitiveRoot (t^2) 11 := ht.pow (by decide) (by decide)
  have h := even_frequency_certificate (t^2)
  rw [phi11_zero hz,zero_mul] at h
  exact ⟨sub_eq_zero.mp h,by decide⟩

end
end KElimination.Dirichlet22
