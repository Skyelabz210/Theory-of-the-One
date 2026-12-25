import CrankParitySectors
import CrankParitySummation
import QuantumRadial

namespace KElimination.CrankParityProduct

open Lean.Grind PartitionCrank11 MockTheta CrankParitySectors CrankParitySummation
variable {R : Type} [CommRing R]
attribute [local instance] Ring.intCast

/-- Truncated evaluation; the bound is a number of terms, not the last degree. -/
def ev (q : R) (f : Nat → Int) : Nat → R
  | 0 => 0
  | n+1 => (f 0 : R) + q * ev q (fun d => f (d+1)) n

theorem ev_congr (q : R) (f g : Nat → Int) (n : Nat) (e : ∀ d < n, f d = g d) :
    ev q f n = ev q g n := by
  induction n generalizing f g with
  | zero => rfl
  | succ n ih =>
    rw [ev, ev, e 0 (by omega), ih _ _ (fun d hd => e (d+1) (by omega))]

private theorem ev_zero (q : R) (n : Nat) : ev q (fun _ => 0) n = 0 := by
  induction n with
  | zero => rfl
  | succ n ih => rw [ev, ih]; grind

private theorem ev_add (q : R) (f g : Nat → Int) (n : Nat) :
    ev q (fun d => f d + g d) n = ev q f n + ev q g n := by
  induction n generalizing f g with
  | zero => simp only [ev]; grind
  | succ n ih =>
    simp only [ev]
    rw [ih (fun d => f (d+1)) (fun d => g (d+1))]
    grind

private theorem ev_mul (q : R) (a : Int) (f : Nat → Int) (n : Nat) :
    ev q (fun d => a * f d) n = (a:R) * ev q f n := by
  induction n generalizing f with
  | zero => simp only [ev]; grind
  | succ n ih =>
    simp only [ev]
    rw [ih (fun d => f (d+1))]
    grind

private theorem ev_diff (q : R) (f : Nat → Int) (n m : Nat) :
    ∃ z : R, ev q f (n+m) = ev q f n + q^n*z := by
  induction n generalizing f with
  | zero => exact ⟨ev q f m, by simp only [ev, Semiring.pow_zero, Nat.zero_add]; grind⟩
  | succ n ih =>
    obtain ⟨z,hz⟩ := ih (fun d => f (d+1))
    refine ⟨z, ?_⟩
    simp only [Nat.succ_add, ev, Semiring.pow_succ]
    rw [hz]
    grind

private theorem ev_stable (q : R) (f : Nat → Int) (N j : Nat) (hn : q^N=0) :
    ev q f (N+j) = ev q f N := by
  obtain ⟨z,h⟩ := ev_diff q f N j
  rw [h, hn]
  grind

private theorem ev_shift_plus (q : R) (f : Nat → Int) (n j : Nat) :
    ev q (shift j f) (n+j) = q^j*ev q f n := by
  induction j with
  | zero =>
    have h : shift 0 f = f := by funext d; simp [shift]
    rw [h, Nat.add_zero, Semiring.pow_zero]
    grind
  | succ j ih =>
    simp only [Nat.add_succ, ev, Semiring.pow_succ]
    have h0 : shift (j+1) f 0 = 0 := by simp [shift]
    have h1 : (fun d => shift (j+1) f (d+1)) = shift j f := by
      funext d; simp [shift]
    rw [h0, h1]
    change ((0:Int):R) + q * ev q (shift j f) (n+j) = _
    rw [ih]
    grind

theorem ev_shift (q : R) (f : Nat → Int) (N j : Nat) (hn : q^N=0) :
    ev q (shift j f) N = q^j*ev q f N := by
  rw [← ev_stable q (shift j f) N j hn, ev_shift_plus]

private theorem ev_single (q : R) (N : Nat) :
    ev q (oneSeries : Nat → Int) (N+1) = 1 := by
  rw [ev]
  have h : (fun d => (oneSeries (d+1) : Int)) = fun _ => 0 := by funext d; simp [oneSeries]
  rw [h, ev_zero]
  change ((1 : Int) : R) + q*0 = 1
  grind

