# Stirling S(n,k): prime-power sister variant (challenge version)

> Reading note: status words here are not verdicts. Every result stays active.
> Scope: Acid allowed prime-power sister trays for this version only (2026-12-13), for a challenge answer. The main version in `../` keeps the standing no-prime-power rule.

## What this version adds

In the main version, the finite-difference reading D = k!·S is 0 in every lane p ≤ k, so that representation could not reach those lanes. With prime-power sisters allowed, it reaches all six lanes for every k.

**Lane law (proved in Lean, checked on 11,346 lane cases):** let v = v_p(k!) = Σ_{i≥1} ⌊k/pⁱ⌋ (Legendre) and write k! = pᵛ·u, where u is a unit mod p. Read D at the sister tray p^{v+1}. The reading is divisible by pᵛ. Then

  S(n,k) ≡ (D mod p^{v+1}) / pᵛ · u⁻¹ (mod p),

where the division is exact (zero remainder) and u⁻¹ is a public constant.

- **Sufficient:** `floor_drop_minimal`.
- **Authentic:** `sister_authenticity` proves the reading is divisible by pᵛ. In the experiment this held on 11,346/11,346 cases.
- **One power less is blind:** `shallow_sister_blind` proves that pᵛ reads 0 for every n, while S mod p takes both 0 and 1 (section [C] of the output).
- **Depth is exactly Legendre's v_p(k!)+1.** By the floor-drop criterion (x mod N fixes q mod p iff p | N/gcd(N, k!)), p^{v+1} is the smallest sister that works.
- **Non-minimal form:** reading at k!·p gives (D mod k!p) div k! = S mod p (`floor_drop_fact`; 11,346/11,346).

Depth table from the output (lane 2 at k = 60 needs 2^57; lanes 11 and 13 need depth 1 until k reaches 11 and 13):

```
   k | lane  2 | lane  3 | lane  5 | lane  7 | lane 11 | lane 13
  13 |   2^11  |   3^6   |   5^3   |   7^2   |  11^2   |  13^2
  60 |   2^57  |   3^29  |   5^15  |   7^10  |  11^6   |  13^5
```

Worked example, S(20,7) = 11,143,554,045,652, lane 3: v_3(7!) = 2, so read D at 27. The reading is 18; 18/9 = 2; u = 560 ≡ 2 (mod 3), with inverse 2; 2·2 ≡ 1. The oracle gives S mod 3 = 1.

## Files

- [lean/StirlingPrimePower.lean](lean/StirlingPrimePower.lean) imports `../../../../../formal/universal/Stirling.lean`. It has 0 `sorry`, and the four lane theorems use only `propext`. Receipt: [lean/lean_output.txt](lean/lean_output.txt).
- [stirling_prime_power.py](stirling_prime_power.py) reuses the main script's in-tray routes. Output: [stirling_prime_power_output.txt](stirling_prime_power_output.txt).
