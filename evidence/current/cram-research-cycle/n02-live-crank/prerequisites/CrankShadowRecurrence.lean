import CrankParityProduct
import MockThetaShadow

/-! A triangular logarithmic-derivative recurrence for the corrected ordinary crank
after multiplication by the Euler square. All operations below are formal over ℤ. -/
namespace KElimination.CrankShadowRecurrence

open MockTheta CrankParitySectors CrankParityProduct QuantumRadial

abbrev Seq := Nat → Int

private def add (f g : Seq) : Seq := fun n => f n + g n
private def scale (a : Int) (f : Seq) : Seq := fun n => a * f n
def degree (f : Seq) : Seq := fun n => (n:Int) * f n

private theorem shift_swap (j k : Nat) (f : Seq) :
    shift j (shift k f) = shift k (shift j f) := by
  funext n
  simp only [shift]
  split <;> split <;> (repeat' split) <;> first | rfl | (congr 1 <;> omega) | omega

private theorem mul_add (j : Nat) (u : Int) (f g : Seq) :
    mulBinomial j u (add f g) = add (mulBinomial j u f) (mulBinomial j u g) := by
  funext n; simp only [mulBinomial, shift, add]; split <;> grind

private theorem mul_scale (j : Nat) (u a : Int) (f : Seq) :
    mulBinomial j u (scale a f) = scale a (mulBinomial j u f) := by
  funext n; simp only [mulBinomial, shift, scale]; split <;> grind

private theorem shift_mul (k j : Nat) (u : Int) (f : Seq) :
    shift k (mulBinomial j u f) = mulBinomial j u (shift k f) := by
  funext n
  have h := congrFun (shift_swap k j f) n
  simp only [mulBinomial, shift] at *
  split <;> (repeat' split) <;> grind

private theorem mul_swap (k j : Nat) (v u : Int) (f : Seq) :
    mulBinomial k v (mulBinomial j u f) = mulBinomial j u (mulBinomial k v f) := by
  funext n
  simp only [mulBinomial]
  have h := congrFun (shift_mul k j u f) n
  have h' := congrFun (shift_mul j k v f) n
  simp only [mulBinomial] at h h'
  rw [h, h', shift_swap]; grind

private theorem div_mul (k : Nat) (v : Int) (j : Nat) (hj : 0<j) (u : Int) (f : Seq) :
    divideBinomial j hj u (mulBinomial k v f) =
      mulBinomial k v (divideBinomial j hj u f) := by
  apply mulBinomial_injective j hj u
  rw [mulBinomial_divideBinomial, mul_swap j k, mulBinomial_divideBinomial]

/-- Coefficients of qʲ f/(1+u qʲ). The positive index makes this strictly triangular. -/
def lam (j : Nat) (hj : 0<j) (u : Int) (f : Seq) := shift j (divideBinomial j hj u f)

private theorem lam_mul (j : Nat) (hj : 0<j) (u : Int) (k : Nat) (v : Int) (f : Seq) :
    lam j hj u (mulBinomial k v f) = mulBinomial k v (lam j hj u f) := by
  unfold lam
  rw [div_mul, shift_mul]

private theorem leibniz (j : Nat) (u : Int) (f : Seq) :
    degree (mulBinomial j u f) =
      add (mulBinomial j u (degree f)) (scale ((j:Int)*u) (shift j f)) := by
  funext n
  simp only [degree, add, scale, mulBinomial, shift]
  by_cases h : j≤n
  · simp only [if_pos h, Int.natCast_sub h]; grind
  · simp [h]

private structure Factor where
  index : Nat
  positive : 0 < index
  u : Int
  inverse : Bool

private def applyFactor (p : Factor) (f : Seq) : Seq :=
  if p.inverse then divideBinomial p.index p.positive p.u f else mulBinomial p.index p.u f

private def chain : List Factor → Seq → Seq
  | [], f => f
  | p::ps, f => applyFactor p (chain ps f)

private def logSum : List Factor → Seq → Seq
  | [], _ => fun _ => 0
  | p::ps, f =>
    add (logSum ps f) (scale (if p.inverse then -((p.index:Int)*p.u) else (p.index:Int)*p.u)
      (lam p.index p.positive p.u f))

private theorem log_mul (ps : List Factor) (j : Nat) (u : Int) (f : Seq) :
    logSum ps (mulBinomial j u f) = mulBinomial j u (logSum ps f) := by
  induction ps with
  | nil => funext n; simp [logSum, mulBinomial, shift]
  | cons p ps ih => rw [logSum, logSum, mul_add, mul_scale, ← ih, lam_mul]

private theorem chain_log (ps : List Factor) :
    degree (chain ps oneSeries) = logSum ps (chain ps oneSeries) := by
  induction ps with
  | nil => funext n; simp [chain, logSum, degree, oneSeries]; split <;> simp_all
  | cons p ps ih =>
    rcases p with ⟨j,hj,u,inv⟩
    let f := chain ps (oneSeries : Seq)
    change degree f = logSum ps f at ih
    cases inv with
    | false =>
      change degree (mulBinomial j u f) =
        add (logSum ps (mulBinomial j u f)) (scale ((j:Int)*u) (lam j hj u (mulBinomial j u f)))
      rw [leibniz, ih, log_mul, lam, divideBinomial_mulBinomial]
    | true =>
      let g := divideBinomial j hj u f
      have mg : mulBinomial j u g = f := mulBinomial_divideBinomial j hj u f
      have lhs := leibniz j u g
      rw [mg, ih, ← mg, log_mul] at lhs
      change degree g = add (logSum ps g) (scale (-((j:Int)*u)) (lam j hj u g))
      apply mulBinomial_injective j hj u
      rw [mul_add, mul_scale, ← lam_mul, lam, divideBinomial_mulBinomial]
      funext n
      have eq := congrFun lhs n
      simp only [add, scale] at *
      grind

private def minusF (i : Nat) : Factor := ⟨i+1, by omega, -1, false⟩
private def plusInv (i : Nat) : Factor := ⟨i+1, by omega, 1, true⟩

private def crankFactors : Nat → List Factor
  | 0 => []
  | i+1 => plusInv i :: plusInv i :: minusF i :: crankFactors i

private def squareFactors : Nat → List Factor
  | 0 => []
  | i+1 => minusF i :: minusF i :: squareFactors i

private theorem crank_chain (J : Nat) :
    chain (crankFactors J) oneSeries = crankEuler (-1:Int) (-1) J := by
  induction J with
  | zero => rfl
  | succ i ih => simp only [crankFactors, chain, ih, crankEuler]; rfl

private theorem chain_append (ps qs : List Factor) (f : Seq) :
    chain (ps++qs) f = chain ps (chain qs f) := by
  induction ps with
  | nil => rfl
  | cons p ps ih => simp only [List.cons_append, chain, ih]

private theorem logs_append (ps qs : List Factor) (f : Seq) (n : Nat) :
    logSum (ps++qs) f n = logSum ps f n + logSum qs f n := by
  induction ps with
  | nil => simp [logSum]
  | cons p ps ih => simp only [List.cons_append, logSum, add, ih]; omega

/-- Multiply by the first J factors of E(q)². -/
def eulerSquare : Nat → Seq → Seq
  | 0, f => f
  | j+1, f => mulBinomial (j+1) (-1) (mulBinomial (j+1) (-1) (eulerSquare j f))

private theorem square_chain (J : Nat) (f : Seq) : chain (squareFactors J) f = eulerSquare J f := by
  induction J with
  | zero => rfl
  | succ j ih => simp only [squareFactors, chain, ih, eulerSquare]; rfl

/-- The signed ordinary crank with its singleton correction and the Euler-square weight. -/
def weighted (J : Nat) := eulerSquare J corrected

/-- Logarithmic derivative kernel, represented through division by binomials with unit constant. -/
def kernel : Nat → Seq → Seq
  | 0, _ => fun _ => 0
  | j+1, f => fun n => kernel j f n - ((j+1 : Nat):Int) *
      (3*lam (j+1) (by omega) (-1) f n + 2*lam (j+1) (by omega) 1 f n)

private theorem logs_kernel (J : Nat) (f : Seq) (n : Nat) :
    logSum (squareFactors J ++ crankFactors J) f n = kernel J f n := by
  rw [logs_append]
  induction J with
  | zero => rfl
  | succ j ih =>
    simp only [squareFactors, crankFactors, logSum, minusF, plusInv, Bool.false_eq_true,
      if_false, if_true, add, scale, kernel]
    grind

private theorem mul_prefix (j : Nat) (u : Int) {f g : Seq} (N : Nat)
    (h : ∀ i≤N, f i=g i) : ∀ i≤N, mulBinomial j u f i = mulBinomial j u g i := by
  intro i hi; simp only [mulBinomial, shift]; split <;> simp [h i hi, h (i-j) (by omega)]

private theorem square_prefix (J N : Nat) (f g : Seq) (h : ∀ i≤N, f i=g i) :
    ∀ i≤N, eulerSquare J f i = eulerSquare J g i := by
  induction J with
  | zero => exact h
  | succ j ih => exact mul_prefix _ _ N (mul_prefix _ _ N ih)

private theorem div_prefix (j : Nat) (hj : 0<j) (u : Int) (f g : Seq) (N : Nat)
    (h : ∀ i≤N, f i=g i) : ∀ i≤N, divideBinomial j hj u f i = divideBinomial j hj u g i := by
  intro i
  induction i using Nat.strongRecOn with
  | ind i ih =>
    intro hi
    by_cases e : j≤i
    · rw [divideBinomial_at_or_above _ _ _ _ _ e, divideBinomial_at_or_above _ _ _ g _ e,
        h i hi, ih (i-j) (by omega) (by omega)]
    · rw [divideBinomial_below _ _ _ _ _ (by omega), divideBinomial_below _ _ _ g _ (by omega), h i hi]

private theorem lam_prior (j : Nat) (hj : 0<j) (u : Int) (f g : Seq) (n : Nat)
    (h : ∀ d<n, f d=g d) : lam j hj u f n = lam j hj u g n := by
  simp only [lam, shift]
  split
  · exact div_prefix _ _ _ f g (n-j) (fun i hi => h i (by omega)) _ (by omega)
  · rfl

theorem kernel_prior (J : Nat) (f g : Seq) (n : Nat) (h : ∀ d<n, f d=g d) :
    kernel J f n = kernel J g n := by
  induction J with
  | zero => rfl
  | succ j ih =>
    simp only [kernel, ih, lam_prior (j+1) (by omega) (-1) f g n h, lam_prior (j+1) (by omega) 1 f g n h]

theorem weighted_recurrence (J n : Nat) (hn : n≤J) :
    (n:Int)*weighted J n = kernel J (weighted J) n := by
  let fs := squareFactors J ++ crankFactors J
  let v := chain fs (oneSeries : Seq)
  have h : ∀ d≤n, weighted J d = v d := by
    dsimp [v, fs]
    rw [chain_append, crank_chain, square_chain]
    exact square_prefix J n _ _ (fun i hi => corrected_eq_crankEuler i J (by omega))
  have e := congrFun (chain_log fs) n
  change (n:Int)*v n = logSum (squareFactors J ++ crankFactors J) v n at e
  rw [logs_kernel] at e
  rw [h n (by omega), kernel_prior J (weighted J) v n (fun i hi => h i (by omega)), e]

/-- Equality on a whole prefix is equivalent to its constant term and the triangular recurrence. -/
theorem prefix_iff_recurrence (J : Nat) (candidate : Seq) :
    (∀ n≤J, candidate n = weighted J n) ↔
      candidate 0 = weighted J 0 ∧ (∀ n : Nat, 0<n → n≤J → (n:Int)*candidate n = kernel J candidate n) := by
  constructor
  · intro h; refine ⟨h 0 (by omega), ?_⟩
    intro n _ hn
    rw [h n hn, kernel_prior J candidate (weighted J) n (fun i hi => h i (by omega)), weighted_recurrence J n hn]
  · rintro ⟨hc,hr⟩ n
    induction n using Nat.strongRecOn with
    | ind n ih =>
      intro hn
      by_cases z : n=0
      · subst n; exact hc
      · have e := hr n (by omega) hn
        rw [kernel_prior J candidate (weighted J) n (fun i hi => ih i hi (by omega)),
          ← weighted_recurrence J n hn] at e
        exact Int.eq_of_mul_eq_mul_left (by omega : (n:Int)≠0) e

open ResidueSeries

private theorem sum_front (m : Nat) (f : Nat → Int) :
    sumBelow (m+1) f = f 0 + sumBelow m (fun k => f (k+1)) := by
  induction m with
  | zero => simp [sumBelow]
  | succ m ih => rw [sumBelow_succ, ih, sumBelow_succ m]; omega

private def multiples (j : Nat) (u : Int) (f : Seq) (n m : Nat) : Int :=
  sumBelow m (fun k => (-u)^k * f (n-(k+1)*j))

private theorem multiples_succ (j : Nat) (u : Int) (f : Seq) (n m : Nat) :
    multiples j u f n (m+1) = f (n-j) - u*multiples j u f (n-j) m := by
  unfold multiples
  rw [sum_front]
  simp only [Int.pow_zero, Nat.zero_add, Nat.one_mul, Int.one_mul]
  have eq : (fun k : Nat => (-u)^(k+1)*f (n-(k+1+1)*j)) =
      (fun k => (-u)*((-u)^k*f ((n-j)-(k+1)*j))) := by
    funext k
    have e : n-(k+1+1)*j = (n-j)-(k+1)*j := by
      rw [Nat.succ_mul]; omega
    rw [e, Int.pow_succ]; grind
  rw [eq, sumBelow_mul_left]
  grind

theorem lam_eq_multiples (j : Nat) (hj : 0<j) (u : Int) (f : Seq) (n : Nat) :
    lam j hj u f n = sumBelow (n/j) (fun k => (-u)^k * f (n-(k+1)*j)) := by
  change lam j hj u f n = multiples j u f n (n/j)
  induction n using Nat.strongRecOn with
  | ind n ih =>
    by_cases h : j≤n
    · rw [Nat.div_eq_sub_div hj h, multiples_succ, ← ih (n-j) (by omega)]
      have eq := congrFun (mulBinomial_divideBinomial j hj u f) (n-j)
      change divideBinomial j hj u f (n-j) + u * lam j hj u f (n-j) = _ at eq
      change shift j (divideBinomial j hj u f) n = _
      rw [shift, if_pos h]; omega
    · simp [lam, shift, h, multiples, Nat.div_eq_of_lt (show n<j by omega), sumBelow]

/-- Sum over positive j≤J and m≤n/j, with m=k+1 in the zero-based inner sum. -/
def divisorAction (J : Nat) (f : Seq) (n : Nat) : Int :=
  sumBelow J (fun i => -((i+1:Nat):Int) * sumBelow (n/(i+1))
    (fun k => (3+2*(-1:Int)^k)*f (n-(k+1)*(i+1))))

theorem kernel_eq_divisorAction (J : Nat) (f : Seq) (n : Nat) :
    kernel J f n = divisorAction J f n := by
  induction J with
  | zero => rfl
  | succ j ih =>
    simp only [kernel, ih, lam_eq_multiples]
    unfold divisorAction
    rw [sumBelow_succ j]
    have e : sumBelow (n/(j+1)) (fun k => (3+2*(-1:Int)^k)*f (n-(k+1)*(j+1))) =
        3*sumBelow (n/(j+1)) (fun k => (-(-1:Int))^k*f (n-(k+1)*(j+1))) +
        2*sumBelow (n/(j+1)) (fun k => (-(1:Int))^k*f (n-(k+1)*(j+1))) := by
      rw [← sumBelow_mul_left, ← sumBelow_mul_left, ← sumBelow_add]
      apply sumBelow_congr
      intro k _
      simp only [Int.neg_neg, Int.one_pow, Int.one_mul]
      grind
    rw [e]; grind

private theorem weighted_zero (J : Nat) : weighted J 0 = 1 := by
  induction J with
  | zero =>
    change corrected 0 = 1
    simp [corrected, ordinary, PartitionCrank11.partitions, PartitionCrank11.partitionsAtMost,
      total, paritySign, PartitionCrank11.crank]
  | succ j ih =>
    change mulBinomial _ _ (mulBinomial _ _ (eulerSquare j corrected)) 0 = _
    simpa [mulBinomial, shift] using ih

/-- The normalized square-supported shadow already defined in the repository. -/
def unary (n : Nat) : Int := MockThetaShadow.shadowCoeff (24*n+1)

private theorem unary_zero : unary 0 = 1 := by
  change MockThetaShadow.shadowCoeff (1*1) = _
  rw [MockThetaShadow.shadowCoeff_square]; rfl

/-- Exact remaining condition on the independently defined shadow in each finite prefix. -/
theorem unary_prefix_iff_divisor_recurrence (J : Nat) :
    (∀ n≤J, unary n = weighted J n) ↔
      (∀ n : Nat, 0<n → n≤J → (n:Int)*unary n = divisorAction J unary n) := by
  rw [prefix_iff_recurrence, unary_zero, weighted_zero]
  simp only [true_and, kernel_eq_divisorAction, eq_self]

private theorem divisor_stable (J n : Nat) (hn : n≤J) (f : Seq) :
    divisorAction J f n = divisorAction n f n := by
  unfold divisorAction
  apply ResidueSeries.sumBelow_eq_of_tail_zero _ _ _ hn
  intro i hi _
  rw [Nat.div_eq_of_lt (by omega : n<i+1)]
  simp [sumBelow]

/-- A single identity at each positive degree is equivalent to the full shadow comparison. -/
theorem all_shadow_iff_divisor_recurrence :
    (∀ J n : Nat, n≤J → unary n = weighted J n) ↔
      (∀ n : Nat, 0<n → (n:Int)*unary n = divisorAction n unary n) := by
  constructor
  · intro h n hn
    exact (unary_prefix_iff_divisor_recurrence n).mp (h n) n hn (by omega)
  · intro h J
    apply (unary_prefix_iff_divisor_recurrence J).mpr
    intro n hn hJ
    rw [divisor_stable J n hJ, h n hn]

end KElimination.CrankShadowRecurrence

#print axioms KElimination.CrankShadowRecurrence.kernel_prior
#print axioms KElimination.CrankShadowRecurrence.weighted_recurrence
#print axioms KElimination.CrankShadowRecurrence.prefix_iff_recurrence
#print axioms KElimination.CrankShadowRecurrence.lam_eq_multiples
#print axioms KElimination.CrankShadowRecurrence.kernel_eq_divisorAction
#print axioms KElimination.CrankShadowRecurrence.unary_prefix_iff_divisor_recurrence
#print axioms KElimination.CrankShadowRecurrence.all_shadow_iff_divisor_recurrence