private theorem factor_step (q : R) (N j : Nat) (hn : q^N=0)
    (f g v : Nat → Int) (a : Int)
    (law : ∀ n, f n = g n + (if j ≤ n then a * v (n-j) else 0)) :
    ev q f N = ev q g N + (a:R)*q^j * ev q v N := by
  have e : f = fun d => g d + a * shift j v d := by
    funext d
    rw [law, shift]
    split <;> simp
  rw [e, ev_add, ev_mul, ev_shift _ _ _ _ hn]
  grind


private theorem sign_nat (t : Nat) : ((paritySign (t : Int) : Int) : R) = (-1:R)^t := by
  induction t with
  | zero => simp only [Semiring.pow_zero]; change ((1:Int):R)=1; grind
  | succ t ih =>
    have h : paritySign ((t+1 : Nat) : Int) = -paritySign (t:Int) := by
      unfold paritySign
      split <;> split <;> omega
    rw [h, Ring.intCast_neg, ih, Semiring.pow_succ]
    grind

private theorem sign_neg (t : Nat) : paritySign (-(t:Int)) = paritySign t := by
  unfold paritySign
  split <;> split <;> omega

private theorem power_mul (x y : R) (n : Nat) : (x*y)^n = x^n*y^n := by
  induction n with
  | zero => simp only [Semiring.pow_zero]; grind
  | succ n ih => simp only [Semiring.pow_succ, ih]; grind

private theorem sign_pow (q : R) (j : Nat) :
    ((paritySign (j:Int) : Int) : R)*q^j = (-q)^j := by
  rw [sign_nat, ← power_mul]
  congr 1
  grind

private theorem ev_atom (q : R) (N t : Nat) (hn : q^(N+1)=0) (c : Int) :
    ev q (fun d => if d=t then c else 0) (N+1) = (c:R)*q^t := by
  have e : (fun d => if d=t then c else 0) = (fun d => c * shift t oneSeries d) := by
    funext d
    simp only [shift, oneSeries]
    by_cases he : d=t
    · subst d; simp
    · by_cases h : t ≤ d
      · simp [h, he, show d-t ≠ 0 by omega]
      · simp [h, he]
  rw [e, ev_mul, ev_shift _ _ _ _ hn, ev_single]
  grind

def prod (f : Nat → R) : Nat → R
  | 0 => 1
  | i+1 => prod f i * f i

private theorem prod_succ (f : Nat → R) (i : Nat) :
    prod f (i+1) = prod f i * f i := rfl

private theorem prod_cancel (f g : Nat → R) (h : ∀ i, f i*g i=1) (n : Nat) :
    prod f n * prod g n = 1 := by
  induction n with
  | zero => simp only [prod]; grind
  | succ n ih =>
    simp only [prod]
    have := h n
    calc
      _ = (prod f n * prod g n)*(f n*g n) := by grind
      _ = _ := by rw [ih, this]; grind

def plusP (q : R) (i : Nat) := 1+q^(i+1)
def minusP (q : R) (i : Nat) := 1-q^(i+1)
def ratio (q : R) (u : Nat → R) (i : Nat) := plusP q i * u i

private theorem recover (a v x z : R) (hinv : a*v=1) (h : a*x=z) : x = v*z := by
  calc
    x = (a*v)*x := by rw [hinv]; grind
    _ = v*(a*x) := by grind
    _ = v*z := by rw [h]

