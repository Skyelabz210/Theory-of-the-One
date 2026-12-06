import Std
namespace ReflectedBlock
open Lean.Grind
universe u
variable {R : Type u} [CommRing R]

def prefixSum (f : Nat → R) : Nat → R
  | 0 => 0
  | n+1 => prefixSum f n + f n

def prefixProd (f : Nat → R) : Nat → R
  | 0 => 1
  | n+1 => prefixProd f n * f n

def natRing (n : Nat) : R :=
  n • (1 : R)

theorem normalized (f : Nat → R) (q : R) (hq : q * q = 0) (n : Nat) :
    prefixProd (fun i => 1 + f i * q) n = 1 + prefixSum f n * q := by
  induction n with
  | zero => unfold prefixProd prefixSum; grind
  | succ n ih =>
    rw [prefixProd, prefixSum, ih]
    grind

theorem factorized (a q : R) (f : Nat → R) (n : Nat) :
    prefixProd (fun i => a * (1 + f i * q)) n =
      a ^ n * prefixProd (fun i => 1 + f i * q) n := by
  induction n with
  | zero => unfold prefixProd; grind
  | succ n ih =>
    rw [prefixProd, prefixProd, ih]
    rw [Semiring.pow_succ]
    grind

theorem affine (a inverse δ : R) (hunit : a * inverse = 1)
    (hδ : δ * δ = 0) (n : Nat) :
    prefixProd (fun i => a + natRing i * δ) n =
      a ^ n * (1 + prefixSum natRing n * (inverse * δ)) := by
  have hq : (inverse * δ) * (inverse * δ) = 0 := by grind
  have hfun :
      (fun i => a + natRing i * δ) =
      (fun i => a * (1 + natRing i * (inverse * δ))) := by
    funext i
    grind
  rw [hfun, factorized, normalized natRing _ hq]

def triangular : Nat → Nat
  | 0 => 0
  | n+1 => triangular n + n

theorem triangle_sum (n : Nat) :
    (prefixSum natRing n : R) = natRing (triangular n) := by
  induction n with
  | zero => unfold prefixSum triangular natRing; grind
  | succ n ih => rw [prefixSum, triangular, ih]; unfold natRing; grind

theorem triangle_twice_succ (n : Nat) :
    2 * triangular (n + 1) = n * (n + 1) := by
  induction n with
  | zero => decide
  | succ n ih =>
    rw [show n.succ + 1 = (n + 1) + 1 by rfl, triangular, Nat.mul_add, ih]
    grind

theorem triangle_closed (n : Nat) :
    triangular n = n * (n - 1) / 2 := by
  cases n with
  | zero => decide
  | succ n =>
    have h := triangle_twice_succ n
    rw [Nat.succ_sub_one, Nat.mul_comm]
    omega

theorem affine_closed (a inverse δ : R) (hunit : a * inverse = 1)
    (hδ : δ * δ = 0) (n : Nat) :
    prefixProd (fun i => a + natRing i * δ) n =
      a ^ n * (1 + natRing (n * (n - 1) / 2) * (inverse * δ)) := by
  rw [affine a inverse δ hunit hδ, triangle_sum, triangle_closed]

end ReflectedBlock
#print axioms ReflectedBlock.normalized
#print axioms ReflectedBlock.factorized
#print axioms ReflectedBlock.affine

#print axioms ReflectedBlock.affine_closed
