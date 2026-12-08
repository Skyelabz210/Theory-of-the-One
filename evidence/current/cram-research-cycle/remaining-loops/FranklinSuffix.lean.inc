namespace MockThetaAnalytic.ShadowPentagonal
open Franklin Finset
noncomputable section

private def tags (n : ℕ) : Finset (ℕ × Bool) := insert (0,false) (Icc 1 n ×ˢ univ)
private def shape (v : ℕ × Bool) : Rows := staircase v.1 (if v.2 then v.1 else v.1-1)

private theorem card_parts' (p : Rows) : (parts p).card = p.length := by
  rw [parts,List.toFinset_card_of_nodup (rowsList_sorted p).nodup]
  simp [rowsList]

private theorem shape_fixed (v : ℕ × Bool) : flip (shape v) = shape v := by
  rcases v with ⟨k,b⟩
  by_cases hk : k=0
  · exact (flip_fixed _).mpr (Or.inl hk)
  · apply (flip_fixed _).mpr
    refine Or.inr ⟨staircase_slope _ _ (by omega),?_⟩
    cases b <;> simp only [shape,Bool.false_eq_true,↓reduceIte,staircase_bottom k _ (by omega : 0<k)]
    · exact Or.inl (by change k-1+1=k; omega)
    · exact Or.inr rfl

private theorem shape_injective (n : ℕ) :
    Set.InjOn (fun v => parts (shape v)) (tags n : Set (ℕ × Bool)) := by
  rintro ⟨k,b⟩ hk ⟨j,c⟩ hj he
  have eq := congrArg ofParts he
  simp only [ofParts_parts] at eq
  have eqLen : k=j := congrArg Rows.length eq
  subst j
  by_cases h : k=0
  · subst k; simp [tags] at hk hj; simp_all
  · have hb := congrArg smallest eq
    have hkpos : 0<k := by omega
    cases b <;> cases c <;> first | rfl | (simp only [shape,Bool.false_eq_true,↓reduceIte,staircase_bottom k _ hkpos] at hb; omega)