private theorem positive_eval (q : R) (N t j : Nat) (hn : q^(N+1)=0) (ht : 0<t)
    (u v : Nat → R) (hu : ∀ i, minusP q i*u i=1) (hv : ∀ i, plusP q i*v i=1) :
    ev q (sector t (j+1)) (N+1) =
      (-q)^t*(1-q)*prod v (j+1)*prod (ratio q u) (min t (j+1)) := by
  induction j with
  | zero =>
    have base := funext (fun d => sector_base t d ht)
    rw [base, ev_atom _ _ _ hn, sign_neg, sign_pow]
    rw [Nat.min_eq_right ht]
    simp only [prod, ratio, plusP, Semiring.pow_succ, Semiring.pow_zero]
    have h₁ := hu 0
    have h₂ := hv 0
    simp only [minusP, plusP, Semiring.pow_succ, Semiring.pow_zero] at h₁ h₂
    calc
      _ = (-q)^t*((1-q)*u 0)*((1+q)*v 0) := by grind
      _ = _ := by grind
  | succ j ih =>
    have step := factor_step q (N+1) (j+2) hn _ _ _ _ (sector_step t j · ht)
    by_cases le : j+2 ≤ t
    · have sp : signOfPart t (j+2) = 1 := by simp [signOfPart, show ¬j+2>t by omega]
      rw [sp, Ring.intCast_one] at step
      have e := recover _ _ _ _ (hu (j+1)) (by unfold minusP; exact
        (show (1-q^(j+2))*ev q (sector t (j+2)) (N+1) = ev q (sector t (j+1)) (N+1) by grind))
      rw [e, ih, Nat.min_eq_right (by omega), Nat.min_eq_right le]
      rw [prod_succ v (j+1), prod_succ (ratio q u) (j+1)]
      rw [show ratio q u (j+1) = plusP q (j+1)*u (j+1) by rfl]
      have h₂ := hv (j+1)
      calc
        _ = u (j+1)*((-q)^t*(1-q)*prod v (j+1)*prod (ratio q u) (j+1))*
              (plusP q (j+1)*v (j+1)) := by rw [h₂]; grind
        _ = _ := by grind
    · have sp : signOfPart t (j+2) = -1 := by simp [signOfPart, show j+2>t by omega]
      rw [sp, Ring.intCast_neg_one] at step
      have e := recover _ _ _ _ (hv (j+1)) (by unfold plusP; exact
        (show (1+q^(j+2))*ev q (sector t (j+2)) (N+1) = ev q (sector t (j+1)) (N+1) by grind))
      rw [e, ih, Nat.min_eq_left (by omega), Nat.min_eq_left (by omega)]
      rw [prod_succ v (j+1)]
      grind


private theorem clean_eval (q : R) (N j : Nat) (hn : q^(N+1)=0)
    (u : Nat → R) (hu : ∀ i, minusP q i*u i=1) :
    ev q (cleanCount (j+1)) (N+1) = (1-q)*prod u (j+1) := by
  induction j with
  | zero =>
    rw [funext clean_base, ev_single, prod_succ]
    have h := hu 0
    simp only [minusP, Semiring.pow_succ, Semiring.pow_zero] at h
    change 1 = (1-q)*(1*u 0)
    grind
  | succ j ih =>
    have ls (d : Nat) := clean_step j d
    have step := factor_step q (N+1) (j+2) hn (cleanCount (j+2)) (cleanCount (j+1))
      (cleanCount (j+2)) 1 (fun d => by simpa using ls d)
    rw [Ring.intCast_one] at step
    have e := recover _ _ _ _ (hu (j+1)) (by unfold minusP; exact
      (show (1-q^(j+2))*ev q (cleanCount (j+2)) (N+1) = ev q (cleanCount (j+1)) (N+1) by grind))
    rw [e, ih, prod_succ u (j+1)]
    grind

private theorem zero_eval (q : R) (N j : Nat) (hn : q^(N+1)=0)
    (u : Nat → R) (hu : ∀ i, minusP q i*u i=1) :
    ev q (sector 0 (j+1)) (N+1) = 2*q + (1-q)*partialSum (prod u) (-q) (j+1) := by
  induction j with
  | zero =>
    have e : sector 0 1 = (oneSeries : Nat → Int) := funext (fun d => (zero_base d).1)
    rw [e, ev_single]
    simp only [partialSum, prod, Semiring.pow_zero, Semiring.pow_succ]
    have h := hu 0
    simp only [minusP, Semiring.pow_succ, Semiring.pow_zero] at h
    grind
  | succ j ih =>
    have step := factor_step q (N+1) (j+2) hn _ _ _ _ (zero_step j)
    rw [step, ih, sign_pow, clean_eval _ _ (j+1) hn u hu]
    rw [partialSum.eq_2 (prod u) (-q) (j+1)]
    grind

