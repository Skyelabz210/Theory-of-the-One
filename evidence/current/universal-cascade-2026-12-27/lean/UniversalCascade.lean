/-
  Universal cascade series: Theorems 5 to 9 as finite integer identities.
  Core Lean 4 only (no Mathlib). Every series is a truncated list of Int coefficients
  q^0 .. q^(N-1); every check is a Bool computed in exact integers and closed by native_decide.

  The universal (all-orders, all-s) forms are stated in words above each block; the files here
  prove the finite instances, which is exactly what the paper's section 11 item 6 asked for.
  Compiled with Lean 4.27.0-rc1 (the repo pin), core Lean only: `lean UniversalCascade.lean`.
-/
namespace UC

abbrev Ser := List Int

def get (a : Ser) (i : Nat) : Int := a.getD i 0

/-- truncated product to length N -/
def mulT (N : Nat) (a b : Ser) : Ser :=
  (List.range N).map fun n =>
    (List.range (n+1)).foldl (fun acc i => acc + get a i * get b (n - i)) 0

def oneT (N : Nat) : Ser := (List.range N).map fun n => if n = 0 then 1 else 0

def powT (N : Nat) (a : Ser) : Nat → Ser
  | 0 => oneT N
  | k+1 => mulT N (powT N a k) a

/-- inverse of a series with constant term 1 -/
def invT (N : Nat) (a : Ser) : Ser :=
  (List.range N).foldl (fun r n =>
    if n = 0 then [1]
    else r ++ [-((List.range n).foldl (fun acc k => acc + get a (k+1) * get r (n-1-k)) 0)]) []

/-- integer power, negative exponents through the inverse -/
def ipow (N : Nat) (a : Ser) (e : Int) : Ser :=
  if e ≥ 0 then powT N a e.toNat else powT N (invT N a) (-e).toNat

def shift (N : Nat) (a : Ser) (k : Nat) : Ser :=
  (List.range N).map fun n => if n < k then 0 else get a (n - k)

/-- (1 - (sgn q)^(m n)) multiplied over n = 1 .. N -/
def factor (N m : Nat) (neg : Bool) (n : Nat) : Ser :=
  (List.range N).map fun i =>
    if i = 0 then 1
    else if i = m * n then (if neg && (m * n) % 2 == 1 then 1 else -1)
    else 0

def eulerProd (N m : Nat) (neg : Bool) : Ser :=
  (List.range N).foldl (fun acc n => mulT N acc (factor N m neg (n+1))) (oneT N)

/-- the paper's A = f^4(-q)/f^2(q^2) and t = q f^24(q^2)/f^24(-q), f(-q) = prod (1-(-q)^n) -/
def Aser (N : Nat) : Ser :=
  mulT N (powT N (eulerProd N 1 true) 4) (powT N (invT N (eulerProd N 2 false)) 2)

def tser (N : Nat) : Ser :=
  shift N (mulT N (powT N (eulerProd N 2 false) 24) (powT N (invT N (eulerProd N 1 true)) 24)) 1

def thetaSer (N : Nat) : Ser :=
  (List.range N).map fun n =>
    if n = 0 then 1
    else if (List.range (n+1)).any (fun k => k * k == n) then 2 else 0