private theorem fixed_shape (n : ℕ) (p : Rows) (hf : flip p = p) (hs : size p ≤ n) :
    ∃ v ∈ tags n, shape v = p := by
  have hk : p.length ≤ n := by
    have hn : ∑ _a ∈ parts p, 1 ≤ ∑ a ∈ parts p, a :=
      sum_le_sum (fun a ha => parts_pos p ha)
    simp only [sum_const,smul_eq_mul,mul_one,card_parts',sum_parts] at hn
    exact hn.trans hs
  by_cases hz : p.length=0
  · refine ⟨(0,false),mem_insert_self .., Rows.ext hz.symm ?_⟩
    funext i; rw [p.zero i (by omega)]; rfl
  · have hpos : 0<p.length := by omega
    obtain h | ⟨hsl, hb | hb⟩ := (flip_fixed _).mp hf
    · contradiction
    · refine ⟨(p.length,false),mem_insert_of_mem (by simp [hk]; omega),?_⟩
      simpa [shape,hb] using (rows_eq_staircase p hsl hpos).symm
    · refine ⟨(p.length,true),mem_insert_of_mem (by simp [hk]; omega),?_⟩
      simpa [shape,hb] using (rows_eq_staircase p hsl hpos).symm

/-- Integer generalized pentagonal weights in any one finite coefficient.
The input function is zero at negative arguments. -/
theorem signed_subset_transform (n : ℕ) (f : ℤ → ℤ) (hf : ∀ j < 0, f j=0)
    (flipSign : ∀ p : Rows, flip p ≠ p → (-1:ℤ)^(flip p).length = -((-1:ℤ)^p.length)) :
    (∑ s ∈ (Icc 1 n).powerset, (-1:ℤ)^s.card * f ((n:ℤ) - ↑(∑ a ∈ s, a))) =
    f n + ∑ k ∈ Icc 1 n, (-1:ℤ)^k *
      (f ((n:ℤ) - (k:ℤ)*(3*k-1)/2) + f ((n:ℤ) - (k:ℤ)*(3*k+1)/2)) := by
  classical
  have hav : Icc 1 n = available n := by ext i; simp only [mem_Icc,mem_available]; omega
  nth_rw 1 [hav]
  let deg (s : Finset ℕ) := ∑ a ∈ s, a
  let w (s : Finset ℕ) : ℤ := (-1:ℤ)^s.card * f ((n:ℤ)-deg s)
  let pool := (available n).powerset
  let S := pool.filter (fun s => deg s ≤ n)
  let fixed := S.filter (fun s => flipParts s=s)
  have member {s} (hs : s ∈ S) : s ∈ distinctOfSize n (deg s) :=
    mem_filter.mpr ⟨(mem_filter.mp hs).1,rfl⟩
  have reduce : ∑ s ∈ pool, w s = ∑ s ∈ fixed, w s := by
    rw [← sum_filter_add_sum_filter_not pool (fun s => deg s ≤ n)]
    have high : ∑ s ∈ pool.filter (fun s => ¬deg s ≤ n), w s = 0 := by
      apply sum_eq_zero; intro s hs
      have hh := (mem_filter.mp hs).2
      simp [w,hf _ (by omega : (n:ℤ)-deg s < 0)]
    rw [high,add_zero]
    change ∑ s ∈ S, w s = _
    rw [← sum_filter_add_sum_filter_not S (fun s => flipParts s=s)]
    suffices h : ∑ s ∈ S.filter (fun s => flipParts s≠s), w s = 0 by rw [h,add_zero]
    apply sum_involution (g := fun s _ => flipParts s)
    · intro s hs
      have hS := (mem_filter.mp hs).1
      have hm := member hS
      have hd : deg (flipParts s) = deg s := (sum_parts _).trans ((flip_size _).trans (distinct_size hm))
      have hcard : s.card = (ofParts s).length := by
        rw [← card_parts', parts_ofParts,erase_eq_of_notMem (zero_not_mem hm)]
      have flipne := (mt (flipParts_fixed_iff hm).mpr) (mem_filter.mp hs).2
      change (-1:ℤ)^s.card * _ + (-1:ℤ)^(parts (flip (ofParts s))).card * _ = 0
      rw [hd,hcard,card_parts',flipSign _ flipne]; ring
    · intro s hs _; exact (mem_filter.mp hs).2
    · intro s hs
      have hS := (mem_filter.mp hs).1
      have hm := member hS
      have ht := flipParts_mem (mem_filter.mp hS).2 s hm
      have ht' := mem_filter.mp ht
      have hd : deg (flipParts s) = deg s := ht'.2
      exact mem_filter.mpr ⟨mem_filter.mpr ⟨ht'.1,hd ▸ (mem_filter.mp hS).2⟩,
        fun he => (mem_filter.mp hs).2 (he.symm.trans (flipParts_involution s hm))⟩
    · intro s hs; exact flipParts_involution _ (member (mem_filter.mp hs).1)
  let T := (tags n).filter (fun v => size (shape v) ≤ n)
  have image_eq : T.image (fun v => parts (shape v)) = fixed := by
    ext s; constructor
    · intro hs
      obtain ⟨v,hv,rfl⟩ := mem_image.mp hs
      have hsz := (mem_filter.mp hv).2
      have ht := distinct_parts (shape v) rfl hsz
      exact mem_filter.mpr ⟨mem_filter.mpr ⟨(mem_filter.mp ht).1,by simpa [deg,sum_parts] using hsz⟩,
        by simp [flipParts,ofParts_parts,shape_fixed]⟩
    · intro hs
      have hS := (mem_filter.mp hs).1
      have hm := member hS
      obtain ⟨v,hv,he⟩ := fixed_shape n (ofParts s) ((flipParts_fixed_iff hm).mp (mem_filter.mp hs).2)
        ((distinct_size hm).le.trans (mem_filter.mp hS).2)
      exact mem_image.mpr ⟨v,mem_filter.mpr ⟨hv,he ▸ (distinct_size hm).le.trans (mem_filter.mp hS).2⟩,
        by rw [he,parts_ofParts,erase_eq_of_notMem (zero_not_mem hm)]⟩
  have sumtags : ∑ s ∈ fixed, w s = ∑ v ∈ tags n, w (parts (shape v)) := by
    rw [← image_eq,sum_image (fun _ h _ h' he => shape_injective n (mem_filter.mp h).1 (mem_filter.mp h').1 he)]
    apply sum_subset (filter_subset ..)
    intro v hv hn
    have hh : ¬size (shape v) ≤ n := fun h => hn (mem_filter.mpr ⟨hv,h⟩)
    simp only [w,deg,sum_parts,hf _ (by omega : (n:ℤ)-size (shape v)<0),mul_zero]
  change (∑ s ∈ pool,w s) = _
  rw [reduce,sumtags,tags,sum_insert (by simp),sum_product]
  have law (k : ℕ) (hk : k ∈ Icc 1 n) (b : Bool) :
      (size (shape (k,b)) : ℤ) =
      (if b then (k:ℤ)*(3*k+1)/2 else (k:ℤ)*(3*k-1)/2) := by
    have hp := (mem_Icc.mp hk).1
    cases b <;> simp only [shape,Bool.false_eq_true,↓reduceIte]
    · have hh := twice_staircase_size k (k-1)
      have hu : k-1+1=k := by omega
      rw [hu] at hh
      zify [show 1≤k by omega] at hh
      have eq : 2*(size (staircase k (k-1)):ℤ)=(k:ℤ)*(3*k-1) := by nlinarith [hh]
      omega
    · have hh := twice_staircase_size k k
      zify [show 1≤k by omega] at hh
      have eq : 2*(size (staircase k k):ℤ)=(k:ℤ)*(3*k+1) := by nlinarith [hh]
      omega
  change w (parts (shape (0,false))) + _ = _
  have ze : w (parts (shape (0,false))) = f n := by
    simp only [w,deg,sum_parts,card_parts']
    simp [shape,staircase,size]
  rw [ze]; congr 1
  apply sum_congr rfl; intro k hk
  rw [Fintype.sum_bool]
  simp only [w,deg,sum_parts,card_parts',law k hk,↓reduceIte,Bool.false_eq_true]
  change (-1:ℤ)^k * _ + (-1:ℤ)^k * _ = _
  ring

end
end MockThetaAnalytic.ShadowPentagonal

#check MockThetaAnalytic.ShadowPentagonal.signed_subset_transform
#print axioms MockThetaAnalytic.ShadowPentagonal.signed_subset_transform