private def sectorSum (b : Nat) : Nat → Nat → Int
  | 0, d => sector 0 b d
  | t+1, d => sectorSum b t d + sector (t+1) b d

private theorem sectorSum_list (b t d : Nat) : sectorSum b t d =
    ((List.range (t+1)).map (fun i => sector i b d)).sum := by
  induction t with
  | zero => simp [sectorSum]
  | succ t ih =>
    rw [sectorSum, ih, (show List.range ((t+1)+1) = _ from @List.range_succ (t+1)), List.map_append, List.map_singleton]
    generalize List.map _ (List.range (t+1)) = xs
    induction xs with
    | nil => simp
    | cons x xs ih => simp [← ih, Int.add_assoc]

private theorem sectors_eval (q : R) (N t : Nat) (hn : q^(N+1)=0) (ht : t ≤ N+1)
    (u v : Nat → R) (hu : ∀ i, minusP q i*u i=1) (hv : ∀ i, plusP q i*v i=1) :
    ev q (sectorSum (N+1) t) (N+1) = ev q (sector 0 (N+1)) (N+1) +
      (1-q)*prod v (N+1)*(partialSum (prod (ratio q u)) (-q) t - 1) := by
  induction t with
  | zero => simp only [sectorSum, partialSum, prod]; grind
  | succ t ih =>
    change ev q (fun d => sectorSum (N+1) t d + sector (t+1) (N+1) d) (N+1) = _
    rw [ev_add, ih (by omega), positive_eval q N (t+1) N hn (by omega) u v hu hv,
      Nat.min_eq_left ht, partialSum.eq_2 (prod (ratio q u)) (-q) t]
    grind

private theorem ordinary_eval (q : R) (N : Nat) (hn : q^(N+1)=0)
    (u v : Nat → R) (hu : ∀ i, minusP q i*u i=1) (hv : ∀ i, plusP q i*v i=1) :
    ev q ordinary (N+1) = 2*q + (1-q)*partialSum (prod u) (-q) (N+1) +
      (1-q)*prod v (N+1)*(partialSum (prod (ratio q u)) (-q) (N+1) - 1) := by
  rw [ev_congr q ordinary (sectorSum (N+1) (N+1)) (N+1) (fun d hd => by
    rw [ordinary_at_cap (N+1) d (by omega), sectorSum_list])]
  rw [sectors_eval _ _ _ hn (by omega) u v hu hv, zero_eval _ _ _ hn u hu]


private theorem factors_plus (q : R) (n : Nat) : factors q (-q) n = prod (plusP q) n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [factors, ih, prod_succ, plusP, Semiring.pow_succ]
    grind

private theorem factors_zero (q : R) (n : Nat) : factors q 0 n = 1 := by
  induction n with
  | zero => rfl
  | succ n ih => rw [factors, ih]; grind

private theorem shifted_minus (q : R) (n : Nat) :
    (1-q)*factors q ((-q)*(-q)) n = (1-q^(n+1))*prod (minusP q) n := by
  induction n with
  | zero => simp only [factors, prod, Semiring.pow_succ, Semiring.pow_zero]; grind
  | succ n ih =>
    rw [factors, prod_succ]
    rw [← Semiring.mul_assoc, ih, minusP, Semiring.pow_succ q (n+1), Semiring.pow_succ q n]
    grind

private def geometric (x : R) : Nat → R
  | 0 => 0
  | n+1 => 1 + x*geometric x n

private theorem geometric_clears (x : R) (n : Nat) :
    (1-x)*geometric x n = 1-x^n := by
  induction n with
  | zero => simp only [geometric, Semiring.pow_zero]; grind
  | succ n ih =>
    rw [geometric, Semiring.pow_succ]
    calc
      _ = (1-x) + x*((1-x)*geometric x n) := by grind
      _ = _ := by rw [ih]; grind

theorem nil_multiple (q c : R) (B : Nat) (hn : q^B=0) : (q*c)^B=0 := by
  rw [power_mul, hn]; grind