/-- coefficients c_0 .. c_J of F in powers of t (t = q + O(q^2)) -/
def inT (N J : Nat) (F : Ser) : List Int :=
  let t := tser N
  let step := fun (st : Ser × List Int) (j : Nat) =>
    let F' := st.1
    let c := get F' j
    let tj := powT N t j
    (List.zipWith (fun x y => x - c * y) F' tj, st.2 ++ [c])
  ((List.range (J+1)).foldl step (F, [])).2

/-- u_j(s) = [t^j] q A^(-s), j = 1 .. J -/
def uvec (N J : Nat) (s : Int) : List Int :=
  (inT N J (shift N (ipow N (Aser N) (-s)) 1)).drop 1

/-- c_{nj} = [q^n] A^s t^j -/
def cnj (N : Nat) (s : Int) (n j : Nat) : Int :=
  get (mulT N (ipow N (Aser N) s) (powT N (tser N) j)) n

/-- (L_s^{-1})_{ni} = [t^n] q^i A^(-s) -/
def linv (N : Nat) (s : Int) (n i : Nat) : Int :=
  get (inT N n (shift N (ipow N (Aser N) (-s)) i)) n

def binomInt (s : Int) (i : Nat) : Int :=
  ((List.range i).foldl (fun (acc : Int) (k : Nat) => acc * (s - (k : Int))) 1) / ((List.range i).foldl (fun (acc : Int) (k : Nat) => acc * ((k : Int) + 1)) 1)

/-- w_{i,j} = [t^j] q (A^(-1) - 1)^i -/
def wij (N : Nat) (i j : Nat) : Int :=
  let B := (invT N (Aser N)).set 0 0
  get (inT N j (shift N (powT N B i) 1)) j

/-! Proposition 1 (finite form): A = theta^2 and A ≡ 1 coefficientwise mod 4 to O(q^N). -/
def checkProp1 (N : Nat) : Bool :=
  Aser N == mulT N (thetaSer N) (thetaSer N)

/-! Theorem 5 (finite form): sum_{j<=n} c_{nj} u_j = δ_{n1} for 1 <= n <= d. -/
def checkThm5 (N d : Nat) (s : Int) : Bool :=
  let u := uvec N d s
  (List.range d).all fun n0 =>
    let n := n0 + 1
    ((List.range n).foldl (fun acc j0 => acc + cnj N s n (j0+1) * get u j0) 0) == (if n = 1 then 1 else 0)

/-! Theorem 6 (finite form): u_j(s) = sum_{i<j} w_{i,j} binom(s,i), with w_{j-1,j} = (-4)^(j-1). -/
def checkThm6 (N d : Nat) (ss : List Int) : Bool :=
  ss.all fun s =>
    let u := uvec N d s
    (List.range d).all fun j0 =>
      let j := j0 + 1
      get u j0 == (List.range j).foldl (fun acc i => acc + wij N i j * binomInt s i) 0
      && wij N (j-1) j == (-4 : Int) ^ (j-1)

/-! Theorem 7 (finite form): L_s · M = I with M_{ni} = [t^n] q^i A^(-s). -/
def checkThm7 (N d : Nat) (s : Int) : Bool :=
  (List.range d).all fun r0 => (List.range d).all fun c0 =>
    ((List.range d).foldl (fun acc k0 => acc + cnj N s (r0+1) (k0+1) * linv N s (k0+1) (c0+1)) 0)
      == (if r0 = c0 then 1 else 0)

/-! Corollary 7.1: (L_s^{-1})_{i+1,i} = -4 (s - 6 i). -/
def checkCor71 (N d : Nat) (s : Int) : Bool :=
  (List.range (d-1)).all fun i0 => linv N s (i0+2) (i0+1) == -4 * (s - 6 * (i0+1))

/-! Theorem 8 (finite form): L_{s'} L_s^{-1} = T_{s'-s}, T_σ the Toeplitz matrix of A^σ. -/
def checkThm8 (N d : Nat) (s s' : Int) : Bool :=
  let a := ipow N (Aser N) (s' - s)
  (List.range d).all fun r0 => (List.range d).all fun c0 =>
    ((List.range d).foldl (fun acc k0 => acc + cnj N s' (r0+1) (k0+1) * linv N s (k0+1) (c0+1)) 0)
      == (if c0 ≤ r0 then get a (r0 - c0) else 0)

/-! Theorem 9 (finite form): with k_1 slipped by e1 and later coefficients derived,
    R_1 = -e1, R_2..R_d = 0, R_n = e1 * sum_{d<j<=n} c_{nj} u_j for d < n <= nmax.
    The true line enters only through V = sum k_j P_j, so the identity is checked on the error part. -/
def checkThm9 (N d nmax : Nat) (s e1 : Int) : Bool :=
  let u := uvec N nmax s
  (List.range nmax).all fun n0 =>
    let n := n0 + 1
    let R := -(e1 * (List.range d).foldl (fun acc j0 => acc + cnj N s n (j0+1) * get u j0) 0)
    let pred := if n = 1 then -e1 else if n ≤ d then 0
                else e1 * (List.range n).foldl (fun acc j0 =>
                       if j0 + 1 > d then acc + cnj N s n (j0+1) * get u j0 else acc) 0
    R == pred

theorem prop1_N30 : checkProp1 30 = true := by native_decide
theorem thm5_s11 : checkThm5 12 8 11 = true := by native_decide
theorem thm5_s17 : checkThm5 12 8 17 = true := by native_decide
theorem thm6_cases : checkThm6 10 7 [-5, -1, 0, 6, 9, 11, 13, 15, 17, 41] = true := by native_decide
theorem thm7_s13 : checkThm7 10 6 13 = true := by native_decide
theorem thm7_s15 : checkThm7 10 6 15 = true := by native_decide
theorem thm7_s17 : checkThm7 10 6 17 = true := by native_decide
theorem cor71_s17 : checkCor71 10 6 17 = true := by native_decide
theorem thm8_9_11 : checkThm8 10 6 11 9 = true := by native_decide
theorem thm8_17_0 : checkThm8 10 6 0 17 = true := by native_decide
theorem thm9_s11 : checkThm9 14 2 12 11 6144 = true := by native_decide
theorem thm9_s15 : checkThm9 14 3 12 15 7 = true := by native_decide

/-- the values printed in the paper, as exact equalities -/
theorem u17_values : uvec 10 6 17 = [1, -44, -32, -5056, -227266, -10662760] := by native_decide
theorem u11_values : uvec 10 8 11 = [1, -20, -248, -7904, -315770, -14138936, -678476272, -34111822528] := by native_decide

end UC
