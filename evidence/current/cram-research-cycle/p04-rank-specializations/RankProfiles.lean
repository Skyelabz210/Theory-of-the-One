import RankHooks
import MockTheta

namespace KElimination.RankSeries

/-- The sum of a signed integer observable over a literal finite list. -/
def total (f : α → Int) : List α → Int
  | [] => 0
  | x :: l => f x + total f l

theorem total_append (f : α → Int) (l t : List α) :
    total f (l ++ t) = total f l + total f t := by
  induction l with
  | nil => simp [total]
  | cons a l ih => simp [total,ih,Int.add_assoc]

theorem total_map (f : α → β) (g : β → Int) (l : List α) :
    total g (l.map f) = total (fun a => g (f a)) l := by
  induction l <;> simp [total, *]

theorem total_neg (f : α → Int) (l : List α) : total (fun a => - f a) l = - total f l := by
  induction l <;> simp [total, *] <;> omega

theorem total_perm {l t : List α} (p : l.Perm t) (f : α → Int) : total f l = total f t := by
  induction p <;> simp_all [total] <;> omega

def paritySign (k : Int) : Int := if k % 2 = 0 then 1 else -1

private theorem sign_succ (k : Int) : paritySign (k+1) = -paritySign k := by
  unfold paritySign
  split <;> split <;> omega

/-- Every power of the self-inverse unit -1 is determined by parity, also at negative ranks. -/
theorem sign_eq_unit_power (k : Int) : paritySign k = (-1 : Int)^k.natAbs := by
  have h : ∀ n : Nat, paritySign (n : Int) = (-1 : Int)^n := by
    intro n
    induction n with
    | zero => rfl
    | succ n ih => rw [Int.natCast_succ,sign_succ,ih,Int.pow_succ]; simp
  cases k with
  | ofNat n => exact h n
  | negSucc n =>
    change paritySign (.negSucc n) = (-1 : Int)^(n+1)
    rw [← h]
    unfold paritySign
    split <;> split <;> omega

theorem sign_split (k : Int) (x y : Nat) :
    paritySign (k + (x : Int) - y) = paritySign x * (paritySign y * paritySign k) := by
  unfold paritySign
  split <;> split <;> split <;> split <;> omega

private def next (v : Nat × α) : Nat × α := (v.1+1,v.2)

/-- Adjoin a free multiplicity of parts of size j at fixed remaining degree. -/
def coins (j : Nat) (hj : 0 < j) (base : Nat → List α) (n : Nat) : List (Nat × α) :=
  (base n).map (fun a => (0,a)) ++
    if j ≤ n then (coins j hj base (n-j)).map next else []
termination_by n
decreasing_by omega

theorem mem_coins (j : Nat) (hj : 0 < j) (base : Nat → List α) (n x : Nat) (a : α) :
    (x,a) ∈ coins j hj base n ↔ ∃ k, a ∈ base k ∧ k+j*x=n := by
  rw [coins]
  by_cases h : j ≤ n
  · rw [if_pos h,List.mem_append]
    cases x with
    | zero =>
      simp [List.mem_map,next]
    | succ x =>
      have key : (∃ v, v ∈ coins j hj base (n-j) ∧ next v = (x+1,a)) ↔
          (x,a) ∈ coins j hj base (n-j) := by simp [next]
      simp only [List.mem_map] at *
      rw [key,mem_coins j hj base (n-j) x a]
      simp [Nat.mul_succ]
      constructor <;> rintro ⟨k,hk,he⟩ <;> exact ⟨k,hk,by omega⟩
  · rw [if_neg h,List.append_nil]
    cases x with
    | zero => simp
    | succ x =>
      simp [Nat.mul_succ]
      intro k _; omega
termination_by n
decreasing_by omega

theorem coins_nodup (j : Nat) (hj : 0 < j) (base : Nat → List α) (hb : ∀ k, (base k).Nodup)
    (n : Nat) : (coins j hj base n).Nodup := by
  rw [coins]
  have left : ((base n).map (fun a => ((0 : Nat),a))).Nodup :=
    (hb n).map _ (fun _ _ h he => h (congrArg Prod.snd he))
  split
  next h =>
    apply List.nodup_append.mpr
    refine ⟨left,(coins_nodup j hj base hb (n-j)).map next (by
      intro a b hab he; cases a; cases b; simp [next] at he; grind),?_⟩
    intro a ha b hb' he
    obtain ⟨_,_,rfl⟩ := List.mem_map.mp ha
    obtain ⟨_,_,rfl⟩ := List.mem_map.mp hb'
    simp [next] at he
  next => simpa using left
termination_by n
decreasing_by omega

