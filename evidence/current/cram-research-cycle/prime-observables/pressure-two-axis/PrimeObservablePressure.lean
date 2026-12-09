import Std
namespace CRAM.PrimeObservable

theorem pressure_numerator_split (r j b u v : Int) :
    (((r + u - b) * (r + u) - 3 * (j + v) * (r + u) + 3 * (j + v)^2) * r
      - ((r - b) * r - 3 * j * r + 3 * j^2) * (r + u))
    = u * (r^2 - 3*j^2 + r*u) + 3 * (r + u) * v * (2*j-r+v)
      - 3*u*v*(2*j+v) := by
  grind

/-- A certificate of exact oscillation order, with no definition of v_p(0). -/
theorem pressure_split_sharp (s t : Int) (A B C : Int → Int → Int)
    (hA : ∀ x y, s ∣ A x y) (hB : ∀ x y, s ∣ B x y) (hC : ∀ x y, s ∣ C x y)
    (attain :
      (∃ x, ¬ t ∣ A x 0 ∧ B x 0 = 0 ∧ C x 0 = 0) ∨
      (∃ y, ¬ t ∣ B 0 y ∧ A 0 y = 0 ∧ C 0 y = 0) ∨
      (∃ x y, ¬ t ∣ C x y ∧ t ∣ A x y ∧ t ∣ B x y)) :
    (∀ x y, s ∣ A x y + B x y + C x y) ∧
      ∃ x y, ¬ t ∣ A x y + B x y + C x y := by
  refine ⟨fun x y => Int.dvd_add (Int.dvd_add (hA x y) (hB x y)) (hC x y), ?_⟩
  rcases attain with ⟨x, hx, hb, hc⟩ | ⟨y, hy, ha, hc⟩ | ⟨x,y,hxy,ha,hb⟩
  · exact ⟨x, 0, by simpa [hb, hc] using hx⟩
  · exact ⟨0, y, by simpa [ha, hc] using hy⟩
  · refine ⟨x, y, fun h => hxy ?_⟩
    have hs := Int.dvd_sub h (Int.dvd_add ha hb)
    have heq : A x y + B x y + C x y - (A x y + B x y) = C x y := by omega
    simpa only [heq] using hs

/-- If just one coefficient survives the first digit, the unit step attains it.
The factored valuation powers are supplied separately by the source contract. -/
theorem normalized_unequal_attains (p A U : Int)
    (h : (A % p = 0 ∧ U % p ≠ 0) ∨ (A % p ≠ 0 ∧ U % p = 0)) :
    (1 * (A + U * 1)) % p ≠ 0 := by
  rw [Int.one_mul, Int.mul_one, Int.add_emod]
  rcases h with ⟨hA, hU⟩ | ⟨hA, hU⟩
  · simpa [hA] using hU
  · simpa [hU] using hA

/-- The dyadic bonus can lower a monotonicity comparison by at most one. -/
def pressureMu (dyadic : Bool) (s w : Int) : Int :=
  min s w + if dyadic = true ∧ s = w then 1 else 0

theorem pressureMu_almost_monotone (d : Bool) (e t w : Int) (h : e ≤ t) :
    pressureMu d e w ≤ pressureMu d t w + 1 := by
  simp only [pressureMu]
  split <;> split <;> omega

theorem pressureMu_before_tie (d : Bool) (r e w : Int) (hre : r < e) (hwr : w ≤ r) :
    pressureMu d e w ≤ pressureMu d r w := by
  simp only [pressureMu]
  split <;> split <;> omega

/-- Algebraic comparison after supplying the two elementary valuation inputs:
if E outranks 2J then the latter has density valuation, and cancellation in E
does not also raise the density-axis candidate above its source width. -/
theorem pressure_mixed_redundant
    (d : Bool) (r t e a w v2 A : Int)
    (ha : r < a) (hv2 : v2 ≤ 1)
    (ht : t < e → t = r)
    (hA : t < e → A ≤ a) :
    min A (w + pressureMu d e w - v2 - r) ≤
      a+w+pressureMu d t w-v2-2*r := by
  by_cases h : e ≤ t
  · have hmono := pressureMu_almost_monotone d e t w h
    omega
  · have hte : t < e := by omega
    have htr := ht hte
    by_cases hwr : w ≤ r
    · have hmono := pressureMu_before_tie d r e w (by omega) hwr
      rw [htr]
      omega
    · have hw : r < w := by omega
      have hz : pressureMu d r w = r := by
        have hn : r ≠ w := by omega
        simp [pressureMu, Int.min_eq_left (by omega : r ≤ w), hn]
      rw [htr, hz]
      have hAa := hA hte
      omega

end CRAM.PrimeObservable

#print axioms CRAM.PrimeObservable.pressure_numerator_split
#print axioms CRAM.PrimeObservable.pressure_split_sharp

#print axioms CRAM.PrimeObservable.normalized_unequal_attains

#print axioms CRAM.PrimeObservable.pressureMu_almost_monotone
#print axioms CRAM.PrimeObservable.pressureMu_before_tie
#print axioms CRAM.PrimeObservable.pressure_mixed_redundant

