import MockThetaShadow

/-! Coefficients of the zero Fourier-degree class, in the integer-scaled variable. -/
namespace MockThetaAnalytic.HM02

open KElimination.MockThetaShadow

theorem sign_mul (a b : Nat) : shadowSign (a*b) = shadowSign a * shadowSign b := by
  have table : ∀ i j : Fin 6, shadowSign (i.val*j.val) = shadowSign i.val * shadowSign j.val := by
    decide
  simpa only [shadowSign, Nat.mul_mod a b 6, Nat.mod_mod] using
    table ⟨a%6, Nat.mod_lt _ (by decide)⟩ ⟨b%6, Nat.mod_lt _ (by decide)⟩

theorem weight_mul (t n : Nat) : shadowWeight (t*n) = shadowWeight t * shadowWeight n := by
  simp only [shadowWeight, sign_mul, Int.natCast_mul]
  ac_rfl

def projectCoeff (d k : Nat) : Int := if d ∣ k then shadowCoeff k else 0

def dilateCoeff (t k : Nat) : Int := if t*t ∣ k then shadowCoeff (k/(t*t)) else 0

/-- A complete, periodic decision procedure for a proposed root stride. -/
theorem selection_of_table (d t : Nat) (hd : 0 < d) (htd : t ∣ d)
    (table : ∀ r : Fin d, (r.val*r.val)%d = 0 ↔ t ∣ r.val) (n : Nat) :
    d ∣ n*n ↔ t ∣ n := by
  rw [Nat.dvd_iff_mod_eq_zero, Nat.mul_mod]
  exact (table ⟨n%d, Nat.mod_lt _ hd⟩).trans (Nat.dvd_mod_iff htd)

theorem five_selections (n : Nat) :
    (11 ∣ n*n ↔ 11 ∣ n) ∧ (13 ∣ n*n ↔ 13 ∣ n) ∧ (121 ∣ n*n ↔ 11 ∣ n) ∧
    (1331 ∣ n*n ↔ 121 ∣ n) ∧ (143 ∣ n*n ↔ 143 ∣ n) := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;> apply selection_of_table <;> decide +kernel

private theorem coeff_scaled_square (d t j : Nat) (ht : 0 < t)
    (sel : ∀ n, d ∣ n*n ↔ t ∣ n) :
    shadowCoeff ((t*t)*j) = shadowWeight t * shadowCoeff j := by
  by_cases hj : ∃ m : Nat, j = m*m
  · obtain ⟨m, rfl⟩ := hj
    rw [show (t*t)*(m*m) = (t*m)*(t*m) by ac_rfl, shadowCoeff_square, shadowCoeff_square, weight_mul]
  · have hj0 : shadowCoeff j = 0 := by
      apply Classical.byContradiction
      intro h
      obtain ⟨m, hm, _⟩ := (shadowCoeff_ne_zero_iff j).mp h
      exact hj ⟨m, hm⟩
    rw [hj0, Int.mul_zero]
    apply Classical.byContradiction
    intro h
    obtain ⟨n, hn, _⟩ := (shadowCoeff_ne_zero_iff _).mp h
    have hdiv : d ∣ n*n := Nat.dvd_trans ((sel t).mpr (Nat.dvd_refl t)) ⟨j, hn.symm⟩
    obtain ⟨m, rfl⟩ := (sel n).mp hdiv
    exact hj ⟨m, Nat.eq_of_mul_eq_mul_left (Nat.mul_pos ht ht)
      (hn.trans (by ac_rfl))⟩