private theorem corrected_eval (q : R) (N : Nat) (hn : q^(N+1)=0) :
    ev q corrected (N+1) = ev q ordinary (N+1) - 2*q := by
  have h : corrected = (fun d => ordinary d + (if d=1 then -2 else 0)) := by
    funext d
    unfold corrected
    split <;> omega
  rw [h, ev_add, ev_atom q N 1 hn (-2), Semiring.pow_succ, Semiring.pow_zero]
  grind

/-- The ordinary signed crank, with its singleton correction, satisfies the cleared
Euler quotient in every nilpotent specialization of every truncation. -/
theorem corrected_euler (q : R) (N : Nat) (hn : q^(N+1)=0) :
    (prod (plusP q) (N+1))^2 * ev q corrected (N+1) = prod (minusP q) (N+1) := by
  let B := N+1
  let u := fun i => geometric (q^(i+1)) B
  let v := fun i => geometric (-(q^(i+1))) B
  have hu (i : Nat) : minusP q i*u i=1 := by
    change (1-q^(i+1))*geometric _ B=1
    rw [geometric_clears]
    have e : q^(i+1)=q*q^i := by rw [Semiring.pow_succ]; grind
    rw [e, nil_multiple _ _ _ hn]; grind
  have hv (i : Nat) : plusP q i*v i=1 := by
    change (1+q^(i+1))*geometric _ B=1
    rw [show 1+q^(i+1) = 1-(-(q^(i+1))) by grind, geometric_clears]
    have e : -(q^(i+1))=q*(-q^i) := by rw [Semiring.pow_succ]; grind
    rw [e, nil_multiple _ _ _ hn]; grind
  have invU := prod_cancel _ _ hv B
  have rec₀ (i : Nat) : (1-q^(i+1))*prod u (i+1) = (1-(0:R)*q^i)*prod u i := by
    rw [prod_succ]
    have h := hu i
    unfold minusP at h
    calc
      _ = ((1-q^(i+1))*u i)*prod u i := by grind
      _ = _ := by rw [h]; grind
  have rec₁ (i : Nat) : (1-q^(i+1))*prod (ratio q u) (i+1) =
      (1-(-q)*q^i)*prod (ratio q u) i := by
    rw [prod_succ, show ratio q u i = (1+q^(i+1))*u i by rfl]
    have h := hu i
    unfold minusP at h
    calc
      _ = ((1-q^(i+1))*u i)*(1+q^(i+1))*prod (ratio q u) i := by grind
      _ = _ := by rw [h, Semiring.pow_succ]; grind
  have nx : (-q)^(B+1)=0 := by
    rw [Semiring.pow_succ, show -q=q*(-1) by grind, nil_multiple _ _ B hn]; grind
  have stop : (-q)*q^B=0 := by rw [hn]; grind
  have q₀ := finite_product q 0 (-q) (prod u) B (fun i _ => rec₀ i) nx stop
  have q₁ := finite_product q (-q) (-q) (prod (ratio q u)) B (fun i _ => rec₁ i) nx stop
  rw [factors_plus, show (0:R)*(-q)=0 by grind, factors_zero] at q₀
  rw [factors_plus] at q₁
  have h₀ : prod (plusP q) B * partialSum (prod u) (-q) B = 1 := by
    change _ = 1*1 at q₀
    rw [q₀]; grind
  have h₁ : (1-q)*(prod (plusP q) B * partialSum (prod (ratio q u)) (-q) B) =
      prod (minusP q) B := by
    rw [q₁]
    change (1-q)*(factors q ((-q)*(-q)) B*1)=_
    rw [Semiring.mul_one, shifted_minus, Semiring.pow_succ, hn]
    grind
  rw [corrected_eval q N hn, ordinary_eval _ _ hn u v hu hv]
  change (prod (plusP q) B)^2 * _ = prod (minusP q) B
  change (prod (plusP q) B)^2 *
    (2*q + (1-q)*partialSum (prod u) (-q) B +
      (1-q)*prod v B*(partialSum (prod (ratio q u)) (-q) B-1) - 2*q) = _
  calc
    _ = (1-q)*prod (plusP q) B*(prod (plusP q) B*partialSum (prod u) (-q) B) +
        (prod (plusP q) B*prod v B)*((1-q)*prod (plusP q) B*
          (partialSum (prod (ratio q u)) (-q) B - 1)) := by grind
    _ = _ := by rw [h₀, invU, ← h₁]; grind

