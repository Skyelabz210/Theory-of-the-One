# Dresden → CRAM complete research session (31 December 2026)

This is the full independent three-cycle session, added 1 January 2027. It extends the original [Venus correction pack](https://github.com/Skyelabz210/dccms/tree/main/research/starlift_venus_2026-12-31) and the prior [branch continuity register](../cram-branch-continuity-2027-01-01/README.md). Neither earlier evidence nor the reference contract is rewritten.

| Cycle | Report | Replay | Main results |
|---|---|---|---|
| I | [report](cycle-I/README.md) | `cd cycle-I && python -B verify.py` | Adjacent closure defect, full-lock coordinate decoder, signed carry, lower-flank witness, 819 bridge, F55b and F24 source audit |
| II | [report](cycle-II/README.md) | `cd cycle-II && python -B run.py` | Live normalized domain, lane-11 relative and deep-shadow motions, single-sister refusal, chronological Venus holdout |
| III | [report](cycle-III/REPORT.md) | [commands](cycle-III/README.md) | Dual 11³/13² shadow, beat read, PhaseLock22, FD recovery, Gauss/pentagonal transforms, partition/order-7 verification, p.52 source correction |

The [session law and observation ledger](laws.json) distinguishes derivations, live measurements, external oracle tests, scoped negatives, document observations and open questions. The same ledger is indexed in the [laws collection](../laws-collection-2026-12-30/parallel-runs/dresden-cram-session-2026-12-31/README.md). Overlap with BC01–BC32 is kept as separate independent evidence, not counted as a new independent discovery without qualification.

The complete cycle-I manuscript scans and audit are in [dccms research](https://github.com/Skyelabz210/dccms/tree/main/research/starlift_session_2026-12-31); original reports and receipts are preserved. The unchanged executable reference contract is pinned in each cycle for replay. Cycle III uses Python 3.12 and SymPy 1.14.0 for exact cyclotomic polynomial construction. The Lean draft is archived as an uncompiled experimental file; no production Rust, formal build, contract, or CI is changed.

Archive SHA-256 manifests validate each committed packet. The original private source report is retained in the user's Library, not published, following the existing public-repo law-collection convention. The historical reports reference the original private ZIP; see the local provenance notes for what is not duplicated. All findings are about exact mathematics or the declared computational model; physical identification and historical intent remain open.