/-- One free multiplicity, weighted by its parity, is literal formal division by 1+q^j. -/
theorem coins_series (j : Nat) (hj : 0 < j) (base : Nat → List α) (f : α → Int) (n : Nat) :
    total (fun v => paritySign v.1 * f v.2) (coins j hj base n) =
      MockTheta.divideBinomial j hj 1 (fun k => total f (base k)) n := by
  rw [coins,total_append,total_map]
  have hzero : (fun a => paritySign (0 : Nat) * f a) = f := by
    funext a; simp [paritySign]
  rw [hzero]
  by_cases h : j ≤ n
  · rw [if_pos h,total_map, MockTheta.divideBinomial_at_or_above _ _ _ _ _ h]
    have flip : (fun v : Nat × α => paritySign (next v).1 * f (next v).2) =
        fun v => -(paritySign v.1 * f v.2) := by
      funext v; simp [next,sign_succ,Int.neg_mul]
    rw [flip,total_neg,coins_series j hj base f (n-j)]
    simp [Int.sub_eq_add_neg]
  · rw [if_neg h,MockTheta.divideBinomial_below _ _ _ _ _ (by omega)]
    simp [total]
termination_by n
decreasing_by omega

private def join (v : Nat × (Nat × Code)) : Code := v.2.2 ++ [(v.1,v.2.1)]

def profiles : Nat → Nat → List Code
  | 0, n => if n=0 then [[]] else []
  | d+1, n => (coins (d+1) (by omega) (coins (d+1) (by omega) (profiles d)) n).map join

private theorem join_inj {u v : Nat × (Nat × Code)} (h : join u = join v) : u=v := by
  obtain ⟨hu,hv⟩ := List.append_singleton_inj.mp h
  rcases u with ⟨a,b,t⟩
  rcases v with ⟨x,y,s⟩
  simp_all

theorem profiles_nodup (d n : Nat) : (profiles d n).Nodup := by
  induction d generalizing n with
  | zero => simp [profiles]; split <;> simp
  | succ d ih =>
    exact (coins_nodup _ _ _ (coins_nodup _ _ _ ih) n).map join (fun _ _ h he => h (join_inj he))

theorem mem_profiles (d n : Nat) (cs : Code) :
    cs ∈ profiles d n ↔ cs.length=d ∧ cost cs=n := by
  induction d generalizing n cs with
  | zero =>
    by_cases h : n=0 <;> cases cs <;> simp [profiles,cost,h] <;> omega
  | succ d ih =>
    constructor
    · intro h
      obtain ⟨⟨x,y,t⟩,hm,rfl⟩ := List.mem_map.mp h
      obtain ⟨k,hk,he⟩ := (mem_coins _ _ _ _ _ _).mp hm
      obtain ⟨l,hl,hf⟩ := (mem_coins _ _ _ _ _ _).mp hk
      obtain ⟨hd,hc⟩ := (ih l t).mp hl
      simp [join,(cost_snoc t x y).2,hd,hc,Nat.mul_add]
      omega
    · rintro ⟨hd,hc⟩
      rcases List.eq_nil_or_concat cs with he | ⟨t,⟨x,y⟩,he⟩
      · simp [he] at hd
      · rw [List.concat_eq_append] at he
        subst cs
        have hl : t.length=d := by simpa using hd
        rw [(cost_snoc t x y).2,hl,Nat.mul_add] at hc
        apply List.mem_map.mpr
        refine ⟨(x,y,t),(mem_coins _ _ _ _ _ _).mpr ⟨cost t+(d+1)*y,?_,by omega⟩,rfl⟩
        exact (mem_coins _ _ _ _ _ _).mpr ⟨cost t,(ih _ _).mpr ⟨hl,rfl⟩,rfl⟩

theorem profiles_series (d n : Nat) :
    total (fun cs => paritySign (excess cs)) (profiles d n) =
      (MockTheta.inverseSquaredPochhammer d n : Int) := by
  induction d generalizing n with
  | zero =>
    by_cases h : n=0 <;> simp [profiles,MockTheta.inverseSquaredPochhammer,MockTheta.oneSeries,
      total,excess,paritySign,h]
  | succ d ih =>
    rw [profiles,total_map]
    have weight : (fun v => paritySign (excess (join v))) =
        fun v : Nat × (Nat × Code) => paritySign v.1 * (paritySign v.2.1 * paritySign (excess v.2.2)) := by
      funext v
      exact (congrArg paritySign (excess_snoc _ _ _)).trans (sign_split _ _ _)
    rw [weight,coins_series _ _ _ (fun u : Nat × Code => paritySign u.1 * paritySign (excess u.2))]
    rw [show (fun k => total (fun u : Nat × Code => paritySign u.1 * paritySign (excess u.2))
        (coins (d+1) (by omega) (profiles d) k)) = MockTheta.divideBinomial (d+1) (by omega) 1
          (fun k => total (fun cs => paritySign (excess cs)) (profiles d k)) by
            funext k; exact coins_series _ _ (profiles d) (fun cs => paritySign (excess cs)) k]
    rw [show (fun k => total (fun cs => paritySign (excess cs)) (profiles d k)) =
      MockTheta.inverseSquaredPochhammer d by funext k; exact ih k]
    rfl

end KElimination.RankSeries