private theorem euler_double (q : R) (m : Nat) :
    prod (minusP (q*q)) m = prod (minusP q) m * prod (plusP q) m := by
  induction m with
  | zero => simp only [prod]; grind
  | succ m ih =>
    rw [prod_succ, ih, prod_succ (minusP q), prod_succ (plusP q)]
    unfold minusP plusP
    rw [power_mul]
    grind

theorem corrected_eta_quotient (q : R) (N : Nat) (hn : q^(N+1)=0) :
    (prod (minusP (q*q)) (N+1))^2 * ev q corrected (N+1) =
      (prod (minusP q) (N+1))^3 := by
  rw [euler_double]
  calc
    _ = (prod (minusP q) (N+1))^2 *
        ((prod (plusP q) (N+1))^2 * ev q corrected (N+1)) := by grind
    _ = _ := by rw [corrected_euler _ _ hn]; grind


private theorem modfactor_eval (q : R) (N j : Nat) (hn : q^(N+1)=0) (a : Int)
    (f : Nat → Int) :
    ev q (mulBinomial j a f) (N+1) = (1+(a:R)*q^j)*ev q f (N+1) := by
  change ev q (fun d => f d + a*shift j f d) _ = _
  rw [ev_add, ev_mul, ev_shift _ _ _ _ hn]; grind

private theorem divfactor_eval (q : R) (N j : Nat) (hn : q^(N+1)=0) (hj : 0<j)
    (a : Int) (f : Nat → Int) :
    (1+(a:R)*q^j)*ev q (divideBinomial j hj a f) (N+1) = ev q f (N+1) := by
  rw [← modfactor_eval q N j hn, mulBinomial_divideBinomial]

private theorem repo_eval (q : R) (N J : Nat) (hn : q^(N+1)=0) :
    (prod (plusP q) J)^2*ev q (QuantumRadial.crankEuler (-1:Int) (-1) J) (N+1) =
      prod (minusP q) J := by
  induction J with
  | zero => rw [QuantumRadial.crankEuler, ev_single]; simp only [prod]; grind
  | succ j ih =>
    simp only [QuantumRadial.crankEuler, Int.neg_neg, prod_succ]
    let f := QuantumRadial.crankEuler (-1:Int) (-1) j
    let a := mulBinomial (j+1) (-1) f
    let b := divideBinomial (j+1) (by omega) 1 a
    change (prod (plusP q) j * plusP q j)^2 *
      ev q (divideBinomial (j+1) (by omega) 1 b) _ = _
    have h₁ := divfactor_eval q N (j+1) hn (by omega) 1 b
    have h₂ := divfactor_eval q N (j+1) hn (by omega) 1 a
    have h₃ := modfactor_eval q N (j+1) hn (-1) f
    rw [Ring.intCast_one, Semiring.one_mul] at h₁ h₂
    rw [Ring.intCast_neg_one] at h₃
    change plusP q j * ev q _ _ = ev q b _ at h₁
    change plusP q j * ev q b _ = ev q a _ at h₂
    change ev q a _ = _ at h₃
    change _ * ev q f _ = _ at ih
    calc
      _ = (prod (plusP q) j)^2 * (plusP q j * (plusP q j * ev q (divideBinomial (j+1) (by omega) 1 b) (N+1))) := by grind
      _ = (1+(-1)*q^(j+1))*((prod (plusP q) j)^2*ev q f (N+1)) := by rw [h₁,h₂,h₃]; grind
      _ = _ := by rw [ih]; unfold minusP; grind

