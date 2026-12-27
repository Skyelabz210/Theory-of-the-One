# Continuum CRAM: adaptive StarLift, two-sided winding and FPD
**Research integration note — 27 December 2026**

This note records the continuum-facing CRAM path. It does not make NINE65 the target runtime. The immutable primary remains S6 = {2, 3, 5, 7, 11, 13}, with M = 30,030. The winding is derived from authentic readings on demand; no persistent K field or global magnitude ceiling is introduced.

## 1. The source is an unbounded compatible residue point

For each positive modulus b, the integer source has a coordinate X mod b. Compatible coordinates satisfy

    (X mod c) mod b = X mod b       whenever b divides c.

The formal ResiduePoint in formal/universal/ProfiniteObservations.lean stores such a coherent family and has no scalar X or K field. intPoint embeds every signed integer into the family; point_ext identifies two points when all coordinates agree. positivePeriods admits every positive modulus.

This is the right meaning of unbounded continuum state: no fixed finite coordinate set identifies every integer, but each requested finite observation has a finite exact route, and the directed schedule can be refined without a predeclared final rung.

## 2. StarLift uses local signed windows, not a global bound

At active shell P, let r = X mod P and let s+ = X mod (P+1). Since P = -1 mod (P+1),

    K = floor(X/P) = r - s+        (mod P+1).

The opposite orientation uses s- = X mod (P-1), since P = 1 mod (P-1),

    K = s- - r                    (mod P-1).

The pair is two-sided: both are exact winding congruences for arbitrary signed X. A signed representative is selected inside the current rung's local window. Before that window is crossed, the executable contract lifts the pair:

    P_next = P(P+1),       A_next = P_next + 1.

The new P_next, P_next+1 and P_next-1 readings are transduced from the current pair. This repeats as needed. For every finite signed integer, the recurrence reaches a sufficient finite rung; there is no fixed source-magnitude ceiling. The scalar signed source is used only at ingest or an explicit I/O boundary.

The exact executable reference is the State implementation in root AGENTS.md: State.ingest, State._lifted, State.step_add, State.K_signed and State.boundary_X. The latter is the explicit boundary readout; K is not stored in the state.

## 3. Generalized K-elimination handles arbitrary positive anchors

For any positive M,A, set d = gcd(M,A), a = A/d and m = M/d. For authentic same-source observations r = X mod M and s = X mod A,

    K = floor(X/M) = ((s-r)/d) * inverse(m mod a)  (mod a).

The defect s-r is divisible by d, and gcd(m,a)=1. If a=1 the quotient observation is trivial. No inverse of M in the original, possibly nonunit modulus A is attempted. This is a congruence for arbitrary signed X; it does not require a global bound on X. A bound is needed only when someone insists on turning one residue class into a unique ordinary integer representative.

This is the theorem already formalized in formal/universal/IntegerSpecialization.lean (nonunit_chart_query, query_quotient_congruence) and used by formal/universal/WindingEngine.lean.

## 4. FPD as an authentic same-source sister read

For exact division X = dQ, with d != 0 and target b > 0, obtain the authentic source-bound sister

    t = X mod (|d| b).

Because |d| divides X, t is divisible by |d|, and

    Q mod b = sign(d) * (t/|d|) mod b.

This is a direct quotient-residue read. It does not require d to be a unit modulo M, and it works for composite b, including b that shares factors with M. It does require an authentic observation of the same source, operation and event, plus the exact-divisibility condition. It is not permission to manufacture t from an unrelated or stale reading.

For all six primary coordinates at once, the one sister X mod (|d| M) yields Q mod M, after which the six S6 coordinates are ordinary projections. For a single arbitrary target b, X mod (|d| b) suffices.

The old astrology_remastered/project/src/core/div-chimera.js is useful lineage and contains V1–V5 routes, but its V1/V5 signatures accept a scalar aVal and calculate q = aVal/d; it is not itself the strict no-scalar continuum implementation described above. The new FPD provider should expose the typed same-source sister and return only quotient residue observations on the hot path.

## 5. Recombinant multi-sister resolution is an LCM problem

For sister moduli A_i, define reduced winding periods

    h_i = A_i / gcd(M,A_i),       H = lcm(h_1,...,h_n).

A target b is readable from their joint information exactly when

    b/gcd(M,b) divides H.

Each pair of overlapping readings must agree modulo the gcd of its moduli. A2 is preserved by retaining the compatible residue tuple and deriving only the requested target coordinate. It is not necessary to collapse the lanes into a positional integer.

A concrete case is target 484: its required winding period is 22. Sisters at 2M and 11M supply K mod 2 and K mod 11; their joint LCM is 22. Neither alone suffices. For these coprime reduced periods, the one-shot idempotent CRT sum is

    K mod 22 = (11(K mod 2) + 12(K mod 11)) mod 22.

This is one direct residue projection, not a sequential mixed-radix digit chain. General overlapping moduli additionally require the pairwise gcd compatibility check. The formal LCM criterion is already in formal/universal/CoupledAnchors.lean and adapters/MockThetaAnalytic/SisterSchedule.lean; root AGENTS.md's current Config.covering() is narrower because it asks for one sister to cover the target by itself. The executable continuum layer should be generalized to match the already-proved LCM contract.

## 6. Two-sided SVD diagnostic for the up/down StarLift

