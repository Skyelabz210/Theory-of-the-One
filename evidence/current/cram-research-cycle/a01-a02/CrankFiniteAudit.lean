import QuantumRadial

open KElimination

theorem signed_crank_mod11_collision_c05 :
    PartitionCrank11.crank [7] = 7 ∧
    PartitionCrank11.crank [3, 1, 1, 1, 1] = -4 ∧
    PartitionCrank11.crank [7] % 11 = PartitionCrank11.crank [3, 1, 1, 1, 1] % 11 ∧
    PartitionCrank11.crank [7] % 2 ≠ PartitionCrank11.crank [3, 1, 1, 1, 1] % 2 := by
  decide

theorem signed_crank_euler_degree_one_c05 (J : Nat) (hJ : 0 < J) :
    QuantumRadial.crankEuler (-1 : Int) (-1) J 1 = -3 ∧
    PartitionCrank11.crank [1] = -1 := by
  rw [QuantumRadial.crankEuler_degree_one _ _ J hJ]
  decide

theorem signed_index_square_c05 (k : Int) :
    (6*k+1)^2 = 24*(k*(3*k+1)/2)+1 := by
  have h : (k * (3*k+1)) % 2 = 0 := by
    rw [Int.mul_emod]
    have h0 : (3*k+1)%2 = (k%2+1)%2 := by omega
    rw [h0]
    have hk : k%2 = 0 ∨ k%2 = 1 := by omega
    rcases hk with hk | hk <;> rw [hk] <;> decide
  have h2 : 2*(k*(3*k+1)/2) = k*(3*k+1) := by omega
  have h3 : 24*(k*(3*k+1)/2) = 12*(k*(3*k+1)) := by omega
  rw [h3]
  grind

#print axioms signed_crank_mod11_collision_c05
#print axioms signed_crank_euler_degree_one_c05
#print axioms signed_index_square_c05