/-- Equality at every Fourier degree once the square-divisibility criterion holds. -/
theorem coeff_of_selection (d t k : Nat) (ht : 0 < t)
    (sel : ∀ n, d ∣ n*n ↔ t ∣ n) :
    projectCoeff d k = shadowWeight t * dilateCoeff t k := by
  by_cases hk : t*t ∣ k
  · obtain ⟨j, rfl⟩ := hk
    have hd' := Nat.dvd_trans ((sel t).mpr (Nat.dvd_refl t)) (Nat.dvd_mul_right (t*t) j)
    simp only [projectCoeff, dilateCoeff, if_pos hd', if_pos (Nat.dvd_mul_right (t*t) j),
      Nat.mul_div_cancel_left j (Nat.mul_pos ht ht)]
    exact coeff_scaled_square d t j ht sel
  · simp only [dilateCoeff, if_neg hk, Int.mul_zero, projectCoeff]
    split <;> rename_i hdk
    · apply Classical.byContradiction
      intro h
      obtain ⟨n, rfl, _⟩ := (shadowCoeff_ne_zero_iff _).mp h
      obtain ⟨m, rfl⟩ := (sel n).mp hdk
      exact hk ⟨m*m, by ac_rfl⟩
    · rfl

/-- GCD of d and the square roots of zero among the first k residues. -/
private def rootGcd (d : Nat) : Nat → Nat
  | 0 => d
  | k+1 => if d ∣ k*k then (rootGcd d k).gcd k else rootGcd d k

private theorem rootGcd_square (d k : Nat) : d ∣ (rootGcd d k)^2 := by
  induction k with
  | zero => simpa [rootGcd, Nat.pow_succ] using Nat.dvd_mul_right d d
  | succ k ih =>
    simp only [rootGcd]
    split <;> rename_i hk
    · rw [← Nat.pow_gcd_pow]
      exact Nat.dvd_gcd ih (by simpa [Nat.pow_succ] using hk)
    · exact ih

private theorem rootGcd_dvd (d k : Nat) :
    rootGcd d k ∣ d ∧ ∀ r < k, d ∣ r*r → rootGcd d k ∣ r := by
  induction k with
  | zero => exact ⟨Nat.dvd_refl _, by omega⟩
  | succ k ih =>
    simp only [rootGcd]
    split <;> rename_i hk
    · have h := Nat.gcd_dvd_left (rootGcd d k) k
      refine ⟨Nat.dvd_trans h ih.1, ?_⟩
      intro r hr hs
      by_cases he : r = k
      · subst r; exact Nat.gcd_dvd_right _ _
      · exact Nat.dvd_trans h (ih.2 r (by omega) hs)
    · refine ⟨ih.1, ?_⟩
      intro r hr hs
      have hne : r ≠ k := fun h => hk (h ▸ hs)
      exact ih.2 r (by omega) hs

/-- The least positive root stride, computed without a factorization library. -/
def rootStride (d : Nat) : Nat := rootGcd d d

theorem rootStride_pos {d : Nat} (hd : 0 < d) : 0 < rootStride d :=
  Nat.pos_of_dvd_of_pos (rootGcd_dvd d d).1 hd

theorem square_selection (d n : Nat) (hd : 0 < d) : d ∣ n*n ↔ rootStride d ∣ n := by
  constructor
  · intro h
    apply (Nat.dvd_mod_iff (rootGcd_dvd d d).1).mp
    apply (rootGcd_dvd d d).2 _ (Nat.mod_lt n hd)
    exact Nat.dvd_of_mod_eq_zero ((Nat.mul_mod n n d).symm.trans (Nat.mod_eq_zero_of_dvd h))
  · intro h
    exact Nat.dvd_trans (by simpa [rootStride, Nat.pow_succ] using rootGcd_square d d)
      (Nat.mul_dvd_mul h h)

theorem projected_coeff (d k : Nat) (hd : 0 < d) :
    projectCoeff d k = shadowWeight (rootStride d) * dilateCoeff (rootStride d) k :=
  coeff_of_selection d _ k (rootStride_pos hd) (fun n => square_selection d n hd)

theorem stride_unique (d t : Nat) (hd : 0 < d) (sel : ∀ n, d ∣ n*n ↔ t ∣ n) :
    rootStride d = t :=
  Nat.dvd_antisymm ((square_selection _ _ hd).mp ((sel t).mpr (Nat.dvd_refl _)))
    ((sel _).mp ((square_selection _ _ hd).mpr (Nat.dvd_refl _)))

