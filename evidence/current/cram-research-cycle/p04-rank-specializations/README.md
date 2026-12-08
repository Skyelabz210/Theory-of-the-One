# P04 · Rank specializations

This portable local checkpoint is based on Skyelabz210/Theory-of-the-One draft #5 at **a14a1032d0620b14c8e95d9a8f37010b64e39e6a**. A read of origin/main returned **fde33876dc4745feb50ba7da43c93b8765ea84a1**. The proof reuses the partition/rank enumeration in `formal/universal/PartitionCrank11.lean`, the formal series in `formal/universal/MockTheta.lean`, and the P02 lane theorem in the draft's `PartitionLanes.lean`. All new proofs are additive and Std-only. The pinned compiler is `leanprover/lean4:v4.27.0-rc1`. No Mathlib dependency is required.

## Result and replay

The named theorem `KElimination.RankSeries.signed_unit_specializations` proves the two integer formal-series identities for all degrees. Independent tests enumerate all ordinary partitions through degree 42 and expand the formal product using integer arithmetic. PROOF.md gives the matching argument and a rank-mod-11 alias at fixed degree. Audit.lean prints the theorem types and their transitive axioms.

With an existing local git checkout at the exact draft SHA and the pinned Lean binary, run from this directory:

```sh
python3 -I verify.py /path/to/Theory-of-the-One --lean /path/to/lean
```

The replay uses a new temporary output directory, checks the bytes of each imported project module against the pinned git object and treats Lean warnings as errors. It checks the named axiom reports, then runs the independent integer controls. It does not need a network connection or a prebuilt project cache. `receipts/build.log` and `receipts/exact.log` contain the original fresh runs. `SHA256SUMS` covers the bundle contents other than itself. The included review.patch adds the proof and evidence under `evidence/current/cram-research-cycle/p04-rank-specializations/` on the pinned tree.

| File | Statement coverage |
| --- | --- |
| RankHooks.lean | Unique decomposition of a literal partition, signed rank and area at every depth |
| RankProfiles.lean | Two nonnegative multiplicities per depth with their parity signs, coefficient recurrence, square inverse Pochhammer series |
| RankSpecializations.lean | Reindexing, stable Euler product, both rank specializations, fixed-degree alias and small controls |
| Audit.lean | Exact types and transitive kernel axiom reports |
| check_exact.py | Independent ascending partition generator, signed explicit geometric series, separate checks by Durfee depth |

The `Integer` sign weight retains negative ranks. No crank-to-rank assumption or analytic completion theorem enters the dependency closure.