private theorem factor_stable {q : R} {N : Nat} (hn : q^(N+1)=0) (J : Nat) (hj : N ≤ J) :
    prod (plusP q) J = prod (plusP q) N ∧ prod (minusP q) J = prod (minusP q) N := by
  induction J with
  | zero =>
    have e : N=0 := by omega
    subst N; exact ⟨rfl,rfl⟩
  | succ j ih =>
    by_cases e : N=j+1
    · subst N; exact ⟨rfl,rfl⟩
    · obtain ⟨a,b⟩ := ih (by omega)
      have pw : q^(j+1)=0 := by
        have le : j+1=(N+1)+(j-N) := by omega
        rw [le, Semiring.pow_add, hn]; grind
      rw [prod_succ, prod_succ (minusP q), a,b, plusP,minusP,pw]
      constructor <;> grind

private theorem ev_repo_eq (q : R) (N J : Nat) (hn : q^(N+1)=0) (hj : N ≤ J) :
    ev q corrected (N+1) = ev q (QuantumRadial.crankEuler (-1:Int) (-1) J) (N+1) := by
  have a := corrected_euler q N hn
  have b := repo_eval q N J hn
  let v := fun i => geometric (-(q^(i+1))) (N+1)
  have hv (i : Nat) : plusP q i*v i=1 := by
    change (1+q^(i+1))*geometric _ (N+1)=1
    rw [show 1+q^(i+1) = 1-(-(q^(i+1))) by grind, geometric_clears]
    have e : -(q^(i+1))=q*(-q^i) := by rw [Semiring.pow_succ]; grind
    rw [e, nil_multiple _ _ _ hn]; grind
  have ⟨p,m⟩ := factor_stable hn J hj
  have ⟨p',m'⟩ := factor_stable hn (N+1) (by omega)
  rw [p,m] at b
  rw [p',m'] at a
  have inv := prod_cancel _ _ hv N
  have inv2 : (prod (plusP q) N)^2*(prod v N)^2=1 := by
    calc
      _ = (prod (plusP q) N * prod v N)^2 := by grind
      _ = _ := by rw [inv]; grind
  rw [recover _ _ _ _ inv2 a, recover _ _ _ _ inv2 b]

private theorem ev_top (q : R) (f g : Nat → Int) (n : Nat) (h : ∀ i<n, f i=g i) :
    ev q f (n+1) - ev q g (n+1) = q^n*((f n - g n : Int):R) := by
  induction n generalizing f g with
  | zero => simp only [ev, Semiring.pow_zero, Ring.intCast_sub]; grind
  | succ n ih =>
    have sub := ih (fun d => f (d+1)) (fun d => g (d+1)) (fun d hd => h _ (by omega))
    rw [ev.eq_2 q f (n+1), ev.eq_2 q g (n+1), h 0 (by omega), Semiring.pow_succ]
    grind

attribute [local instance] Semiring.natCast

private theorem fin_cast_in_window {L : Nat} [NeZero L] (a : Int) (ha : a.natAbs<L)
    (h : (a : Fin L)=0) : a=0 := by
  change Fin.intCast a = 0 at h
  unfold Fin.intCast at h
  split at h
  · have e := congrArg Fin.val h
    simp only [Fin.val_ofNat, Fin.val_zero, Nat.mod_eq_of_lt ha] at e
    omega
  · have z : Fin.ofNat L a.natAbs = 0 := by
      have e := congrArg Neg.neg h
      simpa only [AddCommGroup.neg_neg, AddCommGroup.neg_zero] using e
    have e := congrArg Fin.val z
    simp only [Fin.val_ofNat, Fin.val_zero, Nat.mod_eq_of_lt ha] at e
    omega

