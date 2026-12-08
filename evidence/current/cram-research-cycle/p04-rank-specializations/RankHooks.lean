import PartitionCrank11

namespace KElimination.RankSeries
open PartitionCrank11

abbrev Code := List (Nat × Nat)

/-- Add a new first row and first column; x and y are their excess lengths. -/
def wrap (x y : Nat) (p : List Nat) : List Nat :=
  (p.headD 0 + 1 + x) :: (p.map Nat.succ ++ List.replicate y 1)

def rows : Code → List Nat
  | [] => []
  | (x,y) :: cs => wrap x y (rows cs)

def width : Code → Nat
  | [] => 0
  | (x,y) :: cs => x + y + width cs

/-- Linear weight, with one-based depth counted from the outer hook. -/
def cost : Code → Nat
  | [] => 0
  | (x,y) :: cs => x + y + width cs + cost cs

def excess : Code → Int
  | [] => 0
  | (x,y) :: cs => (x : Int) - y + excess cs

private theorem sum_succ (p : List Nat) : (p.map Nat.succ).sum = p.sum + p.length := by
  induction p with
  | nil => rfl
  | cons a p ih => simp [ih]; omega

theorem rows_perimeter (cs : Code) :
    (rows cs).headD 0 + (rows cs).length = 2 * cs.length + width cs := by
  induction cs with
  | nil => rfl
  | cons e cs ih => rcases e with ⟨x,y⟩; simp [rows,wrap,width] at *; omega

theorem rows_area (cs : Code) : (rows cs).sum = cs.length * cs.length + cost cs := by
  induction cs with
  | nil => rfl
  | cons e cs ih =>
    rcases e with ⟨x,y⟩
    have hp := rows_perimeter cs
    simp [rows,wrap,cost,sum_succ,ih,Nat.add_mul,Nat.mul_add]
    simp at hp
    omega

theorem rows_rank (cs : Code) : rank (rows cs) = excess cs := by
  induction cs with
  | nil => rfl
  | cons e cs ih =>
    rcases e with ⟨x,y⟩
    simp [rows,wrap,rank,excess] at *
    omega

theorem cost_snoc (cs : Code) (x y : Nat) :
    width (cs ++ [(x,y)]) = width cs + (x+y) ∧
    cost (cs ++ [(x,y)]) = cost cs + (cs.length + 1) * (x+y) := by
  induction cs with
  | nil => simp [width,cost]
  | cons e cs ih =>
    rcases e with ⟨u,v⟩
    simp [width,cost,ih,Nat.succ_mul]
    omega

theorem excess_snoc (cs : Code) (x y : Nat) :
    excess (cs ++ [(x,y)]) = excess cs + (x : Int) - y := by
  induction cs with
  | nil => simp [excess]
  | cons e cs ih => rcases e with ⟨u,v⟩; simp [excess,ih]; omega

private theorem one_tail (n y : Nat) (h : 0 < n) :
    orderedBelow n (List.replicate y 1) := by
  induction y generalizing n with
  | zero => trivial
  | succ y ih => exact ⟨by decide,h,ih 1 (by decide)⟩

private theorem lifted_tail (b y : Nat) (p : List Nat) (h : orderedBelow b p) :
    orderedBelow (b+1) (p.map Nat.succ ++ List.replicate y 1) := by
  induction p generalizing b with
  | nil => exact one_tail _ _ (by omega)
  | cons a p ih => exact ⟨by omega, Nat.succ_le_succ h.2.1, ih a h.2.2⟩

private theorem ordered_head {b : Nat} {p : List Nat} (hp : orderedBelow b p) :
    orderedBelow (p.headD 0) p := by
  cases p with
  | nil => trivial
  | cons a ps => exact ⟨hp.1,Nat.le_refl _,hp.2.2⟩

private theorem relax {b h : Nat} {p : List Nat} (hp : orderedBelow b p) (hle : b ≤ h) :
    orderedBelow h p := by
  cases p with
  | nil => trivial
  | cons a ps => exact ⟨hp.1,Nat.le_trans hp.2.1 hle,hp.2.2⟩

theorem rows_ordered (cs : Code) : orderedBelow ((rows cs).headD 0) (rows cs) := by
  induction cs with
  | nil => trivial
  | cons e cs ih =>
    rcases e with ⟨x,y⟩
    exact ⟨by omega,Nat.le_refl _,relax (lifted_tail _ y _ ih) (by omega)⟩

