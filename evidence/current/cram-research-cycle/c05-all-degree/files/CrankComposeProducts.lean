import CrankComposeSeries
import Mathlib.Algebra.DualNumber
import Mathlib.Data.ZMod.Basic

namespace CrankCompose
open CrankJacobiRectangle CrankQuintuple KElimination
open scoped BigOperators
variable {R : Type*} [CommRing R]

def lane (q : R) (N u g : ℕ) := ∏ i ∈ Finset.range N, (1-q^(u+g*i))

theorem lane_succ (q : R) (N u g : ℕ) :
    lane q (N+1) u g = lane q N u g*(1-q^(u+g*N)) := by
  unfold lane; rw [Finset.prod_range_succ]

theorem lane_stable {q : R} {D N n u g : ℕ} (h : q^(D+1)=0)
    (hu : 0<u) (hg : 0<g) (hD : D ≤ N) (hn : N ≤ n) :
    lane q n u g = lane q N u g := by
  induction n, hn using Nat.le_induction with
  | base => rfl
  | succ n hn ih =>
    have hh : n ≤ g*n := by simpa using Nat.mul_le_mul_right n (show 1 ≤ g by omega)
    rw [lane_succ, ih, nil_pow h (show D<u+g*n by omega), sub_zero, mul_one]

theorem lane_twice (q : R) (N : ℕ) :
    lane q (2*N) 1 1 = lane q N 1 2 * lane q N 2 2 := by
  induction N with
  | zero => simp [lane]
  | succ N ih =>
    rw [show 2*(N+1) = (2*N+1)+1 by omega, lane_succ, lane_succ, ih,
      lane_succ q N 1 2, lane_succ q N 2 2]
    rw [show 1+1*(2*N+1)=2+2*N by omega, show 1+1*(2*N)=1+2*N by omega]; ring

theorem lane_thrice (q : R) (N : ℕ) :
    lane q (3*N) 2 2 = lane q N 2 6 * lane q N 4 6 * lane q N 6 6 := by
  induction N with
  | zero => simp [lane]
  | succ N ih =>
    rw [show 3*(N+1) = ((3*N+1)+1)+1 by omega, lane_succ, lane_succ, lane_succ, ih,
      lane_succ q N 2 6, lane_succ q N 4 6, lane_succ q N 6 6]
    rw [show 2+2*((3*N+1)+1)=6+6*N by omega, show 2+2*(3*N+1)=4+6*N by omega,
      show 2+2*(3*N)=2+6*N by omega]; ring

theorem euler_lane (q : R) (g N : ℕ) (hn : IsNilpotent (q^g)) :
    (euler hn N : R) = lane q N g g := by
  induction N with
  | zero => simp [euler,lane]
  | succ n ih =>
    rw [euler_succ, ih, lane_succ, ← pow_mul, show g*(n+1)=g+g*n by ring]

theorem scalar_jacobi {q : R} {D : ℕ} (h : q^(D+1)=0) (u v : ℕ) (hg : 0<u+v) :
    moment q D u v (fun _ => 1) =
    lane q (width D) (u+v) (u+v) * (lane q (width D) u (u+v) * lane q (width D) v (u+v)) := by
  have hw : 2*D+2 ≤ width D := le_rfl
  have e := jacobi_evaluate h u v hg _ _ hw hw (1:Rˣ)
  rw [euler_lane, ← lane_stable h hg hg (le_refl D) (show D ≤ width D by unfold width; omega)] at e
  simpa only [moment, box, lane, one_mul, one_zpow, inv_one, Units.val_one, mul_one,
    sign, parity, apply_ite (fun z : ℤ => (z:R)), Int.cast_one, Int.cast_neg] using e.symm

private theorem zero_lane (q : R) (N g : ℕ) (hn : 0<N) : lane q N 0 g = 0 := by
  unfold lane
  exact Finset.prod_eq_zero (i:=0) (Finset.mem_range.mpr hn) (by simp)

theorem scalar_J {q : R} {D : ℕ} (h : q^(D+1)=0) : moment q D 0 1 (fun _ => 1) = 0 := by
  rw [scalar_jacobi h 0 1 (by decide), zero_lane q _ _ (by unfold width; omega), zero_mul, mul_zero]

theorem scalar_K {q : R} {D : ℕ} (h : q^(D+1)=0) :
    moment q D 1 1 (fun _ => 1) = lane q (width D) 2 2 * (lane q (width D) 1 2)^2 := by
  rw [scalar_jacobi h 1 1 (by decide), pow_two]

theorem scalar_residual {q : R} {D : ℕ} (h : q^(D+1)=0) :
    moment q D 4 2 (fun _ => 1) = lane q (width D) 2 2 := by
  rw [scalar_jacobi h 4 2 (by decide),
    ← lane_stable h (u:=2) (g:=2) (by decide) (by decide) (show D ≤ width D by unfold width; omega)
      (show width D ≤ 3*width D by omega), lane_thrice]
  ring

end CrankCompose
