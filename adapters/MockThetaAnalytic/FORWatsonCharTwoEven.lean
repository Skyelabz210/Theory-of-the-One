import FORWatsonCharTwo

/-! The Watson difference in characteristic two at even half-periods.

Write `P_m = ∏_{j<m}(1+x^(2j+1))` (`watsonDen x 1 m`), `u_n = ∏_{i≤n}(1+x^(2i))` and
`U_k = ∑_{n<k} u_n x^(n+1)` (`uPartial k x`). Work in any commutative ring with `2 = 0` and
an element `x` with `x^(2k) = 1`; the universal case is `𝔽₂[X]/(X^(2k)+1)`.

* Node 5a. For even `k` and `n ≤ k`, `x^(n²) S_n = P_(k-n)`, where `S_n = ∏_{j=n}^{k-1}(1+x^(2j+1))`.
  Summing over `n`, the cleared Watson difference is
  `E_k = ∑_{m=1}^{k} P_m + (P_k+1)(1+U_k)`.
* Node 5b. `E_k = 0` for every `k`. The argument is a cyclic q-difference relation. With
  `H(y) = ∑_{m<k} P_m y^m` one has, exactly in every commutative ring,
  `(1-y) H(y) = 1 - P_k y^k + x y H(x² y)`.
  At `y = (x²)^j` the term `y^k` is 1, and `H` at `(x²)^k` is `H` at 1, so the relations close up
  into a cycle. The first coefficient `1-(x²)^0` vanishes in every ring, which breaks the cycle and
  determines each `H((x²)^j)` by a linear recursion. Unrolling it and reflecting the tail products
  `∏_{l=i+1}^{k-1}(1-(x²)^l)` into `∏_{r≤nn}((x²)^r-1)` gives, in every commutative ring with
  `x^(2k) = 1`,
  `∑_{m<k} P_m = (P_k - 1) ∑_{n<k} x^(n+1) ∏_{i=1}^{n}(x^(2i) - 1)`.
  With `2 = 0` the right side is `(P_k+1) U_k`, which is `E_k = 0`.

Over `𝔽₂[X]` this gives `(X^k+1)² ∣ Δ_k` for every `k`, and `(X+1)^(2^(e+1)) ∣ Δ_(h·2^e)`.
It gives a lower bound only. Whether the root −1 has exactly this multiplicity at even `k`
needs the cofactor at 1, which stays with the replay. -/

noncomputable section
namespace MockThetaAnalytic

open Finset Polynomial KElimination.QuantumRadial KElimination.ResidueSeries

section Cyclic

variable {A : Type*} [CommRing A]

/-- The prefix sum `∑_{m<k} P_m yᵐ` of the odd-exponent products. -/
def watsonOddPrefixSum (x : A) (k : ℕ) (y : A) : A :=
  ∑ m ∈ range k, watsonDen x 1 m * y^m

theorem watsonDen_one_succ (x : A) (m : ℕ) :
    watsonDen x 1 (m+1) = watsonDen x 1 m * (1 + x^(2*m+1)) := by
  simp [watsonDen, prod_range_succ]

/-- The q-difference relation, exact in every commutative ring. -/
theorem watsonOddPrefixSum_relation (x : A) (k : ℕ) (y : A) :
    (1 - y) * watsonOddPrefixSum x k y =
      1 - watsonDen x 1 k * y^k + x * y * watsonOddPrefixSum x k (x^2 * y) := by
  induction k with
  | zero => simp [watsonOddPrefixSum, watsonDen]
  | succ k ih =>
    unfold watsonOddPrefixSum at ih ⊢
    rw [sum_range_succ, sum_range_succ, watsonDen_one_succ]
    linear_combination ih

/-- At `y = (x²)^j` with `x^(2k) = 1` the relation closes up cyclically. -/
theorem watsonOddPrefixSum_cyclic (x : A) (k : ℕ) (hx : x^(2*k) = 1) (j : ℕ) :
    (1 - (x^2)^j) * watsonOddPrefixSum x k ((x^2)^j) =
      1 - watsonDen x 1 k + x * (x^2)^j * watsonOddPrefixSum x k ((x^2)^(j+1)) := by
  have h := watsonOddPrefixSum_relation x k ((x^2)^j)
  have hjk : ((x^2)^j)^k = 1 := by
    calc ((x^2)^j)^k = (x^(2*k))^j := by ring
      _ = 1 := by rw [hx, one_pow]
  rw [hjk, mul_one] at h
  have hs : (x^2)^(j+1) = x^2 * (x^2)^j := by ring
  rw [hs]
  exact h