/-- Remove the first column below the corner, recording terminal one-rows. -/
def splitTail : List Nat → List Nat × Nat
  | [] => ([],0)
  | a :: t => if a ≤ 1 then ([],t.length+1) else
      let (u,y) := splitTail t
      ((a-1) :: u,y)

private theorem split_ones (y : Nat) : splitTail (List.replicate y 1) = ([],y) := by
  cases y <;> simp [splitTail,List.replicate_succ]

private theorem split_lift {p : List Nat} {b : Nat} (hp : orderedBelow b p) (y : Nat) :
    splitTail (p.map Nat.succ ++ List.replicate y 1) = (p,y) := by
  induction p generalizing b with
  | nil => exact split_ones y
  | cons a p ih =>
    have ha : 0 < a := hp.1
    simp [splitTail,show ¬a+1 ≤ 1 by omega,ih hp.2.2]

theorem rows_injective {cs ds : Code} (h : rows cs = rows ds) : cs = ds := by
  induction cs generalizing ds with
  | nil => cases ds <;> simp_all [rows,wrap]
  | cons e cs ih =>
    rcases e with ⟨x,y⟩
    cases ds with
    | nil => simp [rows,wrap] at h
    | cons f ds =>
      rcases f with ⟨u,v⟩
      obtain ⟨hhead,htail⟩ := List.cons.inj h
      have hs := congrArg splitTail htail
      rw [split_lift (rows_ordered cs), split_lift (rows_ordered ds)] at hs
      obtain ⟨hp,rfl⟩ := Prod.mk.inj hs
      obtain rfl := ih hp
      have : x = u := by change (rows cs).headD 0 + 1 + x = (rows cs).headD 0 + 1 + u at hhead; omega
      simp [this]

private theorem only_ones {p : List Nat} (hp : orderedBelow 1 p) :
    p = List.replicate p.length 1 := by
  induction p with
  | nil => rfl
  | cons a t ih =>
    have ha : a = 1 := by have := hp.1; have := hp.2.1; omega
    subst a
    simpa [List.replicate_succ] using congrArg (List.cons 1) (ih hp.2.2)

private theorem split_spec (p : List Nat) (b : Nat) (hp : orderedBelow (b+1) p) :
    p = (splitTail p).1.map Nat.succ ++ List.replicate (splitTail p).2 1 ∧
    orderedBelow b (splitTail p).1 := by
  induction p generalizing b with
  | nil => exact ⟨rfl,True.intro⟩
  | cons a t ih =>
    have ha := hp.1
    have hb := hp.2.1
    by_cases he : a ≤ 1
    · have : a = 1 := by omega
      subst a
      exact ⟨by simp [splitTail,List.replicate_succ,← only_ones hp.2.2],True.intro⟩
    · have ht : orderedBelow ((a-1)+1) t := by simpa [show a-1+1=a by omega] using hp.2.2
      obtain ⟨hh,ho⟩ := ih (a-1) ht
      simp only [splitTail, if_neg he, List.map_cons,List.cons_append,List.cons.injEq,orderedBelow]
      exact ⟨⟨by omega,hh⟩,by omega,by omega,ho⟩

private theorem head_le {b : Nat} {p : List Nat} (h : orderedBelow b p) : p.headD 0 ≤ b := by
  cases p with
  | nil => simp
  | cons a t => exact h.2.1

theorem rows_surjective (p : List Nat) (b : Nat) (hp : orderedBelow b p) :
    ∃ cs, rows cs = p := by
  cases p with
  | nil => exact ⟨[],rfl⟩
  | cons a t =>
    have ha := hp.1
    obtain ⟨ht,ho⟩ := split_spec t (a-1) (by simpa [show a-1+1=a by omega] using hp.2.2)
    let u := (splitTail t).1
    have hlen : u.length ≤ t.length := by have hh := congrArg List.length ht; simp at hh; dsimp [u]; omega
    obtain ⟨cs,hcs⟩ := rows_surjective u (a-1) ho
    have hhead : u.headD 0 ≤ a-1 := by
      have hh : orderedBelow (a-1) u := ho
      exact head_le hh
    refine ⟨(a-1-u.headD 0,(splitTail t).2)::cs,?_⟩
    simp only [rows,wrap,hcs,List.cons.injEq]
    exact ⟨by omega,ht.symm⟩
termination_by p.length
decreasing_by subst p; exact Nat.lt_succ_of_le hlen

end KElimination.RankSeries