/-- Recover the next integer coefficient from nilpotent evaluations once all previous
coefficients agree. The modulus for the separating test can depend on the discrepancy. -/
theorem eq_at_of_nilpotent_eval (f g : Nat → Int) (n : Nat)
    (lower : ∀ i<n, f i=g i)
    (equalEval : ∀ (L : Nat) [NeZero L] (q : Fin L), q^(n+1)=0 →
      ev q f (n+1) = ev q g (n+1)) : f n=g n := by
  let D := f n-g n
  let b := D.natAbs+2
  let L := b^(n+1)
  have hb : 0<b := by dsimp [b]; omega
  have hp : 0<b^n := Nat.pow_pos hb
  letI : NeZero L := ⟨Nat.ne_of_gt (Nat.pow_pos hb)⟩
  let q : Fin L := (b : Fin L)
  have hn : q^(n+1)=0 := by
    change (b:Fin L)^(n+1)=0
    rw [← Semiring.natCast_pow]
    apply Fin.ext
    change L%L=0
    exact Nat.mod_self L
  have eq := equalEval L q hn
  change ev q f (n+1)=ev q g (n+1) at eq
  have e := ev_top q f g n lower
  rw [eq] at e
  have z : q^n*(D:Fin L)=0 := by rw [← e, AddCommGroup.sub_self]
  have castZ : (((b^n:Nat):Int)*D : Int) = 0 := by
    apply fin_cast_in_window (L := L)
    · rw [Int.natAbs_mul, Int.natAbs_natCast]
      change b^n * D.natAbs < b^(n+1)
      rw [Nat.pow_succ]
      exact Nat.mul_lt_mul_of_pos_left (by dsimp [b]; omega) hp
    · rw [Ring.intCast_mul, Ring.intCast_natCast, Semiring.natCast_pow]
      exact z
  have nonzero : ((b^n : Nat) : Int) ≠ 0 := by omega
  have eD : D=0 := (Int.mul_eq_zero.mp castZ).resolve_left nonzero
  omega

/-- A finite Euler product at a nilpotent base can be canceled even over a ring
with zero divisors. -/
theorem cancel_euler_square (q : R) (D N : Nat) (hn : q^(D+1)=0) (x y : R)
    (h : (prod (minusP q) N)^2*x = (prod (minusP q) N)^2*y) : x=y := by
  let inv := fun i : Nat => geometric (q^(i+1)) (D+1)
  have hi (i : Nat) : minusP q i*inv i = 1 := by
    change (1-q^(i+1))*geometric _ _ = 1
    rw [geometric_clears]
    have e : q^(i+1)=q*q^i := by rw [Semiring.pow_succ]; grind
    rw [e, nil_multiple _ _ _ hn]; grind
  have hprod := prod_cancel _ _ hi N
  have hi2 : (prod (minusP q) N)^2 * (prod inv N)^2 = 1 := by
    calc
      _ = (prod (minusP q) N * prod inv N)^2 := by grind
      _ = _ := by rw [hprod]; grind
  exact (recover _ _ _ _ hi2 h).trans (recover _ _ _ _ hi2 rfl).symm

/-- All integer coefficients of the literal corrected ordinary crank agree with
the repository's Euler product once its cutoff covers the requested degree. -/
theorem corrected_eq_crankEuler (n J : Nat) (hj : n ≤ J) :
    corrected n = QuantumRadial.crankEuler (-1:Int) (-1) J n := by
  induction n using Nat.strongRecOn with
  | ind n ih =>
    exact eq_at_of_nilpotent_eval _ _ n (fun i hi => ih i hi (by omega))
      (fun _ _ q hq => ev_repo_eq q n J hq hj)

/-- Same identity with the literal list sum and the signed singleton visible. -/
theorem ordinary_parity_product (n J : Nat) (hj : n ≤ J) :
    ((partitions n).map (fun p => if crank p % 2 = 0 then (1:Int) else -1)).sum -
      (if n=1 then 2 else 0) = QuantumRadial.crankEuler (-1:Int) (-1) J n :=
  corrected_eq_crankEuler n J hj

end KElimination.CrankParityProduct

#print axioms KElimination.CrankParityProduct.ev_shift
#print axioms KElimination.CrankParityProduct.corrected_euler
#print axioms KElimination.CrankParityProduct.corrected_eta_quotient
#print axioms KElimination.CrankParityProduct.corrected_eq_crankEuler
#print axioms KElimination.CrankParityProduct.ordinary_parity_product
#print axioms KElimination.CrankParityProduct.ev_congr
#print axioms KElimination.CrankParityProduct.nil_multiple
#print axioms KElimination.CrankParityProduct.eq_at_of_nilpotent_eval
#print axioms KElimination.CrankParityProduct.cancel_euler_square