For the unwrapped local coordinate chart at P=36, the three readings are

    y = (r, r-K, r+K)^T = L (r,K)^T,
    L = [[1,0], [1,-1], [1,1]].

Then L^T L = diag(3,2). Its singular values are sqrt(3) and sqrt(2), and its condition number is sqrt(3/2) ≈ 1.224744871. The pseudoinverse averages the three shell-centered views to recover r and takes half the difference of the down/up views to recover K.

This is a geometric conditioning diagnostic of the unwrapped local linear frame. It is not the modular proof, and it is not a performance benchmark. The exact modular identities are the two StarLift congruences above. The symmetric up/down packet is close to isotropic and gives an independent cross-check channel.

## 7. Ramanujan square-law connection

formal/universal/SquaresStep.lean identifies a coefficient step V(2)=k2+m*k1 with the fifth-operator transduction theorem. At m=36 the adjacent anchor is 37. The 30-squares row has

    k1 = 5,980,796,664
    k2 = -42,401,497,344
    V(2) = 172,907,182,560

and the exact StarLift check returns k1 mod 37 = 3 from (k2 - V(2)) mod 37. The same module records the corrected 22-squares pair (1,109,416, -944,768), not the printed first coefficient with the 2^13/2^11 slip.

These are concrete exact law instances and feed the continuum readout. They do not assert that every possible square identity has been proved or that every isolated component obeys every whole-series closure law. Use each Ramanujan square law as a candidate prediction map, then test it across addresses, lanes and negative controls before admitting it as an operator rule.

## 8. Primary roles and the prime boundary

The selected role vocabulary in the profinite bridge assigns 2 to parking/parity, 3 to fabric, 5 to surface, 7 to bridge, 11 to shadow/navigation, and 13 to boundary. The important machine-level consequence is that S6 stops at 13: primes beyond 13 are not new primary lanes by default; they enter only as explicitly admitted sister/extension observations. “13 is the boundary” is an architecture role, not a theorem that mathematical primes stop at 13 or that every integer above 13 is composite. A primality claim needs its own predicate/certificate.

## 9. Exact replay performed for this integration

The companion script is tools/check_continuum_lift_fpd.py. It loads the executable root AGENTS.md contract and runs:

- the four admission controls plus primary tuple and target/boundary oracle checks;
- adaptive StarLift ingest and up/down step_add across positive and negative 10^10,000-scale values;
- generalized gcd-reduced K-elimination for arbitrary signed sources and anchors;
- direct FPD sister reads for arbitrary divisors and target moduli;
- two-sided StarLift queries;
- LCM/Recombinant joining for the 2/11 winding observations into target 484;
- the coprime packing (6,35,143) of the unchanged primary;
- the 30-squares and corrected 22-squares exact coefficient checks.

Independent exact probes performed for this note additionally checked 100,000 arbitrary signed 1–4096-bit FPD cases, 20,000 whole-primary FPD cases, 100,000 two-sided StarLift cases, and 100,000 LCM 2/11 recombination cases. All matched direct integer oracles. The generalized K-elimination probe covered 50,000 random positive anchor pairs and signed sources. These are exact arithmetic experiments, not a freshly compiled Lean build.

## 10. A continuum-side 3-SAT observability fixture

The new tools/check_continuum_3sat_observability.py is independent of NINE65 and exercises the target-fiber mechanism on a deterministic 10-variable, 22-clause 3-SAT formula:

- 1,024 Boolean assignments, 107 satisfying assignments.
- The primary square-index packet across 2, 3, 5 and 7 produces 94 fibers: 81 singleton rows plus 13 collision fibers containing 26 rows. No target variable is globally constant on every primary fiber.
- A lazy linear shadow read L_11(x) = sum((i+1)*x_i) mod 11 is evaluated only for those 26 rows. It splits all 13 collision fibers, producing 107 distinct signatures and making all ten target variables observable within their fibers.
- A cubic boundary observation mod 13 adds no further split on this fixture.

This is an exact, source-enumerated observability result. The current probe enumerates all 2^10 candidate assignments; it is not yet a general SAT search algorithm or a runtime speedup claim. The next step is to wire the same source-bound residue queries into the solver's propagation/search path and measure which candidate branches can be eliminated before full assignment enumeration.

## 10. Deployment seams still to close

1. Bind every sister read to the same source, event, operation and phase at the producer boundary.
2. Replace the single-sister Config.covering() restriction with the LCM/gcd-compatible Recombinant resolver, preserving the no-Garner/no-mixed-radix compute path.
3. Add the direct FPD observation provider at modulus |d|b (or |d|M for all primary lanes), with non-divisibility and stale-source rejection controls.
4. Connect the new continuum-side 3-SAT observability fixture to a propagation/search path that can use the lazy 11-shadow query before enumerating all assignments. Preserve exact unresolved-fiber reporting; NINE65 is not the destination implementation.
5. Keep analytic continuation, radial convergence rates/uniformity, and claims about zeta-zero locations as separate obligations. Exact residue addressing is not by itself a theorem about the zeros of ζ(s).

The continuum path is therefore: coherent residue point → locally adaptive two-sided StarLift → gcd-reduced K-elimination and source-bound FPD → LCM-compatible Recombinant target views → Ramanujan/square-law and SAT consumers. The fixed primary is the floor; its derived observations supply the lift.
