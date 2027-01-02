# Observables, rules and research continuity

This collection joins the 1 January work with the repository's earlier law collection and submitted branch research. Start with the [register](REGISTER.md), which has the original run path, status, claim, observation, window and links for 656 criteria in 55 saved result files. It also lists 81 rules and findings. Machine-readable JSONL, a comparison of overlapping runs, and hashes of the original result files accompany the register.

The source of each observation matters. The [primary tests](../tests/) and [PR 42 parallel tests](../parallel-runs/pr-42/) remain complete and distinct. The overlap comparison reports changes in claims, windows, observed values and status. Shared IDs do not establish that two files contain the same run. Prior evidence marked blocked or failed remains in the register. PR 42's N5b reconstructed two experiments with numerical counts matching the reported counts, while the original source definition remains unlocated.

The [branch continuity record](../../cram-branch-continuity-2027-01-01/) brings 32 findings from seven research notes into this collection. Its labels distinguish reference-model runs, independent arithmetic oracles, deductions and prior reported results. The 49 session and synthesis findings in [rules.tsv](rules.tsv) link specific observables to their evidence and assumptions.

## Reproduced studies

| Study | Observable | Material |
|---|---|---|
| Architecture and transcript | State, event, operation, coefficient ring, and value | [Ring-aware expansion](studies/expanded_cram/CRAM_Ring_Aware_Expansion.md), [video readout audit](studies/video_audit/CRAM_Ring_Readout_Analysis.md) |
| Dresden instruction model | 78 positions, 134 program records, transitions and unresolved transcriptions | [Atlas](studies/atlas/CRAM_Mechanics.md), [interactive atlas](studies/atlas/CRAM_Atlas.html), [fold engine](studies/machine/README.md) |
| Pair registration and prime sign | Page coordinates, independent class readers, coefficient comparison | [Arithmetic and registration audit](studies/audit/README.md) |
| Prime and composite layers | Four-ring address, phase exclusions, prime-power depth and lag windows | [Prime study](studies/prime_torus/CRAM_Prime_Torus_Discovery.md), [extended registration](studies/atom_layers_next/CRAM_Atom_Registration_Extended_Verification.md), [composites](studies/composite_extension/CRAM_Composite_Extension_Verification.md) |
| Mock-theta observations | Root order, coefficient ring, observation channels and loss of rank | [Mock-theta study](studies/mock_insights/CRAM_Mock_Theta_Insight_Mining.md) |
| Phase and observer timing | Coupled phase states, delayed channels and carry-current projections | [New exact tests](science/README.md) |

The atlas records a computational reconstruction. Manuscript attribution and the historical meaning of glyph matches remain research questions. The bundled articles describe when each standalone model was written. Their references to an upstream repository or supplied report are historical context.

The [profinite synthesis crosswalk](PR48-LAWS.md) records the 17 A, T, G and Q categories and links them to the complete report, executable evidence and original receipts.

## Questions advanced here

1. **Can different readouts explain an apparent change in update order?** Yes, in a constructed 1,573-state model. The observed reversal follows exactly from one channel being delayed by one event. A calibrated synchronized pair separates the two orders. The original video does not provide the event data needed to identify its particular cause.
2. **Can a current exist when each bit stream looks reversible?** Yes. The four-addend carry process has nonzero state current, but every fixed deterministic binary observation is reversible at every word length. Two jointly timed views can recover it. State-dependent probabilistic emissions have additional behavior, with exact word tests in the [certificate](science/carry_observer.py).
3. **Do quotient beats determine the carry current?** Under complete-period uniform sampling and independent uniform digit columns, the new identity connects their variance to the carry current. A correlated digit control has the same marginal beat statistics and zero current. A short period can give a wrong variance.
4. **Does registration explain observed prime recurrence?** The bounded controls show substantial improvement in conditional recurrence predictions as local exclusions are included. The residual depends on the model and observation window. Curvature in prime density and a universal finite-residue primality test remain separate questions.
5. **Can a physics experiment distinguish observation from dynamics?** A controlled Markov or digital apparatus could record complete states, synchronize channels, introduce known delays and compare forward and reversed words. An inference about physical entropy production would also require independently measured rates, physical units and an energy model.
6. **Which earlier questions still need attention?** Source-authenticated event capture, the affected N7 and P6b mutants, page-52 transcription alternatives, historical glyph identification, the cone A3 bound, and formal proof replay with the repository's pinned Lean toolchain. The [register](REGISTER.md) preserves exact failures and blocked outcomes.

These are finite models and mathematical results under their stated conditions. They do not establish a manuscript interpretation, physical force law, universal prime generator, or production hardware result.

## Reproduction

From a clean copy at the repository root use Python 3.10 or newer with assertions enabled, a C++17 compiler, NumPy, SymPy and Node. The files science/beat.py and science/phase_order.py use the Python standard library, while science/carry_observer.py uses SymPy. The phase test loads the root AGENTS.md reference and checks its hash.

From this directory, run python3 -I register.py to check the generated register against all saved inputs. Use sh replay.sh for the larger replay in a temporary directory. It compiles and runs the 300-million-address census and a separate 300-million-address holdout, and reproduces stored result files. It needs substantial time, RAM and disk space. The reports contain smaller individual commands and describe their own inputs. The binary bitmaps, temporary large tables, raw uploads and compiled programs are deliberately excluded from the public tree and are rebuilt from source.

The latest local replay matched the machine, prime and composite outputs, the video audit, the registration and 10 selected archived arithmetic receipts. The 10 prior replay receipts with source hashes are in [science/replay.json](science/replay.json). Lean was unavailable in this environment. The archived reports retain their previous proof references, and this run does not claim to have rerun Lean.