/-- Normalising by `x^(j²)` turns the cycle into a recursion whose first coefficient is zero. -/
theorem watsonOddPrefixSum_normalised_step (x : A) (k : ℕ) (hx : x^(2*k) = 1) (j : ℕ) :
    x^((j+1)^2) * watsonOddPrefixSum x k ((x^2)^(j+1)) =
      (1 - (x^2)^j) * (x^(j^2) * watsonOddPrefixSum x k ((x^2)^j)) +
        x^(j^2) * (watsonDen x 1 k - 1) := by
  have h := watsonOddPrefixSum_cyclic x k hx j
  have e : x^((j+1)^2) = x^(j^2) * (x * (x^2)^j) := by ring
  rw [e]
  linear_combination (-(x^(j^2))) * h

/-- The unrolled recursion. -/
theorem watsonOddPrefixSum_normalised_closed (x : A) (k : ℕ) (hx : x^(2*k) = 1) (j : ℕ) :
    x^((j+1)^2) * watsonOddPrefixSum x k ((x^2)^(j+1)) =
      (watsonDen x 1 k - 1) *
        ∑ i ∈ range (j+1), x^(i^2) * ∏ l ∈ Ico (i+1) (j+1), (1 - (x^2)^l) := by
  induction j with
  | zero =>
    have h := watsonOddPrefixSum_normalised_step x k hx 0
    simp at h ⊢
    linear_combination h
  | succ j ih =>
    rw [watsonOddPrefixSum_normalised_step x k hx (j+1), ih]
    have hsum : ∑ i ∈ range (j+1), x^(i^2) * ∏ l ∈ Ico (i+1) (j+1+1), (1 - (x^2)^l)
        = (∑ i ∈ range (j+1), x^(i^2) * ∏ l ∈ Ico (i+1) (j+1), (1 - (x^2)^l)) *
            (1 - (x^2)^(j+1)) := by
      rw [sum_mul]
      refine sum_congr rfl (fun i hi => ?_)
      have hle : i+1 ≤ j+1 := by have := mem_range.mp hi; omega
      rw [prod_Ico_succ_top hle]
      ring
    rw [sum_range_succ _ (j+1), hsum]
    simp
    ring

