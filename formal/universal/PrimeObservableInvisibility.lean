import PrimeObservableCenter

namespace CRAM.PrimeObservable

/-- An aligned background is invisible to this normalized chart exactly when
    its normalized contribution is a multiple of the chart period. -/
theorem centered_background_invisible_iff
    (p b d : Int) (K r e : Nat) (hp : 0 < p) (hre : r ≤ e) (hd : p ^ r ∣ d) :
    ((b * p ^ e + d) / p ^ r) % p ^ K = (d / p ^ r) % p ^ K ↔
      p ^ K ∣ b * p ^ (e - r) := by
  rw [center_background_div p b d r e hp hre hd,
    Int.emod_eq_emod_iff_emod_sub_eq_zero, Int.dvd_iff_emod_eq_zero]
  rw [Int.add_comm (d / p ^ r), Int.add_sub_cancel]

/-- Exponent headroom suffices for invisibility, regardless of the public
    coefficient b. This is local to the declared integer chart. -/
theorem centered_background_invisible_at_depth
    (p b d : Int) (K r e : Nat) (hp : 0 < p) (hdepth : r + K ≤ e) (hd : p ^ r ∣ d) :
    ((b * p ^ e + d) / p ^ r) % p ^ K = (d / p ^ r) % p ^ K := by
  apply (centered_background_invisible_iff p b d K r e hp (by omega) hd).2
  have hk : e - r = K + (e - r - K) := by omega
  refine ⟨b * p ^ (e - r - K), ?_⟩
  calc
    _ = b * p ^ (K + (e - r - K)) := congrArg (fun n : Nat => b * p ^ n) hk
    _ = _ := by rw [Int.pow_add]; ac_rfl

end CRAM.PrimeObservable

#print axioms CRAM.PrimeObservable.centered_background_invisible_iff
#print axioms CRAM.PrimeObservable.centered_background_invisible_at_depth