/-- The usual divisor definition of a prime, using only Lean core arithmetic. -/
def IsPrime (p : Nat) : Prop := 1 < p ∧ ∀ q, q ∣ p → q = 1 ∨ q = p

private theorem prime_square {p n : Nat} (hp : IsPrime p) : p ∣ n*n ↔ p ∣ n := by
  constructor
  · intro h
    rcases hp.2 _ (Nat.gcd_dvd_left p n) with hc | he
    · exact Nat.Coprime.dvd_of_dvd_mul_left hc h
    · exact he ▸ Nat.gcd_dvd_right p n
  · exact fun h => Nat.dvd_trans h (Nat.dvd_mul_right n n)

/-- Removing two powers of a prime from the degree removes one from the root. -/
theorem prime_power_selection {p : Nat} (hp : IsPrime p) :
    ∀ e n : Nat, p^e ∣ n*n ↔ p^((e+1)/2) ∣ n
  | 0, n => by simp
  | 1, n => by simpa using prime_square (n := n) hp
  | e+2, n => by
    have pp : 0 < p := Nat.lt_trans Nat.zero_lt_one hp.1
    have strip : p^(e+2) = (p*p)*p^e := by rw [Nat.pow_add]; simp [Nat.pow_succ, Nat.mul_comm]
    have stridePow : p^((e+2+1)/2) = p*p^((e+1)/2) := by
      rw [show (e+2+1)/2 = (e+1)/2 + 1 by omega, Nat.pow_add_one']
    rw [strip, stridePow]
    by_cases hn : p ∣ n
    · obtain ⟨m, rfl⟩ := hn
      rw [show (p*m)*(p*m) = p*p*(m*m) by ac_rfl, Nat.mul_dvd_mul_iff_left (Nat.mul_pos pp pp),
        Nat.mul_dvd_mul_iff_left pp, prime_power_selection hp e m]
    · constructor
      · intro h
        exact False.elim (hn ((prime_square hp).mp (Nat.dvd_trans
          (Nat.dvd_trans (Nat.dvd_mul_right p p) (Nat.dvd_mul_right _ _)) h)))
      · intro h
        exact False.elim (hn (Nat.dvd_trans (Nat.dvd_mul_right _ _) h))

private theorem product_dvd {a b n : Nat} (hc : a.Coprime b) : a*b ∣ n ↔ a ∣ n ∧ b ∣ n :=
  ⟨fun h => ⟨Nat.dvd_trans (Nat.dvd_mul_right _ _) h, Nat.dvd_trans (Nat.dvd_mul_left _ _) h⟩,
    fun h => hc.mul_dvd_of_dvd_of_dvd h.1 h.2⟩

/-- A list of distinct prime powers represents d and its ceiling-exponent product t. -/
inductive Factorization : Nat → Nat → Prop
  | one : Factorization 1 1
  | cons {p e d t : Nat} (prime : IsPrime p) (exp_pos : 0 < e) (coprime : p.Coprime d)
      (tail : Factorization d t) : Factorization (p^e*d) (p^((e+1)/2)*t)

private theorem prime_divisor (d : Nat) (hd : 1 < d) : ∃ p, IsPrime p ∧ p ∣ d := by
  induction d using Nat.strongRecOn with
  | ind d ih =>
    by_cases hp : IsPrime d
    · exact ⟨d, hp, Nat.dvd_refl _⟩
    · have hq : ∃ q, q ∣ d ∧ q ≠ 1 ∧ q ≠ d := by
        apply Classical.byContradiction
        intro hn
        exact hp ⟨hd, fun q h => Classical.or_iff_not_imp_left.mpr
          (fun h1 => Classical.byContradiction (fun h2 => hn ⟨q, h, h1, h2⟩))⟩
      obtain ⟨q, hqd, hq1, hne⟩ := hq
      have hd0 : 0 < d := by omega
      have := Nat.pos_of_dvd_of_pos hqd hd0
      have := Nat.le_of_dvd hd0 hqd
      obtain ⟨p, hp, hpq⟩ := ih q (by omega) (by omega)
      exact ⟨p, hp, Nat.dvd_trans hpq hqd⟩

private theorem strip_prime (p d : Nat) (hp : 1 < p) (hd : 0 < d) :
    ∃ e c, d = p^e*c ∧ ¬p ∣ c := by
  induction d using Nat.strongRecOn with
  | ind d ih =>
    by_cases h : p ∣ d
    · obtain ⟨k, rfl⟩ := h
      have hk : 0 < k := Nat.pos_of_dvd_of_pos (Nat.dvd_mul_left _ _) hd
      have hlt : k < p*k := by simpa using Nat.mul_lt_mul_of_pos_right hp hk
      obtain ⟨e,c,he,hc⟩ := ih k hlt hk
      exact ⟨e+1, c, by rw [he, Nat.pow_add_one', Nat.mul_assoc], hc⟩
    · exact ⟨0, d, by simp, h⟩

theorem factorization_exists (d : Nat) (hd : 0 < d) : ∃ t, Factorization d t := by
  induction d using Nat.strongRecOn with
  | ind d ih =>
    by_cases hd1 : d = 1
    · subst d; exact ⟨1, .one⟩
    obtain ⟨p, hp, hpd⟩ := prime_divisor d (by omega)
    obtain ⟨e,c,he,hc⟩ := strip_prime p d hp.1 hd
    have he0 : e ≠ 0 := by rintro rfl; simp at he; exact hc (he ▸ hpd)
    have hc0 := Nat.pos_of_dvd_of_pos (he ▸ Nat.dvd_mul_left c (p^e) : c ∣ d) hd
    have hlt : c < d := by rw [he]; simpa using Nat.mul_lt_mul_of_pos_right (Nat.one_lt_pow he0 hp.1) hc0
    obtain ⟨t, ht⟩ := ih c hlt hc0
    have hco : p.Coprime c := by
      rcases hp.2 _ (Nat.gcd_dvd_left p c) with h | h
      · exact h
      · exact False.elim (hc (h ▸ Nat.gcd_dvd_right p c))
    rw [he]
    exact ⟨_, .cons hp (Nat.pos_of_ne_zero he0) hco ht⟩

theorem Factorization.selection {d t : Nat} (f : Factorization d t) (n : Nat) :
    d ∣ n*n ↔ t ∣ n := by
  induction f generalizing n with
  | one => simp
  | @cons p e d t hp he hc tail ih =>
    have ht : t ∣ d := (ih d).mp (Nat.dvd_mul_right _ _)
    have hc₁ : (p^e).Coprime d := Nat.gcd_pow_left_of_gcd_eq_one hc
    have hc₂ : (p^((e+1)/2)).Coprime t :=
      Nat.Coprime.coprime_dvd_right ht (Nat.gcd_pow_left_of_gcd_eq_one hc)
    rw [product_dvd hc₁, product_dvd hc₂, prime_power_selection hp, ih n]

theorem factorization_stride {d t : Nat} (hd : 0 < d) (f : Factorization d t) : rootStride d = t :=
  stride_unique d t hd f.selection

theorem five_streams (k : Nat) :
    projectCoeff 11 k = -11 * dilateCoeff 11 k ∧
    projectCoeff 13 k = 13 * dilateCoeff 13 k ∧
    projectCoeff 121 k = -11 * dilateCoeff 11 k ∧
    projectCoeff 1331 k = 121 * dilateCoeff 121 k ∧
    projectCoeff 143 k = -143 * dilateCoeff 143 k :=
  ⟨coeff_of_selection 11 11 k (by decide) (fun n => (five_selections n).1),
   coeff_of_selection 13 13 k (by decide) (fun n => (five_selections n).2.1),
   coeff_of_selection 121 11 k (by decide) (fun n => (five_selections n).2.2.1),
   coeff_of_selection 1331 121 k (by decide) (fun n => (five_selections n).2.2.2.1),
   coeff_of_selection 143 143 k (by decide) (fun n => (five_selections n).2.2.2.2)⟩

theorem same_stream (k : Nat) : projectCoeff 11 k = projectCoeff 121 k :=
  (five_streams k).1.trans (five_streams k).2.2.1.symm

theorem different_stream : projectCoeff 11 121 = -11 ∧ projectCoeff 1331 121 = 0 := by
  change (if 11 ∣ 121 then shadowCoeff (11*11) else 0) = -11 ∧ _
  rw [shadowCoeff_square]
  decide

def projectHolCoeff (d : Int) (k : Int) : Int :=
  if d ∣ k then holomorphicCoeff k else 0

/-- At each negative square frequency, the correction sign after reindexing.
The erfc argument and exponential depend on m²y and m²z respectively. -/
theorem correction_sign (d n : Nat) (hd : 0 < d) :
    (if d ∣ n*n then shadowSign n else 0) =
    (if rootStride d ∣ n then shadowSign (rootStride d) * shadowSign (n / rootStride d) else 0) := by
  simp only [square_selection d n hd]
  split <;> rename_i h
  · obtain ⟨m, rfl⟩ := h
    rw [Nat.mul_div_cancel_left _ (rootStride_pos hd), sign_mul]
  · rfl

def kernelHolCoeff (d t : Nat) (k : Int) : Int :=
  let a : Int := (t*t : Nat)
  projectHolCoeff d k - shadowSign t * (if a ∣ k then holomorphicCoeff (k/a) else 0)

theorem identity_kernel (k : Int) : kernelHolCoeff 1 1 k = 0 := by
  simp [kernelHolCoeff, projectHolCoeff, shadowSign]

theorem ramified_kernel {d : Nat} (hd : 0 < d) (h : 2 ∣ d ∨ 3 ∣ d) (k : Int) :
    kernelHolCoeff d (rootStride d) k = 0 := by
  let t := rootStride d
  have hs := (square_selection d t hd).mpr (Nat.dvd_refl _)
  have hroot : 2 ∣ t ∨ 3 ∣ t := by
    rcases h with h2 | h3
    · exact Or.inl (selection_of_table 2 2 (by decide) (by decide) (by decide) t |>.mp
        (Nat.dvd_trans h2 hs))
    · exact Or.inr (selection_of_table 3 3 (by decide) (by decide) (by decide) t |>.mp
        (Nat.dvd_trans h3 hs))
  have hsign : shadowSign t = 0 := by
    unfold shadowSign
    have h1 : t % 6 ≠ 1 := by omega
    have h5 : t % 6 ≠ 5 := by omega
    simp [h1, h5]
  change projectHolCoeff d k - shadowSign t * _ = _
  simp only [hsign, Int.zero_mul, Int.sub_zero, projectHolCoeff]
  split <;> rename_i hdk
  · apply holomorphicCoeff_off_lattice
    right
    rcases h with h2 | h3
    · have h2' : (2 : Int) ∣ k := Int.dvd_trans (Int.ofNat_dvd.mpr h2) hdk
      omega
    · have h3' : (3 : Int) ∣ k := Int.dvd_trans (Int.ofNat_dvd.mpr h3) hdk
      omega
  · rfl

theorem kernel_pole (d t : Nat) (ht : 1 < t) :
    kernelHolCoeff d t (-((t*t : Nat) : Int)) = -shadowSign t := by
  let a : Int := (t*t : Nat)
  have ht' : 1 < t*t := Nat.lt_of_lt_of_le ht (Nat.le_mul_self t)
  have ha : 1 < a := by dsimp [a]; omega
  have hz : (holomorphicCoeff (-a) : Int) = 0 := holomorphicCoeff_off_lattice _ (Or.inl (by omega))
  have hq : -a / a = -1 := by
    rw [show -a = (-1)*a by simp, Int.mul_ediv_cancel _ (by omega)]
  have h0 : (holomorphicCoeff (-1) : Int) = 1 := by decide
  change (if (d : Int) ∣ -a then holomorphicCoeff (-a) else 0) -
    shadowSign t * (if a ∣ -a then holomorphicCoeff (-a / a) else 0) = _
  simp [hz, hq, h0]

theorem five_kernel_poles :
    kernelHolCoeff 11 11 (-121) = 1 ∧ kernelHolCoeff 13 13 (-169) = -1 ∧
    kernelHolCoeff 121 11 (-121) = 1 ∧ kernelHolCoeff 1331 121 (-14641) = -1 ∧
    kernelHolCoeff 143 143 (-20449) = 1 :=
  ⟨kernel_pole 11 11 (by decide), kernel_pole 13 13 (by decide), kernel_pole 121 11 (by decide),
   kernel_pole 1331 121 (by decide), kernel_pole 143 143 (by decide)⟩

theorem matched_first (k : Int) (hk : k < 143) :
    projectHolCoeff 11 k = 0 ∧ projectHolCoeff 13 k = 0 := by
  constructor <;> unfold projectHolCoeff <;> split
  all_goals first | rfl | apply holomorphicCoeff_off_lattice; omega

theorem matched_value : projectHolCoeff 11 143 = -5 ∧ projectHolCoeff 13 143 = -5 := by
  decide +kernel

theorem shadow143_first (k : Nat) (hk : k < 20449) : projectCoeff 143 k = 0 := by
  rw [(five_streams k).2.2.2.2]
  simp only [dilateCoeff]
  by_cases h : k = 0
  · subst k; decide
  · rw [if_neg (fun hd => by have := Nat.le_of_dvd (Nat.pos_of_ne_zero h) hd; omega)]
    rfl

theorem shadow143_value : projectCoeff 143 20449 = -143 := by
  change (if 143 ∣ 20449 then shadowCoeff (143*143) else 0) = -143
  rw [shadowCoeff_square]
  decide

#print axioms MockThetaAnalytic.HM02.correction_sign
#print axioms MockThetaAnalytic.HM02.identity_kernel
#print axioms MockThetaAnalytic.HM02.ramified_kernel
#print axioms MockThetaAnalytic.HM02.kernel_pole
#print axioms MockThetaAnalytic.HM02.five_kernel_poles
#print axioms MockThetaAnalytic.HM02.matched_first
#print axioms MockThetaAnalytic.HM02.matched_value
#print axioms MockThetaAnalytic.HM02.shadow143_first
#print axioms MockThetaAnalytic.HM02.shadow143_value
#print axioms MockThetaAnalytic.HM02.prime_power_selection
#print axioms MockThetaAnalytic.HM02.factorization_exists
#print axioms MockThetaAnalytic.HM02.factorization_stride
#print axioms MockThetaAnalytic.HM02.square_selection
#print axioms MockThetaAnalytic.HM02.projected_coeff
#print axioms MockThetaAnalytic.HM02.stride_unique
#print axioms MockThetaAnalytic.HM02.sign_mul
#print axioms MockThetaAnalytic.HM02.weight_mul
#print axioms MockThetaAnalytic.HM02.five_selections
#print axioms MockThetaAnalytic.HM02.coeff_of_selection
#print axioms MockThetaAnalytic.HM02.five_streams
#print axioms MockThetaAnalytic.HM02.same_stream
#print axioms MockThetaAnalytic.HM02.different_stream
#print axioms MockThetaAnalytic.HM02.selection_of_table
#print axioms MockThetaAnalytic.HM02.rootStride_pos
#print axioms MockThetaAnalytic.HM02.Factorization.selection

end MockThetaAnalytic.HM02