/-- Reflecting the tail of a cyclic product: `z^k = 1` pairs `l` with `k-l`. -/
theorem watson_reflect_one_sub (z : A) (k : ℕ) (hz : z^k = 1) (nn : ℕ) (hnn : nn ≤ k) :
    z^(∑ i ∈ range nn, (i+1)) * ∏ l ∈ Ico (k - nn) k, (1 - z^l) =
      ∏ i ∈ range nn, (z^(i+1) - 1) := by
  induction nn with
  | zero => simp
  | succ nn ih =>
    have hle : nn ≤ k := by omega
    have hlt : k - (nn+1) < k := by omega
    have hb : k - (nn+1) + 1 = k - nn := by omega
    rw [prod_eq_prod_Ico_succ_bot hlt, hb, sum_range_succ, pow_add, prod_range_succ, ← ih hle]
    have e : z^(nn+1) * z^(k-(nn+1)) = 1 := by
      rw [← pow_add, Nat.add_sub_cancel' hnn, hz]
    linear_combination (-(z^(∑ i ∈ range nn, (i+1)) * ∏ l ∈ Ico (k - nn) k, (1 - z^l))) * e

theorem watson_triangular_double (nn : ℕ) : 2 * ∑ r ∈ range nn, (r+1) = nn * (nn+1) := by
  induction nn with
  | zero => simp
  | succ nn ih =>
    rw [sum_range_succ, mul_add, ih]
    ring

/-- The exponent bookkeeping behind the reflection, with `K = i + nn + 1` and `x^(2K) = 1`. -/
theorem watson_exponent_reflection (x : A) (K i nn : ℕ) (hK : K = i + nn + 1)
    (hx : x^(2*K) = 1) :
    x^(K^2) * x^(i^2) = x^(nn+1) * (x^2)^(∑ r ∈ range nn, (r+1)) := by
  have hT : (x^2)^(∑ r ∈ range nn, (r+1)) = x^(nn * (nn+1)) := by
    rw [← pow_mul, watson_triangular_double]
  rw [hT, ← pow_add, ← pow_add]
  have e : K^2 + i^2 = 2*K*i + (nn + 1 + nn*(nn+1)) := by subst hK; ring
  rw [e, pow_add, pow_mul, hx, one_pow, one_mul]

/-- The cyclic partial-sum identity, valid in every commutative ring with `x^(2k) = 1`.
Reducing it modulo 2 is node 5b. -/
theorem watson_odd_prefix_sum_identity (x : A) (k : ℕ) (hx : x^(2*k) = 1) :
    ∑ m ∈ range k, watsonDen x 1 m =
      (watsonDen x 1 k - 1) *
        ∑ n ∈ range k, x^(n+1) * ∏ i ∈ range n, ((x^2)^(i+1) - 1) := by
  cases k with
  | zero => simp
  | succ k' =>
    have hz : (x^2)^(k'+1) = 1 := by rw [← pow_mul]; exact hx
    have hclosed := watsonOddPrefixSum_normalised_closed x (k'+1) hx k'
    rw [hz] at hclosed
    have hV : watsonOddPrefixSum x (k'+1) 1 = ∑ m ∈ range (k'+1), watsonDen x 1 m := by
      simp [watsonOddPrefixSum]
    rw [hV] at hclosed
    have hsq : x^((k'+1)^2) * x^((k'+1)^2) = 1 := by
      calc x^((k'+1)^2) * x^((k'+1)^2) = (x^(2*(k'+1)))^(k'+1) := by ring
        _ = 1 := by rw [hx, one_pow]
    have hterm : ∀ i ∈ range (k'+1),
        x^((k'+1)^2) * (x^(i^2) * ∏ l ∈ Ico (i+1) (k'+1), (1 - (x^2)^l)) =
          (fun n => x^(n+1) * ∏ r ∈ range n, ((x^2)^(r+1) - 1)) (k' + 1 - 1 - i) := by
      intro i hi
      have hik : i ≤ k' := by have := mem_range.mp hi; omega
      have hidx : k' + 1 - 1 - i = k' - i := by omega
      simp only [hidx]
      have href := watson_reflect_one_sub (x^2) (k'+1) hz (k' - i) (by omega)
      have hlo : k' + 1 - (k' - i) = i + 1 := by omega
      rw [hlo] at href
      have hexp := watson_exponent_reflection x (k'+1) i (k'-i) (by omega) hx
      rw [← href]
      calc x^((k'+1)^2) * (x^(i^2) * ∏ l ∈ Ico (i+1) (k'+1), (1 - (x^2)^l))
          = (x^((k'+1)^2) * x^(i^2)) * ∏ l ∈ Ico (i+1) (k'+1), (1 - (x^2)^l) := by ring
        _ = _ := by rw [hexp]; ring
    have hrefl := sum_range_reflect
      (fun n => x^(n+1) * ∏ r ∈ range n, ((x^2)^(r+1) - 1)) (k'+1)
    calc ∑ m ∈ range (k'+1), watsonDen x 1 m
        = (x^((k'+1)^2) * x^((k'+1)^2)) * ∑ m ∈ range (k'+1), watsonDen x 1 m := by
          rw [hsq, one_mul]
      _ = x^((k'+1)^2) * (x^((k'+1)^2) * ∑ m ∈ range (k'+1), watsonDen x 1 m) := by ring
      _ = x^((k'+1)^2) * ((watsonDen x 1 (k'+1) - 1) *
            ∑ i ∈ range (k'+1), x^(i^2) * ∏ l ∈ Ico (i+1) (k'+1), (1 - (x^2)^l)) := by
          rw [hclosed]
      _ = (watsonDen x 1 (k'+1) - 1) * ∑ i ∈ range (k'+1),
            x^((k'+1)^2) * (x^(i^2) * ∏ l ∈ Ico (i+1) (k'+1), (1 - (x^2)^l)) := by
          rw [mul_left_comm, mul_sum]
      _ = (watsonDen x 1 (k'+1) - 1) * ∑ i ∈ range (k'+1),
            (fun n => x^(n+1) * ∏ r ∈ range n, ((x^2)^(r+1) - 1)) (k' + 1 - 1 - i) := by
          rw [sum_congr rfl hterm]
      _ = _ := by rw [hrefl]

/-- The partial sum `U_k` as a plain `Finset` sum. -/
theorem watson_uPartial_eq_sum_range (x : A) (k : ℕ) :
    uPartial k x = ∑ n ∈ range k, uProduct x n * x^(n+1) := by
  induction k with
  | zero => simp [uPartial, uPolynomial, sumBelow]
  | succ k ih =>
    rw [sum_range_succ, ← ih]
    rfl

/-- With `2 = 0` the squared Pochhammer factor is the sign-free product. -/
theorem watson_uProduct_char_two (x : A) (h2 : (2 : A) = 0) (n : ℕ) :
    uProduct x n = ∏ i ∈ range n, ((x^2)^(i+1) - 1) := by
  induction n with
  | zero => simp [uProduct]
  | succ n ih =>
    rw [uProduct, ih, prod_range_succ]
    congr 1
    linear_combination (1 + x^(n+1)) * h2

theorem watson_uPartial_char_two (x : A) (h2 : (2 : A) = 0) (k : ℕ) :
    uPartial k x = ∑ n ∈ range k, x^(n+1) * ∏ i ∈ range n, ((x^2)^(i+1) - 1) := by
  rw [watson_uPartial_eq_sum_range]
  refine sum_congr rfl (fun n _ => ?_)
  rw [watson_uProduct_char_two x h2, mul_comm]

/-- The sign-free class `E_k = ∑_{m=1}^{k} P_m + (P_k+1)(1+U_k)`. -/
def watsonSignFreeE (x : A) (k : ℕ) : A :=
  ∑ m ∈ range k, watsonDen x 1 (m+1) + (watsonDen x 1 k + 1) * (1 + uPartial k x)

/-- Node 5b: the sign-free identity `E_k = 0` for every `k`, when `2 = 0` and `x^(2k) = 1`. -/
theorem watson_E_eq_zero (x : A) (h2 : (2 : A) = 0) (k : ℕ) (hx : x^(2*k) = 1) :
    watsonSignFreeE x k = 0 := by
  unfold watsonSignFreeE
  have hV := watson_odd_prefix_sum_identity x k hx
  rw [← watson_uPartial_char_two x h2] at hV
  have hshift : ∑ m ∈ range k, watsonDen x 1 (m+1) + watsonDen x 1 0 =
      ∑ m ∈ range k, watsonDen x 1 m + watsonDen x 1 k := by
    have h1 := sum_range_succ (fun m => watsonDen x 1 m) k
    have h2' := sum_range_succ' (fun m => watsonDen x 1 m) k
    simp only at h1 h2'
    rw [← h1, ← h2']
  have h0 : watsonDen x 1 0 = 1 := by simp [watsonDen]
  rw [h0] at hshift
  linear_combination hshift + hV + (watsonDen x 1 k * (1 + uPartial k x)) * h2

/-- The odd-exponent suffix product reflects to the prefix product. -/
theorem watson_odd_suffix_reflection (x : A) (k : ℕ) (hx : x^(2*k) = 1) (t : ℕ)
    (ht : t ≤ k) :
    x^(t^2) * ∏ j ∈ Ico (k - t) k, (1 + x^(2*j+1)) = watsonDen x 1 t := by
  induction t with
  | zero => simp [watsonDen]
  | succ t ih =>
    have hle : t ≤ k := by omega
    have hlt : k - (t+1) < k := by omega
    have hb : k - (t+1) + 1 = k - t := by omega
    rw [prod_eq_prod_Ico_succ_bot hlt, hb, watsonDen_one_succ, ← ih hle]
    have e : x^(2*t+1) * x^(2*(k-(t+1))+1) = 1 := by
      rw [← pow_add]
      have : 2*t+1 + (2*(k-(t+1))+1) = 2*k := by omega
      rw [this, hx]
    have e2 : x^((t+1)^2) = x^(t^2) * x^(2*t+1) := by ring
    rw [e2]
    linear_combination (x^(t^2) * ∏ j ∈ Ico (k - t) k, (1 + x^(2*j+1))) * e

/-- Node 5a: for even `k`, `x^(n²) S_n = P_(k-n)` when `x^(2k) = 1`. -/
theorem watson_symmetry_lemma (x : A) (k : ℕ) (hk : Even k) (hx : x^(2*k) = 1)
    (n : ℕ) (hn : n ≤ k) :
    x^(n^2) * ∏ j ∈ Ico n k, (1 + x^(2*j+1)) = watsonDen x 1 (k - n) := by
  have h := watson_odd_suffix_reflection x k hx (k - n) (by omega)
  have hk' : k - (k - n) = n := by omega
  rw [hk'] at h
  have hexp : x^((k-n)^2) = x^(n^2) := by
    obtain ⟨s, hs⟩ := hk
    obtain ⟨m, hm⟩ : ∃ m, k = n + m := ⟨k - n, by omega⟩
    have hkm : k - n = m := by omega
    have h1 : m^2 + 2*k*n = 2*k*s + n^2 := by
      have hk2 : k * k = 2 * k * s := by nlinarith [hs]
      have : m^2 + 2*k*n = k*k + n^2 := by subst hm; ring
      rw [this, hk2]
    have h3 : x^(m^2) * x^(2*k*n) = x^(2*k*s) * x^(n^2) := by rw [← pow_add, ← pow_add, h1]
    rw [pow_mul x (2*k) n, pow_mul x (2*k) s, hx, one_pow, one_pow, mul_one, one_mul] at h3
    rw [hkm]
    exact h3
  rw [hexp] at h
  exact h

/-- Node 5a, summed: at even `k` the Watson difference is the sign-free `E_k`. -/
theorem watson_even_difference_eq_E (x : A) (h2 : (2 : A) = 0) (k : ℕ) (hk : Even k)
    (hx : x^(2*k) = 1) :
    watsonCongruenceDifference k x = watsonSignFreeE x k := by
  unfold watsonSignFreeE
  have hneg : ∀ a : A, -a = a := fun a => by linear_combination (-a) * h2
  have hnum : watsonClearedNumerator x 1 k = ∑ m ∈ range k, watsonDen x 1 (m+1) := by
    unfold watsonClearedNumerator
    have hterm : ∀ n ∈ range k, (-x)^(n^2) * ∏ j ∈ Ico n k, (1 + x^(2*j+1)) =
        (fun m => watsonDen x 1 (m+1)) (k - 1 - n) := by
      intro n hn
      have hnk : n < k := mem_range.mp hn
      rw [hneg x, watson_symmetry_lemma x k hk hx n hnk.le]
      simp only
      congr 1
      omega
    rw [sum_congr rfl hterm, sum_range_reflect (fun m => watsonDen x 1 (m+1)) k]
  simp only [watsonCongruenceDifference, if_pos hk]
  rw [hnum]
  linear_combination (-(watsonDen x 1 k * (1 + uPartial k x))) * h2

end Cyclic

section Polynomial

private theorem two_eq_zero_poly' : (2 : (ZMod 2)[X]) = 0 := by
  exact_mod_cast CharP.cast_eq_zero (ZMod 2)[X] 2

private theorem frobenius_sq (m : ℕ) : (X^m + 1 : (ZMod 2)[X])^2 = X^(2*m) + 1 := by
  linear_combination (X^m : (ZMod 2)[X]) * two_eq_zero_poly'

/-- Nodes 5a and 5b together: over 𝔽₂, `(X^k+1)²` divides the Watson difference at every
even `k`. -/
theorem watson_char_two_sq_dvd_of_even {k : ℕ} (hk : Even k) :
    (X^k+1 : (ZMod 2)[X])^2 ∣ watsonCongruenceDifference k (X : (ZMod 2)[X]) := by
  rw [frobenius_sq]
  set f : (ZMod 2)[X] := X^(2*k) + 1 with hf
  have h2 : (2 : AdjoinRoot f) = 0 := by
    calc (2 : AdjoinRoot f) = AdjoinRoot.mk f 2 := (map_ofNat (AdjoinRoot.mk f) 2).symm
      _ = AdjoinRoot.mk f 0 := by rw [two_eq_zero_poly']
      _ = 0 := map_zero _
  have hroot : (AdjoinRoot.root f)^(2*k) = 1 := by
    have h := AdjoinRoot.eval₂_root f
    simp only [hf, eval₂_add, eval₂_pow, eval₂_X, eval₂_one] at h
    linear_combination h - h2
  have hE := watson_even_difference_eq_E (AdjoinRoot.root f) h2 k hk hroot
  have hz := watson_E_eq_zero (AdjoinRoot.root f) h2 k hroot
  have hmap := map_watsonCongruenceDifference (AdjoinRoot.mk f) k (X : (ZMod 2)[X])
  rw [AdjoinRoot.mk_X] at hmap
  exact AdjoinRoot.mk_eq_zero.mp (hmap.trans (hE.trans hz))

/-- The unified characteristic-two divisibility, every `k`: odd `k` is
`watson_char_two_sq_dvd`. -/
theorem watson_char_two_sq_dvd_all (k : ℕ) :
    (X^k+1 : (ZMod 2)[X])^2 ∣ watsonCongruenceDifference k (X : (ZMod 2)[X]) := by
  rcases Nat.even_or_odd k with hk | hk
  · exact watson_char_two_sq_dvd_of_even hk
  · exact watson_char_two_sq_dvd hk

/-- For `k = h·2^e` the linear factor of the root −1 occurs at least `2^(e+1)` times. -/
theorem watson_char_two_root_pow_dvd (h e : ℕ) :
    (X - C (-1 : ZMod 2))^(2^(e+1)) ∣
      watsonCongruenceDifference (h * 2^e) (X : (ZMod 2)[X]) := by
  have hroot : (X - C (-1 : ZMod 2)) ∣ (X^h + 1 : (ZMod 2)[X]) :=
    dvd_iff_isRoot.mpr (by simp [IsRoot.def]; decide)
  have h1 : (X - C (-1 : ZMod 2))^(2^(e+1)) ∣ ((X^h + 1)^(2^e))^2 := by
    rw [← pow_mul, ← pow_succ]
    exact pow_dvd_pow_of_dvd hroot _
  have h3 : ((X^h + 1 : (ZMod 2)[X])^(2^e))^2 = (X^(h * 2^e) + 1)^2 := by
    rw [add_pow_char_pow (p := 2), one_pow, ← pow_mul]
  rw [h3] at h1
  exact h1.trans (watson_char_two_sq_dvd_all (h * 2^e))

/-- At `x = 0` the denominators are 1 and the cleared numerator keeps only the `n = 0` term. -/
theorem watsonCongruenceDifference_zero {A : Type*} [CommRing A] {k : ℕ} (hk : 0 < k) :
    watsonCongruenceDifference k (0 : A) = 1 := by
  have hden (c m : ℕ) (hc : 0 < c) : watsonDen (0 : A) c m = 1 := by
    unfold watsonDen
    exact prod_eq_one (fun j _ => by rw [zero_pow (by omega), add_zero])
  have hnum (c : ℕ) (hc : 0 < c) : watsonClearedNumerator (0 : A) c k = 1 := by
    unfold watsonClearedNumerator
    rw [sum_eq_single 0]
    · have : ∏ j ∈ Ico 0 k, (1 + (0 : A)^(2*j+c)) = 1 :=
        prod_eq_one (fun j _ => by rw [zero_pow (by omega), add_zero])
      rw [this]
      simp
    · intro n _ hn
      rw [neg_zero, zero_pow (by positivity), zero_mul]
    · intro h
      exact absurd (mem_range.mpr hk) h
  unfold watsonCongruenceDifference
  by_cases he : Even k
  · simp only [if_pos he]
    rw [hnum 1 (by norm_num), hden 1 k (by norm_num)]
    simp
  · simp only [if_neg he]
    rw [hnum 2 (by norm_num), hden 2 k (by norm_num)]
    simp

theorem watsonCongruenceDifference_ne_zero {k : ℕ} (hk : 0 < k) :
    watsonCongruenceDifference k (X : (ZMod 2)[X]) ≠ 0 := by
  intro h
  have h0 := congrArg (evalRingHom (0 : ZMod 2)) h
  rw [map_watsonCongruenceDifference] at h0
  simp only [coe_evalRingHom, eval_X, map_zero] at h0
  rw [watsonCongruenceDifference_zero hk] at h0
  exact one_ne_zero h0

/-- Node 6: for every `k = h·2^e` with `h > 0`, the root −1 of the Watson difference over 𝔽₂
has multiplicity at least `2^(e+1)`. For odd `h` this is the exponent the replay observes. -/
theorem watson_rootMultiplicity_char_two_ge {h : ℕ} (hh : 0 < h) (e : ℕ) :
    2^(e+1) ≤ (watsonCongruenceDifference (h * 2^e) (X : (ZMod 2)[X])).rootMultiplicity (-1) := by
  have hne := watsonCongruenceDifference_ne_zero (k := h * 2^e) (by positivity)
  exact (le_rootMultiplicity_iff hne).mpr (watson_char_two_root_pow_dvd h e)

end Polynomial

end MockThetaAnalytic
