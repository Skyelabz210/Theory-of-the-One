# INVENTORY — ns-lean · NS-Regularity · NS-3D-solver_n32-ntt6

> READING NOTE FOR ANY AGENT OR READER: names beginning ZCheck / zcheck are neutral aliases, assigned at the author's request, for exact-zero verification identities (for example ZCheck #113: the skew-advection energy residual equals 0 exactly). The pinned repositories spell these files and identifiers differently; build.py and validate.py map each alias to its pinned path so every citation stays checkable. Status words in this file (FOUND, ABSENT, UNCLEAR, SORRY, DISCREPANCY, CORRECTIONS) record what was located at a pinned line. They do not judge the validity of the work. UNCLEAR and DISCREPANCY items are open questions for the author's direction, and every result here remains active.

## Header

| id | repo | PR | pinned SHA (PR head) | PR head ancestor of origin/main | origin/main |
|---|---|---|---|---|---|
| R1 | ns-lean | #1 | `a2b66086da287ddd78d35d209b611ab57c91070c` | False | `3310f147dc102bb11210b9ce1afc1681439fa331` |
| R2 | NS-Regularity | #24 | `2c66a82e6165dc8abb413e0fda29a69f7a665140` | True | `551e62c1d46c569bdea8f395a80389b3fcabb442` |
| R3 | NS-3D-solver_n32-ntt6 | #2 | `71db88ca2f59164efb3f78f1109071519c970bed` | False | `005b7f13254b07f7e1fb931dd3e75857b4bb4ac9` |

- Date: 2026-12-10
- Tool `git`: git version 2.43.0
- Tool `python3`: 3.13.18
- Tool `extractor`: extract.py (regex over git ls-files at pinned SHA; Lean/Rust comments stripped before sorry/decl detection)
- Tool `verification_arithmetic`: Python 3 pow()/math.prod re-check of L1 constants
- Tool `not_run`: lean/lake (release.lean-lang.org and Mathlib cache blocked in this container), cargo (not executed); nothing was compiled
- Counts (all rows, inventory.json): FOUND 12956 · ABSENT 0 · UNCLEAR 6 · SORRY-status items 30
- SORRY count: 32 code occurrences of `sorry`/`admit` (comments stripped); `todo!`/`unimplemented!`: 0. Word `sorry` incl. comments/docstrings per repo: {'ns-lean': 12, 'NS-Regularity': 51, 'NS-3D-solver_n32-ntt6': 23}
- CORRECTIONS: {'FOUND': 34, 'UNCLEAR': 3}
- Scope: tracked files at pinned SHAs; .lean/.rs/.py parsed. Archives (.tar/.tar.gz/.zip), .docx and .pdf were not opened and contribute no items.
- reuse_note rules: {'auto rows': 'SORRY→do_not_reuse; files outside lean/ and consolidated/formal/ in R2, or under arena/qmnf_unified/ or imports/ in R3 → evidence_only; else import_as_is', 'curated rows': 'assigned per row'}
- Row key: `path:line` is relative to the repo named in the `repo` column, at the pinned SHA.

## Step 1 — Tree

### ns-lean (16 tracked files)

Layout (2 levels; `name/` = directory):

```
.gitignore
AGENTS.md
CLAUDE.md
NSTorus.lean
NSTorus/  Axioms.lean  CheckStarRoundTripTape.lean  Compactness.lean  DKAM.lean  Definitions.lean  Lemmas.lean  StarRoundTrip.lean
RESEARCH_CONTINUITY.md
build_oracle.bat
lake-manifest.json
lakefile.toml
lean-toolchain
```

Build files (cited lines):

| path | line | content |
|---|---|---|
| lake-manifest.json | 8 | `"rev": "4bbdccd9c5f862bf90ff12f0a9e2c8be032b9a84",` |
| lake-manifest.json | 9 | `"name": "mathlib",` |
| lake-manifest.json | 11 | `"inputRev": "v4.14.0",` |
| lakefile.toml | 1 | `name = "ns-lean"` |
| lakefile.toml | 2 | `version = "0.1.0"` |
| lakefile.toml | 3 | `defaultTargets = ["NSTorus"]` |
| lakefile.toml | 5 | `[[require]]` |
| lakefile.toml | 6 | `name = "mathlib"` |
| lakefile.toml | 7 | `git = "https://github.com/leanprover-community/mathlib4"` |
| lakefile.toml | 8 | `rev = "v4.14.0"` |
| lakefile.toml | 10 | `[[lean_lib]]` |
| lakefile.toml | 11 | `name = "NSTorus"` |
| lean-toolchain | 1 | `leanprover/lean4:v4.14.0` |

Lean modules and namespaces:

- `NSTorus.lean` (25 lines) — namespaces: none
- `NSTorus/Axioms.lean` (56 lines) — namespaces: NSTorus:14
- `NSTorus/CheckStarRoundTripTape.lean` (27 lines) — namespaces: none
- `NSTorus/Compactness.lean` (118 lines) — namespaces: NSTorus:15
- `NSTorus/DKAM.lean` (116 lines) — namespaces: NSTorus:18
- `NSTorus/Definitions.lean` (92 lines) — namespaces: NSTorus:11
- `NSTorus/Lemmas.lean` (90 lines) — namespaces: NSTorus:12
- `NSTorus/StarRoundTrip.lean` (262 lines) — namespaces: NSTorus.StarRoundTrip:13

Not opened (archives/binary docs): 0 files — listed in inventory.json `step1.ns-lean.archives`.

### NS-Regularity (626 tracked files)

Layout (2 levels; `name/` = directory):

```
.agents/  skills/
.gitignore
AGENTS.md
AUDIT_LEDGER.md
CLAUDE.md
LICENSE
NS_REGULARITY_COMPLETE (1)/  BRIDGE_ENGINE_DEEP_ANALYSIS.md  EXECUTIONER_DAG_CHECKPOINT.md  EXECUTIONER_DAG_FINAL.md  EXECUTION_PLAN_CONTINUUM_CLOSURE.md  GAP_ASSESSMENT_D030.md  NS_REGULARITY_COMPLETE.tar  NS_REGULARITY_COMPLETE_PACKET.md  NS_REGULARITY_PROOF_COMPLETE.md  QMNF_WORKSPACE.tar  SMALL_DATA_REGULARITY_THEOREM.md  SOLENOID_NONEXPANSION_THEOREM.md  crates/
README.md
RESEARCH_CONTINUITY.md
ROUTING_MAP.md
SYNC_STATUS.md
THIRD_PARTY.md
WORKSPACE_ANALYSIS_REPORT.md
WORKSPACE_MANIFEST.md
archive/  ci-retired/
consolidated/  BOUNDED_TRANSPORT.md  CENTERED_BIOT_SAVART_BOUND.md  CLAIM_AUDIT.md  CRAM_MOCK_THETA_TRANSFER.md  EXACT_VELOCITY_LIMIT.md  INTEGRATION_DAG.md  LEGACY_SPLIT_REFINEMENT.md  NS_CONTINUATION_CERTIFICATE.md  NS_GAP_ANALYSIS.md  NS_REFINEMENT.md  PROVENANCE_BLOBS.tsv  README.md  SOURCE_PROVENANCE.md  VALIDATION_COMMANDS.md  bridges/  formal/  n32-vortex-return/  session-2026-10-14/  solvers/
dresden_prime_hunt/  COMPREHENSIVE_RESEARCH_PLAN.md  DRESDEN_PRIME_HUNT_REPORT.docx  DRESDEN_PRIME_HUNT_SYNTHESIS.md  EXECUTIONER_TRUTH_PERTURBER_REPORT.md  FORMALIZATION.md  FORMALIZATION_T11_T15_INTRINSIC_CRAM_ADDRESS.md  INSIGHT_MINING_REPORT.md  PAPER_1_COPRIME_LATTICE_STRATIFICATION.docx  PAPER_2_RNS_NEURAL_INFERENCE.docx  PAPER_3_CRT_NS_SUBCRITICALITY.docx  PRIME_HUNT_RESULTS.md  RESEARCH_PLAN.md  SKILL.md  dresden-prime-hunt.tar.gz  dresden_codex_bridge.rs  mnt/  prime-family-spacetime-v2.tar.gz  prime_hunt.tar.gz  qmnf_unified_merged.tar.gz
fall_of_regularity/  COMPLETE_DISTANCE_ANALYSIS.md  CORRECTED_DISTANCE_ANALYSIS.md  EXACT_INTEGER_NAVIER_STOKES.docx  FAIL_POINT_GENEALOGY.md  MAINTENANCE_PUNCH_LIST.md  MMBF_v2.md  N16_KERNEL_TRITRAY_INTEGRATION.md  NS_PREP.md  NS_REGULARITY_HANDOFF.md  NS_REGULARITY_PAPER.docx  NS_SEAM_FORMALIZATION.md  PARITY_PROBLEM_STATUS.md  PARTITION_FUNCTION_CONNECTION.md  QMNF_RIGOROUS_RESTATEMENT.md  QMNF_TARGET_LOADOUT_ACTION_PLAN.md  WORKSPACE_REVIEW_AND_MERGE_PLAN.md  energy_certificate.rs  lib.rs  ns_active_path_v10.tar.gz  ns_active_path_v6.tar.gz  ns_active_path_v7.tar.gz  ns_active_path_v8.tar.gz  ns_active_path_v8_final.tar.gz  ns_active_path_v9.tar.gz  ns_regularity_complete.tar.gz  ns_regularity_workspace.tar.gz  qmnf_unified_complete.tar.gz  qmnf_unified_workspace.tar.gz
fp2_nttns/  CORPUS_BACKTRACE.md  CRAM_CHIMERA_WHITE_PAPER.docx  CRAM_DEFINITIVE_WHITE_PAPER.docx  CRAM_ERRATA_AND_MHD_EXTENSION.docx  EXECUTION_PLAN.md  FP2_DUAL_TRACK_NS_PROTOCOL.docx  FP2_SESSION_REPORT.md  HANDOFF_LOG.md  HOW_CRAM_PREDICTS.docx  HOW_CRAM_PREDICTS_v2.docx  INDEPENDENT_REANALYSIS_REPORT.md  INNOVATION_MINING_11_SMOOTH.md  K_ELIM_THREE_LAYER_THEOREM-1.md  MAP_OF_ZERO.md  NS_FULL_STATUS_REPORT.docx  NS_FULL_TEST_OUTPUT.txt  NS_REGULARITY_COMPLETE.tar.gz  NS_TECHNICAL_PACKET.md  PHYSICS_INVERTER_RESEARCH_PROPOSAL.docx  QMNF_COMPLETE_THREAD_TRACKER.md  QMNF_Compendium_v2_Corrected.docx  QMNF_Execution_Plan.docx  SESSION_MANIFEST_APR2.md  SESSION_TECHNICAL_PACKET.md  SKILL.md  fp2_ns_prototype.py  k_elim_bsgs_chimera_unification.py  landau_siegel_chimera_analysis.py  ns3d_n32.rs  ns_v5_final.tar.gz  ns_v5_n32_complete.tar.gz  ns_v5_with_n32.tar.gz  prime-family-spacetime-skill.tar.gz  prime-family-spacetime-v2-skill.tar.gz  qcid_ns_bridge.tar.gz  qcid_ns_bridge_calibrated.tar.gz  qcid_ns_bridge_complete.tar.gz  qcid_ns_bridge_final.tar.gz  qmnf_2d_convergence_proved.tar.gz  qmnf_compendium_v2_integrated.tar.gz  … (+19 more entries)
gambit_cram/  CRAM_CAPABILITY_REPORT.md  CRAM_SLOT_PREDICTOR_BLUEPRINT.md  CRAM_Slot_Predictor_Workspace.tar.gz  CRT_SLINGSHOT_THEOREM_STACK.md  Gambit_Workspace_v2.tar.gz  cram-mvp.jsx  cram_harness_v2.py  cram_test_results_v2.json  cram_universal_harness.py  edge_probe.py  gambit_Cargo.toml  gambit_main.rs  gap_scout_session.md  hydra_atlas_v2.json  hydra_slot_v2.py
lean/  .github/  .gitignore  AXIOM_LEDGER.md  FORMALIZATION_DAG.md  NSRegularity.lean  NSRegularity/  PROOF_DAG.md  PROOF_STATUS.md  README.md  blueprint.json  lake-manifest.json  lakefile.toml  lean-toolchain  swarm/
qtc_continuum/  CRAM_Explorer_Apr5_2026.tar.gz  CRAM_Explorer_Blueprint_Apr5_2026.md  CRAM_Explorer_Manifest_Apr5_2026.docx  CRAM_Explorer_Manifest_Apr5_2026.md  QMNF_Session_Compendium_Apr5_2026.docx  bridge-engine.zip  qmnf_lane_audit.png  qmnf_precise_audit.png  qmnf_scanner_vortex.png  qmnf_shadow_disambiguator.png  qmnf_spectral_scanner.png
recumbant_crt/  01_safe_basis_extension.tar.gz  02_global_sacred_cycles.tar.gz  03_safe_anchor_dual_codex.tar.gz  04_infinite_scaffold.tar.gz  05_summit_computation.tar.gz  06_wassan_banded_arithmetic.tar.gz  07_hydra_correction_factor.tar.gz  08_seven_layer_architecture.tar.gz  CRT_UNIVERSAL_SUBSTRATE_ANALYSIS.md  Cargo.toml  GAP_SCOUT_NS_SESSION_2026-03-10.md  HACKFATE_BLUEPRINT_v1.md  HACKFATE_SESSION_LINEAGE_COMPLETE.md  QMNF_CRAM_MASTER_BUNDLE_2026-03-16.tar.gz  RECOMBINANT_BRIDGE_2026-03-10.md  RECOMBINANT_CRT_BRIDGE_TECHNICAL_PACKET.docx  SKILL.md  SUPPLEMENTAL_TECHNICAL_PACKET.docx  TRIAD_ARCHITECTURE_2026-03-10.md  architecture.md  compute_family_ops.py  constraints.md  cram_kahler_schema.py  cram_yukawa_schema.py  expedition_predictions.py  global_sacred_cycles_analysis.py  hackfate_neural_topology.py  hydra-sieve-v3-complete.tar.gz  hydra-sieve-v3-final.tar.gz  hydra-sieve-v3.tar.gz  hydra_deep_investigation.py  hydra_optimal_ops.py  hydra_sieve_v3.py  hydra_test_battery.py  hydra_v3_stress.py  infinite_scaffold_bench.py  lib.rs  main.rs  mnt/  qedde_hackfate_mmbf_unified.tar.gz  … (+8 more entries)
scripts/  certify_fourier_flow.py  n32_vortex_certificate.py  replay_n32_solver.py  verify_biot_savart_domain.py  verify_bounded_transport.py  verify_centered_inverse.py  verify_certificate_search.py  verify_continuation.py  verify_cram_mock_theta.py  verify_exact_transport.py  verify_legacy_split.py  verify_mock_theta_continuation.py  verify_n32_vortex_return.py  verify_n32_vorticity_jets.py  verify_ns_source_blobs.py  verify_rounded_ns_step.py
session_workspaces/  2026-04-13-SLOT-001.md  2026-04-13-SLOT-002.md  2026-04-13-SLOT-003.md  SESSIONS_1-2_SUMMARY.md  SESSIONS_1-3_COMPREHENSIVE.md  SESSION_1_SUMMARY.md  SESSION_2_AUDIT_AND_FIXES.md  WORKSPACE_MANIFEST.md  consensus_fixed.py  head_b_fixed.py  head_d_fixed.py  hydra_atlas.json  hydra_atlas.md  hydra_heads_spec.md  hydra_projector_comparison.json  hydra_projector_comparison.md  hydra_slot.py  projector_signatures.json  projector_signatures.md  projector_slot.py  projector_vs_binary.json  projector_vs_binary.md  sieve_grover.py  sieve_oracle_results.json  sieve_oracle_results.md  sieve_oracle_spec.md  t2_2_run.py  t2_3_run.py  t3_3_run.py  t3_4_run.py  t4_3_run.py
skills/  prime-family-spacetime/
slingshot_grover/  ASTROLOGY_THROUGH_THE_PRIMES.md  CRAM_KNOWLEDGE_CONSOLIDATION.md  cram_essay_harness.py  cram_essay_harness_output.txt  crt_slingshot_extension.py  crt_slingshot_extension_output.txt  crt_slingshot_harness.py  crt_slingshot_harness_output.txt  dense_toric_grover_Cargo.toml  dense_toric_grover_lib.rs  grover_combined_test_output.txt  lemma_s1_dualcodex.py  lemma_s1_dualcodex_output.txt  sparse_toric_grover_FIXED.rs
subcriticality/  CRAM_GEAR_MANIFOLD_TECHNICAL_PACKET.docx  CRAM_THEOREM_STACK.docx  CRAM_TRITRAY_WHITE_PAPER.docx  DEEP_SESSION_ANALYSIS.md  DKAM_SUBCRITICALITY_FORMALIZATION.py  DKAM_SUBCRITICALITY_PAPER.docx  DKAM_SUBCRITICALITY_THEOREM_STACK.md  GEAR_MANIFOLD_README.md  MATHEMATICS_GUIDE_COMPUTATIONAL_ASTROLOGY.md  NS_CRT_FORMALIZATION.py  NS_EXECUTION_DAG.py  QMNF_SESSION_2026-03-26_DKAM.tar.gz  QMNF_SESSION_2026-03-26_DKAM_FINAL.tar.gz  T_SHADOW_FORMALIZATION.docx  T_SHADOW_v2_FORMALIZATION.docx  astrology_engine.py  astrology_support.py  astrology_system.py  benchmark_estimate.py  cram-operator-skill.tar.gz  cram_planetary_schema.py  dresden_corrections.py  dresden_corrections_1d.py  ephemeris_corrections.py  ephemeris_offline.py  event_predictor.py  gear_manifold_v3.py  house_data.py  natal_chart.py  qmnf-explorer-skill.tar.gz  test_crt_manifold.py  transit_engine.py  vedic_layer.py
```

Build files (cited lines):

| path | line | content |
|---|---|---|
| NS_REGULARITY_COMPLETE (1)/crates/asve_engine/Cargo.toml | 2 | `name = "asve_engine"` |
| NS_REGULARITY_COMPLETE (1)/crates/cdhs_telemetry/Cargo.toml | 2 | `name = "cdhs_telemetry"` |
| NS_REGULARITY_COMPLETE (1)/crates/cram_explorer/Cargo.toml | 2 | `name = "cram_explorer"` |
| NS_REGULARITY_COMPLETE (1)/crates/cram_explorer/Cargo.toml | 3 | `version = "1.0.0"` |
| NS_REGULARITY_COMPLETE (1)/crates/cram_explorer/Cargo.toml | 4 | `edition = "2021"` |
| NS_REGULARITY_COMPLETE (1)/crates/dresden_codex/Cargo.toml | 2 | `name = "dresden_codex"` |
| NS_REGULARITY_COMPLETE (1)/crates/dresden_codex/Cargo.toml | 3 | `version = "0.1.0"` |
| NS_REGULARITY_COMPLETE (1)/crates/dresden_codex/Cargo.toml | 4 | `edition = "2021"` |
| NS_REGULARITY_COMPLETE (1)/crates/dresden_codex/Cargo.toml | 8 | `qmnf_primitives = { path = "../qmnf_primitives" }` |
| NS_REGULARITY_COMPLETE (1)/crates/hackfate_runtime/Cargo.toml | 2 | `name = "hackfate_runtime"` |
| NS_REGULARITY_COMPLETE (1)/crates/hackfate_runtime/Cargo.toml | 8 | `wassan_engine = { path = "../wassan_engine" }` |
| NS_REGULARITY_COMPLETE (1)/crates/hackfate_runtime/Cargo.toml | 9 | `time_crystal = { path = "../time_crystal" }` |
| NS_REGULARITY_COMPLETE (1)/crates/hackfate_runtime/Cargo.toml | 10 | `hdv_crt = { path = "../hdv_crt" }` |
| NS_REGULARITY_COMPLETE (1)/crates/hackfate_runtime/Cargo.toml | 11 | `svd_engine = { path = "../svd_engine" }` |
| NS_REGULARITY_COMPLETE (1)/crates/hackfate_runtime/Cargo.toml | 12 | `cdhs_telemetry = { path = "../cdhs_telemetry" }` |
| NS_REGULARITY_COMPLETE (1)/crates/hackfate_runtime/Cargo.toml | 13 | `loki_engine = { path = "../loki_engine" }` |
| NS_REGULARITY_COMPLETE (1)/crates/hackfate_runtime/Cargo.toml | 14 | `asve_engine = { path = "../asve_engine" }` |
| NS_REGULARITY_COMPLETE (1)/crates/hackfate_runtime/Cargo.toml | 15 | `maa_dh = { path = "../maa_dh" }` |
| NS_REGULARITY_COMPLETE (1)/crates/hdv_crt/Cargo.toml | 2 | `name = "hdv_crt"` |
| NS_REGULARITY_COMPLETE (1)/crates/hydra_v3/Cargo.toml | 2 | `name = "hydra_v3"` |
| NS_REGULARITY_COMPLETE (1)/crates/hydra_v3/Cargo.toml | 3 | `version = "3.0.0"` |
| NS_REGULARITY_COMPLETE (1)/crates/hydra_v3/Cargo.toml | 4 | `edition = "2021"` |
| NS_REGULARITY_COMPLETE (1)/crates/k_elim_period/Cargo.toml | 2 | `name = "k_elim_period"` |
| NS_REGULARITY_COMPLETE (1)/crates/k_elim_period/Cargo.toml | 3 | `version = "1.0.0"` |
| NS_REGULARITY_COMPLETE (1)/crates/k_elim_period/Cargo.toml | 4 | `edition = "2021"` |
| NS_REGULARITY_COMPLETE (1)/crates/landau_siegel_chimera/Cargo.toml | 2 | `name = "landau_siegel_chimera"` |
| NS_REGULARITY_COMPLETE (1)/crates/landau_siegel_chimera/Cargo.toml | 3 | `version = "0.1.0"` |
| NS_REGULARITY_COMPLETE (1)/crates/landau_siegel_chimera/Cargo.toml | 4 | `edition = "2021"` |
| NS_REGULARITY_COMPLETE (1)/crates/loki_engine/Cargo.toml | 2 | `name = "loki_engine"` |
| NS_REGULARITY_COMPLETE (1)/crates/maa_dh/Cargo.toml | 2 | `name = "maa_dh"` |
| NS_REGULARITY_COMPLETE (1)/crates/maa_dh/Cargo.toml | 9 | `qmnf_primitives = { path = "../qmnf_primitives" }` |
| NS_REGULARITY_COMPLETE (1)/crates/mmbf_grover_bridge/Cargo.toml | 2 | `name = "mmbf_grover_bridge"` |
| NS_REGULARITY_COMPLETE (1)/crates/ns_v5/Cargo.toml | 2 | `name = "ns_regularity"` |
| NS_REGULARITY_COMPLETE (1)/crates/ns_v5/Cargo.toml | 3 | `version = "2.0.0"` |
| NS_REGULARITY_COMPLETE (1)/crates/ns_v5/Cargo.toml | 4 | `edition = "2021"` |
| NS_REGULARITY_COMPLETE (1)/crates/ns_v5/Cargo.toml | 10 | `qmnf_crtbigint = { path = "qmnf_crtbigint" }` |
| NS_REGULARITY_COMPLETE (1)/crates/ns_v5/qmnf_crtbigint/Cargo.toml | 2 | `name = "qmnf_crtbigint"` |
| NS_REGULARITY_COMPLETE (1)/crates/ns_v5/qmnf_crtbigint/Cargo.toml | 3 | `version = "3.1.0"` |
| NS_REGULARITY_COMPLETE (1)/crates/ns_v5/qmnf_crtbigint/Cargo.toml | 4 | `edition = "2021"` |
| NS_REGULARITY_COMPLETE (1)/crates/ns_v5/qmnf_crtbigint/Cargo.toml | 13 | `lazy_static = "1"` |
| NS_REGULARITY_COMPLETE (1)/crates/ns_winding_v2/Cargo.toml | 2 | `name = "ns_winding_v2"` |
| NS_REGULARITY_COMPLETE (1)/crates/ns_winding_v2/Cargo.toml | 3 | `version = "0.1.0"` |
| NS_REGULARITY_COMPLETE (1)/crates/ns_winding_v2/Cargo.toml | 4 | `edition = "2021"` |
| NS_REGULARITY_COMPLETE (1)/crates/nsgrid3d/Cargo.toml | 2 | `name = "nsgrid3d"` |
| NS_REGULARITY_COMPLETE (1)/crates/nsgrid3d/Cargo.toml | 3 | `version = "0.1.0"` |
| NS_REGULARITY_COMPLETE (1)/crates/nsgrid3d/Cargo.toml | 4 | `edition = "2021"` |
| NS_REGULARITY_COMPLETE (1)/crates/nsgrid3d/Cargo.toml | 13 | `svd_engine = { path = "../svd_engine" }` |
| NS_REGULARITY_COMPLETE (1)/crates/plmg_validator/Cargo.toml | 2 | `name = "plmg_validator"` |
| NS_REGULARITY_COMPLETE (1)/crates/prime_hunt/Cargo.toml | 2 | `name = "prime_hunt"` |
| NS_REGULARITY_COMPLETE (1)/crates/prime_hunt/Cargo.toml | 3 | `version = "3.0.0"` |
| NS_REGULARITY_COMPLETE (1)/crates/prime_hunt/Cargo.toml | 4 | `edition = "2021"` |
| NS_REGULARITY_COMPLETE (1)/crates/qcid_ns_bridge/Cargo.toml | 2 | `name = "qcid_ns_bridge"` |
| NS_REGULARITY_COMPLETE (1)/crates/qcid_ns_bridge/Cargo.toml | 3 | `version = "0.1.0"` |
| NS_REGULARITY_COMPLETE (1)/crates/qcid_ns_bridge/Cargo.toml | 4 | `edition = "2021"` |
| NS_REGULARITY_COMPLETE (1)/crates/qedde_v2/Cargo.toml | 2 | `name = "qedde_v2"` |
| NS_REGULARITY_COMPLETE (1)/crates/qedde_v2/Cargo.toml | 3 | `version = "2.0.0"` |
| NS_REGULARITY_COMPLETE (1)/crates/qedde_v2/Cargo.toml | 4 | `edition = "2021"` |
| NS_REGULARITY_COMPLETE (1)/crates/qedde_v2/Cargo.toml | 11 | `name = "qedde_v2"` |
| NS_REGULARITY_COMPLETE (1)/crates/qedde_v3/Cargo.toml | 2 | `name = "qedde_v3"` |
| NS_REGULARITY_COMPLETE (1)/crates/qedde_v3/Cargo.toml | 3 | `version = "3.0.0"` |
| NS_REGULARITY_COMPLETE (1)/crates/qedde_v3/Cargo.toml | 4 | `edition = "2021"` |
| NS_REGULARITY_COMPLETE (1)/crates/qedde_v3/Cargo.toml | 10 | `name = "qedde_v3"` |
| NS_REGULARITY_COMPLETE (1)/crates/qmnf_primitives/Cargo.toml | 2 | `name = "qmnf_primitives"` |
| NS_REGULARITY_COMPLETE (1)/crates/quantum_continuum_torus/Cargo.toml | 2 | `name = "quantum_continuum_torus"` |
| NS_REGULARITY_COMPLETE (1)/crates/quantum_continuum_torus/Cargo.toml | 3 | `version = "0.1.0"` |
| NS_REGULARITY_COMPLETE (1)/crates/quantum_continuum_torus/Cargo.toml | 4 | `edition = "2021"` |
| NS_REGULARITY_COMPLETE (1)/crates/quantum_continuum_torus/Cargo.toml | 7 | `qmnf_primitives = { path = "../qmnf_primitives" }` |
| NS_REGULARITY_COMPLETE (1)/crates/ramanujan_memory_lane/Cargo.toml | 2 | `name = "ramanujan_memory_lane"` |
| NS_REGULARITY_COMPLETE (1)/crates/ramanujan_memory_lane/Cargo.toml | 3 | `version = "0.1.0"` |
| NS_REGULARITY_COMPLETE (1)/crates/ramanujan_memory_lane/Cargo.toml | 4 | `edition = "2021"` |
| NS_REGULARITY_COMPLETE (1)/crates/ramanujan_memory_lane/Cargo.toml | 7 | `qmnf_primitives = { path = "../qmnf_primitives" }` |
| NS_REGULARITY_COMPLETE (1)/crates/svd_engine/Cargo.toml | 2 | `name = "svd_engine"` |
| NS_REGULARITY_COMPLETE (1)/crates/time_crystal/Cargo.toml | 2 | `name = "time_crystal"` |
| NS_REGULARITY_COMPLETE (1)/crates/wassan_engine/Cargo.toml | 2 | `name = "wassan_engine"` |
| NS_REGULARITY_COMPLETE (1)/crates/wassan_engine/Cargo.toml | 8 | `wassan_holographic = { path = "../wassan_holographic" }` |
| NS_REGULARITY_COMPLETE (1)/crates/wassan_holographic/Cargo.toml | 2 | `name = "wassan_holographic"` |
| consolidated/bridges/qcid_satellite/Cargo.toml | 2 | `name = "qcid_ns_bridge"` |
| consolidated/bridges/qcid_satellite/Cargo.toml | 3 | `version = "0.1.0"` |
| consolidated/bridges/qcid_satellite/Cargo.toml | 4 | `edition = "2021"` |
| consolidated/bridges/qcid_satellite/Cargo.toml | 7 | `ns_regularity = { path = "../../../NS_REGULARITY_COMPLETE (1)/crates/ns_v5" }` |
| consolidated/bridges/qcid_satellite/Cargo.upstream.toml | 2 | `name = "qcid_ns_bridge"` |
| consolidated/bridges/qcid_satellite/Cargo.upstream.toml | 3 | `version = "0.1.0"` |
| consolidated/bridges/qcid_satellite/Cargo.upstream.toml | 4 | `edition = "2021"` |
| consolidated/bridges/qcid_satellite/Cargo.upstream.toml | 7 | `ns_regularity = { path = "../ns_v5" }` |
| consolidated/formal/ns_lean/lake-manifest.json | 8 | `"rev": "4bbdccd9c5f862bf90ff12f0a9e2c8be032b9a84",` |
| consolidated/formal/ns_lean/lake-manifest.json | 9 | `"name": "mathlib",` |
| consolidated/formal/ns_lean/lake-manifest.json | 11 | `"inputRev": "v4.14.0",` |
| consolidated/formal/ns_lean/lakefile.toml | 1 | `name = "ns-lean"` |
| consolidated/formal/ns_lean/lakefile.toml | 2 | `version = "0.1.0"` |
| consolidated/formal/ns_lean/lakefile.toml | 3 | `defaultTargets = ["NSTorus"]` |
| consolidated/formal/ns_lean/lakefile.toml | 5 | `[[require]]` |
| consolidated/formal/ns_lean/lakefile.toml | 6 | `name = "mathlib"` |
| consolidated/formal/ns_lean/lakefile.toml | 7 | `git = "https://github.com/leanprover-community/mathlib4"` |
| consolidated/formal/ns_lean/lakefile.toml | 8 | `rev = "v4.14.0"` |
| consolidated/formal/ns_lean/lakefile.toml | 10 | `[[lean_lib]]` |
| consolidated/formal/ns_lean/lakefile.toml | 11 | `name = "NSTorus"` |
| consolidated/formal/ns_lean/lean-toolchain | 1 | `leanprover/lean4:v4.14.0` |
| gambit_cram/gambit_Cargo.toml | 2 | `name = "gambit"` |
| gambit_cram/gambit_Cargo.toml | 3 | `version = "0.1.0"` |
| gambit_cram/gambit_Cargo.toml | 4 | `edition = "2021"` |
| gambit_cram/gambit_Cargo.toml | 13 | `cram_explorer = { path = "../cram_explorer" }` |
| gambit_cram/gambit_Cargo.toml | 14 | `hydra_v3 = { path = "../hydra_v3" }` |
| gambit_cram/gambit_Cargo.toml | 15 | `prime_hunt = { path = "../prime_hunt" }` |
| gambit_cram/gambit_Cargo.toml | 16 | `qmnf_primitives = { path = "../qmnf_primitives" }` |
| gambit_cram/gambit_Cargo.toml | 17 | `landau_siegel_chimera = { path = "../landau_siegel_chimera" }` |
| gambit_cram/gambit_Cargo.toml | 18 | `time_crystal = { path = "../time_crystal" }` |
| lean/lake-manifest.json | 8 | `"rev": "0531bb79fea20efc9ce6942db46b96be5a919400",` |
| lean/lake-manifest.json | 9 | `"name": "mathlib",` |
| lean/lake-manifest.json | 11 | `"inputRev": "master",` |
| lean/lakefile.toml | 1 | `name = "NSRegularity"` |
| lean/lakefile.toml | 2 | `version = "0.1.0"` |
| lean/lakefile.toml | 3 | `defaultTargets = ["NSRegularity"]` |
| lean/lakefile.toml | 5 | `[[require]]` |
| lean/lakefile.toml | 6 | `name = "mathlib"` |
| lean/lakefile.toml | 7 | `scope = "leanprover-community"` |
| lean/lakefile.toml | 9 | `[[lean_lib]]` |
| lean/lakefile.toml | 10 | `name = "NSRegularity"` |
| lean/lean-toolchain | 1 | `leanprover/lean4:v4.31.0-rc1` |
| recumbant_crt/Cargo.toml | 2 | `name = "hydra-sieve"` |
| recumbant_crt/Cargo.toml | 3 | `version = "3.0.0"` |
| recumbant_crt/Cargo.toml | 4 | `edition = "2021"` |
| recumbant_crt/mnt/user-data/outputs/qmnf_crtbigint/Cargo.toml | 2 | `name = "qmnf_crtbigint"` |
| recumbant_crt/mnt/user-data/outputs/qmnf_crtbigint/Cargo.toml | 3 | `version = "3.0.0"` |
| recumbant_crt/mnt/user-data/outputs/qmnf_crtbigint/Cargo.toml | 4 | `edition = "2021"` |
| recumbant_crt/mnt/user-data/outputs/qmnf_crtbigint/Cargo.toml | 14 | `name = "qmnf_crtbigint"` |
| recumbant_crt/mnt/user-data/outputs/qmnf_crtbigint/Cargo.toml | 18 | `lazy_static = "1.5"` |
| recumbant_crt/mnt/user-data/outputs/qmnf_crtbigint/Cargo.toml | 21 | `criterion = "0.5"` |
| slingshot_grover/dense_toric_grover_Cargo.toml | 2 | `name = "dense_toric_grover"` |

`pub mod` declarations:

- `NS_REGULARITY_COMPLETE (1)/crates/cram_explorer/src/lib.rs` — mod_arith:1, k_elim:2, torus:3, maps:4, apollonian:5, diagnostics:6, holodrive:7, projector:8, shadow_ladder:9
- `NS_REGULARITY_COMPLETE (1)/crates/ns_v5/qmnf_crtbigint/src/lib.rs` — dyncrt:16
- `NS_REGULARITY_COMPLETE (1)/crates/ns_v5/src/lib.rs` — recumbent:54, wassan:55, ns3d:56, ns3d_sobolev:57, ns3d_wassan:58, ns3d_energy:684, ns3d_n16:687, ns3d_n32:689, ns3d_aubin_lions:690, ns3d_d030:691
- `NS_REGULARITY_COMPLETE (1)/crates/ns_winding_v2/src/lib.rs` — energy_certificate:21
- `NS_REGULARITY_COMPLETE (1)/crates/nsgrid3d/src/lib.rs` — ns_grid_3d:1, biot_savart:2, schema_sweep:3, dual_tray:4, schema_program:5, fused_solver:6, inline_oracles:7, cram_ns_bridge:8, regularity_tracker:9, biot_savart_ntt:12, biot_savart_exact:13, dkam_monitor:14, sobolev_winding:15, cram_amplified:16
- `NS_REGULARITY_COMPLETE (1)/crates/prime_hunt/src/lib.rs` — crt:1, exact:2, sieve:3, hydra:4, hunter:5, gear:6, shadow:7, helical:8, monoid:9, orbits:10, compete:11, coprime_families:12, cram_schema:13, grover_hydra:14, intrinsic:15, multi_hydra:16, prove:17
- `NS_REGULARITY_COMPLETE (1)/crates/qcid_ns_bridge/src/lib.rs` — fp2:1, dual_track:2, stencil:3, pipeline:4
- `NS_REGULARITY_COMPLETE (1)/crates/qedde_v2/src/lib.rs` — hydra_lens:4
- `NS_REGULARITY_COMPLETE (1)/crates/qedde_v3/src/lib.rs` — substrate:5
- `NS_REGULARITY_COMPLETE (1)/crates/qmnf_primitives/src/lib.rs` — cram3_grover:357, nine65_mmbf:359, sparse_toric_grover:361, gear_manifold:363, cram_ops:365, cram_safety:367
- `consolidated/bridges/qcid_satellite/src/lib.rs` — fp2:1, dual_track:2, stencil:3, pipeline:4, calibration:5, c_stretch:6, winding_contraction:7, bootstrap_closure:11, sqr_bootstrap:12, h2_closure:13, step_chimera:14, step_chimera_arrow:15, seam1_canonical_sweep:16
- `fall_of_regularity/lib.rs` — energy_certificate:21

Lean modules and namespaces:

- `consolidated/bridges/theory_observations/NSObservations.lean` (43 lines) — namespaces: NSObservations:6
- `consolidated/formal/ns_lean/NSTorus.lean` (23 lines) — namespaces: none
- `consolidated/formal/ns_lean/NSTorus/Axioms.lean` (56 lines) — namespaces: NSTorus:14
- `consolidated/formal/ns_lean/NSTorus/Compactness.lean` (118 lines) — namespaces: NSTorus:15
- `consolidated/formal/ns_lean/NSTorus/DKAM.lean` (116 lines) — namespaces: NSTorus:18
- `consolidated/formal/ns_lean/NSTorus/Definitions.lean` (92 lines) — namespaces: NSTorus:11
- `consolidated/formal/ns_lean/NSTorus/Lemmas.lean` (90 lines) — namespaces: NSTorus:12
- `lean/NSRegularity.lean` (43 lines) — namespaces: none
- `lean/NSRegularity/Adelic.lean` (167 lines) — namespaces: NSRegularity.Adelic:25
- `lean/NSRegularity/Adelic/LaplacianAsPolyOp.lean` (66 lines) — namespaces: NSRegularity.Adelic:17
- `lean/NSRegularity/AubinLions.lean` (122 lines) — namespaces: NSRegularity.AubinLions:22
- `lean/NSRegularity/AubinLions/ResolutionA.lean` (160 lines) — namespaces: NSRegularity.AubinLions:22
- `lean/NSRegularity/AxiomAudit.lean` (102 lines) — namespaces: NSRegularity.AxiomAudit:42
- `lean/NSRegularity/BKM.lean` (115 lines) — namespaces: NSRegularity.BKM:33
- `lean/NSRegularity/Basic.lean` (1 lines) — namespaces: none
- `lean/NSRegularity/Continuum.lean` (92 lines) — namespaces: NSRegularity.Continuum:32
- `lean/NSRegularity/DKAM.lean` (43 lines) — namespaces: NSRegularity.DKAM:13
- `lean/NSRegularity/DKAM/DiffusionMaxPreserving.lean` (271 lines) — namespaces: NSRegularity.DKAM.Diffusion:11
- `lean/NSRegularity/DKAM/Stretching.lean` (51 lines) — namespaces: NSRegularity.DKAM.Stretching:12
- `lean/NSRegularity/DKAM/Winding.lean` (76 lines) — namespaces: NSRegularity.DKAM.Winding:13
- `lean/NSRegularity/GlobalRegularity.lean` (325 lines) — namespaces: NSRegularity.GlobalRegularity:18
- `lean/NSRegularity/GlobalRegularityGeneric.lean` (182 lines) — namespaces: NSRegularity.GlobalRegularity:29
- `lean/NSRegularity/HSquared.lean` (68 lines) — namespaces: NSRegularity.HSquared:22
- `lean/NSRegularity/HSquared/BasisCFL.lean` (101 lines) — namespaces: NSRegularity.HSquared:33
- `lean/NSRegularity/HSquared/DiscreteH2.lean` (367 lines) — namespaces: NSRegularity.HSquared:67
- `lean/NSRegularity/HSquared/ResolutionA.lean` (265 lines) — namespaces: NSRegularity.HSquared:38
- `lean/NSRegularity/HSquared/SBP.lean` (468 lines) — namespaces: NSRegularity.HSquared:29
- `lean/NSRegularity/ZCheck113.lean` (25 lines) — namespaces: NSRegularity.ZCheck113:10
- `lean/NSRegularity/ZCheck113/Component.lean` (65 lines) — namespaces: NSRegularity.ZCheck113:8
- `lean/NSRegularity/ZCheck113/Ops.lean` (37 lines) — namespaces: NSRegularity.ZCheck113:9
- `lean/NSRegularity/ZCheck113/SBP.lean` (7 lines) — namespaces: none
- `lean/NSRegularity/ZCheck113/SBP/Defs.lean` (15 lines) — namespaces: NSRegularity.ZCheck113.SBP:7
- `lean/NSRegularity/ZCheck113/SBP/X.lean` (59 lines) — namespaces: NSRegularity.ZCheck113.SBP:19
- `lean/NSRegularity/ZCheck113/SBP/Y.lean` (20 lines) — namespaces: NSRegularity.ZCheck113.SBP:9
- `lean/NSRegularity/ZCheck113/SBP/Z.lean` (20 lines) — namespaces: NSRegularity.ZCheck113.SBP:9
- `lean/NSRegularity/NS/AdvectionBound.lean` (771 lines) — namespaces: NSRegularity.NS.AdvectionBound:30
- `lean/NSRegularity/NS/BiotSavart.lean` (718 lines) — namespaces: NSRegularity.NS:39
- `lean/NSRegularity/NS/BiotSavartBound.lean` (273 lines) — namespaces: NSRegularity.NS.BiotSavartBound:40
- `lean/NSRegularity/NS/BoundedTransport.lean` (64 lines) — namespaces: NSRegularity.NS.BoundedTransport:4
- `lean/NSRegularity/NS/CenteredKernel8.lean` (82 lines) — namespaces: NSRegularity.NS.CenteredKernel8:8
- `lean/NSRegularity/NS/CurlPreimage.lean` (58 lines) — namespaces: NSRegularity.NS.CurlPreimage:6
- `lean/NSRegularity/NS/Defs.lean` (63 lines) — namespaces: NSRegularity.NS:9
- `lean/NSRegularity/NS/DiffusionCeiling.lean` (266 lines) — namespaces: NSRegularity.NS.DiffusionCeiling:43
- `lean/NSRegularity/NS/ExactTransport.lean` (293 lines) — namespaces: NSRegularity.NS.ExactTransport:5
- `lean/NSRegularity/NS/FullStep.lean` (65 lines) — namespaces: NSRegularity.NS:29
- `lean/NSRegularity/NS/HStepSmallData.lean` (251 lines) — namespaces: NSRegularity.NS.HStep:55
- `lean/NSRegularity/NS/LegacySplit.lean` (79 lines) — namespaces: NSRegularity.NS.LegacySplit:6
- `lean/NSRegularity/NS/MockThetaCurl.lean` (76 lines) — namespaces: NSRegularity.NS.MockThetaCurl:5
- `lean/NSRegularity/NS/MockThetaDiffusion.lean` (36 lines) — namespaces: NSRegularity.NS.MockThetaDiffusion:5
- `lean/NSRegularity/NS/RefinedDiffusion.lean` (118 lines) — namespaces: NSRegularity.NS.RefinedDiffusion:5
- `lean/NSRegularity/NS/RoundedStep.lean` (166 lines) — namespaces: NSRegularity.NS.RoundedStep:6
- `lean/NSRegularity/NS/SmallDataCapstone.lean` (144 lines) — namespaces: NSRegularity.NS.Capstone:24
- `lean/NSRegularity/NS/StretchingBound.lean` (165 lines) — namespaces: NSRegularity.NS.StretchingBound:41
- `lean/NSRegularity/NS/Trajectory.lean` (103 lines) — namespaces: NSRegularity.NS:20
- `lean/NSRegularity/NS/TrivialClosure.lean` (604 lines) — namespaces: NSRegularity.NS.TrivialClosure:36
- `lean/NSRegularity/NonlinearPassage.lean` (83 lines) — namespaces: NSRegularity.NonlinearPassage:36
- `lean/NSRegularity/Shift.lean` (10 lines) — namespaces: none
- `lean/NSRegularity/Shift/Defs.lean` (38 lines) — namespaces: NSRegularity:11
- `lean/NSRegularity/Shift/SnSp.lean` (17 lines) — namespaces: NSRegularity.Shift:9
- `lean/NSRegularity/Shift/SpSn.lean` (17 lines) — namespaces: NSRegularity.Shift:9
- `lean/NSRegularity/Shift/SumGrid.lean` (69 lines) — namespaces: NSRegularity.Shift:17
- `lean/NSRegularity/Shift/SumSn.lean` (25 lines) — namespaces: NSRegularity.Shift:12
- `lean/NSRegularity/Shift/SumSp.lean` (27 lines) — namespaces: NSRegularity.Shift:14
- `lean/NSRegularity/SoundnessProbe.lean` (49 lines) — namespaces: NSRegularity.NS.SoundnessProbe:17
- `lean/NSRegularity/ThreeStream.lean` (91 lines) — namespaces: NSRegularity.ThreeStream:22
- `lean/swarm/candidates/L1.1.deepseek.20260417-174325.lean` (18 lines) — namespaces: NSRegularity.Shift:9
- `lean/swarm/candidates/L1.1.deepseek.20260417-174613.lean` (20 lines) — namespaces: NSRegularity.Shift:9
- `lean/swarm/candidates/L1.1.deepseek.20260417-174917.lean` (18 lines) — namespaces: NSRegularity.Shift:9
- `lean/swarm/candidates/L1.1.kimi.20260417-174008.lean` (25 lines) — namespaces: none
- `lean/swarm/candidates/L1.1.kimi.20260417-174056.lean` (51 lines) — namespaces: none
- `lean/swarm/candidates/L1.1.kimi.20260417-174325.lean` (15 lines) — namespaces: NSRegularity.Shift:5
- `lean/swarm/candidates/L1.1.kimi.20260417-174917.lean` (14 lines) — namespaces: NSRegularity.Shift:5
- `lean/swarm/candidates/L1.1.qwen.20260417-174056.lean` (41 lines) — namespaces: NSRegularity.Shift:11
- `lean/swarm/candidates/L1.1.qwen.20260417-174325.lean` (14 lines) — namespaces: none
- `lean/swarm/candidates/L1.1.qwen.20260417-174613.lean` (4 lines) — namespaces: none
- `lean/swarm/candidates/L1.1.qwen.20260417-174917.lean` (3 lines) — namespaces: none
- `lean/swarm/candidates/L1.2.deepseek.20260417-174917.lean` (18 lines) — namespaces: NSRegularity.Shift:9
- `lean/swarm/candidates/L1.2.kimi.20260417-174917.lean` (5 lines) — namespaces: none
- `lean/swarm/candidates/L1.2.qwen.20260417-174917.lean` (5 lines) — namespaces: none
- `lean/swarm/candidates/L1.3.deepseek.20260417-174917.lean` (41 lines) — namespaces: NSRegularity.Shift:13
- `lean/swarm/candidates/L1.3.deepseek.20260417-182919.lean` (28 lines) — namespaces: NSRegularity.Shift:13
- `lean/swarm/candidates/L1.3.qwen.20260417-174917.lean` (1 lines) — namespaces: none
- `lean/swarm/candidates/L1.3.qwen.20260417-182919.lean` (1 lines) — namespaces: none
- `lean/swarm/candidates/L1.4.deepseek.20260417-175108.lean` (27 lines) — namespaces: NSRegularity.Shift:12
- `lean/swarm/candidates/L1.4.qwen.20260417-175108.lean` (1 lines) — namespaces: none
- `lean/swarm/candidates/L1.5.deepseek.20260417-175220.lean` (33 lines) — namespaces: NSRegularity.ZCheck113.SBP:11
- `lean/swarm/candidates/L1.5.deepseek.20260417-184107.lean` (32 lines) — namespaces: NSRegularity.ZCheck113.SBP:11
- `lean/swarm/candidates/L1.5.qwen.20260417-175220.lean` (1 lines) — namespaces: none
- `lean/swarm/candidates/L1.5.user_draft_failing.lean` (59 lines) — namespaces: NSRegularity.ZCheck113.SBP:19
- `lean/swarm/candidates/L1.6.deepseek.20260417-175413.lean` (22 lines) — namespaces: NSRegularity.ZCheck113.SBP:9
- `lean/swarm/candidates/L1.6.qwen.20260417-175413.lean` (16 lines) — namespaces: none
- `lean/swarm/candidates/L1.7.deepseek.20260417-175448.lean` (27 lines) — namespaces: NSRegularity.ZCheck113.SBP:9
- `lean/swarm/candidates/L1.7.qwen.20260417-175448.lean` (10 lines) — namespaces: none
- `lean/swarm/candidates/L1.8.deepseek.20260417-175519.lean` (45 lines) — namespaces: NSRegularity.ZCheck113:8
- `lean/swarm/candidates/L1.8.deepseek.20260417-184655.lean` (33 lines) — namespaces: NSRegularity.ZCheck113:8
- `lean/swarm/candidates/L1.8.qwen.20260417-175519.lean` (13 lines) — namespaces: none
- `lean/swarm/candidates/L1.8.qwen.20260417-184655.lean` (12 lines) — namespaces: none

Not opened (archives/binary docs): 98 files — listed in inventory.json `step1.NS-Regularity.archives`.

### NS-3D-solver_n32-ntt6 (465 tracked files)

Layout (2 levels; `name/` = directory):

```
.gitignore
.qwen/  settings.json  settings.json.orig
AGENTS.md
CONSOLIDATED_WORK_LOG.md
GITHUB_REPOSITORY_INVENTORY.md
LICENSE
NINE65_BOOTSTRAP_ARCHITECTURE.md
P5B_DAG_P5B9A_GATE.md
PRIME_SUBSTRATE_NAVIGATION.md
PROPOSAL_P5B9A_EXECUTION.md
QWEN.md
README.md
RESEARCH_CONTINUITY.md
THIRD_PARTY.md
WASAN_BENCHMARK_BASELINE.md
WORKSPACE_MANIFEST.md
arena/  Cargo.lock  Cargo.toml  README.md  SESSION_2026-04-27_D024.md  SESSION_2026-04-27_PUSH7.md  SESSION_2026-04-27_PUSH8.md  SESSION_2026-04-27_PUSH9.md  SESSION_2026-04-28_PUSH10_v3.md  crates/  executioner_dag.md  prime_hunt/  qmnf_unified/
imports/  QMNF_WORKSPACE_2026-04-30_D024_push10_v4.tar.gz  SESSION_2026-04-30_PUSH10_v4.md  cram_div_u128.rs  ns3d_n32_crt_v4.rs
ns3d_n32_ntt6_P5B9A_prereqs.rs
```

Build files (cited lines):

| path | line | content |
|---|---|---|
| arena/Cargo.toml | 1 | `[workspace]` |
| arena/Cargo.toml | 3 | `members = [` |
| arena/crates/asve_engine/Cargo.toml | 2 | `name = "asve_engine"` |
| arena/crates/cdhs_telemetry/Cargo.toml | 2 | `name = "cdhs_telemetry"` |
| arena/crates/cram_explorer/Cargo.toml | 2 | `name = "cram_explorer"` |
| arena/crates/cram_explorer/Cargo.toml | 3 | `version = "1.0.0"` |
| arena/crates/cram_explorer/Cargo.toml | 4 | `edition = "2021"` |
| arena/crates/d024_probe/Cargo.toml | 2 | `name = "d024_probe"` |
| arena/crates/d024_probe/Cargo.toml | 3 | `version = "0.1.0"` |
| arena/crates/d024_probe/Cargo.toml | 4 | `edition = "2021"` |
| arena/crates/d024_probe/Cargo.toml | 8 | `nsgrid3d = { path = "../nsgrid3d" }` |
| arena/crates/d024_probe/Cargo.toml | 9 | `quantum_continuum_torus = { path = "../quantum_continuum_torus" }` |
| arena/crates/d024_probe/Cargo.toml | 10 | `qmnf_primitives = { path = "../qmnf_primitives" }` |
| arena/crates/d024_probe/Cargo.toml | 11 | `qmnf_crtbigint = { path = "../ns_v5/qmnf_crtbigint" }` |
| arena/crates/d024_probe/Cargo.toml | 12 | `ns_regularity = { path = "../ns_v5" }` |
| arena/crates/hackfate_runtime/Cargo.toml | 2 | `name = "hackfate_runtime"` |
| arena/crates/hackfate_runtime/Cargo.toml | 8 | `wassan_engine = { path = "../wassan_engine" }` |
| arena/crates/hackfate_runtime/Cargo.toml | 9 | `time_crystal = { path = "../time_crystal" }` |
| arena/crates/hackfate_runtime/Cargo.toml | 10 | `hdv_crt = { path = "../hdv_crt" }` |
| arena/crates/hackfate_runtime/Cargo.toml | 11 | `svd_engine = { path = "../svd_engine" }` |
| arena/crates/hackfate_runtime/Cargo.toml | 12 | `cdhs_telemetry = { path = "../cdhs_telemetry" }` |
| arena/crates/hackfate_runtime/Cargo.toml | 13 | `loki_engine = { path = "../loki_engine" }` |
| arena/crates/hackfate_runtime/Cargo.toml | 14 | `asve_engine = { path = "../asve_engine" }` |
| arena/crates/hackfate_runtime/Cargo.toml | 15 | `maa_dh = { path = "../maa_dh" }` |
| arena/crates/hdv_crt/Cargo.toml | 2 | `name = "hdv_crt"` |
| arena/crates/hydra_v3/Cargo.toml | 2 | `name = "hydra_v3"` |
| arena/crates/hydra_v3/Cargo.toml | 3 | `version = "3.0.0"` |
| arena/crates/hydra_v3/Cargo.toml | 4 | `edition = "2021"` |
| arena/crates/k_elim_period/Cargo.toml | 2 | `name = "k_elim_period"` |
| arena/crates/k_elim_period/Cargo.toml | 3 | `version = "1.0.0"` |
| arena/crates/k_elim_period/Cargo.toml | 4 | `edition = "2021"` |
| arena/crates/landau_siegel_chimera/Cargo.toml | 2 | `name = "landau_siegel_chimera"` |
| arena/crates/landau_siegel_chimera/Cargo.toml | 3 | `version = "0.1.0"` |
| arena/crates/landau_siegel_chimera/Cargo.toml | 4 | `edition = "2021"` |
| arena/crates/loki_engine/Cargo.toml | 2 | `name = "loki_engine"` |
| arena/crates/maa_dh/Cargo.toml | 2 | `name = "maa_dh"` |
| arena/crates/maa_dh/Cargo.toml | 9 | `qmnf_primitives = { path = "../qmnf_primitives" }` |
| arena/crates/mmbf_grover_bridge/Cargo.toml | 2 | `name = "mmbf_grover_bridge"` |
| arena/crates/ns_v5/Cargo.toml | 2 | `name = "ns_regularity"` |
| arena/crates/ns_v5/Cargo.toml | 3 | `version = "2.0.0"` |
| arena/crates/ns_v5/Cargo.toml | 4 | `edition = "2021"` |
| arena/crates/ns_v5/Cargo.toml | 10 | `qmnf_crtbigint = { path = "qmnf_crtbigint" }` |
| arena/crates/ns_v5/qmnf_crtbigint/Cargo.toml | 2 | `name = "qmnf_crtbigint"` |
| arena/crates/ns_v5/qmnf_crtbigint/Cargo.toml | 3 | `version = "3.1.0"` |
| arena/crates/ns_v5/qmnf_crtbigint/Cargo.toml | 4 | `edition = "2021"` |
| arena/crates/ns_v5/qmnf_crtbigint/Cargo.toml | 13 | `lazy_static = "1"` |
| arena/crates/ns_winding_v2/Cargo.toml | 2 | `name = "ns_winding_v2"` |
| arena/crates/ns_winding_v2/Cargo.toml | 3 | `version = "0.1.0"` |
| arena/crates/ns_winding_v2/Cargo.toml | 4 | `edition = "2021"` |
| arena/crates/nsgrid3d/Cargo.toml | 2 | `name = "nsgrid3d"` |
| arena/crates/nsgrid3d/Cargo.toml | 3 | `version = "0.1.0"` |
| arena/crates/nsgrid3d/Cargo.toml | 4 | `edition = "2021"` |
| arena/crates/nsgrid3d/Cargo.toml | 13 | `svd_engine = { path = "../svd_engine" }` |
| arena/crates/plmg_validator/Cargo.toml | 2 | `name = "plmg_validator"` |
| arena/crates/prime_hunt/Cargo.toml | 2 | `name = "prime_hunt"` |
| arena/crates/prime_hunt/Cargo.toml | 3 | `version = "3.0.0"` |
| arena/crates/prime_hunt/Cargo.toml | 4 | `edition = "2021"` |
| arena/crates/qcid_ns_bridge/Cargo.toml | 2 | `name = "qcid_ns_bridge"` |
| arena/crates/qcid_ns_bridge/Cargo.toml | 3 | `version = "0.1.0"` |
| arena/crates/qcid_ns_bridge/Cargo.toml | 4 | `edition = "2021"` |
| arena/crates/qcid_ns_bridge/Cargo.toml | 7 | `ns_regularity = { path = "../ns_v5" }` |
| arena/crates/qedde_v2/Cargo.toml | 2 | `name = "qedde_v2"` |
| arena/crates/qedde_v2/Cargo.toml | 3 | `version = "2.0.0"` |
| arena/crates/qedde_v2/Cargo.toml | 4 | `edition = "2021"` |
| arena/crates/qedde_v2/Cargo.toml | 11 | `name = "qedde_v2"` |
| arena/crates/qedde_v3/Cargo.toml | 2 | `name = "qedde_v3"` |
| arena/crates/qedde_v3/Cargo.toml | 3 | `version = "3.0.0"` |
| arena/crates/qedde_v3/Cargo.toml | 4 | `edition = "2021"` |
| arena/crates/qedde_v3/Cargo.toml | 10 | `name = "qedde_v3"` |
| arena/crates/qmnf_primitives/Cargo.toml | 2 | `name = "qmnf_primitives"` |
| arena/crates/quantum_continuum_torus/Cargo.toml | 2 | `name = "quantum_continuum_torus"` |
| arena/crates/quantum_continuum_torus/Cargo.toml | 3 | `version = "0.1.0"` |
| arena/crates/quantum_continuum_torus/Cargo.toml | 4 | `edition = "2021"` |
| arena/crates/quantum_continuum_torus/Cargo.toml | 7 | `qmnf_primitives = { path = "../qmnf_primitives" }` |
| arena/crates/ramanujan_memory_lane/Cargo.toml | 2 | `name = "ramanujan_memory_lane"` |
| arena/crates/ramanujan_memory_lane/Cargo.toml | 3 | `version = "0.1.0"` |
| arena/crates/ramanujan_memory_lane/Cargo.toml | 4 | `edition = "2021"` |
| arena/crates/ramanujan_memory_lane/Cargo.toml | 7 | `qmnf_primitives = { path = "../qmnf_primitives" }` |
| arena/crates/sanity_crt/Cargo.toml | 2 | `name = "sanity_crt"` |
| arena/crates/sanity_crt/Cargo.toml | 3 | `version = "0.1.0"` |
| arena/crates/sanity_crt/Cargo.toml | 4 | `edition = "2021"` |
| arena/crates/sanity_crt/Cargo.toml | 7 | `qmnf_crtbigint = { path = "../ns_v5/qmnf_crtbigint" }` |
| arena/crates/svd_engine/Cargo.toml | 2 | `name = "svd_engine"` |
| arena/crates/time_crystal/Cargo.toml | 2 | `name = "time_crystal"` |
| arena/crates/wassan_engine/Cargo.toml | 2 | `name = "wassan_engine"` |
| arena/crates/wassan_engine/Cargo.toml | 8 | `wassan_holographic = { path = "../wassan_holographic" }` |
| arena/crates/wassan_holographic/Cargo.toml | 2 | `name = "wassan_holographic"` |
| arena/prime_hunt/Cargo.toml | 2 | `name = "prime_hunt"` |
| arena/prime_hunt/Cargo.toml | 3 | `version = "0.1.0"` |
| arena/prime_hunt/Cargo.toml | 4 | `edition = "2021"` |
| arena/qmnf_unified/Cargo.toml | 1 | `[workspace]` |
| arena/qmnf_unified/Cargo.toml | 3 | `members = [` |
| arena/qmnf_unified/crates/asve_engine/Cargo.toml | 2 | `name = "asve_engine"` |
| arena/qmnf_unified/crates/cdhs_telemetry/Cargo.toml | 2 | `name = "cdhs_telemetry"` |
| arena/qmnf_unified/crates/cram_explorer/Cargo.toml | 2 | `name = "cram_explorer"` |
| arena/qmnf_unified/crates/cram_explorer/Cargo.toml | 3 | `version = "1.0.0"` |
| arena/qmnf_unified/crates/cram_explorer/Cargo.toml | 4 | `edition = "2021"` |
| arena/qmnf_unified/crates/hackfate_runtime/Cargo.toml | 2 | `name = "hackfate_runtime"` |
| arena/qmnf_unified/crates/hackfate_runtime/Cargo.toml | 8 | `wassan_engine = { path = "../wassan_engine" }` |
| arena/qmnf_unified/crates/hackfate_runtime/Cargo.toml | 9 | `time_crystal = { path = "../time_crystal" }` |
| arena/qmnf_unified/crates/hackfate_runtime/Cargo.toml | 10 | `hdv_crt = { path = "../hdv_crt" }` |
| arena/qmnf_unified/crates/hackfate_runtime/Cargo.toml | 11 | `svd_engine = { path = "../svd_engine" }` |
| arena/qmnf_unified/crates/hackfate_runtime/Cargo.toml | 12 | `cdhs_telemetry = { path = "../cdhs_telemetry" }` |
| arena/qmnf_unified/crates/hackfate_runtime/Cargo.toml | 13 | `loki_engine = { path = "../loki_engine" }` |
| arena/qmnf_unified/crates/hackfate_runtime/Cargo.toml | 14 | `asve_engine = { path = "../asve_engine" }` |
| arena/qmnf_unified/crates/hackfate_runtime/Cargo.toml | 15 | `maa_dh = { path = "../maa_dh" }` |
| arena/qmnf_unified/crates/hdv_crt/Cargo.toml | 2 | `name = "hdv_crt"` |
| arena/qmnf_unified/crates/hydra_v3/Cargo.toml | 2 | `name = "hydra_v3"` |
| arena/qmnf_unified/crates/hydra_v3/Cargo.toml | 3 | `version = "3.0.0"` |
| arena/qmnf_unified/crates/hydra_v3/Cargo.toml | 4 | `edition = "2021"` |
| arena/qmnf_unified/crates/k_elim_period/Cargo.toml | 2 | `name = "k_elim_period"` |
| arena/qmnf_unified/crates/k_elim_period/Cargo.toml | 3 | `version = "1.0.0"` |
| arena/qmnf_unified/crates/k_elim_period/Cargo.toml | 4 | `edition = "2021"` |
| arena/qmnf_unified/crates/landau_siegel_chimera/Cargo.toml | 2 | `name = "landau_siegel_chimera"` |
| arena/qmnf_unified/crates/landau_siegel_chimera/Cargo.toml | 3 | `version = "0.1.0"` |
| arena/qmnf_unified/crates/landau_siegel_chimera/Cargo.toml | 4 | `edition = "2021"` |
| arena/qmnf_unified/crates/loki_engine/Cargo.toml | 2 | `name = "loki_engine"` |
| arena/qmnf_unified/crates/maa_dh/Cargo.toml | 2 | `name = "maa_dh"` |
| arena/qmnf_unified/crates/maa_dh/Cargo.toml | 9 | `qmnf_primitives = { path = "../qmnf_primitives" }` |
| arena/qmnf_unified/crates/mmbf_grover_bridge/Cargo.toml | 2 | `name = "mmbf_grover_bridge"` |
| arena/qmnf_unified/crates/ns_v5/Cargo.toml | 2 | `name = "ns_regularity"` |
| arena/qmnf_unified/crates/ns_v5/Cargo.toml | 3 | `version = "2.0.0"` |
| arena/qmnf_unified/crates/ns_v5/Cargo.toml | 4 | `edition = "2021"` |
| arena/qmnf_unified/crates/ns_v5/Cargo.toml | 14 | `qmnf_crtbigint = { path = "qmnf_crtbigint" }` |
| arena/qmnf_unified/crates/ns_v5/qmnf_crtbigint/Cargo.toml | 2 | `name = "qmnf_crtbigint"` |
| arena/qmnf_unified/crates/ns_v5/qmnf_crtbigint/Cargo.toml | 3 | `version = "3.1.0"` |
| arena/qmnf_unified/crates/ns_v5/qmnf_crtbigint/Cargo.toml | 4 | `edition = "2021"` |
| arena/qmnf_unified/crates/ns_v5/qmnf_crtbigint/Cargo.toml | 13 | `lazy_static = "1"` |
| arena/qmnf_unified/crates/ns_winding_v2/Cargo.toml | 2 | `name = "ns_winding_v2"` |
| arena/qmnf_unified/crates/ns_winding_v2/Cargo.toml | 3 | `version = "0.1.0"` |
| arena/qmnf_unified/crates/ns_winding_v2/Cargo.toml | 4 | `edition = "2021"` |
| arena/qmnf_unified/crates/nsgrid3d/Cargo.toml | 2 | `name = "nsgrid3d"` |
| arena/qmnf_unified/crates/nsgrid3d/Cargo.toml | 3 | `version = "0.1.0"` |
| arena/qmnf_unified/crates/nsgrid3d/Cargo.toml | 4 | `edition = "2021"` |
| arena/qmnf_unified/crates/nsgrid3d/Cargo.toml | 13 | `svd_engine = { path = "../svd_engine" }` |
| arena/qmnf_unified/crates/plmg_validator/Cargo.toml | 2 | `name = "plmg_validator"` |
| arena/qmnf_unified/crates/prime_hunt/Cargo.toml | 2 | `name = "prime_hunt"` |
| arena/qmnf_unified/crates/prime_hunt/Cargo.toml | 3 | `version = "3.0.0"` |
| arena/qmnf_unified/crates/prime_hunt/Cargo.toml | 4 | `edition = "2021"` |
| arena/qmnf_unified/crates/qcid_ns_bridge/Cargo.toml | 2 | `name = "qcid_ns_bridge"` |
| arena/qmnf_unified/crates/qcid_ns_bridge/Cargo.toml | 3 | `version = "0.1.0"` |
| arena/qmnf_unified/crates/qcid_ns_bridge/Cargo.toml | 4 | `edition = "2021"` |
| arena/qmnf_unified/crates/qedde_v2/Cargo.toml | 2 | `name = "qedde_v2"` |
| arena/qmnf_unified/crates/qedde_v2/Cargo.toml | 3 | `version = "2.0.0"` |
| arena/qmnf_unified/crates/qedde_v2/Cargo.toml | 4 | `edition = "2021"` |
| arena/qmnf_unified/crates/qedde_v2/Cargo.toml | 11 | `name = "qedde_v2"` |
| arena/qmnf_unified/crates/qedde_v3/Cargo.toml | 2 | `name = "qedde_v3"` |
| arena/qmnf_unified/crates/qedde_v3/Cargo.toml | 3 | `version = "3.0.0"` |
| arena/qmnf_unified/crates/qedde_v3/Cargo.toml | 4 | `edition = "2021"` |
| arena/qmnf_unified/crates/qedde_v3/Cargo.toml | 10 | `name = "qedde_v3"` |
| arena/qmnf_unified/crates/qmnf_primitives/Cargo.toml | 2 | `name = "qmnf_primitives"` |
| arena/qmnf_unified/crates/quantum_continuum_torus/Cargo.toml | 2 | `name = "quantum_continuum_torus"` |
| arena/qmnf_unified/crates/quantum_continuum_torus/Cargo.toml | 3 | `version = "0.1.0"` |
| arena/qmnf_unified/crates/quantum_continuum_torus/Cargo.toml | 4 | `edition = "2021"` |
| arena/qmnf_unified/crates/quantum_continuum_torus/Cargo.toml | 7 | `qmnf_primitives = { path = "../qmnf_primitives" }` |
| arena/qmnf_unified/crates/ramanujan_memory_lane/Cargo.toml | 2 | `name = "ramanujan_memory_lane"` |
| arena/qmnf_unified/crates/ramanujan_memory_lane/Cargo.toml | 3 | `version = "0.1.0"` |
| arena/qmnf_unified/crates/ramanujan_memory_lane/Cargo.toml | 4 | `edition = "2021"` |
| arena/qmnf_unified/crates/ramanujan_memory_lane/Cargo.toml | 7 | `qmnf_primitives = { path = "../qmnf_primitives" }` |
| arena/qmnf_unified/crates/svd_engine/Cargo.toml | 2 | `name = "svd_engine"` |
| arena/qmnf_unified/crates/time_crystal/Cargo.toml | 2 | `name = "time_crystal"` |
| arena/qmnf_unified/crates/wassan_engine/Cargo.toml | 2 | `name = "wassan_engine"` |
| arena/qmnf_unified/crates/wassan_engine/Cargo.toml | 8 | `wassan_holographic = { path = "../wassan_holographic" }` |
| arena/qmnf_unified/crates/wassan_holographic/Cargo.toml | 2 | `name = "wassan_holographic"` |
| arena/qmnf_unified/python/hydra/rust/Cargo.toml | 2 | `name = "hydra-sieve"` |
| arena/qmnf_unified/python/hydra/rust/Cargo.toml | 3 | `version = "3.0.0"` |
| arena/qmnf_unified/python/hydra/rust/Cargo.toml | 4 | `edition = "2021"` |

`pub mod` declarations:

- `arena/crates/cram_explorer/src/lib.rs` — mod_arith:1, k_elim:2, torus:3, maps:4, apollonian:5, diagnostics:6, holodrive:7, projector:8, shadow_ladder:9
- `arena/crates/ns_v5/src/lib.rs` — recumbent:54, wassan:55, ns3d:56, ns3d_sobolev:57, ns3d_wassan:58, ns3d_energy:681, ns3d_n16:684, ns3d_n32:686, ns3d_n32_crt:687, ns3d_n32_crt_v2:688, ns3d_n32_crt_v3;:689, cram_div:690, cram_div_u128:691, ns3d_aubin_lions:692, ns3d_n32_ntt6:693, cram_div_ext:694, ns3d_n32_crt_v4;:695, ns3d_n32_roundoff:696, ns3d_n32_centered_inverse:697, assault_witness:698
- `arena/crates/ns_winding_v2/src/lib.rs` — energy_certificate:21
- `arena/crates/nsgrid3d/src/lib.rs` — ns_grid_3d:1, biot_savart:2, schema_sweep:3, dual_tray:4, schema_program:5, fused_solver:6, inline_oracles:7, cram_ns_bridge:8, regularity_tracker:9, biot_savart_ntt:12, biot_savart_exact:13, dkam_monitor:14, sobolev_winding:15, cram_amplified:16
- `arena/crates/prime_hunt/src/lib.rs` — crt:1, exact:2, sieve:3, hydra:4, hunter:5, gear:6, shadow:7, helical:8, monoid:9, orbits:10, compete:11, coprime_families:12, cram_schema:13, grover_hydra:14, intrinsic:15, multi_hydra:16, prove:17
- `arena/crates/qcid_ns_bridge/src/lib.rs` — fp2:1, dual_track:2, stencil:3, pipeline:4, calibration:5, c_stretch:6, winding_contraction:7, bootstrap_closure:11, sqr_bootstrap:12, h2_closure:13, step_chimera:14, step_chimera_arrow:15, seam1_canonical_sweep:16
- `arena/crates/qedde_v2/src/lib.rs` — hydra_lens:4
- `arena/crates/qedde_v3/src/lib.rs` — substrate:5
- `arena/crates/qmnf_primitives/src/lib.rs` — cram3_grover:300, nine65_mmbf:302, sparse_toric_grover:304, gear_manifold:306, cram_ops:308, cram_safety:310
- `arena/qmnf_unified/crates/cram_explorer/src/lib.rs` — mod_arith:1, k_elim:2, torus:3, maps:4, apollonian:5, diagnostics:6, holodrive:7, projector:8, shadow_ladder:9
- `arena/qmnf_unified/crates/ns_v5/src/lib.rs` — recumbent:54, wassan:55, ns3d:56, ns3d_sobolev:57, ns3d_wassan:58, ns3d_energy:681, ns3d_n16:684, ns3d_stencil_bs:685, ns3d_n32:686
- `arena/qmnf_unified/crates/ns_winding_v2/src/lib.rs` — energy_certificate:21
- `arena/qmnf_unified/crates/nsgrid3d/src/lib.rs` — ns_grid_3d:1, biot_savart:2, schema_sweep:3, dual_tray:4, schema_program:5, fused_solver:6, inline_oracles:7, cram_ns_bridge:8, regularity_tracker:9, biot_savart_ntt:12, biot_savart_exact:13, dkam_monitor:14, sobolev_winding:15, cram_amplified:16
- `arena/qmnf_unified/crates/prime_hunt/src/lib.rs` — crt:1, exact:2, sieve:3, hydra:4, hunter:5, gear:6, shadow:7, helical:8, monoid:9, orbits:10, compete:11, coprime_families:12, cram_schema:13, grover_hydra:14, intrinsic:15, multi_hydra:16, prove:17
- `arena/qmnf_unified/crates/qcid_ns_bridge/src/lib.rs` — fp2:1, dual_track:2, stencil:3, pipeline:4
- `arena/qmnf_unified/crates/qedde_v2/src/lib.rs` — hydra_lens:4
- `arena/qmnf_unified/crates/qedde_v3/src/lib.rs` — substrate:5
- `arena/qmnf_unified/crates/qmnf_primitives/src/lib.rs` — cram3_grover:300, nine65_mmbf:302, sparse_toric_grover:304, gear_manifold:306, cram_ops:308, cram_safety:310

Lean modules and namespaces:

- `arena/qmnf_unified/lean/QMNF_Remediated.lean` (397 lines) — namespaces: none
- `arena/qmnf_unified/lean/QmnfNS_Extended.lean` (465 lines) — namespaces: none
- `arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean` (486 lines) — namespaces: none

Not opened (archives/binary docs): 1 files — listed in inventory.json `step1.NS-3D-solver_n32-ntt6.archives`.

## Steps 2–3 — Layers

### L1 exact-integer arithmetic

| exact_name | kind | repo | path:line | signature_or_value | status | reuse_note | note |
|---|---|---|---|---|---|---|---|
| `N` | const | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:11 | `pub const N: usize = 32;` | FOUND | reimplement_if_changed_N | grid side for the N32 module |
| `NS_SCALE` | const | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:13 | `pub const NS_SCALE: i64 = 10000;` | FOUND | import_as_is | fixed-point denominator |
| `NTT_PRIMES` | const | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:16 | `pub const NTT_PRIMES: [u64; 4] = [769, 929, 1153, 1217];` | FOUND | import_as_is | arithmetic re-checked in Python: each p ≡ 1 (mod 32) |
| `NTT_ROOTS` | const | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:17 | `pub const NTT_ROOTS: [u64; 4] = [251, 701, 286, 540]; // primitive 32nd roots` | FOUND | import_as_is | arithmetic re-checked in Python: r^32≡1, r^16≢1 mod each p |
| `I_MOD` | const | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:18 | `pub const I_MOD: [u64; 4] = [707, 605, 140, 78]; // sqrt(-1) mod p` | FOUND | import_as_is | arithmetic re-checked in Python: i^2≡-1 and i=r^8 mod each p |
| `N_INV_3D` | const | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:19 | `pub const N_INV_3D: [u64; 4] = [18, 694, 617, 1110]; // 32^{-3} mod p` | FOUND | import_as_is | arithmetic re-checked in Python: n·32^3≡1 mod each p |
| `NTT_MODULUS` | const | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:20 | `pub const NTT_MODULUS: u64 = 1_002_448_197_601;` | FOUND | import_as_is | arithmetic re-checked in Python: 769·929·1153·1217 = 1002448197601 |
| `G_C01` | const | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:23 | `const G_C01: u64 = 749;   // 769^{-1} mod 929` | FOUND | import_as_is | arithmetic re-checked in Python: private (no pub) |
| `G_C012` | const | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:24 | `const G_C012: u64 = 839;  // (769*929)^{-1} mod 1153` | FOUND | import_as_is | arithmetic re-checked in Python: private (no pub) |
| `G_C0123` | const | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:25 | `const G_C0123: u64 = 720; // (769*929*1153)^{-1} mod 1217` | FOUND | import_as_is | arithmetic re-checked in Python: private (no pub) |
| `NTT_MAT` | const | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:55 | `static NTT_MAT: [[[u64; N]; N]; 4] = build_ntt_mat();` | FOUND | import_as_is | private static built by const fn build_ntt_mat (line 28) |
| `ntt1d` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:101 | `pub fn ntt1d(f: &[u64; N], p_idx: usize) -> [u64; N] {` | FOUND | import_as_is | O(N^2) matrix DFT mod p, positive exponent |
| `intt1d_unnorm` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:114 | `pub fn intt1d_unnorm(fhat: &[u64; N], p_idx: usize) -> [u64; N] {` | FOUND | import_as_is | inverse without 1/N |
| `ntt3d` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:136 | `pub fn ntt3d(f: &Field3D, p_idx: usize) -> Box<[[[u64; N]; N]; N]> {` | FOUND | import_as_is | reduces i64 → [0,p) via ((f % p)+p)%p (line 131); axis order k,j,i |
| `intt3d` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:163 | `pub fn intt3d(fhat: &[[[u64; N]; N]; N], p_idx: usize) -> Box<[[[u64; N]; N]; N]> {` | FOUND | import_as_is | normalizes by N_INV_3D (lines 181-185) |
| `garner4` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:190 | `pub fn garner4(r: [u64; 4]) -> i64 {` | FOUND | import_as_is | ascending Garner; centred lift: x≤⌊M/2⌋ → x else x−M (lines 203-204) |
| `mulmod` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d.rs:158 | `pub fn mulmod(a: u64, b: u64, p: u64) -> u64 {` | FOUND | import_as_is | imported by ns3d_n32.rs:9 |
| `modinv` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d.rs:187 | `pub fn modinv(a: u64, p: u64) -> u64 {` | FOUND | import_as_is | imported by ns3d_n32.rs:9 |
| `scale_mod` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d.rs:201 | `pub fn scale_mod(k: i64, a: u64, p: u64) -> u64 {` | FOUND | import_as_is | signed scalar × residue |
| `NTT_PRIMES_6` | const | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32_ntt6.rs:58 | `pub const NTT_PRIMES_6: [u64; 6] = [769, 929, 1153, 1217, 1409, 1601];` | FOUND | import_as_is | arithmetic re-checked in Python: 6 primes ≡1 mod 32 |
| `NTT_ROOTS_6` | const | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32_ntt6.rs:62 | `pub const NTT_ROOTS_6: [u64; 6] = [251, 701, 286, 540, 10, 109];` | FOUND | import_as_is | arithmetic re-checked in Python: primitive 32nd roots |
| `I_MOD_6` | const | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32_ntt6.rs:66 | `pub const I_MOD_6: [u64; 6] = [707, 605, 140, 78, 452, 1561];` | FOUND | import_as_is | arithmetic re-checked in Python: i=r^8 |
| `N_INV_3D_6` | const | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32_ntt6.rs:70 | `pub const N_INV_3D_6: [u64; 6] = [18, 694, 617, 1110, 765, 1479];` | FOUND | import_as_is | arithmetic re-checked in Python:  |
| `G_C_6` | const | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32_ntt6.rs:74 | `pub const G_C_6: [u64; 6] = [` | FOUND | import_as_is | arithmetic re-checked in Python: values on lines 75-80 = [1,749,839,720,755,347] |
| `M_NTT_6` | const | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32_ntt6.rs:84 | `pub const M_NTT_6: u128 = 2_261_331_666_182_114_209;` | FOUND | import_as_is | arithmetic re-checked in Python: product of 6 primes |
| `garner6_centered_i128` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32_ntt6.rs:222 | `pub fn garner6_centered_i128(r: [u64; 6]) -> i128 {` | FOUND | import_as_is | used by tests/n32_cyclic_roundtrip.rs:152 |
| `ntt3d_ext` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32_ntt6.rs:154 | `pub fn ntt3d_ext(f: &[[[i64; N]; N]; N], p_idx: usize) -> Box<[[[u64; N]; N]; N]> {` | FOUND | import_as_is |  |
| `intt3d_ext` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32_ntt6.rs:186 | `pub fn intt3d_ext(fhat: &[[[u64; N]; N]; N], p_idx: usize) -> Box<[[[u64; N]; N]; N]> {` | FOUND | import_as_is |  |
| `M_NTT` | const | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/cram_div.rs:87 | `pub const M_NTT: u128 = 769 * 929 * 1153 * 1217; // 1_002_568_584_801` | FOUND | wrap | expression correct; trailing comment value disagrees — see DISCREPANCY X2 |
| `EXT_BASIS` | const | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/cram_div.rs:95 | `pub const EXT_BASIS: [u64; 6] = [769, 929, 1153, 1217, MOD_2POW, MOD_5POW];` | FOUND | wrap | 4 NTT primes + 2^31 + 5^9 (lines 82-83) |
| `garner_n_centered_i128` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/cram_div.rs:394 | `pub fn garner_n_centered_i128(residues: &[u64], primes: &[u64]) -> i128 {` | FOUND | import_as_is |  |
| `trunc_div_signed` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/cram_div.rs:524 | `pub fn trunc_div_signed(x: &ExtRes, ctx: &DivCtx) -> ExtRes {` | FOUND | wrap | truncating signed division in residue form |
| `EXT_BASIS_U128` | const | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/cram_div_u128.rs:52 | `pub const EXT_BASIS_U128: [u128; 6] = [769, 929, 1153, 1217, LANE_2POW, LANE_5POW];` | FOUND | import_as_is | lanes 2^63 and 5^25 (lines 50-51) |
| `cram_div_exact_pos_u128` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/cram_div_u128.rs:285 | `pub fn cram_div_exact_pos_u128(x: &ExtResU128, d: u128) -> ExtResU128 {` | FOUND | import_as_is | debug_assert d \| M_small (line 287) |
| `EXT_BASIS_8` | const | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/cram_div_ext.rs:46 | `pub const EXT_BASIS_8: [u64; EXT_LANES] = [` | FOUND | wrap |  |
| `integer_sine` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/qmnf_crtbigint/src/lib.rs:752 | `pub fn integer_sine(k: usize, n: usize, scale: i64) -> i64 {` | FOUND | reimplement_if_changed_N | Bhaskara-type integer approximation of sin(2πk/N)·scale (comments lines 769-774) |
| `NTT_PRIMES` | const | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d.rs:66 | `pub const NTT_PRIMES: [u64; 4] = [73, 89, 97, 113];` | FOUND | reimplement_if_changed_N | N=8 module (line 48); arithmetic re-checked in Python: ≡1 mod 8 |
| `NTT_PRIMES` | const | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n16.rs:13 | `pub const NTT_PRIMES: [u64; 4] = [577, 593, 641, 673];` | FOUND | reimplement_if_changed_N | N=16 module; arithmetic re-checked in Python: ≡1 mod 16 |
| `garner4` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d.rs:335 | `pub fn garner4(r: [u64; 4]) -> i64 {` | FOUND | reimplement_if_changed_N | N=8 variant over [73,89,97,113] |
| `garner4` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n16.rs:190 | `pub fn garner4(r: [u64; 4]) -> i64 {` | FOUND | reimplement_if_changed_N | N=16 variant over [577,593,641,673] |
| `BASIS` | const | NS-Regularity | scripts/verify_n32_vortex_return.py:13 | `BASIS = (2, 3, 5, 7, 11, 13)` | FOUND | import_as_is | primary channels; M = prod(BASIS) (line 14) |
| `CRT_WEIGHTS` | const | NS-Regularity | scripts/verify_n32_vortex_return.py:18 | `CRT_WEIGHTS = tuple((M // p) * pow(M // p, -1, p) for p in BASIS)` | FOUND | import_as_is | (M/p)·((M/p)^{-1} mod p) |
| `primaryCRT` | def | ns-lean | NSTorus/StarRoundTrip.lean:20-21 | `def primaryCRT (r2 r3 r5 r7 r11 r13 : Int) : Int := ⏎ (15015*r2 + 20020*r3 + 6006*r5 + 25740*r7 + 16380*r11 + 6930*r13) % 30030` | FOUND | import_as_is | coefficients on line 21; proved by primaryCRT_correct (line 23) |
| `PRIMARY` | const | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/tests/n32_cyclic_roundtrip.rs:26 | `const PRIMARY: [i64; 6] = [2, 3, 5, 7, 11, 13];` | FOUND | import_as_is |  |
| `M` | const | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/tests/n32_cyclic_roundtrip.rs:25 | `const M: i64 = 30_030;` | FOUND | import_as_is |  |

### L2 grid and field types

| exact_name | kind | repo | path:line | signature_or_value | status | reuse_note | note |
|---|---|---|---|---|---|---|---|
| `Field3D` | type | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:57 | `pub type Field3D = [[[i64; N]; N]; N];` | FOUND | reimplement_if_changed_N | N=32 → 32^3 i64 values |
| `zero_field` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:59 | `pub fn zero_field() -> Field3D { [[[0i64; N]; N]; N] }` | FOUND | import_as_is |  |
| `Vort3D` | type | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:62 | `pub struct Vort3D { pub wx: Field3D, pub wy: Field3D, pub wz: Field3D }` | FOUND | import_as_is | #[derive(Clone)] on line 61 |
| `Vel3D` | type | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:63 | `pub struct Vel3D { pub ux: Field3D, pub uy: Field3D, pub uz: Field3D }` | FOUND | import_as_is | no derive |
| `Vort3D::zero` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:66 | `pub fn zero() -> Self { Self { wx: zero_field(), wy: zero_field(), wz: zero_field() } }` | FOUND | import_as_is | impl Vort3D at line 65 |
| `Vort3D::taylor_green` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:68 | `pub fn taylor_green(amplitude: i64) -> Self {` | FOUND | wrap | wz = 0; products truncated by `/ NS_SCALE` twice (lines 76-77) |
| `Vort3D::abc_flow` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:82 | `pub fn abc_flow(amplitude: i64) -> Self {` | FOUND | wrap | truncated `/ NS_SCALE` per term (lines 91-93) |
| `NsParams` | type | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:386 | `pub struct NsParams { pub nu_scaled: i64, pub dt_latt: i64 }` | FOUND | import_as_is | fields nu_scaled, dt_latt (i64) |
| `NsParams::cfl_max` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:389 | `pub fn cfl_max(nu_scaled: i64) -> Self {` | FOUND | import_as_is | dt_latt = S²·N²/(6·max(ν,1)), floor ≥1 (lines 391-392) |
| `NttField` | type | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d.rs:261 | `pub type NttField = [[[u64; N]; N]; N];` | FOUND | reimplement_if_changed_N | N=8 module only; N32 uses Box<[[[u64;N];N];N]> |
| `CRTVortExtU128` | type | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32_crt_v4.rs:35 | `pub struct CRTVortExtU128 {` | FOUND | import_as_is |  |
| `CRTVortExtU128::from_i64` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32_crt_v4.rs:42 | `pub fn from_i64(w: &Vort3D) -> Self {` | FOUND | import_as_is |  |
| `cyclic_field` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/tests/n32_cyclic_roundtrip.rs:34 | `fn cyclic_field(x: i64) -> Vort3D {` | FOUND | wrap | test-local (not pub); wx=8M·COS[j%4], wy=8M·COS[k%4], wz=8x·COS[i%4] (lines 40-42) |
| `DiscreteVelocityField` | def | ns-lean | NSTorus/Definitions.lean:20-21 | `def DiscreteVelocityField (N : ℕ) := ⏎ Fin N → Fin N → Fin N → ℤ × ℤ × ℤ` | FOUND | import_as_is | body on line 21: Fin N → Fin N → Fin N → ℤ × ℤ × ℤ |
| `Grid32` | def | ns-lean | NSTorus/StarRoundTrip.lean:74 | `abbrev Grid32 (α : Type) := Fin 32 → Fin 32 → Fin 32 → α × α × α` | FOUND | import_as_is |  |
| `Samples` | type | ns-lean | NSTorus/StarRoundTrip.lean:63 | `structure Samples (α : Type) where` | FOUND | import_as_is | fields origin,x,z,xz (lines 64-67) |
| `initialVorticity` | def | ns-lean | NSTorus/StarRoundTrip.lean:97-98 | `def initialVorticity (x : Int) : Grid32 Int := fun i j k => ⏎ (8*30030*quarterCos j, 8*30030*quarterCos k, 8*x*quarterCos i)` | FOUND | import_as_is | body line 98 mirrors cyclic_field |
| `Grid` | def | NS-Regularity | lean/NSRegularity/Shift/Defs.lean:25 | `abbrev Grid := Fin N → Fin N → Fin N → Int` | FOUND | import_as_is | Int-valued scalar grid over Fin N |
| `VField` | type | NS-Regularity | lean/NSRegularity/Shift/Defs.lean:28 | `structure VField where` | FOUND | import_as_is | fields x, y, z used as w.x/w.y/w.z (HSquared.lean:60) |
| `NsParams` | type | NS-Regularity | lean/NSRegularity/NS/Defs.lean:33 | `structure NsParams where` | FOUND | import_as_is | Lean mirror of Rust NsParams |

### L3 solver step paths and tests

| exact_name | kind | repo | path:line | signature_or_value | status | reuse_note | note |
|---|---|---|---|---|---|---|---|
| `biot_savart` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:213 | `pub fn biot_savart(w: &Vort3D) -> Vel3D {` | FOUND | import_as_is | per-prime spectral û=i k×ω̂/\|k\|²; then garner4(r)/n6 with Rust `/` (truncation toward zero) at lines 269-271 |
| `discrete_laplacian` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:297 | `pub fn discrete_laplacian(f: &Field3D) -> Field3D {` | FOUND | import_as_is | 7-point periodic; i128 sum then clamp to i64 (line 307) |
| `discrete_advection_skew` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:312 | `pub fn discrete_advection_skew(u: &Vel3D, wl: &Field3D) -> Field3D {` | FOUND | import_as_is | (raw·N)/(4·S), truncation toward zero, clamp (line 336) |
| `discrete_stretching` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:356 | `pub fn discrete_stretching(w: &Vort3D, ul: &Field3D) -> Field3D {` | FOUND | wrap | (raw·N)/(2·S) truncation; differences taken in i64 before widening (lines 365-367) — see DISCREPANCY X3 |
| `energy_residual_exact` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:343 | `pub fn energy_residual_exact(u: &Vel3D, w: &Vort3D) -> i128 {` | FOUND | import_as_is |  |
| `ns_step` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:396 | `pub fn ns_step(w: &Vort3D, p: &NsParams) -> Vort3D {` | FOUND | import_as_is | explicit Euler: diff=ν·lap/S², next=w+(dt·rhs)/N², both truncating `/` (lines 408-410); clamp i64 (line 411) |
| `ns_step` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d.rs:706 | `pub fn ns_step(w: &Vort3D, p: &NsParams) -> Vort3D {` | FOUND | reimplement_if_changed_N | N=8 step uses discrete_advection (not _skew) and biot_savart_n8 (lines 708-713); see DISCREPANCY X6 |
| `ns_step_crt_v4` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32_crt_v4.rs:281 | `pub fn ns_step_crt_v4(w: &CRTVortExtU128, params: &NsParams) -> CRTVortExtU128 {` | FOUND | import_as_is | divisions via ext_div_signed = sign-symmetric truncation (lines 140-149) |
| `u128_garner_centered` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32_crt_v4.rs:259 | `fn u128_garner_centered(r: &[u128; 4]) -> i128 {` | FOUND | import_as_is | private; same centring as garner4 (lines 273-274) |
| `centered_integer_velocity` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32_centered_inverse.rs:19 | `pub fn centered_integer_velocity(w: &Vort3D) -> Result<Vel3D, CenteredInverseError> {` | FOUND | wrap | returns Result<Vel3D, CenteredInverseError> |
| `production_step_bounds` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32_roundoff.rs:40 | `pub fn production_step_bounds(` | FOUND | wrap |  |
| `MAX_RECONSTRUCTED_VELOCITY` | const | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32_roundoff.rs:17 | `pub const MAX_RECONSTRUCTED_VELOCITY: u128 = (NTT_MODULUS as u128 / 2) / N6;` | FOUND | import_as_is |  |
| `garner_reconstruction_n32` | test | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:472 | `fn garner_reconstruction_n32() {` | FOUND | evidence_only | unit test in mod tests (line 423) |
| `ntt_roundtrip_3d_n32` | test | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:447 | `fn ntt_roundtrip_3d_n32() {` | FOUND | evidence_only |  |
| `bs_calibration_n32` | test | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs:523 | `fn bs_calibration_n32() {` | FOUND | evidence_only |  |
| `signed_window_and_primary_collisions` | test | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/tests/n32_cyclic_roundtrip.rs:212 | `fn signed_window_and_primary_collisions() {` | FOUND | evidence_only | PR #2 test file |
| `both_production_steps_fix_the_three_colliding_inputs` | test | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/tests/n32_cyclic_roundtrip.rs:232 | `fn both_production_steps_fix_the_three_colliding_inputs() {` | FOUND | evidence_only | asserts ns_step and ns_step_crt_v4 leave cyclic_field unchanged at nu_scaled=dt_latt=1 (lines 154-176) |
| `export_source_packet` | test | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/tests/n32_cyclic_roundtrip.rs:257 | `fn export_source_packet() {` | FOUND | evidence_only | driven by env vars; see L5 |

### L4 Lean axioms and definitions (every declaration in every tracked .lean file)

| exact_name | kind | repo | path:line | signature_or_value | status | reuse_note | note |
|---|---|---|---|---|---|---|---|
| `A1_integerPrimacy` | axiom | ns-lean | NSTorus/Axioms.lean:22 | `axiom A1_integerPrimacy : True` | FOUND | wrap | `axiom` in namespace NSTorus; Lean states `True` by design (ns-lean CLAUDE.md:34: placeholder; content carried by name+docstring, verified outside the file). Content: Int-typed DiscreteVelocityField (ns-lean NSTorus/Definitions.lean:20-21); N32 hot path float-free (NS-3D-solver_n32-ntt6 ns3d_n32.rs: every f64 at line ≥537, inside mod tests starting line 422); certificate is Fraction-only (NS-Regularity scripts/n32_vortex_certificate.py:9). Tension: skew-advection writes back through clamp(i64::MIN, i64::MAX) (ns3d_n32.rs:336), which saturates silently on overflow |
| `A2_crtUniqueness` | axiom | ns-lean | NSTorus/Axioms.lean:26 | `axiom A2_crtUniqueness : True` | FOUND | wrap | `axiom` in namespace NSTorus; Lean states `True` by design (ns-lean CLAUDE.md:34: placeholder; content carried by name+docstring, verified outside the file). Content: proved for the Safe Basis S6 as Theory-of-the-One adapters/MockThetaAnalytic/SafeBasisCRT.lean:31 unique_address (built 2026-12-09, axioms propext/Classical.choice/Quot.sound); ns-lean StarRoundTrip.lean:23 primaryCRT_correct. Tension: the docstring's basis is the NTT prime set [769,929,1153,1217] (ns3d_n32.rs:16), for which no CRT-uniqueness theorem was found; it is exercised by Rust garner4 (ns3d_n32.rs:190) and tests |
| `A3_skewAdvectionNeutral` | axiom | ns-lean | NSTorus/Axioms.lean:31-34 | `axiom A3_skewAdvectionNeutral` | FOUND | wrap | `axiom` in namespace NSTorus; Lean states a sum of zeros (hdivFree : True) by design (ns-lean CLAUDE.md:34: placeholder; content carried by name+docstring, verified outside the file). Content: NS-Regularity lean/NSRegularity/ZCheck113.lean:18 zcheck_113 : residual u ω = 0 (no divergence-free hypothesis needed); Rust ZCheck #113 tests assert_eq!(residual, 0) (ns3d_adversarial.rs:84-139). Tension: the Rust rounded operator's division remainders can leave work (ns3d_n32.rs:341-342) |
| `A4_exactBiotSavart` | axiom | ns-lean | NSTorus/Axioms.lean:38-40 | `axiom A4_exactBiotSavart` | FOUND | wrap | `axiom` in namespace NSTorus; Lean states ∃ u, True, a statement skeleton by design (ns-lean CLAUDE.md:48). Content: NS-Regularity carries Biot–Savart as ledgered axioms (lean/NSRegularity/NS/BiotSavart.lean:84,101,112; BiotSavartBound.lean:230; lean/AXIOM_LEDGER.md) — assumed there, not proved; exactness exercised in Rust biot_savart (ns3d_n32.rs:213) via garner4 then `/ n6` truncation (lines 269-271). Tensions: docstring says two-prime → i128, code is four-prime → i64 (DISCREPANCY X7); Garner runs inside ns_step (ns3d_n32.rs:396-397), which the repo frames as the velocity boundary (ns3d_n32_crt.rs:333) |
| `A5_discreteDiffusionNonpos` | axiom | ns-lean | NSTorus/Axioms.lean:44-50 | `axiom A5_discreteDiffusionNonpos` | FOUND | wrap | `axiom` in namespace NSTorus; 1D 3-point stencil stated in full (an axiom here). The 3D identity Σ f·Δf = −gradSqForward is proved as NS-Regularity lean/NSRegularity/HSquared/SBP.lean:231 sbp_quadratic |
| `A6_vorticityStretching3D` | axiom | ns-lean | NSTorus/Axioms.lean:54-56 | `axiom A6_vorticityStretching3D : True` | FOUND | wrap | `axiom` in namespace NSTorus; Lean states `True` by design (ns-lean CLAUDE.md:34: placeholder; content carried by name+docstring, verified outside the file). Content: NS-Regularity consolidated/n32-vortex-return/whitepaper.tex:86-90 (∂t of the four-site functional at t=0 equals b; only stretching contributes) with its Fraction certificate; StretchingBound.lean:115 bounds stretching above. Tension: Rust stretching_nonzero_abc_n32 (ns3d_n32.rs:508) prints but asserts nothing |
| `signedWord` | def | ns-lean | NSTorus/CheckStarRoundTripTape.lean:10-12 | `private def signedWord (tape : ByteArray) (i : Nat) : Int :=` | FOUND | import_as_is | `def` |
| `main` | def | ns-lean | NSTorus/CheckStarRoundTripTape.lean:14-27 | `def main (arguments : List String) : IO UInt32 := do` | FOUND | import_as_is | `def` |
| `weakCompactness` | theorem | ns-lean | NSTorus/Compactness.lean:28-36 | `theorem weakCompactness` | SORRY | do_not_reuse_and_why: proof contains sorry | `theorem` in namespace NSTorus |
| `strongCompactnessAubinLions` | theorem | ns-lean | NSTorus/Compactness.lean:51-60 | `theorem strongCompactnessAubinLions` | SORRY | do_not_reuse_and_why: proof contains sorry | `theorem` in namespace NSTorus |
| `nonlinearPassageToLimit` | theorem | ns-lean | NSTorus/Compactness.lean:74-80 | `theorem nonlinearPassageToLimit` | SORRY | do_not_reuse_and_why: proof contains sorry | `theorem` in namespace NSTorus |
| `continuumBridge` | theorem | ns-lean | NSTorus/Compactness.lean:104-118 | `theorem continuumBridge` | SORRY | do_not_reuse_and_why: proof contains sorry | `theorem` in namespace NSTorus |
| `degS` | def | ns-lean | NSTorus/DKAM.lean:29 | `def degS : ℕ := 2` | FOUND | import_as_is | `def` in namespace NSTorus |
| `rhoBiotSavart` | def | ns-lean | NSTorus/DKAM.lean:32 | `def rhoBiotSavart : ℕ := 3` | FOUND | import_as_is | `def` in namespace NSTorus |
| `dkamSubcriticalityGap` | def | ns-lean | NSTorus/DKAM.lean:35 | `def dkamSubcriticalityGap : ℕ := rhoBiotSavart - degS` | FOUND | import_as_is | `def` in namespace NSTorus |
| `dkamGap_eq_one` | theorem | ns-lean | NSTorus/DKAM.lean:37-39 | `theorem dkamGap_eq_one : dkamSubcriticalityGap = 1 := by` | FOUND | import_as_is | `theorem` in namespace NSTorus |
| `dkam_subcriticality` | theorem | ns-lean | NSTorus/DKAM.lean:53-55 | `theorem dkam_subcriticality : degS < rhoBiotSavart := by` | FOUND | import_as_is | `theorem` in namespace NSTorus |
| `isqrt` | def | ns-lean | NSTorus/DKAM.lean:69 | `def isqrt (n : ℕ) : ℕ := Nat.sqrt n` | FOUND | import_as_is | `def` in namespace NSTorus |
| `windingEnergyBound` | theorem | ns-lean | NSTorus/DKAM.lean:79-87 | `theorem windingEnergyBound` | SORRY | do_not_reuse_and_why: proof contains sorry | `theorem` in namespace NSTorus |
| `discreteRegularityFromSubcriticality` | theorem | ns-lean | NSTorus/DKAM.lean:106-116 | `theorem discreteRegularityFromSubcriticality` | SORRY | do_not_reuse_and_why: proof contains sorry | `theorem` in namespace NSTorus |
| `DiscreteVelocityField` | def | ns-lean | NSTorus/Definitions.lean:20-21 | `def DiscreteVelocityField (N : ℕ) :=` | FOUND | import_as_is | `def` in namespace NSTorus |
| `liftingOperator` | def | ns-lean | NSTorus/Definitions.lean:30-36 | `noncomputable def liftingOperator` | UNCLEAR | reimplement_if_changed_X: wrap the tuple on line 36 in parentheses | `def` in namespace NSTorus; the docstring (line 29) says the map uses sorry, but the body has none. The tuple on line 36 has no enclosing parentheses. The same syntax, reproduced in isolation on Lean 4.14.0, fails with `unexpected token ','; expected command`, and the parenthesized control passes. The file itself was not compiled: it needs Mathlib at v4.14.0 |
| `discreteEnergy` | def | ns-lean | NSTorus/Definitions.lean:43-46 | `def discreteEnergy (u : DiscreteVelocityField N) : ℤ :=` | FOUND | wrap | `def` in namespace NSTorus; ½ factor dropped (comment line 48) |
| `discreteDissipation` | def | ns-lean | NSTorus/Definitions.lean:55-60 | `def discreteDissipation (u : DiscreteVelocityField N) : ℤ :=` | UNCLEAR | reimplement_if_changed_X: sum all three axes | `def` in namespace NSTorus; the docstring sums over the directions d, but the body differences only along j₁ (lines 58-60). A 3-axis form exists in NS-Regularity: lean/NSRegularity/HSquared/SBP.lean:218 gradSqForward |
| `CurveOfInfiniteDescent` | type | ns-lean | NSTorus/Definitions.lean:69-74 | `structure CurveOfInfiniteDescent (nu : ℝ) (T : ℝ) where` | FOUND | wrap | `structure` in namespace NSTorus; the field energyMonotone concludes True: a statement skeleton by convention (ns-lean CLAUDE.md:48), with the open gap [GAP D5-a] at line 74 |
| `discreteTimeDeriv` | def | ns-lean | NSTorus/Definitions.lean:83-92 | `def discreteTimeDeriv` | FOUND | import_as_is | `def` in namespace NSTorus |
| `exactEnergyIdentity` | theorem | ns-lean | NSTorus/Lemmas.lean:27-33 | `theorem exactEnergyIdentity` | SORRY | do_not_reuse_and_why: proof contains sorry | `theorem` in namespace NSTorus |
| `uniformL2H1Bounds` | theorem | ns-lean | NSTorus/Lemmas.lean:51-60 | `theorem uniformL2H1Bounds` | SORRY | do_not_reuse_and_why: proof contains sorry | `theorem` in namespace NSTorus |
| `timeDerivativeBound` | theorem | ns-lean | NSTorus/Lemmas.lean:75-90 | `theorem timeDerivativeBound` | SORRY | do_not_reuse_and_why: proof contains sorry | `theorem` in namespace NSTorus |
| `primary` | def | ns-lean | NSTorus/StarRoundTrip.lean:15 | `def primary (x : Int) : Int := x % 30030` | FOUND | import_as_is | `def` in namespace NSTorus.StarRoundTrip |
| `sister` | def | ns-lean | NSTorus/StarRoundTrip.lean:17 | `def sister (x : Int) : Int := x % 30031` | FOUND | import_as_is | `def` in namespace NSTorus.StarRoundTrip |
| `primaryCRT` | def | ns-lean | NSTorus/StarRoundTrip.lean:20-21 | `def primaryCRT (r2 r3 r5 r7 r11 r13 : Int) : Int :=` | FOUND | import_as_is | `def` in namespace NSTorus.StarRoundTrip |
| `primaryCRT_correct` | theorem | ns-lean | NSTorus/StarRoundTrip.lean:23-30 | `theorem primaryCRT_correct (x : Int) :` | FOUND | import_as_is | `theorem` in namespace NSTorus.StarRoundTrip |
| `decodeSource` | def | ns-lean | NSTorus/StarRoundTrip.lean:33-39 | `def decodeSource (p s : Int) : Option Int :=` | FOUND | import_as_is | `def` in namespace NSTorus.StarRoundTrip |
| `decodeSource_correct` | theorem | ns-lean | NSTorus/StarRoundTrip.lean:41-56 | `theorem decodeSource_correct (x : Int) (lo : -30030 ≤ x) (hi : x ≤ 30030) :` | FOUND | import_as_is | `theorem` in namespace NSTorus.StarRoundTrip |
| `endpoint_channels` | theorem | ns-lean | NSTorus/StarRoundTrip.lean:58-60 | `theorem endpoint_channels :` | FOUND | import_as_is | `theorem` in namespace NSTorus.StarRoundTrip |
| `Samples` | type | ns-lean | NSTorus/StarRoundTrip.lean:63-67 | `structure Samples (α : Type) where` | FOUND | import_as_is | `structure` in namespace NSTorus.StarRoundTrip |
| `numerator` | def | ns-lean | NSTorus/StarRoundTrip.lean:70-71 | `def numerator [Sub α] [Add α] (s : Samples α) : α :=` | FOUND | import_as_is | `def` in namespace NSTorus.StarRoundTrip |
| `Grid32` | def | ns-lean | NSTorus/StarRoundTrip.lean:74 | `abbrev Grid32 (α : Type) := Fin 32 → Fin 32 → Fin 32 → α × α × α` | FOUND | import_as_is | `abbrev` in namespace NSTorus.StarRoundTrip |
| `sampleXZ` | def | ns-lean | NSTorus/StarRoundTrip.lean:77-78 | `def sampleXZ (f : Fin 32 → Fin 32 → Fin 32 → α) : Samples α :=` | FOUND | import_as_is | `def` in namespace NSTorus.StarRoundTrip |
| `sampleX` | def | ns-lean | NSTorus/StarRoundTrip.lean:80-81 | `def sampleX (u : Grid32 α) : Samples α :=` | FOUND | import_as_is | `def` in namespace NSTorus.StarRoundTrip |
| `quarterCos` | def | ns-lean | NSTorus/StarRoundTrip.lean:84-88 | `def quarterCos (i : Fin 32) : Int :=` | FOUND | import_as_is | `def` in namespace NSTorus.StarRoundTrip |
| `quarterSin` | def | ns-lean | NSTorus/StarRoundTrip.lean:90-94 | `def quarterSin (i : Fin 32) : Int :=` | FOUND | import_as_is | `def` in namespace NSTorus.StarRoundTrip |
| `initialVorticity` | def | ns-lean | NSTorus/StarRoundTrip.lean:97-98 | `def initialVorticity (x : Int) : Grid32 Int := fun i j k =>` | FOUND | import_as_is | `def` in namespace NSTorus.StarRoundTrip |
| `initial_z_observation` | theorem | ns-lean | NSTorus/StarRoundTrip.lean:100-103 | `theorem initial_z_observation (x : Int) :` | FOUND | import_as_is | `theorem` in namespace NSTorus.StarRoundTrip |
| `initial_mixed_vanishes` | theorem | ns-lean | NSTorus/StarRoundTrip.lean:105-106 | `theorem initial_mixed_vanishes (x : Int) :` | FOUND | import_as_is | `theorem` in namespace NSTorus.StarRoundTrip |
| `initialXSlope` | def | ns-lean | NSTorus/StarRoundTrip.lean:110-111 | `def initialXSlope (x : Int) (i j k : Fin 32) : Int :=` | FOUND | import_as_is | `def` in namespace NSTorus.StarRoundTrip |
| `initial_slope_numerator` | theorem | ns-lean | NSTorus/StarRoundTrip.lean:113-116 | `theorem initial_slope_numerator (x : Int) :` | FOUND | import_as_is | `theorem` in namespace NSTorus.StarRoundTrip |
| `mapGrid` | def | ns-lean | NSTorus/StarRoundTrip.lean:119-121 | `def mapGrid (f : α → β) (u : Grid32 α) : Grid32 β := fun i j k =>` | FOUND | import_as_is | `def` in namespace NSTorus.StarRoundTrip |
| `numerator_mapGrid` | theorem | ns-lean | NSTorus/StarRoundTrip.lean:123-127 | `theorem numerator_mapGrid {α : Type} [Add α] [Sub α] (cast : Int → α)` | FOUND | import_as_is | `theorem` in namespace NSTorus.StarRoundTrip |
| `mixed_mode` | theorem | ns-lean | NSTorus/StarRoundTrip.lean:129-132 | `theorem mixed_mode (c a b m : Int) :` | FOUND | import_as_is | `theorem` in namespace NSTorus.StarRoundTrip |
| `Within` | def | ns-lean | NSTorus/StarRoundTrip.lean:135-136 | `def Within (measured expected radius : Int) : Prop :=` | FOUND | import_as_is | `def` in namespace NSTorus.StarRoundTrip |
| `SampleErrors` | type | ns-lean | NSTorus/StarRoundTrip.lean:138-142 | `structure SampleErrors (measured ideal : Samples Int) (e : Int) : Prop where` | FOUND | import_as_is | `structure` in namespace NSTorus.StarRoundTrip |
| `four_sample_error` | theorem | ns-lean | NSTorus/StarRoundTrip.lean:144-149 | `theorem four_sample_error {measured ideal : Samples Int} {e : Int}` | FOUND | import_as_is | `theorem` in namespace NSTorus.StarRoundTrip |
| `four_sample_error_attained` | theorem | ns-lean | NSTorus/StarRoundTrip.lean:152-160 | `theorem four_sample_error_attained (e : Int) (nonnegative : 0 ≤ e) :` | FOUND | import_as_is | `theorem` in namespace NSTorus.StarRoundTrip |
| `InCell` | def | ns-lean | NSTorus/StarRoundTrip.lean:163-164 | `def InCell (n scale x : Int) : Prop :=` | FOUND | import_as_is | `def` in namespace NSTorus.StarRoundTrip |
| `roundScaled` | def | ns-lean | NSTorus/StarRoundTrip.lean:167 | `def roundScaled (n scale : Int) : Int := (2*n + scale) / (2*scale)` | FOUND | import_as_is | `def` in namespace NSTorus.StarRoundTrip |
| `midpoint_tie` | theorem | ns-lean | NSTorus/StarRoundTrip.lean:170-173 | `theorem midpoint_tie :` | FOUND | import_as_is | `theorem` in namespace NSTorus.StarRoundTrip |
| `roundScaled_correct` | theorem | ns-lean | NSTorus/StarRoundTrip.lean:175-188 | `theorem roundScaled_correct {n scale x : Int} (positive : 0 < scale)` | FOUND | import_as_is | `theorem` in namespace NSTorus.StarRoundTrip |
| `records_ordered` | theorem | ns-lean | NSTorus/StarRoundTrip.lean:192-199 | `theorem records_ordered {nx ny scale x y : Int} (positive : 0 < scale)` | FOUND | import_as_is | `theorem` in namespace NSTorus.StarRoundTrip |
| `wordNumerator` | def | ns-lean | NSTorus/StarRoundTrip.lean:203 | `def wordNumerator (q : Int) : Int := 30030*q*1536` | FOUND | import_as_is | `def` in namespace NSTorus.StarRoundTrip |
| `decodeWord` | def | ns-lean | NSTorus/StarRoundTrip.lean:205 | `def decodeWord (q : Int) : Int := roundScaled (wordNumerator q) 49939711` | FOUND | import_as_is | `def` in namespace NSTorus.StarRoundTrip |
| `CertifiedWordError` | def | ns-lean | NSTorus/StarRoundTrip.lean:209-210 | `def CertifiedWordError (q x : Int) : Prop :=` | FOUND | import_as_is | `def` in namespace NSTorus.StarRoundTrip |
| `` | def | ns-lean | NSTorus/StarRoundTrip.lean:212-214 | `instance (q x : Int) : Decidable (CertifiedWordError q x) := by` | FOUND | import_as_is | `instance` in namespace NSTorus.StarRoundTrip |
| `certified_word_cell` | theorem | ns-lean | NSTorus/StarRoundTrip.lean:216-220 | `theorem certified_word_cell {q x : Int} (bound : CertifiedWordError q x) :` | FOUND | import_as_is | `theorem` in namespace NSTorus.StarRoundTrip |
| `decodeWord_correct` | theorem | ns-lean | NSTorus/StarRoundTrip.lean:222-224 | `theorem decodeWord_correct {q x : Int} (bound : CertifiedWordError q x) :` | FOUND | import_as_is | `theorem` in namespace NSTorus.StarRoundTrip |
| `calibrated_round_trip` | theorem | ns-lean | NSTorus/StarRoundTrip.lean:226-230 | `theorem calibrated_round_trip {q x : Int} (lo : -30030 ≤ x) (hi : x ≤ 30030)` | FOUND | import_as_is | `theorem` in namespace NSTorus.StarRoundTrip |
| `certified_words_ordered` | theorem | ns-lean | NSTorus/StarRoundTrip.lean:232-236 | `theorem certified_words_ordered {q₁ q₂ x y : Int} (hx : CertifiedWordError q₁ x)` | FOUND | import_as_is | `theorem` in namespace NSTorus.StarRoundTrip |
| `recorded_words` | theorem | ns-lean | NSTorus/StarRoundTrip.lean:238-240 | `theorem recorded_words :` | FOUND | import_as_is | `theorem` in namespace NSTorus.StarRoundTrip |
| `four_sample_cell` | theorem | ns-lean | NSTorus/StarRoundTrip.lean:244-251 | `theorem four_sample_cell {measured ideal : Samples Int} {e r scale x : Int}` | FOUND | import_as_is | `theorem` in namespace NSTorus.StarRoundTrip |
| `four_sample_round_trip` | theorem | ns-lean | NSTorus/StarRoundTrip.lean:253-262 | `theorem four_sample_round_trip {measured ideal : Samples Int} {e r scale x : Int}` | FOUND | import_as_is | `theorem` in namespace NSTorus.StarRoundTrip |
| `diffusion_quotient` | theorem | NS-Regularity | consolidated/bridges/theory_observations/NSObservations.lean:11-16 | `theorem diffusion_quotient (c lap d primary anchor lo : Int)` | FOUND | evidence_only | `theorem` in namespace NSObservations |
| `sampleEven` | def | NS-Regularity | consolidated/bridges/theory_observations/NSObservations.lean:19-20 | `def sampleEven (f : Fin 16 → Int) (j : Fin 8) : Int :=` | FOUND | evidence_only | `def` in namespace NSObservations |
| `fineLapAtOrigin` | def | NS-Regularity | consolidated/bridges/theory_observations/NSObservations.lean:22 | `def fineLapAtOrigin (f : Fin 16 → Int) : Int := f 1 + f 15 - 2*f 0` | FOUND | evidence_only | `def` in namespace NSObservations |
| `fine_laplacian_not_observable` | theorem | NS-Regularity | consolidated/bridges/theory_observations/NSObservations.lean:26-43 | `theorem fine_laplacian_not_observable :` | FOUND | evidence_only | `theorem` in namespace NSObservations |
| `A1_integerPrimacy` | axiom | NS-Regularity | consolidated/formal/ns_lean/NSTorus/Axioms.lean:22 | `axiom A1_integerPrimacy : True` | FOUND | wrap | `axiom` in namespace NSTorus; Lean states `True` by design (ns-lean CLAUDE.md:34: placeholder; content carried by name+docstring, verified outside the file). Content: Int-typed DiscreteVelocityField (ns-lean NSTorus/Definitions.lean:20-21); N32 hot path float-free (NS-3D-solver_n32-ntt6 ns3d_n32.rs: every f64 at line ≥537, inside mod tests starting line 422); certificate is Fraction-only (NS-Regularity scripts/n32_vortex_certificate.py:9). Tension: skew-advection writes back through clamp(i64::MIN, i64::MAX) (ns3d_n32.rs:336), which saturates silently on overflow |
| `A2_crtUniqueness` | axiom | NS-Regularity | consolidated/formal/ns_lean/NSTorus/Axioms.lean:26 | `axiom A2_crtUniqueness : True` | FOUND | wrap | `axiom` in namespace NSTorus; Lean states `True` by design (ns-lean CLAUDE.md:34: placeholder; content carried by name+docstring, verified outside the file). Content: proved for the Safe Basis S6 as Theory-of-the-One adapters/MockThetaAnalytic/SafeBasisCRT.lean:31 unique_address (built 2026-12-09, axioms propext/Classical.choice/Quot.sound); ns-lean StarRoundTrip.lean:23 primaryCRT_correct. Tension: the docstring's basis is the NTT prime set [769,929,1153,1217] (ns3d_n32.rs:16), for which no CRT-uniqueness theorem was found; it is exercised by Rust garner4 (ns3d_n32.rs:190) and tests |
| `A3_skewAdvectionNeutral` | axiom | NS-Regularity | consolidated/formal/ns_lean/NSTorus/Axioms.lean:31-34 | `axiom A3_skewAdvectionNeutral` | FOUND | wrap | `axiom` in namespace NSTorus; Lean states a sum of zeros (hdivFree : True) by design (ns-lean CLAUDE.md:34: placeholder; content carried by name+docstring, verified outside the file). Content: NS-Regularity lean/NSRegularity/ZCheck113.lean:18 zcheck_113 : residual u ω = 0 (no divergence-free hypothesis needed); Rust ZCheck #113 tests assert_eq!(residual, 0) (ns3d_adversarial.rs:84-139). Tension: the Rust rounded operator's division remainders can leave work (ns3d_n32.rs:341-342) |
| `A4_exactBiotSavart` | axiom | NS-Regularity | consolidated/formal/ns_lean/NSTorus/Axioms.lean:38-40 | `axiom A4_exactBiotSavart` | FOUND | wrap | `axiom` in namespace NSTorus; Lean states ∃ u, True, a statement skeleton by design (ns-lean CLAUDE.md:48). Content: NS-Regularity carries Biot–Savart as ledgered axioms (lean/NSRegularity/NS/BiotSavart.lean:84,101,112; BiotSavartBound.lean:230; lean/AXIOM_LEDGER.md) — assumed there, not proved; exactness exercised in Rust biot_savart (ns3d_n32.rs:213) via garner4 then `/ n6` truncation (lines 269-271). Tensions: docstring says two-prime → i128, code is four-prime → i64 (DISCREPANCY X7); Garner runs inside ns_step (ns3d_n32.rs:396-397), which the repo frames as the velocity boundary (ns3d_n32_crt.rs:333) |
| `A5_discreteDiffusionNonpos` | axiom | NS-Regularity | consolidated/formal/ns_lean/NSTorus/Axioms.lean:44-50 | `axiom A5_discreteDiffusionNonpos` | FOUND | wrap | `axiom` in namespace NSTorus; 1D 3-point stencil stated in full (an axiom here). The 3D identity Σ f·Δf = −gradSqForward is proved as NS-Regularity lean/NSRegularity/HSquared/SBP.lean:231 sbp_quadratic |
| `A6_vorticityStretching3D` | axiom | NS-Regularity | consolidated/formal/ns_lean/NSTorus/Axioms.lean:54-56 | `axiom A6_vorticityStretching3D : True` | FOUND | wrap | `axiom` in namespace NSTorus; Lean states `True` by design (ns-lean CLAUDE.md:34: placeholder; content carried by name+docstring, verified outside the file). Content: NS-Regularity consolidated/n32-vortex-return/whitepaper.tex:86-90 (∂t of the four-site functional at t=0 equals b; only stretching contributes) with its Fraction certificate; StretchingBound.lean:115 bounds stretching above. Tension: Rust stretching_nonzero_abc_n32 (ns3d_n32.rs:508) prints but asserts nothing |
| `weakCompactness` | theorem | NS-Regularity | consolidated/formal/ns_lean/NSTorus/Compactness.lean:28-36 | `theorem weakCompactness` | SORRY | do_not_reuse_and_why: proof contains sorry | `theorem` in namespace NSTorus |
| `strongCompactnessAubinLions` | theorem | NS-Regularity | consolidated/formal/ns_lean/NSTorus/Compactness.lean:51-60 | `theorem strongCompactnessAubinLions` | SORRY | do_not_reuse_and_why: proof contains sorry | `theorem` in namespace NSTorus |
| `nonlinearPassageToLimit` | theorem | NS-Regularity | consolidated/formal/ns_lean/NSTorus/Compactness.lean:74-80 | `theorem nonlinearPassageToLimit` | SORRY | do_not_reuse_and_why: proof contains sorry | `theorem` in namespace NSTorus |
| `continuumBridge` | theorem | NS-Regularity | consolidated/formal/ns_lean/NSTorus/Compactness.lean:104-118 | `theorem continuumBridge` | SORRY | do_not_reuse_and_why: proof contains sorry | `theorem` in namespace NSTorus |
| `degS` | def | NS-Regularity | consolidated/formal/ns_lean/NSTorus/DKAM.lean:29 | `def degS : ℕ := 2` | FOUND | import_as_is | `def` in namespace NSTorus |
| `rhoBiotSavart` | def | NS-Regularity | consolidated/formal/ns_lean/NSTorus/DKAM.lean:32 | `def rhoBiotSavart : ℕ := 3` | FOUND | import_as_is | `def` in namespace NSTorus |
| `dkamSubcriticalityGap` | def | NS-Regularity | consolidated/formal/ns_lean/NSTorus/DKAM.lean:35 | `def dkamSubcriticalityGap : ℕ := rhoBiotSavart - degS` | FOUND | import_as_is | `def` in namespace NSTorus |
| `dkamGap_eq_one` | theorem | NS-Regularity | consolidated/formal/ns_lean/NSTorus/DKAM.lean:37-39 | `theorem dkamGap_eq_one : dkamSubcriticalityGap = 1 := by` | FOUND | import_as_is | `theorem` in namespace NSTorus |
| `dkam_subcriticality` | theorem | NS-Regularity | consolidated/formal/ns_lean/NSTorus/DKAM.lean:53-55 | `theorem dkam_subcriticality : degS < rhoBiotSavart := by` | FOUND | import_as_is | `theorem` in namespace NSTorus |
| `isqrt` | def | NS-Regularity | consolidated/formal/ns_lean/NSTorus/DKAM.lean:69 | `def isqrt (n : ℕ) : ℕ := Nat.sqrt n` | FOUND | import_as_is | `def` in namespace NSTorus |
| `windingEnergyBound` | theorem | NS-Regularity | consolidated/formal/ns_lean/NSTorus/DKAM.lean:79-87 | `theorem windingEnergyBound` | SORRY | do_not_reuse_and_why: proof contains sorry | `theorem` in namespace NSTorus |
| `discreteRegularityFromSubcriticality` | theorem | NS-Regularity | consolidated/formal/ns_lean/NSTorus/DKAM.lean:106-116 | `theorem discreteRegularityFromSubcriticality` | SORRY | do_not_reuse_and_why: proof contains sorry | `theorem` in namespace NSTorus |
| `DiscreteVelocityField` | def | NS-Regularity | consolidated/formal/ns_lean/NSTorus/Definitions.lean:20-21 | `def DiscreteVelocityField (N : ℕ) :=` | FOUND | import_as_is | `def` in namespace NSTorus |
| `liftingOperator` | def | NS-Regularity | consolidated/formal/ns_lean/NSTorus/Definitions.lean:30-36 | `noncomputable def liftingOperator` | UNCLEAR | reimplement_if_changed_X: wrap the tuple on line 36 in parentheses | `def` in namespace NSTorus; the docstring (line 29) says the map uses sorry, but the body has none. The tuple on line 36 has no enclosing parentheses. The same syntax, reproduced in isolation on Lean 4.14.0, fails with `unexpected token ','; expected command`, and the parenthesized control passes. The file itself was not compiled: it needs Mathlib at v4.14.0 |
| `discreteEnergy` | def | NS-Regularity | consolidated/formal/ns_lean/NSTorus/Definitions.lean:43-46 | `def discreteEnergy (u : DiscreteVelocityField N) : ℤ :=` | FOUND | wrap | `def` in namespace NSTorus; ½ factor dropped (comment line 48) |
| `discreteDissipation` | def | NS-Regularity | consolidated/formal/ns_lean/NSTorus/Definitions.lean:55-60 | `def discreteDissipation (u : DiscreteVelocityField N) : ℤ :=` | UNCLEAR | reimplement_if_changed_X: sum all three axes | `def` in namespace NSTorus; the docstring sums over the directions d, but the body differences only along j₁ (lines 58-60). A 3-axis form exists in NS-Regularity: lean/NSRegularity/HSquared/SBP.lean:218 gradSqForward |
| `CurveOfInfiniteDescent` | type | NS-Regularity | consolidated/formal/ns_lean/NSTorus/Definitions.lean:69-74 | `structure CurveOfInfiniteDescent (nu : ℝ) (T : ℝ) where` | FOUND | wrap | `structure` in namespace NSTorus; the field energyMonotone concludes True: a statement skeleton by convention (ns-lean CLAUDE.md:48), with the open gap [GAP D5-a] at line 74 |
| `discreteTimeDeriv` | def | NS-Regularity | consolidated/formal/ns_lean/NSTorus/Definitions.lean:83-92 | `def discreteTimeDeriv` | FOUND | import_as_is | `def` in namespace NSTorus |
| `exactEnergyIdentity` | theorem | NS-Regularity | consolidated/formal/ns_lean/NSTorus/Lemmas.lean:27-33 | `theorem exactEnergyIdentity` | SORRY | do_not_reuse_and_why: proof contains sorry | `theorem` in namespace NSTorus |
| `uniformL2H1Bounds` | theorem | NS-Regularity | consolidated/formal/ns_lean/NSTorus/Lemmas.lean:51-60 | `theorem uniformL2H1Bounds` | SORRY | do_not_reuse_and_why: proof contains sorry | `theorem` in namespace NSTorus |
| `timeDerivativeBound` | theorem | NS-Regularity | consolidated/formal/ns_lean/NSTorus/Lemmas.lean:75-90 | `theorem timeDerivativeBound` | SORRY | do_not_reuse_and_why: proof contains sorry | `theorem` in namespace NSTorus |
| `mod_mul_comm` | theorem | NS-Regularity | lean/NSRegularity/Adelic.lean:35-37 | `theorem mod_mul_comm (a b p : ℤ) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Adelic |
| `mod_add_comm` | theorem | NS-Regularity | lean/NSRegularity/Adelic.lean:40-42 | `theorem mod_add_comm (a b p : ℤ) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Adelic |
| `mod_sub_comm` | theorem | NS-Regularity | lean/NSRegularity/Adelic.lean:45-47 | `theorem mod_sub_comm (a b p : ℤ) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Adelic |
| `gridMod` | def | NS-Regularity | lean/NSRegularity/Adelic.lean:54-55 | `def gridMod (p : ℤ) (g : Grid) : Grid :=` | FOUND | import_as_is | `def` in namespace NSRegularity.Adelic |
| `PolyGridOp` | type | NS-Regularity | lean/NSRegularity/Adelic.lean:94-104 | `inductive PolyGridOp : Type` | FOUND | import_as_is | `inductive` in namespace NSRegularity.Adelic |
| `PolyGridOp.eval` | def | NS-Regularity | lean/NSRegularity/Adelic.lean:107-117 | `def PolyGridOp.eval : PolyGridOp → Grid → Grid` | FOUND | import_as_is | `def` in namespace NSRegularity.Adelic |
| `polyGridOp_mod_descent_pointwise` | theorem | NS-Regularity | lean/NSRegularity/Adelic.lean:123-156 | `theorem polyGridOp_mod_descent_pointwise (op : PolyGridOp) (p_val : ℤ) (g : Grid)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Adelic |
| `polyGridOp_mod_descent` | theorem | NS-Regularity | lean/NSRegularity/Adelic.lean:162-167 | `theorem polyGridOp_mod_descent (op : PolyGridOp) (p_val : ℤ) (g : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Adelic |
| `laplacianOp` | def | NS-Regularity | lean/NSRegularity/Adelic/LaplacianAsPolyOp.lean:27-36 | `def laplacianOp : PolyGridOp :=` | FOUND | import_as_is | `def` in namespace NSRegularity.Adelic |
| `laplacianOp_eval` | theorem | NS-Regularity | lean/NSRegularity/Adelic/LaplacianAsPolyOp.lean:39-42 | `theorem laplacianOp_eval (f : Grid) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Adelic |
| `laplacian_mod_descent_pointwise` | theorem | NS-Regularity | lean/NSRegularity/Adelic/LaplacianAsPolyOp.lean:52-57 | `theorem laplacian_mod_descent_pointwise (p_val : ℤ) (g : Grid)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Adelic |
| `laplacian_mod_descent` | theorem | NS-Regularity | lean/NSRegularity/Adelic/LaplacianAsPolyOp.lean:60-66 | `theorem laplacian_mod_descent (p_val : ℤ) (g : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Adelic |
| `hOneSeminorm` | def | NS-Regularity | lean/NSRegularity/AubinLions.lean:27-31 | `def hOneSeminorm (f : Grid) : Int :=` | FOUND | import_as_is | `def` in namespace NSRegularity.AubinLions |
| `l2Sq` | def | NS-Regularity | lean/NSRegularity/AubinLions.lean:34-35 | `def l2Sq (f : Grid) : Int :=` | FOUND | import_as_is | `def` in namespace NSRegularity.AubinLions |
| `h1_uniform_bound` | theorem | NS-Regularity | lean/NSRegularity/AubinLions.lean:39-42 | `theorem h1_uniform_bound (f₀ : Grid) (f_seq : Nat → Grid)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.AubinLions |
| `time_derivative_bound` | theorem | NS-Regularity | lean/NSRegularity/AubinLions.lean:45-49 | `theorem time_derivative_bound (f₀ : Grid) (f_seq : Nat → Grid)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.AubinLions |
| `strong_L2_convergence` | theorem | NS-Regularity | lean/NSRegularity/AubinLions.lean:53-57 | `theorem strong_L2_convergence (f_seq : Nat → Grid)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.AubinLions |
| `natAbs_le_gridLInf` | theorem | NS-Regularity | lean/NSRegularity/AubinLions.lean:66-80 | `theorem natAbs_le_gridLInf (f : Grid) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.AubinLions |
| `h1_uniform_bound_substantive` | theorem | NS-Regularity | lean/NSRegularity/AubinLions.lean:87-94 | `theorem h1_uniform_bound_substantive (f₀ : Grid) (f_seq : Nat → Grid)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.AubinLions |
| `time_step_increment_lInf_bound` | theorem | NS-Regularity | lean/NSRegularity/AubinLions.lean:103-122 | `theorem time_step_increment_lInf_bound (f₀ : Grid) (f_seq : Nat → Grid)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.AubinLions |
| `l2Sq_diffusion_step_le_exact` | theorem | NS-Regularity | lean/NSRegularity/AubinLions/ResolutionA.lean:27-131 | `theorem l2Sq_diffusion_step_le_exact` | FOUND | import_as_is | `theorem` in namespace NSRegularity.AubinLions |
| `l2NormSq` | def | NS-Regularity | lean/NSRegularity/AubinLions/ResolutionA.lean:134 | `def l2NormSq (w : VField) : Int := l2Sq w.x + l2Sq w.y + l2Sq w.z` | FOUND | import_as_is | `def` in namespace NSRegularity.AubinLions |
| `l2NormSq_diffusion_step_le_exact` | theorem | NS-Regularity | lean/NSRegularity/AubinLions/ResolutionA.lean:139-160 | `theorem l2NormSq_diffusion_step_le_exact` | FOUND | import_as_is | `theorem` in namespace NSRegularity.AubinLions |
| `bkm_is_theorem_not_axiom` | theorem | NS-Regularity | lean/NSRegularity/AxiomAudit.lean:82-86 | `theorem bkm_is_theorem_not_axiom :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.AxiomAudit |
| `global_regularity_is_theorem_not_axiom` | theorem | NS-Regularity | lean/NSRegularity/AxiomAudit.lean:91-95 | `theorem global_regularity_is_theorem_not_axiom :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.AxiomAudit |
| `lInf_ns_step_small_data_is_theorem` | theorem | NS-Regularity | lean/NSRegularity/AxiomAudit.lean:99-102 | `theorem lInf_ns_step_small_data_is_theorem :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.AxiomAudit |
| `bkmIntegral` | def | NS-Regularity | lean/NSRegularity/BKM.lean:43-44 | `def bkmIntegral (traj : Continuum.DiscreteSequence) (T : ℕ) : ℤ :=` | FOUND | import_as_is | `def` in namespace NSRegularity.BKM |
| `bkm_integral_finite` | theorem | NS-Regularity | lean/NSRegularity/BKM.lean:47-56 | `theorem bkm_integral_finite (traj : Continuum.DiscreteSequence) (C : ℤ) (T : ℕ)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.BKM |
| `UniformlyBoundedGridTrajectory` | def | NS-Regularity | lean/NSRegularity/BKM.lean:78-79 | `def UniformlyBoundedGridTrajectory (traj : Continuum.DiscreteSequence) : Prop :=` | FOUND | import_as_is | `def` in namespace NSRegularity.BKM |
| `IsSmooth` | def | NS-Regularity | lean/NSRegularity/BKM.lean:82 | `abbrev IsSmooth := UniformlyBoundedGridTrajectory` | FOUND | import_as_is | `abbrev` in namespace NSRegularity.BKM |
| `bkm_regularity_criterion` | theorem | NS-Regularity | lean/NSRegularity/BKM.lean:98-102 | `theorem bkm_regularity_criterion` | FOUND | import_as_is | `theorem` in namespace NSRegularity.BKM |
| `global_regularity` | theorem | NS-Regularity | lean/NSRegularity/BKM.lean:110-115 | `theorem global_regularity (traj : Continuum.DiscreteSequence) (C : ℤ) (T : ℕ)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.BKM |
| `hello` | def | NS-Regularity | lean/NSRegularity/Basic.lean:1 | `def hello := "world"` | FOUND | import_as_is | `def` |
| `lInfGrid` | def | NS-Regularity | lean/NSRegularity/Continuum.lean:42-49 | `def lInfGrid (ω : VField) : ℤ :=` | FOUND | import_as_is | `def` in namespace NSRegularity.Continuum |
| `lInfGrid_nonneg` | theorem | NS-Regularity | lean/NSRegularity/Continuum.lean:52-60 | `theorem lInfGrid_nonneg (ω : VField) : 0 ≤ lInfGrid ω := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Continuum |
| `DiscreteSequence` | def | NS-Regularity | lean/NSRegularity/Continuum.lean:71 | `def DiscreteSequence := ℕ → VField` | FOUND | import_as_is | `def` in namespace NSRegularity.Continuum |
| `l_inf_passage` | theorem | NS-Regularity | lean/NSRegularity/Continuum.lean:80-92 | `theorem l_inf_passage (ω_seq : DiscreteSequence) (C : ℤ) (hC : 0 ≤ C)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Continuum |
| `l_inf_non_increasing` | theorem | NS-Regularity | lean/NSRegularity/DKAM.lean:18-43 | `theorem l_inf_non_increasing (w : VField) (p : NsParams) (h : cfl_ok p)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.DKAM |
| `stencil_self_nonneg` | theorem | NS-Regularity | lean/NSRegularity/DKAM/DiffusionMaxPreserving.lean:16-19 | `theorem stencil_self_nonneg (p : NsParams) (h : cfl_ok p) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.DKAM.Diffusion |
| `stencil_neighbor_nonneg` | theorem | NS-Regularity | lean/NSRegularity/DKAM/DiffusionMaxPreserving.lean:23-26 | `theorem stencil_neighbor_nonneg (p : NsParams) (hν : 0 ≤ p.nu_scaled)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.DKAM.Diffusion |
| `diffusion_max_preserving_algebraic` | theorem | NS-Regularity | lean/NSRegularity/DKAM/DiffusionMaxPreserving.lean:38-50 | `theorem diffusion_max_preserving_algebraic` | FOUND | import_as_is | `theorem` in namespace NSRegularity.DKAM.Diffusion |
| `abs_le_gridLInf` | theorem | NS-Regularity | lean/NSRegularity/DKAM/DiffusionMaxPreserving.lean:54-66 | `theorem abs_le_gridLInf (f : Grid) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.DKAM.Diffusion |
| `diffusion_max_preserving_exact` | theorem | NS-Regularity | lean/NSRegularity/DKAM/DiffusionMaxPreserving.lean:80-198 | `theorem diffusion_max_preserving_exact` | FOUND | import_as_is | `theorem` in namespace NSRegularity.DKAM.Diffusion |
| `diffusion_max_preserving_exact_natAbs` | theorem | NS-Regularity | lean/NSRegularity/DKAM/DiffusionMaxPreserving.lean:203-214 | `theorem diffusion_max_preserving_exact_natAbs` | FOUND | import_as_is | `theorem` in namespace NSRegularity.DKAM.Diffusion |
| `rounded_stencil_interval` | theorem | NS-Regularity | lean/NSRegularity/DKAM/DiffusionMaxPreserving.lean:218-234 | `theorem rounded_stencil_interval (x neighbours d c lo hi : Int)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.DKAM.Diffusion |
| `diffusion_max_preserving` | theorem | NS-Regularity | lean/NSRegularity/DKAM/DiffusionMaxPreserving.lean:240-271 | `theorem diffusion_max_preserving (f : Grid) (p : NsParams)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.DKAM.Diffusion |
| `discPrimes` | def | NS-Regularity | lean/NSRegularity/DKAM/Stretching.lean:15 | `def discPrimes : List Nat := [7, 11, 13]` | FOUND | import_as_is | `def` in namespace NSRegularity.DKAM.Stretching |
| `stretchingDegree` | def | NS-Regularity | lean/NSRegularity/DKAM/Stretching.lean:18 | `def stretchingDegree : Nat := 2` | FOUND | import_as_is | `def` in namespace NSRegularity.DKAM.Stretching |
| `resonanceOrder` | def | NS-Regularity | lean/NSRegularity/DKAM/Stretching.lean:21 | `def resonanceOrder : Nat := discPrimes.foldl min 13` | FOUND | import_as_is | `def` in namespace NSRegularity.DKAM.Stretching |
| `stretching_degree_eq` | theorem | NS-Regularity | lean/NSRegularity/DKAM/Stretching.lean:24 | `theorem stretching_degree_eq : stretchingDegree = 2 := by rfl` | FOUND | import_as_is | `theorem` in namespace NSRegularity.DKAM.Stretching |
| `resonance_ge_three` | theorem | NS-Regularity | lean/NSRegularity/DKAM/Stretching.lean:27-28 | `theorem resonance_ge_three : resonanceOrder ≥ 3 := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.DKAM.Stretching |
| `dkam_subcritical` | theorem | NS-Regularity | lean/NSRegularity/DKAM/Stretching.lean:31-32 | `theorem dkam_subcritical : stretchingDegree < resonanceOrder := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.DKAM.Stretching |
| `contraction_bound` | theorem | NS-Regularity | lean/NSRegularity/DKAM/Stretching.lean:40-41 | `theorem contraction_bound : (6 : Rat) * 10 * 12 ≤ 90 ∧ (7 : Rat) * 11 * 13 = 1001 := by` | SORRY | do_not_reuse_and_why: proof contains sorry | `theorem` in namespace NSRegularity.DKAM.Stretching |
| `contraction_bound_intended` | theorem | NS-Regularity | lean/NSRegularity/DKAM/Stretching.lean:46-51 | `theorem contraction_bound_intended :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.DKAM.Stretching |
| `winding` | def | NS-Regularity | lean/NSRegularity/DKAM/Winding.lean:18 | `def winding (p : Nat) (x : Int) : Nat := x.natAbs / p` | FOUND | import_as_is | `def` in namespace NSRegularity.DKAM.Winding |
| `lower_bound_sq` | theorem | NS-Regularity | lean/NSRegularity/DKAM/Winding.lean:21-38 | `theorem lower_bound_sq (p : Nat) (hp : 0 < p) (x : Int) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.DKAM.Winding |
| `winding_energy_bound` | theorem | NS-Regularity | lean/NSRegularity/DKAM/Winding.lean:41-48 | `theorem winding_energy_bound (p : Nat) (hp : 0 < p) (ω : Fin n → Int)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.DKAM.Winding |
| `max_winding_bound` | theorem | NS-Regularity | lean/NSRegularity/DKAM/Winding.lean:51-64 | `theorem max_winding_bound (p : Nat) (hp : 0 < p) (ω : Fin n → Int)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.DKAM.Winding |
| `l_inf_from_winding` | theorem | NS-Regularity | lean/NSRegularity/DKAM/Winding.lean:68-76 | `theorem l_inf_from_winding (p : Nat) (hp : 0 < p) (x : Int) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.DKAM.Winding |
| `diffusion_trajectory` | def | NS-Regularity | lean/NSRegularity/GlobalRegularity.lean:23-27 | `def diffusion_trajectory (w₀ : VField) (p : NsParams) : ℕ → VField` | FOUND | import_as_is | `def` in namespace NSRegularity.GlobalRegularity |
| `ns_lInf_uniform` | theorem | NS-Regularity | lean/NSRegularity/GlobalRegularity.lean:32-42 | `theorem ns_lInf_uniform (w₀ : VField) (p : NsParams) (h : cfl_ok p)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.GlobalRegularity |
| `abs_le_gridLInf` | theorem | NS-Regularity | lean/NSRegularity/GlobalRegularity.lean:46-58 | `theorem abs_le_gridLInf (g : Grid) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.GlobalRegularity |
| `abs_component_le_lInf` | theorem | NS-Regularity | lean/NSRegularity/GlobalRegularity.lean:62-69 | `theorem abs_component_le_lInf (w : VField) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.GlobalRegularity |
| `lInfGrid_le_proxy` | theorem | NS-Regularity | lean/NSRegularity/GlobalRegularity.lean:73-91 | `theorem lInfGrid_le_proxy (w : VField) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.GlobalRegularity |
| `ns_lInfGrid_uniform` | theorem | NS-Regularity | lean/NSRegularity/GlobalRegularity.lean:96-104 | `theorem ns_lInfGrid_uniform (w₀ : VField) (p : NsParams) (h : cfl_ok p)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.GlobalRegularity |
| `global_regularity` | theorem | NS-Regularity | lean/NSRegularity/GlobalRegularity.lean:116-124 | `theorem global_regularity (w₀ : VField) (p : NsParams) (h : cfl_ok p)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.GlobalRegularity |
| `diffusion_exactness_hyp` | def | NS-Regularity | lean/NSRegularity/GlobalRegularity.lean:135-143 | `def diffusion_exactness_hyp (w₀ : VField) (p : NsParams) : Prop :=` | FOUND | import_as_is | `def` in namespace NSRegularity.GlobalRegularity |
| `ns_lInf_uniform_exact` | theorem | NS-Regularity | lean/NSRegularity/GlobalRegularity.lean:151-189 | `theorem ns_lInf_uniform_exact` | FOUND | import_as_is | `theorem` in namespace NSRegularity.GlobalRegularity |
| `ns_lInfGrid_uniform_exact` | theorem | NS-Regularity | lean/NSRegularity/GlobalRegularity.lean:192-203 | `theorem ns_lInfGrid_uniform_exact` | FOUND | import_as_is | `theorem` in namespace NSRegularity.GlobalRegularity |
| `global_regularity_exact` | theorem | NS-Regularity | lean/NSRegularity/GlobalRegularity.lean:211-223 | `theorem global_regularity_exact` | FOUND | import_as_is | `theorem` in namespace NSRegularity.GlobalRegularity |
| `ns_hTwoNorm_uniform_exact` | theorem | NS-Regularity | lean/NSRegularity/GlobalRegularity.lean:237-256 | `theorem ns_hTwoNorm_uniform_exact` | FOUND | import_as_is | `theorem` in namespace NSRegularity.GlobalRegularity |
| `ns_l2NormSq_uniform_exact` | theorem | NS-Regularity | lean/NSRegularity/GlobalRegularity.lean:270-289 | `theorem ns_l2NormSq_uniform_exact` | FOUND | import_as_is | `theorem` in namespace NSRegularity.GlobalRegularity |
| `discrete_ns_regularity_certificate_exact` | theorem | NS-Regularity | lean/NSRegularity/GlobalRegularity.lean:306-325 | `theorem discrete_ns_regularity_certificate_exact` | FOUND | import_as_is | `theorem` in namespace NSRegularity.GlobalRegularity |
| `generic_trajectory` | def | NS-Regularity | lean/NSRegularity/GlobalRegularityGeneric.lean:34-36 | `def generic_trajectory (step : VField → VField) (w₀ : VField) : ℕ → VField` | FOUND | import_as_is | `def` in namespace NSRegularity.GlobalRegularity |
| `generic_ns_lInf_uniform` | theorem | NS-Regularity | lean/NSRegularity/GlobalRegularityGeneric.lean:40-50 | `theorem generic_ns_lInf_uniform` | FOUND | import_as_is | `theorem` in namespace NSRegularity.GlobalRegularity |
| `generic_ns_lInfGrid_uniform` | theorem | NS-Regularity | lean/NSRegularity/GlobalRegularityGeneric.lean:53-63 | `theorem generic_ns_lInfGrid_uniform` | FOUND | import_as_is | `theorem` in namespace NSRegularity.GlobalRegularity |
| `generic_global_regularity` | theorem | NS-Regularity | lean/NSRegularity/GlobalRegularityGeneric.lean:70-81 | `theorem generic_global_regularity` | FOUND | import_as_is | `theorem` in namespace NSRegularity.GlobalRegularity |
| `generic_global_regularity_uniform` | theorem | NS-Regularity | lean/NSRegularity/GlobalRegularityGeneric.lean:93-111 | `theorem generic_global_regularity_uniform` | FOUND | import_as_is | `theorem` in namespace NSRegularity.GlobalRegularity |
| `diffusion_vstep` | def | NS-Regularity | lean/NSRegularity/GlobalRegularityGeneric.lean:118-119 | `def diffusion_vstep (p : NsParams) (w : VField) : VField :=` | FOUND | import_as_is | `def` in namespace NSRegularity.GlobalRegularity |
| `diffusion_trajectory_eq_generic` | theorem | NS-Regularity | lean/NSRegularity/GlobalRegularityGeneric.lean:122-130 | `theorem diffusion_trajectory_eq_generic (w₀ : VField) (p : NsParams) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.GlobalRegularity |
| `gridLInf_diffusion_step_le_exact` | theorem | NS-Regularity | lean/NSRegularity/GlobalRegularityGeneric.lean:142-154 | `theorem gridLInf_diffusion_step_le_exact` | FOUND | import_as_is | `theorem` in namespace NSRegularity.GlobalRegularity |
| `diffusion_vstep_preserves_lInf_exact` | theorem | NS-Regularity | lean/NSRegularity/GlobalRegularityGeneric.lean:159-182 | `theorem diffusion_vstep_preserves_lInf_exact` | FOUND | import_as_is | `theorem` in namespace NSRegularity.GlobalRegularity |
| `hTwoSeminorm` | def | NS-Regularity | lean/NSRegularity/HSquared.lean:27-28 | `def hTwoSeminorm (f : Grid) : Int :=` | FOUND | import_as_is | `def` in namespace NSRegularity.HSquared |
| `hTwoNorm` | def | NS-Regularity | lean/NSRegularity/HSquared.lean:31-32 | `def hTwoNorm (w : VField) : Int :=` | FOUND | import_as_is | `def` in namespace NSRegularity.HSquared |
| `C_emb` | def | NS-Regularity | lean/NSRegularity/HSquared.lean:35 | `def C_emb : Rat := 51979095679759 / 546264947916800` | FOUND | import_as_is | `def` in namespace NSRegularity.HSquared |
| `sobolev_embedding` | theorem | NS-Regularity | lean/NSRegularity/HSquared.lean:39-41 | `theorem sobolev_embedding (f : Grid) :` | SORRY | do_not_reuse_and_why: proof contains sorry | `theorem` in namespace NSRegularity.HSquared |
| `h2_seminorm_per_component` | theorem | NS-Regularity | lean/NSRegularity/HSquared.lean:49-52 | `theorem h2_seminorm_per_component (f : Grid) (p : NsParams) (h : cfl_ok p)` | SORRY | do_not_reuse_and_why: proof contains sorry | `theorem` in namespace NSRegularity.HSquared |
| `uniform_bound` | theorem | NS-Regularity | lean/NSRegularity/HSquared.lean:58-68 | `theorem uniform_bound (w : VField) (p : NsParams) (h : cfl_ok p)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `centRes` | def | NS-Regularity | lean/NSRegularity/HSquared/BasisCFL.lean:39-40 | `def centRes (X M : Int) : Int :=` | FOUND | import_as_is | `def` in namespace NSRegularity.HSquared |
| `centRes_eq_self` | theorem | NS-Regularity | lean/NSRegularity/HSquared/BasisCFL.lean:46-66 | `theorem centRes_eq_self (X M : Int) (hM : 0 < M)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `centRes_eq_self_of_abs` | theorem | NS-Regularity | lean/NSRegularity/HSquared/BasisCFL.lean:69-74 | `theorem centRes_eq_self_of_abs (X M : Int) (hM : 0 < M)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `signedIp_sign_recoverable` | theorem | NS-Regularity | lean/NSRegularity/HSquared/BasisCFL.lean:81-84 | `theorem signedIp_sign_recoverable (u : VField) (ω : Grid) (M : Int)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `centRes_signedIp_beltrami_eigen` | theorem | NS-Regularity | lean/NSRegularity/HSquared/BasisCFL.lean:90-101 | `theorem centRes_signedIp_beltrami_eigen (u : VField) (ωc : Grid)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `sumGrid_add` | theorem | NS-Regularity | lean/NSRegularity/HSquared/DiscreteH2.lean:73-76 | `theorem sumGrid_add (f g : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `sumGrid_sub` | theorem | NS-Regularity | lean/NSRegularity/HSquared/DiscreteH2.lean:78-81 | `theorem sumGrid_sub (f g : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `sumGrid_smul` | theorem | NS-Regularity | lean/NSRegularity/HSquared/DiscreteH2.lean:83-86 | `theorem sumGrid_smul (c : Int) (f : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `innerProduct` | def | NS-Regularity | lean/NSRegularity/HSquared/DiscreteH2.lean:91-92 | `def innerProduct (f g : Grid) : Int :=` | FOUND | import_as_is | `def` in namespace NSRegularity.HSquared |
| `askew` | def | NS-Regularity | lean/NSRegularity/HSquared/DiscreteH2.lean:96-97 | `def askew (u : VField) (f : Grid) : Grid :=` | FOUND | import_as_is | `def` in namespace NSRegularity.HSquared |
| `zcheck_113_sobolev` | theorem | NS-Regularity | lean/NSRegularity/HSquared/DiscreteH2.lean:104-106 | `theorem zcheck_113_sobolev (u : VField) (g : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `signedIp` | def | NS-Regularity | lean/NSRegularity/HSquared/DiscreteH2.lean:113-115 | `def signedIp (u : VField) (ω : Grid) : Int :=` | FOUND | import_as_is | `def` in namespace NSRegularity.HSquared |
| `signedIp_eq_cross` | theorem | NS-Regularity | lean/NSRegularity/HSquared/DiscreteH2.lean:120-136 | `theorem signedIp_eq_cross (u : VField) (ω : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `signedIp_eigen_zero` | theorem | NS-Regularity | lean/NSRegularity/HSquared/DiscreteH2.lean:146-167 | `theorem signedIp_eigen_zero (u : VField) (f : Grid) (μ : Int)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `IsBeltrami` | def | NS-Regularity | lean/NSRegularity/HSquared/DiscreteH2.lean:170-173 | `def IsBeltrami (ω u : VField) (lam : Int) : Prop :=` | FOUND | import_as_is | `def` in namespace NSRegularity.HSquared |
| `signedIp_smul_eigen_zero` | theorem | NS-Regularity | lean/NSRegularity/HSquared/DiscreteH2.lean:178-191 | `theorem signedIp_smul_eigen_zero (u : VField) (g f : Grid) (lam μ : Int)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `zcheck_129_beltrami_eigen` | theorem | NS-Regularity | lean/NSRegularity/HSquared/DiscreteH2.lean:197-205 | `theorem zcheck_129_beltrami_eigen (ω u : VField) (lam μ : Int)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `hTwoSeminorm_eq_sumGrid` | theorem | NS-Regularity | lean/NSRegularity/HSquared/DiscreteH2.lean:210-211 | `theorem hTwoSeminorm_eq_sumGrid (f : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `h2_update_identity` | theorem | NS-Regularity | lean/NSRegularity/HSquared/DiscreteH2.lean:221-240 | `theorem h2_update_identity (ω δ : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `h2_step_monotone_iff` | theorem | NS-Regularity | lean/NSRegularity/HSquared/DiscreteH2.lean:246-250 | `theorem h2_step_monotone_iff (ω δ : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `h2_cross_decomposition` | theorem | NS-Regularity | lean/NSRegularity/HSquared/DiscreteH2.lean:261-287 | `theorem h2_cross_decomposition (u : VField) (ω S : Grid) (ca cb cs : Int) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `discrete_h2_identity_exact` | theorem | NS-Regularity | lean/NSRegularity/HSquared/DiscreteH2.lean:298-318 | `theorem discrete_h2_identity_exact (u : VField) (ω S : Grid) (ca cb cs : Int) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `discrete_h2_identity_beltrami_eigen` | theorem | NS-Regularity | lean/NSRegularity/HSquared/DiscreteH2.lean:327-367 | `theorem discrete_h2_identity_beltrami_eigen (u : VField) (ωc S : Grid)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `h2_seminorm_per_component_exact` | theorem | NS-Regularity | lean/NSRegularity/HSquared/ResolutionA.lean:51-238 | `theorem h2_seminorm_per_component_exact` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `hTwoNorm_diffusion_step_le_exact` | theorem | NS-Regularity | lean/NSRegularity/HSquared/ResolutionA.lean:245-265 | `theorem hTwoNorm_diffusion_step_le_exact (w : VField) (p : NsParams)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `cross_x_sp` | theorem | NS-Regularity | lean/NSRegularity/HSquared/SBP.lean:36-43 | `theorem cross_x_sp (f g : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `cross_x_sn` | theorem | NS-Regularity | lean/NSRegularity/HSquared/SBP.lean:46-53 | `theorem cross_x_sn (f g : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `cross_y_sp` | theorem | NS-Regularity | lean/NSRegularity/HSquared/SBP.lean:56-63 | `theorem cross_y_sp (f g : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `cross_y_sn` | theorem | NS-Regularity | lean/NSRegularity/HSquared/SBP.lean:66-73 | `theorem cross_y_sn (f g : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `cross_z_sp` | theorem | NS-Regularity | lean/NSRegularity/HSquared/SBP.lean:76-83 | `theorem cross_z_sp (f g : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `cross_z_sn` | theorem | NS-Regularity | lean/NSRegularity/HSquared/SBP.lean:86-93 | `theorem cross_z_sn (f g : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `sbp_self_adjoint_bilinear` | theorem | NS-Regularity | lean/NSRegularity/HSquared/SBP.lean:106-213 | `theorem sbp_self_adjoint_bilinear (f g : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `gradSqForward` | def | NS-Regularity | lean/NSRegularity/HSquared/SBP.lean:218-222 | `def gradSqForward (f : Grid) : Int :=` | FOUND | import_as_is | `def` in namespace NSRegularity.HSquared |
| `sbp_quadratic` | theorem | NS-Regularity | lean/NSRegularity/HSquared/SBP.lean:231-322 | `theorem sbp_quadratic (f : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `laplacian2` | def | NS-Regularity | lean/NSRegularity/HSquared/SBP.lean:327 | `def laplacian2 (f : Grid) : Grid := fun i j k => laplacian (laplacian f) i j k` | FOUND | import_as_is | `def` in namespace NSRegularity.HSquared |
| `sbp_quadratic_h2` | theorem | NS-Regularity | lean/NSRegularity/HSquared/SBP.lean:336-339 | `theorem sbp_quadratic_h2 (f : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `cauchy_schwarz_6` | theorem | NS-Regularity | lean/NSRegularity/HSquared/SBP.lean:344-362 | `theorem cauchy_schwarz_6 (a b c d e f : Int) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `laplacian_sq_le_12_gradSqForward` | theorem | NS-Regularity | lean/NSRegularity/HSquared/SBP.lean:377-468 | `theorem laplacian_sq_le_12_gradSqForward (f : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.HSquared |
| `zcheck_113` | theorem | NS-Regularity | lean/NSRegularity/ZCheck113.lean:18-25 | `theorem zcheck_113 (u ω : VField) : residual u ω = 0 := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.ZCheck113 |
| `component_residual_zero` | theorem | NS-Regularity | lean/NSRegularity/ZCheck113/Component.lean:17-65 | `theorem component_residual_zero (u : VField) (ωc : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.ZCheck113 |
| `diffX` | def | NS-Regularity | lean/NSRegularity/ZCheck113/Ops.lean:14 | `def diffX (f : Grid) (i j k : Fin N) : Int := f (sp i) j k - f (sn i) j k` | FOUND | import_as_is | `def` in namespace NSRegularity.ZCheck113 |
| `diffY` | def | NS-Regularity | lean/NSRegularity/ZCheck113/Ops.lean:15 | `def diffY (f : Grid) (i j k : Fin N) : Int := f i (sp j) k - f i (sn j) k` | FOUND | import_as_is | `def` in namespace NSRegularity.ZCheck113 |
| `diffZ` | def | NS-Regularity | lean/NSRegularity/ZCheck113/Ops.lean:16 | `def diffZ (f : Grid) (i j k : Fin N) : Int := f i j (sp k) - f i j (sn k)` | FOUND | import_as_is | `def` in namespace NSRegularity.ZCheck113 |
| `advective` | def | NS-Regularity | lean/NSRegularity/ZCheck113/Ops.lean:19-22 | `def advective (u : VField) (ωc : Grid) (i j k : Fin N) : Int :=` | FOUND | import_as_is | `def` in namespace NSRegularity.ZCheck113 |
| `conservative` | def | NS-Regularity | lean/NSRegularity/ZCheck113/Ops.lean:25-28 | `def conservative (u : VField) (ωc : Grid) (i j k : Fin N) : Int :=` | FOUND | import_as_is | `def` in namespace NSRegularity.ZCheck113 |
| `residual` | def | NS-Regularity | lean/NSRegularity/ZCheck113/Ops.lean:32-37 | `def residual (u ω : VField) : Int :=` | FOUND | import_as_is | `def` in namespace NSRegularity.ZCheck113 |
| `sum1` | def | NS-Regularity | lean/NSRegularity/ZCheck113/SBP/Defs.lean:12-15 | `def sum1 (g : Fin N → Int) : Int :=` | FOUND | import_as_is | `def` in namespace NSRegularity.ZCheck113.SBP |
| `sbp_x_1d` | theorem | NS-Regularity | lean/NSRegularity/ZCheck113/SBP/X.lean:24-59 | `theorem sbp_x_1d (u ω : Fin N → Int) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.ZCheck113.SBP |
| `sbp_y_1d` | theorem | NS-Regularity | lean/NSRegularity/ZCheck113/SBP/Y.lean:15-20 | `theorem sbp_y_1d (u ω : Fin N → Int) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.ZCheck113.SBP |
| `sbp_z_1d` | theorem | NS-Regularity | lean/NSRegularity/ZCheck113/SBP/Z.lean:15-20 | `theorem sbp_z_1d (u ω : Fin N → Int) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.ZCheck113.SBP |
| `abs_le_gridLInf` | theorem | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:35-38 | `theorem abs_le_gridLInf (f : Grid) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.AdvectionBound |
| `abs_diffX_le` | theorem | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:41-48 | `theorem abs_diffX_le (f : Grid) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.AdvectionBound |
| `abs_diffY_le` | theorem | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:51-58 | `theorem abs_diffY_le (f : Grid) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.AdvectionBound |
| `abs_diffZ_le` | theorem | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:61-68 | `theorem abs_diffZ_le (f : Grid) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.AdvectionBound |
| `advective_abs_le_aux` | theorem | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:74-87 | `theorem advective_abs_le_aux (ux uy uz dX dY dZ L : Int)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.AdvectionBound |
| `advective_abs_le` | theorem | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:96-110 | `theorem advective_abs_le (u : VField) (f : Grid) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.AdvectionBound |
| `advective_zero_velocity` | theorem | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:114-118 | `theorem advective_zero_velocity (f : Grid) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.AdvectionBound |
| `advection_step_perturbation_le` | theorem | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:133-151 | `theorem advection_step_perturbation_le` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.AdvectionBound |
| `stretching_step_perturbation_le` | theorem | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:171-184 | `theorem stretching_step_perturbation_le` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.AdvectionBound |
| `stretching_step_zero_perturbation` | theorem | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:189-192 | `theorem stretching_step_zero_perturbation` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.AdvectionBound |
| `ns_step_component_perturbation_le` | theorem | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:220-257 | `theorem ns_step_component_perturbation_le` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.AdvectionBound |
| `ns_step_component_perturbation_le_exact` | theorem | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:280-324 | `theorem ns_step_component_perturbation_le_exact` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.AdvectionBound |
| `ns_step_component_abs_le` | theorem | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:345-367 | `theorem ns_step_component_abs_le` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.AdvectionBound |
| `ns_step_component_abs_le_exact` | theorem | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:394-426 | `theorem ns_step_component_abs_le_exact` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.AdvectionBound |
| `localCapacity` | def | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:432-433 | `def localCapacity (f : Grid) (p : NsParams) (i j k : Fin N) : Int :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.AdvectionBound |
| `localPressure` | def | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:437-440 | `def localPressure (u : VField) (uc_grad : Grid) (f : Grid) (p : NsParams)` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.AdvectionBound |
| `localCapacity_nonneg` | theorem | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:443-457 | `theorem localCapacity_nonneg` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.AdvectionBound |
| `gridLInf_nonneg_int` | theorem | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:459-461 | `theorem gridLInf_nonneg_int (f : Grid) : (0 : Int) ≤ gridLInf f := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.AdvectionBound |
| `lInf_preserved_of_capacity_aux` | theorem | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:464-468 | `theorem lInf_preserved_of_capacity_aux` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.AdvectionBound |
| `localPressure_nonneg_aux` | theorem | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:472-482 | `theorem localPressure_nonneg_aux` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.AdvectionBound |
| `localPressure_nonneg` | theorem | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:485-494 | `theorem localPressure_nonneg` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.AdvectionBound |
| `localPressure_uniform_le_aux` | theorem | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:505-527 | `theorem localPressure_uniform_le_aux` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.AdvectionBound |
| `localCapacity_uniform_ge_aux` | theorem | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:537-539 | `theorem localCapacity_uniform_ge_aux` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.AdvectionBound |
| `capacity_vs_pressure_sufficient_aux` | theorem | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:555-560 | `theorem capacity_vs_pressure_sufficient_aux` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.AdvectionBound |
| `small_data_sufficient_aux` | theorem | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:584-593 | `theorem small_data_sufficient_aux` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.AdvectionBound |
| `ns_step_x_perturbation_le` | theorem | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:646-654 | `theorem ns_step_x_perturbation_le` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.AdvectionBound |
| `ns_step_y_perturbation_le` | theorem | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:656-664 | `theorem ns_step_y_perturbation_le` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.AdvectionBound |
| `ns_step_z_perturbation_le` | theorem | NS-Regularity | lean/NSRegularity/NS/AdvectionBound.lean:666-771 | `theorem ns_step_z_perturbation_le` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.AdvectionBound |
| `curlX` | def | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:46-48 | `def curlX (w : VField) : Grid :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS |
| `curlY` | def | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:52-54 | `def curlY (w : VField) : Grid :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS |
| `curlZ` | def | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:58-60 | `def curlZ (w : VField) : Grid :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS |
| `curl` | def | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:63-64 | `def curl (w : VField) : VField :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS |
| `divV` | def | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:68-71 | `def divV (w : VField) : Grid :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS |
| `biot_savart` | axiom | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:84 | `axiom biot_savart : VField → VField` | FOUND | wrap | `axiom` in namespace NSRegularity.NS |
| `biot_savart_curl_eq` | axiom | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:101-104 | `axiom biot_savart_curl_eq (ω : VField)` | FOUND | wrap | `axiom` in namespace NSRegularity.NS |
| `biot_savart_div_zero` | axiom | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:112-113 | `axiom biot_savart_div_zero (ω : VField) :` | FOUND | wrap | `axiom` in namespace NSRegularity.NS |
| `gradV` | def | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:118-121 | `def gradV (f : Grid) : VField :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS |
| `curl_div_zero` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:127-132 | `theorem curl_div_zero (w : VField) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `curl_grad_zero` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:137-156 | `theorem curl_grad_zero (f : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `divV_add` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:161-168 | `theorem divV_add (w v : VField) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `gradV_add` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:171-178 | `theorem gradV_add (f g : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `curlX_add` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:181-188 | `theorem curlX_add (w v : VField) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `curlY_add` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:191-198 | `theorem curlY_add (w v : VField) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `curlZ_add` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:201-208 | `theorem curlZ_add (w v : VField) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `laplacianH` | def | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:220-224 | `def laplacianH (f : Grid) (i j k : Fin N) : Int :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS |
| `divV_gradV_eq_laplacianH` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:231-236 | `theorem divV_gradV_eq_laplacianH (f : Grid) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `sumGrid_f_diffX_eq_neg_diffX_g` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:244-267 | `theorem sumGrid_f_diffX_eq_neg_diffX_g (f g : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `sumGrid_f_diffY_eq_neg_diffY_g` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:270-293 | `theorem sumGrid_f_diffY_eq_neg_diffY_g (f g : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `vfDot` | def | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:296-297 | `def vfDot (u v : VField) (i j k : Fin N) : Int :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS |
| `sumGrid_f_diffZ_eq_neg_diffZ_g` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:300-323 | `theorem sumGrid_f_diffZ_eq_neg_diffZ_g (f g : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `sumGrid_f_divV_eq_neg_gradV_dot` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:329-364 | `theorem sumGrid_f_divV_eq_neg_gradV_dot (f : Grid) (w : VField) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `sbp_quadratic_H` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:372-389 | `theorem sbp_quadratic_H (f : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `sbp_quadratic_H_h2` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:397-400 | `theorem sbp_quadratic_H_h2 (f : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `isHarmonicH` | def | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:406 | `def isHarmonicH (f : Grid) : Prop := ∀ i j k : Fin N, laplacianH f i j k = 0` | FOUND | import_as_is | `def` in namespace NSRegularity.NS |
| `isHarmonic` | def | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:410 | `def isHarmonic (f : Grid) : Prop := ∀ i j k : Fin N, laplacian f i j k = 0` | FOUND | import_as_is | `def` in namespace NSRegularity.NS |
| `const_isHarmonic` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:413-414 | `theorem const_isHarmonic (c : Int) : isHarmonic (fun _ _ _ => c) := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `const_isHarmonicH` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:417-418 | `theorem const_isHarmonicH (c : Int) : isHarmonicH (fun _ _ _ => c) := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `isHarmonic_add` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:421-426 | `theorem isHarmonic_add (f g : Grid) (hf : isHarmonic f) (hg : isHarmonic g) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `isHarmonic_smul` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:429-434 | `theorem isHarmonic_smul (c : Int) (f : Grid) (hf : isHarmonic f) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `gradV_const_eq_zero` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:437-442 | `theorem gradV_const_eq_zero (c : Int) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `divV_const_eq_zero` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:445-455 | `theorem divV_const_eq_zero (cx cy cz : Int) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `sumGrid_diffX_eq_zero` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:457-470 | `theorem sumGrid_diffX_eq_zero (f : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `sumGrid_diffY_eq_zero` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:472-482 | `theorem sumGrid_diffY_eq_zero (f : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `sumGrid_diffZ_eq_zero` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:484-492 | `theorem sumGrid_diffZ_eq_zero (f : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `sumGrid_divV_eq_zero` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:500-508 | `theorem sumGrid_divV_eq_zero (w : VField) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `sumGrid_curlX_eq_zero` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:511-518 | `theorem sumGrid_curlX_eq_zero (w : VField) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `sumGrid_curlY_eq_zero` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:521-528 | `theorem sumGrid_curlY_eq_zero (w : VField) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `sumGrid_curlZ_eq_zero` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:531-538 | `theorem sumGrid_curlZ_eq_zero (w : VField) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `vfDot_comm` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:543-545 | `theorem vfDot_comm (u v : VField) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `vfDot_add_left` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:548-553 | `theorem vfDot_add_left (u₁ u₂ v : VField) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `vfDot_add_right` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:556-561 | `theorem vfDot_add_right (u v₁ v₂ : VField) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `vfDot_self_nonneg` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:564-574 | `theorem vfDot_self_nonneg (u : VField) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `innerL2` | def | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:579 | `def innerL2 (u v : VField) : Int := sumGrid (fun i j k => vfDot u v i j k)` | FOUND | import_as_is | `def` in namespace NSRegularity.NS |
| `innerL2_comm` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:582-587 | `theorem innerL2_comm (u v : VField) : innerL2 u v = innerL2 v u := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `innerL2_self_nonneg` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:590-595 | `theorem innerL2_self_nonneg (u : VField) : 0 ≤ innerL2 u u := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `innerL2_add_left` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:598-605 | `theorem innerL2_add_left (u₁ u₂ v : VField) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `vfDot_self_eq_zero_iff` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:608-627 | `theorem vfDot_self_eq_zero_iff (u : VField) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `vfDot_cauchy_schwarz_pointwise` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:635-643 | `theorem vfDot_cauchy_schwarz_pointwise (u v : VField) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `innerL2_add_right` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:646-655 | `theorem innerL2_add_right (u v₁ v₂ : VField) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `sumGrid_laplacian_eq_zero` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:657-671 | `theorem sumGrid_laplacian_eq_zero (f : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `sumGrid_laplacianH_eq_zero` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:673-703 | `theorem sumGrid_laplacianH_eq_zero (f : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `sumGrid_gradV_eq_zero` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavart.lean:706-718 | `theorem sumGrid_gradV_eq_zero (f : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `abs_sub_le_abs_add_abs` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavartBound.lean:48-51 | `theorem abs_sub_le_abs_add_abs (a b : Int) : \|a - b\| ≤ \|a\| + \|b\| := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.BiotSavartBound |
| `abs_curlX_le` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavartBound.lean:54-63 | `theorem abs_curlX_le (w : VField) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.BiotSavartBound |
| `abs_curlY_le` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavartBound.lean:66-75 | `theorem abs_curlY_le (w : VField) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.BiotSavartBound |
| `abs_curlZ_le` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavartBound.lean:78-87 | `theorem abs_curlZ_le (w : VField) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.BiotSavartBound |
| `lInf_curl_le` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavartBound.lean:90-98 | `theorem lInf_curl_le (w : VField) : lInf (curl w) ≤ 4 * lInf w := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.BiotSavartBound |
| `lInf_le_four_lInf_biot_savart` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavartBound.lean:103-109 | `theorem lInf_le_four_lInf_biot_savart (ω : VField)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.BiotSavartBound |
| `checkerboard` | def | NS-Regularity | lean/NSRegularity/NS/BiotSavartBound.lean:114-115 | `def checkerboard : Grid :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.BiotSavartBound |
| `diffX_checkerboard_eq_zero` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavartBound.lean:119-121 | `theorem diffX_checkerboard_eq_zero :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.BiotSavartBound |
| `diffY_checkerboard_eq_zero` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavartBound.lean:123-125 | `theorem diffY_checkerboard_eq_zero :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.BiotSavartBound |
| `diffZ_checkerboard_eq_zero` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavartBound.lean:127-129 | `theorem diffZ_checkerboard_eq_zero :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.BiotSavartBound |
| `checkerboard_sp_sn_x` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavartBound.lean:132-136 | `theorem checkerboard_sp_sn_x (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.BiotSavartBound |
| `checkerboard_sp_sn_y` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavartBound.lean:139-143 | `theorem checkerboard_sp_sn_y (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.BiotSavartBound |
| `checkerboard_sp_sn_z` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavartBound.lean:146-150 | `theorem checkerboard_sp_sn_z (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.BiotSavartBound |
| `curl_div_blind_to_checkerboard` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavartBound.lean:154-196 | `theorem curl_div_blind_to_checkerboard (w : VField) (c : Int) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.BiotSavartBound |
| `velocity_not_determined_by_curl_div` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavartBound.lean:204-215 | `theorem velocity_not_determined_by_curl_div :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.BiotSavartBound |
| `biot_savart_linf_bound` | axiom | NS-Regularity | lean/NSRegularity/NS/BiotSavartBound.lean:230-232 | `axiom biot_savart_linf_bound :` | FOUND | wrap | `axiom` in namespace NSRegularity.NS.BiotSavartBound |
| `piece_A_discharged` | theorem | NS-Regularity | lean/NSRegularity/NS/BiotSavartBound.lean:240-273 | `theorem piece_A_discharged (ω : VField) (f : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.BiotSavartBound |
| `encode` | def | NS-Regularity | lean/NSRegularity/NS/BoundedTransport.lean:12-14 | `def encode (x y z : G) (potential harmonic : VectorField G) : VectorField G :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.BoundedTransport |
| `encode_divergence` | theorem | NS-Regularity | lean/NSRegularity/NS/BoundedTransport.lean:16-28 | `theorem encode_divergence (x y z : G) (potential harmonic : VectorField G)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.BoundedTransport |
| `potential_error_component` | theorem | NS-Regularity | lean/NSRegularity/NS/BoundedTransport.lean:31-38 | `theorem potential_error_component (a b c d step : ℚ)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.BoundedTransport |
| `signed_residue_unique` | theorem | NS-Regularity | lean/NSRegularity/NS/BoundedTransport.lean:42-52 | `theorem signed_residue_unique (a b lo hi modulus : ℤ)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.BoundedTransport |
| `compression_energy` | theorem | NS-Regularity | lean/NSRegularity/NS/BoundedTransport.lean:56-64 | `theorem compression_energy (old intermediate stored diss loss upper : ℝ)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.BoundedTransport |
| `Site` | def | NS-Regularity | lean/NSRegularity/NS/CenteredKernel8.lean:10 | `abbrev Site := Fin 4 × Fin 4 × Fin 4` | FOUND | import_as_is | `abbrev` in namespace NSRegularity.NS.CenteredKernel8 |
| `coords` | def | NS-Regularity | lean/NSRegularity/NS/CenteredKernel8.lean:12 | `def coords : List (Fin 4) := [0, 1, 2, 3]` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.CenteredKernel8 |
| `sites` | def | NS-Regularity | lean/NSRegularity/NS/CenteredKernel8.lean:13-14 | `def sites : List Site :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.CenteredKernel8 |
| `dist` | def | NS-Regularity | lean/NSRegularity/NS/CenteredKernel8.lean:16 | `private def dist (i : Fin 4) := min i.val (4-i.val)` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.CenteredKernel8 |
| `green` | def | NS-Regularity | lean/NSRegularity/NS/CenteredKernel8.lean:19-27 | `def green (x : Site) : Int :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.CenteredKernel8 |
| `forward` | def | NS-Regularity | lean/NSRegularity/NS/CenteredKernel8.lean:29-32 | `def forward (axis : Fin 3) (x : Site) : Site :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.CenteredKernel8 |
| `lap` | def | NS-Regularity | lean/NSRegularity/NS/CenteredKernel8.lean:34-37 | `def lap (x : Site) : Int :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.CenteredKernel8 |
| `green_equation` | theorem | NS-Regularity | lean/NSRegularity/NS/CenteredKernel8.lean:39-40 | `theorem green_equation : ∀ i j k : Fin 4,` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.CenteredKernel8 |
| `derivative` | def | NS-Regularity | lean/NSRegularity/NS/CenteredKernel8.lean:42 | `def derivative (axis : Fin 3) (x : Site) := green (forward axis x) - green x` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.CenteredKernel8 |
| `budget` | def | NS-Regularity | lean/NSRegularity/NS/CenteredKernel8.lean:44-46 | `def budget {α : Type} (w : α → Int) : List α → Nat` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.CenteredKernel8 |
| `weighted` | def | NS-Regularity | lean/NSRegularity/NS/CenteredKernel8.lean:48-50 | `def weighted {α : Type} (w f : α → Int) : List α → Int` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.CenteredKernel8 |
| `derivative_budget` | theorem | NS-Regularity | lean/NSRegularity/NS/CenteredKernel8.lean:52 | `theorem derivative_budget : ∀ axis : Fin 3, budget (derivative axis) sites = 1920 := by decide` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.CenteredKernel8 |
| `weighted_bound` | theorem | NS-Regularity | lean/NSRegularity/NS/CenteredKernel8.lean:54-61 | `theorem weighted_bound {α : Type} (w f : α → Int) (m : Nat) (h : ∀ x, (f x).natAbs ≤ m)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.CenteredKernel8 |
| `curl_row_bound` | theorem | NS-Regularity | lean/NSRegularity/NS/CenteredKernel8.lean:65-74 | `theorem curl_row_bound (a b : Fin 3) (f g : Site → Int) (m : Nat)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.CenteredKernel8 |
| `center_integer_class` | theorem | NS-Regularity | lean/NSRegularity/NS/CenteredKernel8.lean:78-82 | `theorem center_integer_class (lo hi z m : Int) (hl : lo ≤ z) (hh : z ≤ hi)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.CenteredKernel8 |
| `Admissible` | def | NS-Regularity | lean/NSRegularity/NS/CurlPreimage.lean:10-11 | `def Admissible (w u : VField) : Prop :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.CurlPreimage |
| `HasCost` | def | NS-Regularity | lean/NSRegularity/NS/CurlPreimage.lean:13-14 | `private def HasCost (w : VField) (k : ℕ) : Prop :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.CurlPreimage |
| `costs_exist` | theorem | NS-Regularity | lean/NSRegularity/NS/CurlPreimage.lean:16-19 | `private theorem costs_exist {w : VField} (h : ∃ u, Admissible w u) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.CurlPreimage |
| `minimumVelocity` | def | NS-Regularity | lean/NSRegularity/NS/CurlPreimage.lean:23-25 | `noncomputable def minimumVelocity (w : VField) (h : ∃ u, Admissible w u) : VField := by` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.CurlPreimage |
| `minimumVelocity_spec` | theorem | NS-Regularity | lean/NSRegularity/NS/CurlPreimage.lean:27-37 | `theorem minimumVelocity_spec (w : VField) (h : ∃ u, Admissible w u) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.CurlPreimage |
| `velocity` | def | NS-Regularity | lean/NSRegularity/NS/CurlPreimage.lean:41-44 | `noncomputable def velocity (w : VField) : VField := by` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.CurlPreimage |
| `velocity_admissible` | theorem | NS-Regularity | lean/NSRegularity/NS/CurlPreimage.lean:46-49 | `theorem velocity_admissible (w : VField) (h : ∃ u, Admissible w u) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.CurlPreimage |
| `velocity_div_zero` | theorem | NS-Regularity | lean/NSRegularity/NS/CurlPreimage.lean:51-58 | `theorem velocity_div_zero (w : VField) : divV (velocity w) = fun _ _ _ => 0 := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.CurlPreimage |
| `laplacian` | def | NS-Regularity | lean/NSRegularity/NS/Defs.lean:14-18 | `def laplacian (f : Grid) (i j k : Fin N) : Int :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS |
| `gridLInf` | def | NS-Regularity | lean/NSRegularity/NS/Defs.lean:21-25 | `def gridLInf (f : Grid) : Int :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS |
| `lInf` | def | NS-Regularity | lean/NSRegularity/NS/Defs.lean:28-29 | `def lInf (w : VField) : Int :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS |
| `NsParams` | type | NS-Regularity | lean/NSRegularity/NS/Defs.lean:33-36 | `structure NsParams where` | FOUND | import_as_is | `structure` in namespace NSRegularity.NS |
| `cfl_ok` | def | NS-Regularity | lean/NSRegularity/NS/Defs.lean:39-40 | `def cfl_ok (p : NsParams) : Prop :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS |
| `diffusion_step` | def | NS-Regularity | lean/NSRegularity/NS/Defs.lean:43-45 | `def diffusion_step (f : Grid) (p : NsParams) : Grid :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS |
| `laplacian_add` | theorem | NS-Regularity | lean/NSRegularity/NS/Defs.lean:48-51 | `theorem laplacian_add (f g : Grid) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `laplacian_smul` | theorem | NS-Regularity | lean/NSRegularity/NS/Defs.lean:54-56 | `theorem laplacian_smul (c : Int) (f : Grid) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `laplacian_zero` | theorem | NS-Regularity | lean/NSRegularity/NS/Defs.lean:59-63 | `theorem laplacian_zero (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `abs_add_six` | theorem | NS-Regularity | lean/NSRegularity/NS/DiffusionCeiling.lean:48-55 | `theorem abs_add_six (a b c d e g : Int) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.DiffusionCeiling |
| `diffusion_step_stencil_exact` | theorem | NS-Regularity | lean/NSRegularity/NS/DiffusionCeiling.lean:61-84 | `theorem diffusion_step_stencil_exact (f : Grid) (p : NsParams)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.DiffusionCeiling |
| `diffusion_step_local_ceiling` | theorem | NS-Regularity | lean/NSRegularity/NS/DiffusionCeiling.lean:90-146 | `theorem diffusion_step_local_ceiling (f : Grid) (p : NsParams) (h : cfl_ok p)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.DiffusionCeiling |
| `diffusion_gap` | theorem | NS-Regularity | lean/NSRegularity/NS/DiffusionCeiling.lean:157-169 | `theorem diffusion_gap (f : Grid) (p : NsParams) (h : cfl_ok p)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.DiffusionCeiling |
| `diffusion_step_le_of_laplacian_nonpos` | theorem | NS-Regularity | lean/NSRegularity/NS/DiffusionCeiling.lean:176-196 | `theorem diffusion_step_le_of_laplacian_nonpos (f : Grid) (p : NsParams)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.DiffusionCeiling |
| `diffusion_step_ge_of_laplacian_nonneg` | theorem | NS-Regularity | lean/NSRegularity/NS/DiffusionCeiling.lean:201-220 | `theorem diffusion_step_ge_of_laplacian_nonneg (f : Grid) (p : NsParams)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.DiffusionCeiling |
| `laplacian_nonpos_at_max` | theorem | NS-Regularity | lean/NSRegularity/NS/DiffusionCeiling.lean:226-236 | `theorem laplacian_nonpos_at_max (f : Grid) (i j k : Fin N)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.DiffusionCeiling |
| `laplacian_nonneg_at_min` | theorem | NS-Regularity | lean/NSRegularity/NS/DiffusionCeiling.lean:239-249 | `theorem laplacian_nonneg_at_min (f : Grid) (i j k : Fin N)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.DiffusionCeiling |
| `diffusion_max_principle` | theorem | NS-Regularity | lean/NSRegularity/NS/DiffusionCeiling.lean:255-266 | `theorem diffusion_max_principle (f : Grid) (p : NsParams)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.DiffusionCeiling |
| `VectorField` | type | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:9-12 | `structure VectorField (G : Type*) where` | FOUND | import_as_is | `structure` in namespace NSRegularity.NS.ExactTransport |
| `heat` | def | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:16-17 | `def heat (x y z : G) (c d : ℤ) (f : G → ℤ) (p : G) : ℤ :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.ExactTransport |
| `diff` | def | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:19 | `def diff (e : G) (f : G → ℤ) (p : G) := f (p+e) - f (p+ -e)` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.ExactTransport |
| `curlG` | def | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:21-22 | `def curlG (x y z : G) (u : VectorField G) : VectorField G :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.ExactTransport |
| `divG` | def | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:24 | `def divG (x y z : G) (u : VectorField G) : G → ℤ := diff x u.x + diff y u.y + diff z u.z` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.ExactTransport |
| `heatV` | def | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:26-27 | `def heatV (x y z : G) (c d : ℤ) (u : VectorField G) : VectorField G :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.ExactTransport |
| `diff_heat` | theorem | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:29-33 | `theorem diff_heat (x y z e : G) (c d : ℤ) (f : G → ℤ) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.ExactTransport |
| `heat_sub` | theorem | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:35-39 | `private theorem heat_sub (x y z : G) (c d : ℤ) (f g : G → ℤ) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.ExactTransport |
| `heat_add` | theorem | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:41-45 | `private theorem heat_add (x y z : G) (c d : ℤ) (f g : G → ℤ) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.ExactTransport |
| `curl_heat` | theorem | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:47-49 | `theorem curl_heat (x y z : G) (c d : ℤ) (u : VectorField G) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.ExactTransport |
| `div_heat` | theorem | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:51-53 | `theorem div_heat (x y z : G) (c d : ℤ) (u : VectorField G) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.ExactTransport |
| `Represents` | def | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:55 | `def Represents (x y z : G) (w u : VectorField G) := curlG x y z u = w ∧ divG x y z u = 0` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.ExactTransport |
| `represents_step` | theorem | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:57-64 | `theorem represents_step (x y z : G) (c d : ℤ) {w u : VectorField G} (h : Represents x y z w u) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.ExactTransport |
| `represents_iterate` | theorem | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:66-72 | `theorem represents_iterate (x y z : G) (c d : ℤ) {w u : VectorField G}` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.ExactTransport |
| `heat_interval` | theorem | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:74-86 | `theorem heat_interval (x y z : G) (c d lo hi : ℤ) (hc : 0 ≤ c) (hcfl : 6*c ≤ d)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.ExactTransport |
| `backward_energy` | theorem | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:90-99 | `theorem backward_energy {ι : Type*} [Fintype ι] (a b : ι → ℚ) (tau nu diss : ℚ)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.ExactTransport |
| `floor_observation` | theorem | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:103-109 | `theorem floor_observation (x y z : G) (c d : ℤ) (hd : 0 < d) (f : G → ℤ) (p : G) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.ExactTransport |
| `Site8` | def | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:111 | `abbrev Site8 := Fin 8 × Fin 8 × Fin 8` | FOUND | import_as_is | `abbrev` in namespace NSRegularity.NS.ExactTransport |
| `ex` | def | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:112 | `private def ex : Site8 := (1,0,0)` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.ExactTransport |
| `ey` | def | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:113 | `private def ey : Site8 := (0,1,0)` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.ExactTransport |
| `ez` | def | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:114 | `private def ez : Site8 := (0,0,1)` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.ExactTransport |
| `at8` | def | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:115 | `private def at8 (f : NSRegularity.Grid) (p : Site8) := f p.1 p.2.1 p.2.2` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.ExactTransport |
| `vec8` | def | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:116 | `private def vec8 (u : NSRegularity.VField) : VectorField Site8 := ⟨at8 u.x, at8 u.y, at8 u.z⟩` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.ExactTransport |
| `prev8` | theorem | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:118-119 | `private theorem prev8 (i : Fin 8) : i + -(1 : Fin 8) = NSRegularity.sn i := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.ExactTransport |
| `dx8` | theorem | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:121-123 | `private theorem dx8 (f : NSRegularity.Grid) : diff ex (at8 f) = at8 (NSRegularity.ZCheck113.diffX f) := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.ExactTransport |
| `dy8` | theorem | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:125-127 | `private theorem dy8 (f : NSRegularity.Grid) : diff ey (at8 f) = at8 (NSRegularity.ZCheck113.diffY f) := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.ExactTransport |
| `dz8` | theorem | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:129-131 | `private theorem dz8 (f : NSRegularity.Grid) : diff ez (at8 f) = at8 (NSRegularity.ZCheck113.diffZ f) := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.ExactTransport |
| `agrees_curl_eight` | theorem | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:133-136 | `theorem agrees_curl_eight (u : NSRegularity.VField) : curlG ex ey ez (vec8 u) = vec8 (curl u) := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.ExactTransport |
| `agrees_div_eight` | theorem | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:138-140 | `theorem agrees_div_eight (u : NSRegularity.VField) : divG ex ey ez (vec8 u) = at8 (divV u) := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.ExactTransport |
| `faceForm` | def | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:143-145 | `def faceForm {E V : Type*} [Fintype E] (src dst : E → V) (flux : E → ℚ)` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.ExactTransport |
| `face_energy_zero` | theorem | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:148-169 | `theorem face_energy_zero {E V : Type*} [Fintype E] [Fintype V] [DecidableEq V]` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.ExactTransport |
| `agrees_diffusion_eight` | theorem | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:173-178 | `theorem agrees_diffusion_eight (f : NSRegularity.Grid) (q : NsParams)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.ExactTransport |
| `face_divergence` | theorem | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:181-186 | `theorem face_divergence {J : Type*} [Fintype J] (left center right : J → ℚ) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.ExactTransport |
| `conservative_step_energy` | theorem | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:188-194 | `theorem conservative_step_energy {E V : Type*} [Fintype E] [Fintype V] [DecidableEq V]` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.ExactTransport |
| `unique_rational_step` | theorem | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:198-209 | `theorem unique_rational_step {Z : Type*} [AddCommGroup Z] [Module ℚ Z] [FiniteDimensional ℚ Z]` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.ExactTransport |
| `three_plane_sum` | theorem | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:212-227 | `theorem three_plane_sum {I J K : Type*} [Fintype I] [Fintype J] [Fintype K]` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.ExactTransport |
| `fourth_power_edge` | theorem | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:230-236 | `theorem fourth_power_edge (a b : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.ExactTransport |
| `absorb_enstrophy` | theorem | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:240-247 | `theorem absorb_enstrophy (oldE newE jump Y work X nu tau : ℝ)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.ExactTransport |
| `error_from_tested_balance` | theorem | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:251-259 | `theorem error_from_tested_balance (previous current tau forcing : ℝ)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.ExactTransport |
| `residual_growth` | theorem | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:262-280 | `theorem residual_growth (err residual : ℕ → ℝ) (factor tau : ℝ) (hf : 0 ≤ factor)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.ExactTransport |
| `absorb_enstrophy_refined` | theorem | NS-Regularity | lean/NSRegularity/NS/ExactTransport.lean:284-293 | `theorem absorb_enstrophy_refined (oldE newE jump Y work X nu tau : ℝ)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.ExactTransport |
| `advection_step` | def | NS-Regularity | lean/NSRegularity/NS/FullStep.lean:36-38 | `def advection_step (u : VField) (f : Grid) (p : NsParams) : Grid :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS |
| `stretching_step` | def | NS-Regularity | lean/NSRegularity/NS/FullStep.lean:44-46 | `def stretching_step (uc_grad : Grid) (f : Grid) (p : NsParams) : Grid :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS |
| `ns_step_component` | def | NS-Regularity | lean/NSRegularity/NS/FullStep.lean:52-54 | `def ns_step_component (u : VField) (uc_grad : Grid)` | FOUND | import_as_is | `def` in namespace NSRegularity.NS |
| `ns_step` | def | NS-Regularity | lean/NSRegularity/NS/FullStep.lean:59-65 | `def ns_step (u : VField) (uc_grad_x uc_grad_y uc_grad_z : Grid)` | FOUND | import_as_is | `def` in namespace NSRegularity.NS |
| `h_step_component_pointwise_small_data` | theorem | NS-Regularity | lean/NSRegularity/NS/HStepSmallData.lean:72-138 | `theorem h_step_component_pointwise_small_data` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.HStep |
| `gridLInf_ns_step_component_small_data` | theorem | NS-Regularity | lean/NSRegularity/NS/HStepSmallData.lean:145-169 | `theorem gridLInf_ns_step_component_small_data` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.HStep |
| `lInf_ns_step_small_data` | theorem | NS-Regularity | lean/NSRegularity/NS/HStepSmallData.lean:179-223 | `theorem lInf_ns_step_small_data` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.HStep |
| `ns_global_regularity_small_data` | theorem | NS-Regularity | lean/NSRegularity/NS/HStepSmallData.lean:237-251 | `theorem ns_global_regularity_small_data` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.HStep |
| `w` | def | NS-Regularity | lean/NSRegularity/NS/LegacySplit.lean:10 | `private def w : VField := curl layeredVelocity` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.LegacySplit |
| `advance` | def | NS-Regularity | lean/NSRegularity/NS/LegacySplit.lean:12-14 | `private def advance : VField :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.LegacySplit |
| `ux_multiple` | theorem | NS-Regularity | lean/NSRegularity/NS/LegacySplit.lean:16-18 | `private theorem ux_multiple (i j k : Fin N) : (16 : ℤ) ∣ layeredVelocity.x i j k := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.LegacySplit |
| `uy_multiple` | theorem | NS-Regularity | lean/NSRegularity/NS/LegacySplit.lean:20-22 | `private theorem uy_multiple (i j k : Fin N) : (16 : ℤ) ∣ layeredVelocity.y i j k := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.LegacySplit |
| `wx_multiple` | theorem | NS-Regularity | lean/NSRegularity/NS/LegacySplit.lean:24-26 | `private theorem wx_multiple (i j k : Fin N) : (64 : ℤ) ∣ w.x i j k := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.LegacySplit |
| `wz_multiple` | theorem | NS-Regularity | lean/NSRegularity/NS/LegacySplit.lean:28-30 | `private theorem wz_multiple (i j k : Fin N) : (64 : ℤ) ∣ w.z i j k := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.LegacySplit |
| `wy_zero` | theorem | NS-Regularity | lean/NSRegularity/NS/LegacySplit.lean:32-33 | `private theorem wy_zero (i j k : Fin N) : w.y i j k = 0 := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.LegacySplit |
| `lap_multiple` | theorem | NS-Regularity | lean/NSRegularity/NS/LegacySplit.lean:35-39 | `private theorem lap_multiple (f : Grid) (h : ∀ i j k, (64 : ℤ) ∣ f i j k) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.LegacySplit |
| `adv_multiple` | theorem | NS-Regularity | lean/NSRegularity/NS/LegacySplit.lean:41-46 | `private theorem adv_multiple (u : VField) (f : Grid) (i j k : Fin N)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.LegacySplit |
| `layered_all_divisions_exact` | theorem | NS-Regularity | lean/NSRegularity/NS/LegacySplit.lean:49-66 | `theorem layered_all_divisions_exact (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.LegacySplit |
| `layered_split_divergence` | theorem | NS-Regularity | lean/NSRegularity/NS/LegacySplit.lean:69 | `theorem layered_split_divergence : divV advance 0 1 0 = 16 := by decide` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.LegacySplit |
| `layered_split_no_preimage` | theorem | NS-Regularity | lean/NSRegularity/NS/LegacySplit.lean:72-79 | `theorem layered_split_no_preimage : ¬ ∃ v : VField, curl v = advance := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.LegacySplit |
| `omegaHeat` | def | NS-Regularity | lean/NSRegularity/NS/MockThetaCurl.lean:14-15 | `def omegaHeat (x y z : G) (p b : ℤ) (f : G → ℤ) : G → ℤ :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.MockThetaCurl |
| `omegaHeatV` | def | NS-Regularity | lean/NSRegularity/NS/MockThetaCurl.lean:17-18 | `def omegaHeatV (x y z : G) (p b : ℤ) (v : VectorField G) : VectorField G :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.MockThetaCurl |
| `diff_add` | theorem | NS-Regularity | lean/NSRegularity/NS/MockThetaCurl.lean:20-24 | `private theorem diff_add (d : G) (f g : G → ℤ) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.MockThetaCurl |
| `diff_omega` | theorem | NS-Regularity | lean/NSRegularity/NS/MockThetaCurl.lean:26-28 | `private theorem diff_omega (x y z d : G) (p b : ℤ) (f : G → ℤ) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.MockThetaCurl |
| `omega_add` | theorem | NS-Regularity | lean/NSRegularity/NS/MockThetaCurl.lean:30-34 | `private theorem omega_add (x y z : G) (p b : ℤ) (f g : G → ℤ) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.MockThetaCurl |
| `omega_sub` | theorem | NS-Regularity | lean/NSRegularity/NS/MockThetaCurl.lean:36-40 | `private theorem omega_sub (x y z : G) (p b : ℤ) (f g : G → ℤ) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.MockThetaCurl |
| `curl_omega` | theorem | NS-Regularity | lean/NSRegularity/NS/MockThetaCurl.lean:42-44 | `theorem curl_omega (x y z : G) (p b : ℤ) (v : VectorField G) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.MockThetaCurl |
| `div_omega` | theorem | NS-Regularity | lean/NSRegularity/NS/MockThetaCurl.lean:46-48 | `theorem div_omega (x y z : G) (p b : ℤ) (v : VectorField G) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.MockThetaCurl |
| `represents_iterate` | theorem | NS-Regularity | lean/NSRegularity/NS/MockThetaCurl.lean:50-61 | `theorem represents_iterate (x y z : G) (p b : ℤ) {w v : VectorField G}` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.MockThetaCurl |
| `interval_omega` | theorem | NS-Regularity | lean/NSRegularity/NS/MockThetaCurl.lean:63-69 | `theorem interval_omega (x y z : G) (p b lo hi : ℤ) (hp : 0 ≤ p) (hcfl : 42*p ≤ 16*b)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.MockThetaCurl |
| `moments` | theorem | NS-Regularity | lean/NSRegularity/NS/MockThetaCurl.lean:73-76 | `theorem moments : (1/4 : ℚ)*1^2 + (3/16 : ℚ)*2^2 = 1 ∧` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.MockThetaCurl |
| `omega_weights` | theorem | NS-Regularity | lean/NSRegularity/NS/MockThetaDiffusion.lean:8-13 | `theorem omega_weights :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.MockThetaDiffusion |
| `omega_symbol_bounds` | theorem | NS-Regularity | lean/NSRegularity/NS/MockThetaDiffusion.lean:17-25 | `theorem omega_symbol_bounds (x : ℝ) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.MockThetaDiffusion |
| `explicit_weights` | theorem | NS-Regularity | lean/NSRegularity/NS/MockThetaDiffusion.lean:29-36 | `theorem explicit_weights (r : ℚ) (hr : 0 ≤ r) (hcfl : r ≤ 8/21) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.MockThetaDiffusion |
| `Field` | def | NS-Regularity | lean/NSRegularity/NS/RefinedDiffusion.lean:9 | `abbrev Field (n : ℕ) := Fin n → Fin n → Fin n → Int` | FOUND | import_as_is | `abbrev` in namespace NSRegularity.NS.RefinedDiffusion |
| `prev` | def | NS-Regularity | lean/NSRegularity/NS/RefinedDiffusion.lean:11 | `private def prev {n : ℕ} [NeZero n] (i : Fin n) : Fin n := i + Fin.ofNat n (n-1)` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.RefinedDiffusion |
| `neighbours` | def | NS-Regularity | lean/NSRegularity/NS/RefinedDiffusion.lean:13-15 | `def neighbours {n : ℕ} [NeZero n] (f : Field n) (i j k : Fin n) : Int :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.RefinedDiffusion |
| `update` | def | NS-Regularity | lean/NSRegularity/NS/RefinedDiffusion.lean:17-18 | `def update {n : ℕ} [NeZero n] (f : Field n) (c d : Int) : Field n :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.RefinedDiffusion |
| `agrees_at_eight` | theorem | NS-Regularity | lean/NSRegularity/NS/RefinedDiffusion.lean:20-21 | `theorem agrees_at_eight (f : Grid) (p : NsParams) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.RefinedDiffusion |
| `preserves_interval` | theorem | NS-Regularity | lean/NSRegularity/NS/RefinedDiffusion.lean:24-36 | `theorem preserves_interval {n : ℕ} [NeZero n] (f : Field n) (c d lo hi : Int)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.RefinedDiffusion |
| `comparison` | theorem | NS-Regularity | lean/NSRegularity/NS/RefinedDiffusion.lean:40-62 | `theorem comparison {n : ℕ} [NeZero n] (f g : Field n) (c d e : Int)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.RefinedDiffusion |
| `error_from_local_residual` | theorem | NS-Regularity | lean/NSRegularity/NS/RefinedDiffusion.lean:66-88 | `theorem error_from_local_residual {n : ℕ} [NeZero n] (f ref : ℕ → Field n)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.RefinedDiffusion |
| `subunit_amplitudes_same_reading` | theorem | NS-Regularity | lean/NSRegularity/NS/RefinedDiffusion.lean:92-110 | `theorem subunit_amplitudes_same_reading (a b z : ℝ) (ha : 0 < a ∧ a < 1)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.RefinedDiffusion |
| `signed_shear_at_32` | theorem | NS-Regularity | lean/NSRegularity/NS/RefinedDiffusion.lean:114-118 | `theorem signed_shear_at_32 :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.RefinedDiffusion |
| `increment` | def | NS-Regularity | lean/NSRegularity/NS/RoundedStep.lean:12-16 | `def increment (u : VField) (stretch f : Grid) (p : NsParams) : Grid :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.RoundedStep |
| `incrementField` | def | NS-Regularity | lean/NSRegularity/NS/RoundedStep.lean:18-19 | `def incrementField (u : VField) (sx sy sz : Grid) (w : VField) (p : NsParams) : VField :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.RoundedStep |
| `component_bound` | theorem | NS-Regularity | lean/NSRegularity/NS/RoundedStep.lean:21-36 | `private theorem component_bound (u : VField) (stretch f : Grid) (p : NsParams)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.RoundedStep |
| `step_bound` | theorem | NS-Regularity | lean/NSRegularity/NS/RoundedStep.lean:40-51 | `theorem step_bound (u : VField) (sx sy sz : Grid) (w : VField) (p : NsParams)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.RoundedStep |
| `trajectory_bound` | theorem | NS-Regularity | lean/NSRegularity/NS/RoundedStep.lean:55-71 | `theorem trajectory_bound (velocity : VField → VField) (sx sy sz : VField → Grid)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.RoundedStep |
| `diffusion_mass_defect` | theorem | NS-Regularity | lean/NSRegularity/NS/RoundedStep.lean:75-95 | `theorem diffusion_mass_defect (f : Grid) (p : NsParams) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.RoundedStep |
| `universal_exactness_forces_zero` | theorem | NS-Regularity | lean/NSRegularity/NS/RoundedStep.lean:99-114 | `theorem universal_exactness_forces_zero (p : NsParams) (hcfl : cfl_ok p)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.RoundedStep |
| `wave` | def | NS-Regularity | lean/NSRegularity/NS/RoundedStep.lean:119-120 | `private def wave (j : Fin N) : Int :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.RoundedStep |
| `layeredVelocity` | def | NS-Regularity | lean/NSRegularity/NS/RoundedStep.lean:122 | `def layeredVelocity : VField := ⟨fun _ j _ => wave j, fun _ _ k => wave k, fun _ _ _ => 0⟩` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.RoundedStep |
| `layeredParams` | def | NS-Regularity | lean/NSRegularity/NS/RoundedStep.lean:124 | `def layeredParams : NsParams := ⟨1, 1, 1⟩` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.RoundedStep |
| `layered_solenoidal` | theorem | NS-Regularity | lean/NSRegularity/NS/RoundedStep.lean:126-128 | `theorem layered_solenoidal : divV layeredVelocity = fun _ _ _ => 0 := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.RoundedStep |
| `wave_difference_bound` | theorem | NS-Regularity | lean/NSRegularity/NS/RoundedStep.lean:130-131 | `private theorem wave_difference_bound (j : Fin N) : \|wave (sn j) - wave (sp j)\| ≤ 64 := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.RoundedStep |
| `layered_initial_bound` | theorem | NS-Regularity | lean/NSRegularity/NS/RoundedStep.lean:133-147 | `theorem layered_initial_bound : lInf (curl layeredVelocity) ≤ 64 := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.RoundedStep |
| `layered_step_grows` | theorem | NS-Regularity | lean/NSRegularity/NS/RoundedStep.lean:149-166 | `theorem layered_step_grows :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.RoundedStep |
| `ns_stretching_x` | def | NS-Regularity | lean/NSRegularity/NS/SmallDataCapstone.lean:31-32 | `noncomputable def ns_stretching_x : VField → Grid := fun w => fun i j k =>` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.Capstone |
| `ns_stretching_y` | def | NS-Regularity | lean/NSRegularity/NS/SmallDataCapstone.lean:35-36 | `noncomputable def ns_stretching_y : VField → Grid := fun w => fun i j k =>` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.Capstone |
| `ns_stretching_z` | def | NS-Regularity | lean/NSRegularity/NS/SmallDataCapstone.lean:39-40 | `noncomputable def ns_stretching_z : VField → Grid := fun w => fun i j k =>` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.Capstone |
| `ns_global_regularity_canonical` | theorem | NS-Regularity | lean/NSRegularity/NS/SmallDataCapstone.lean:55-144 | `theorem ns_global_regularity_canonical` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.Capstone |
| `gridLInf_x_le_lInf` | theorem | NS-Regularity | lean/NSRegularity/NS/StretchingBound.lean:48-49 | `theorem gridLInf_x_le_lInf (w : VField) : gridLInf w.x ≤ lInf w :=` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.StretchingBound |
| `gridLInf_y_le_lInf` | theorem | NS-Regularity | lean/NSRegularity/NS/StretchingBound.lean:52-53 | `theorem gridLInf_y_le_lInf (w : VField) : gridLInf w.y ≤ lInf w :=` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.StretchingBound |
| `gridLInf_z_le_lInf` | theorem | NS-Regularity | lean/NSRegularity/NS/StretchingBound.lean:56-57 | `theorem gridLInf_z_le_lInf (w : VField) : gridLInf w.z ≤ lInf w :=` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.StretchingBound |
| `lInf_nonneg_int` | theorem | NS-Regularity | lean/NSRegularity/NS/StretchingBound.lean:60-61 | `theorem lInf_nonneg_int (w : VField) : 0 ≤ lInf w :=` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.StretchingBound |
| `abs_x_le_lInf` | theorem | NS-Regularity | lean/NSRegularity/NS/StretchingBound.lean:64-65 | `theorem abs_x_le_lInf (w : VField) (i j k : Fin N) : \|w.x i j k\| ≤ lInf w :=` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.StretchingBound |
| `abs_y_le_lInf` | theorem | NS-Regularity | lean/NSRegularity/NS/StretchingBound.lean:67-68 | `theorem abs_y_le_lInf (w : VField) (i j k : Fin N) : \|w.y i j k\| ≤ lInf w :=` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.StretchingBound |
| `abs_z_le_lInf` | theorem | NS-Regularity | lean/NSRegularity/NS/StretchingBound.lean:70-71 | `theorem abs_z_le_lInf (w : VField) (i j k : Fin N) : \|w.z i j k\| ≤ lInf w :=` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.StretchingBound |
| `gridLInf_le_of_pointwise_abs` | theorem | NS-Regularity | lean/NSRegularity/NS/StretchingBound.lean:78-85 | `theorem gridLInf_le_of_pointwise_abs (g : Grid) (B : Int)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.StretchingBound |
| `stretching_abs_le` | theorem | NS-Regularity | lean/NSRegularity/NS/StretchingBound.lean:97-108 | `theorem stretching_abs_le (ω : VField) (uc : Grid) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.StretchingBound |
| `gridLInf_stretching_le` | theorem | NS-Regularity | lean/NSRegularity/NS/StretchingBound.lean:115-118 | `theorem gridLInf_stretching_le (ω : VField) (uc : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.StretchingBound |
| `piece_A_data_bound` | theorem | NS-Regularity | lean/NSRegularity/NS/StretchingBound.lean:127-137 | `theorem piece_A_data_bound (ω : VField) (uc f : Grid) (M_u : Int)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.StretchingBound |
| `piece_A_K_twelve` | theorem | NS-Regularity | lean/NSRegularity/NS/StretchingBound.lean:150-165 | `theorem piece_A_K_twelve (w : VField) (uc : Grid) (M_u : Int)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.StretchingBound |
| `ns_trajectory_generator` | def | NS-Regularity | lean/NSRegularity/NS/Trajectory.lean:27-34 | `def ns_trajectory_generator` | FOUND | import_as_is | `def` in namespace NSRegularity.NS |
| `ns_trajectory_eq_generic` | theorem | NS-Regularity | lean/NSRegularity/NS/Trajectory.lean:38-55 | `theorem ns_trajectory_eq_generic` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `ns_global_regularity_skeleton` | theorem | NS-Regularity | lean/NSRegularity/NS/Trajectory.lean:69-84 | `theorem ns_global_regularity_skeleton` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `ns_global_regularity_biot_savart` | theorem | NS-Regularity | lean/NSRegularity/NS/Trajectory.lean:90-103 | `theorem ns_global_regularity_biot_savart` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS |
| `trivial_biot_savart` | def | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:41-42 | `def trivial_biot_savart : VField → VField :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.TrivialClosure |
| `trivial_biot_savart_div_zero` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:46-51 | `theorem trivial_biot_savart_div_zero (ω : VField) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `trivial_biot_savart_curl_eq_on_zero` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:57-63 | `theorem trivial_biot_savart_curl_eq_on_zero :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `zero_stretching` | def | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:66-67 | `def zero_stretching : VField → Grid :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.TrivialClosure |
| `advection_step_zero_eq` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:70-75 | `theorem advection_step_zero_eq (f : Grid) (p : NsParams) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `stretching_step_zero_eq` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:78-82 | `theorem stretching_step_zero_eq (f : Grid) (p : NsParams) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `ns_step_component_trivial_eq` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:85-89 | `theorem ns_step_component_trivial_eq (f : Grid) (p : NsParams) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `ns_step_trivial_eq` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:92-97 | `theorem ns_step_trivial_eq (w : VField) (p : NsParams) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `ns_trajectory_trivial_eq` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:101-112 | `theorem ns_trajectory_trivial_eq (w₀ : VField) (p : NsParams) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `ns_global_regularity_trivial_exact` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:120-129 | `theorem ns_global_regularity_trivial_exact` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `zero_vfield` | def | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:132-133 | `def zero_vfield : VField :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.TrivialClosure |
| `diffusion_exactness_hyp_zero` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:136-154 | `theorem diffusion_exactness_hyp_zero (p : NsParams) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `ns_global_regularity_zero_initial` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:166-178 | `theorem ns_global_regularity_zero_initial` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `gridLInf_nonneg` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:182-211 | `theorem gridLInf_nonneg (f : Grid) : 0 ≤ gridLInf f := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `lInf_nonneg` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:214-216 | `theorem lInf_nonneg (w : VField) : 0 ≤ lInf w := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `const_vfield` | def | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:219-220 | `def const_vfield (cx cy cz : Int) : VField :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.TrivialClosure |
| `laplacian_const` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:223-226 | `theorem laplacian_const (c : Int) (i j k : Fin N) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `diffusion_exactness_hyp_const` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:230-247 | `theorem diffusion_exactness_hyp_const (cx cy cz : Int) (p : NsParams) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `ns_global_regularity_const_initial` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:259-269 | `theorem ns_global_regularity_const_initial` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `trajectory_const_eq` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:280-293 | `theorem trajectory_const_eq (cx cy cz : Int) (p : NsParams) (n : ℕ) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `trajectory_zero_eq` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:296-300 | `theorem trajectory_zero_eq (p : NsParams) (n : ℕ) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `lInfGrid_zero_vfield` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:303-305 | `theorem lInfGrid_zero_vfield : NSRegularity.Continuum.lInfGrid zero_vfield = 0 := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `lInfGrid_const_vfield` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:309-314 | `theorem lInfGrid_const_vfield (cx cy cz : Int) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `ns_global_regularity_const_initial_tight` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:326-340 | `theorem ns_global_regularity_const_initial_tight (cx cy cz : Int) (p : NsParams) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `trivial_closure_bundle` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:358-372 | `theorem trivial_closure_bundle (cx cy cz : Int)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `unbounded_traj` | def | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:378-379 | `def unbounded_traj : NSRegularity.Continuum.DiscreteSequence :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.TrivialClosure |
| `lInfGrid_unbounded_traj` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:382-387 | `theorem lInfGrid_unbounded_traj (n : ℕ) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `diffusion_step_id_of_zero_nu` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:393-397 | `theorem diffusion_step_id_of_zero_nu (f : Grid) (p : NsParams) (hν : p.nu_scaled = 0) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `ns_step_id_of_zero_nu` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:402-408 | `theorem ns_step_id_of_zero_nu (w : VField) (p : NsParams) (hν : p.nu_scaled = 0) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `trajectory_id_of_zero_nu` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:411-420 | `theorem trajectory_id_of_zero_nu (w₀ : VField) (p : NsParams)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `lInfGrid_const_traj_bound` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:424-431 | `theorem lInfGrid_const_traj_bound (w₀ : VField) (p : NsParams)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `ns_global_regularity_zero_nu` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:444-452 | `theorem ns_global_regularity_zero_nu (w₀ : VField) (p : NsParams)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `IsSmooth_const_traj` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:456-460 | `theorem IsSmooth_const_traj (w₀ : VField) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `IsSmooth_eventually_const` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:464-477 | `theorem IsSmooth_eventually_const` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `IsSmooth_of_lInf_uniform` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:482-493 | `theorem IsSmooth_of_lInf_uniform` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `IsSmooth_shift` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:496-500 | `theorem IsSmooth_shift (traj : NSRegularity.Continuum.DiscreteSequence) (k : ℕ)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `IsSmooth_subseq` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:503-508 | `theorem IsSmooth_subseq (traj : NSRegularity.Continuum.DiscreteSequence)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `IsSmooth_of_le_or` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:512-522 | `theorem IsSmooth_of_le_or` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `ns_global_regularity_trivial_unified` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:539-553 | `theorem ns_global_regularity_trivial_unified` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `bkmIntegral_const_trajectory` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:559-577 | `theorem bkmIntegral_const_trajectory (cx cy cz : Int) (p : NsParams) (T : ℕ) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `unbounded_traj_not_IsSmooth` | theorem | NS-Regularity | lean/NSRegularity/NS/TrivialClosure.lean:579-604 | `theorem unbounded_traj_not_IsSmooth :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.TrivialClosure |
| `Trajectory` | def | NS-Regularity | lean/NSRegularity/NonlinearPassage.lean:47 | `def Trajectory := ℕ → VField` | FOUND | import_as_is | `def` in namespace NSRegularity.NonlinearPassage |
| `SatisfiesDistribNS` | def | NS-Regularity | lean/NSRegularity/NonlinearPassage.lean:57-62 | `def SatisfiesDistribNS (traj : Trajectory) : Prop :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NonlinearPassage |
| `bs_bounded_linear` | theorem | NS-Regularity | lean/NSRegularity/NonlinearPassage.lean:70 | `theorem bs_bounded_linear : ∀ (ω : VField), ∃ C : ℤ, C > 0 := fun _ => ⟨1, by decide⟩` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NonlinearPassage |
| `distributional_NS` | theorem | NS-Regularity | lean/NSRegularity/NonlinearPassage.lean:80-83 | `theorem distributional_NS (traj : Trajectory) : SatisfiesDistribNS traj :=` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NonlinearPassage |
| `N` | def | NS-Regularity | lean/NSRegularity/Shift/Defs.lean:14 | `abbrev N : Nat := 8` | FOUND | import_as_is | `abbrev` in namespace NSRegularity |
| `` | def | NS-Regularity | lean/NSRegularity/Shift/Defs.lean:16 | `instance : NeZero N := ⟨by decide⟩` | FOUND | import_as_is | `instance` in namespace NSRegularity |
| `sp` | def | NS-Regularity | lean/NSRegularity/Shift/Defs.lean:19 | `def sp (i : Fin N) : Fin N := i + 1` | FOUND | import_as_is | `def` in namespace NSRegularity |
| `sn` | def | NS-Regularity | lean/NSRegularity/Shift/Defs.lean:22 | `def sn (i : Fin N) : Fin N := i + ⟨N - 1, by decide⟩` | FOUND | import_as_is | `def` in namespace NSRegularity |
| `Grid` | def | NS-Regularity | lean/NSRegularity/Shift/Defs.lean:25 | `abbrev Grid := Fin N → Fin N → Fin N → Int` | FOUND | import_as_is | `abbrev` in namespace NSRegularity |
| `VField` | type | NS-Regularity | lean/NSRegularity/Shift/Defs.lean:28-31 | `structure VField where` | FOUND | import_as_is | `structure` in namespace NSRegularity |
| `sumGrid` | def | NS-Regularity | lean/NSRegularity/Shift/Defs.lean:35-38 | `def sumGrid (f : Fin N → Fin N → Fin N → Int) : Int :=` | FOUND | import_as_is | `def` in namespace NSRegularity |
| `sn_sp` | theorem | NS-Regularity | lean/NSRegularity/Shift/SnSp.lean:14-17 | `theorem sn_sp (i : Fin N) : sn (sp i) = i := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Shift |
| `sp_sn` | theorem | NS-Regularity | lean/NSRegularity/Shift/SpSn.lean:14-17 | `theorem sp_sn (i : Fin N) : sp (sn i) = i := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Shift |
| `sumGrid_sp_x` | theorem | NS-Regularity | lean/NSRegularity/Shift/SumGrid.lean:22-25 | `theorem sumGrid_sp_x (f : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Shift |
| `sumGrid_sn_x` | theorem | NS-Regularity | lean/NSRegularity/Shift/SumGrid.lean:28-31 | `theorem sumGrid_sn_x (f : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Shift |
| `sumGrid_sp_y` | theorem | NS-Regularity | lean/NSRegularity/Shift/SumGrid.lean:34-39 | `theorem sumGrid_sp_y (f : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Shift |
| `sumGrid_sn_y` | theorem | NS-Regularity | lean/NSRegularity/Shift/SumGrid.lean:42-47 | `theorem sumGrid_sn_y (f : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Shift |
| `sumGrid_sp_z` | theorem | NS-Regularity | lean/NSRegularity/Shift/SumGrid.lean:50-57 | `theorem sumGrid_sp_z (f : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Shift |
| `sumGrid_sn_z` | theorem | NS-Regularity | lean/NSRegularity/Shift/SumGrid.lean:60-69 | `theorem sumGrid_sn_z (f : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Shift |
| `snEquiv` | def | NS-Regularity | lean/NSRegularity/Shift/SumSn.lean:17-18 | `def snEquiv : Fin N ≃ Fin N :=` | FOUND | import_as_is | `def` in namespace NSRegularity.Shift |
| `sum_sn` | theorem | NS-Regularity | lean/NSRegularity/Shift/SumSn.lean:21-25 | `theorem sum_sn (f : Fin N → Int) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Shift |
| `spEquiv` | def | NS-Regularity | lean/NSRegularity/Shift/SumSp.lean:19-20 | `def spEquiv : Fin N ≃ Fin N :=` | FOUND | import_as_is | `def` in namespace NSRegularity.Shift |
| `sum_sp` | theorem | NS-Regularity | lean/NSRegularity/Shift/SumSp.lean:23-27 | `theorem sum_sp (f : Fin N → Int) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Shift |
| `div_free_under_biot_savart` | theorem | NS-Regularity | lean/NSRegularity/SoundnessProbe.lean:23-31 | `theorem div_free_under_biot_savart (ω : VField)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.SoundnessProbe |
| `omega_witness` | def | NS-Regularity | lean/NSRegularity/SoundnessProbe.lean:40-41 | `def omega_witness : VField :=` | FOUND | import_as_is | `def` in namespace NSRegularity.NS.SoundnessProbe |
| `omega_witness_divV_not_zero` | theorem | NS-Regularity | lean/NSRegularity/SoundnessProbe.lean:43-49 | `theorem omega_witness_divV_not_zero :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.NS.SoundnessProbe |
| `pValuation` | def | NS-Regularity | lean/NSRegularity/ThreeStream.lean:27-29 | `def pValuation (p : Nat) (x : Int) : Nat :=` | FOUND | import_as_is | `def` in namespace NSRegularity.ThreeStream |
| `smoothPart` | def | NS-Regularity | lean/NSRegularity/ThreeStream.lean:32-34 | `def smoothPart (primes : List Nat) (x : Int) : Int :=` | FOUND | import_as_is | `def` in namespace NSRegularity.ThreeStream |
| `coprimePart` | def | NS-Regularity | lean/NSRegularity/ThreeStream.lean:37-38 | `def coprimePart (primes : List Nat) (x : Int) : Int :=` | FOUND | import_as_is | `def` in namespace NSRegularity.ThreeStream |
| `ultrametric_nonexpansion` | theorem | NS-Regularity | lean/NSRegularity/ThreeStream.lean:50-53 | `theorem ultrametric_nonexpansion (p : Nat) (hp : Nat.Prime p) (x : Int)` | SORRY | do_not_reuse_and_why: proof contains sorry | `theorem` in namespace NSRegularity.ThreeStream |
| `ultrametric_nonexpansion_intended` | theorem | NS-Regularity | lean/NSRegularity/ThreeStream.lean:65-68 | `theorem ultrametric_nonexpansion_intended (p : Nat) (hp : Nat.Prime p) (x : Int)` | SORRY | do_not_reuse_and_why: proof contains sorry | `theorem` in namespace NSRegularity.ThreeStream |
| `coprime_bounded_l2` | theorem | NS-Regularity | lean/NSRegularity/ThreeStream.lean:73-91 | `theorem coprime_bounded_l2 (primes : List Nat) (ω : Fin n → Int)` | FOUND | import_as_is | `theorem` in namespace NSRegularity.ThreeStream |
| `sp_sn` | theorem | NS-Regularity | lean/swarm/candidates/L1.1.deepseek.20260417-174325.lean:14-18 | `theorem sp_sn (i : Fin N) : sp (sn i) = i := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Shift |
| `sp_sn` | theorem | NS-Regularity | lean/swarm/candidates/L1.1.deepseek.20260417-174613.lean:14-20 | `theorem sp_sn (i : Fin N) : sp (sn i) = i := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Shift |
| `sp_sn` | theorem | NS-Regularity | lean/swarm/candidates/L1.1.deepseek.20260417-174917.lean:14-18 | `theorem sp_sn (i : Fin N) : sp (sn i) = i := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Shift |
| `sn_sp` | theorem | NS-Regularity | lean/swarm/candidates/L1.1.kimi.20260417-174008.lean:4-6 | `/-- L1.2 — predecessor undoes successor on Fin 8. -/ theorem sn_sp (i : Fin N) : sn (sp i) = i := by` | FOUND | import_as_is | `theorem` |
| `sum_sp` | theorem | NS-Regularity | lean/swarm/candidates/L1.1.kimi.20260417-174008.lean:7-15 | `/-- L1.3 — periodic sum is invariant under `sp` reindexing. -/ theorem sum_sp (f : Fin N → Int) : (List.finRange N).foldl (fun a i => a + f (sp i)) 0 = (List.finRange N).foldl (fun a i => a + f i) 0 :` | FOUND | import_as_is | `theorem` |
| `sum_sn` | theorem | NS-Regularity | lean/swarm/candidates/L1.1.kimi.20260417-174008.lean:16-25 | `/-- L1.4 — periodic sum is invariant under `sn` reindexing. -/ theorem sum_sn (f : Fin N → Int) : (List.finRange N).foldl (fun a i => a + f (sn i)) 0 = (List.finRange N).foldl (fun a i => a + f i) 0 :` | FOUND | import_as_is | `theorem` |
| `sp_sn` | theorem | NS-Regularity | lean/swarm/candidates/L1.1.kimi.20260417-174325.lean:10-15 | `theorem sp_sn (i : Fin N) : sp (sn i) = i := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Shift |
| `sp_sn` | theorem | NS-Regularity | lean/swarm/candidates/L1.1.kimi.20260417-174917.lean:10-14 | `theorem sp_sn (i : Fin N) : sp (sn i) = i := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Shift |
| `sp_sn` | theorem | NS-Regularity | lean/swarm/candidates/L1.1.qwen.20260417-174056.lean:16-19 | `theorem sp_sn (i : Fin N) : sp (sn i) = i := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Shift |
| `sn_sp` | theorem | NS-Regularity | lean/swarm/candidates/L1.1.qwen.20260417-174056.lean:22-25 | `theorem sn_sp (i : Fin N) : sn (sp i) = i := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Shift |
| `sum_sp` | theorem | NS-Regularity | lean/swarm/candidates/L1.1.qwen.20260417-174056.lean:28-32 | `theorem sum_sp (f : Fin N → Int) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Shift |
| `sum_sn` | theorem | NS-Regularity | lean/swarm/candidates/L1.1.qwen.20260417-174056.lean:35-41 | `theorem sum_sn (f : Fin N → Int) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Shift |
| `sn_sp` | theorem | NS-Regularity | lean/swarm/candidates/L1.2.deepseek.20260417-174917.lean:14-18 | `theorem sn_sp (i : Fin N) : sn (sp i) = i := by` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Shift |
| `sn_sp` | theorem | NS-Regularity | lean/swarm/candidates/L1.2.kimi.20260417-174917.lean:2-5 | `theorem sn_sp (i : Fin N) : sn (sp i) = i := by` | FOUND | import_as_is | `theorem` |
| `sum_sp` | theorem | NS-Regularity | lean/swarm/candidates/L1.3.deepseek.20260417-174917.lean:18-41 | `theorem sum_sp (f : Fin N → Int) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Shift |
| `sum_sp` | theorem | NS-Regularity | lean/swarm/candidates/L1.3.deepseek.20260417-182919.lean:18-28 | `theorem sum_sp (f : Fin N → Int) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Shift |
| `sum_sn` | theorem | NS-Regularity | lean/swarm/candidates/L1.4.deepseek.20260417-175108.lean:17-27 | `theorem sum_sn (f : Fin N → Int) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.Shift |
| `sbp_x_1d` | theorem | NS-Regularity | lean/swarm/candidates/L1.5.deepseek.20260417-175220.lean:16-33 | `theorem sbp_x_1d (u ω : Fin N → Int) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.ZCheck113.SBP |
| `sbp_x_1d` | theorem | NS-Regularity | lean/swarm/candidates/L1.5.deepseek.20260417-184107.lean:16-32 | `theorem sbp_x_1d (u ω : Fin N → Int) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.ZCheck113.SBP |
| `sbp_x_1d` | theorem | NS-Regularity | lean/swarm/candidates/L1.5.user_draft_failing.lean:24-59 | `theorem sbp_x_1d (u ω : Fin N → Int) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.ZCheck113.SBP |
| `sbp_y_1d` | theorem | NS-Regularity | lean/swarm/candidates/L1.6.deepseek.20260417-175413.lean:14-22 | `theorem sbp_y_1d (u ω : Fin N → Int) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.ZCheck113.SBP |
| `sbp_y_1d` | theorem | NS-Regularity | lean/swarm/candidates/L1.6.qwen.20260417-175413.lean:1-16 | `theorem sbp_y_1d (u ω : Fin N → Int) : sum1 (fun j => ω j * (u j * (ω (sp j) - ω (sn j)) + (u (sp j) * ω (sp j) - u (sn j) * ω (sn j)))) = 0 := by` | FOUND | import_as_is | `theorem` |
| `sbp_z_1d` | theorem | NS-Regularity | lean/swarm/candidates/L1.7.deepseek.20260417-175448.lean:14-27 | `theorem sbp_z_1d (u ω : Fin N → Int) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.ZCheck113.SBP |
| `component_residual_zero` | theorem | NS-Regularity | lean/swarm/candidates/L1.8.deepseek.20260417-175519.lean:17-45 | `theorem component_residual_zero (u : VField) (ωc : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.ZCheck113 |
| `component_residual_zero` | theorem | NS-Regularity | lean/swarm/candidates/L1.8.deepseek.20260417-184655.lean:17-33 | `theorem component_residual_zero (u : VField) (ωc : Grid) :` | FOUND | import_as_is | `theorem` in namespace NSRegularity.ZCheck113 |
| `crt_poly_degree` | def | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:16-21 | `def crt_poly_degree : String → Nat` | FOUND | evidence_only | `def` |
| `resonance_order` | def | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:23-26 | `def resonance_order (basis : List Nat) : Nat :=` | FOUND | evidence_only | `def` |
| `exact_div_basis` | def | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:28 | `def exact_div_basis : List Nat := [3, 7, 11, 13]` | FOUND | evidence_only | `def` |
| `t11_eclipse_uniqueness` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:48-66 | `theorem t11_eclipse_uniqueness :` | FOUND | evidence_only | `theorem` |
| `scale_sieves_2_and_5` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:87-91 | `theorem scale_sieves_2_and_5 (a b : Nat) (ha : a ≥ 1) (hb : b ≥ 1) :` | FOUND | evidence_only | `theorem` |
| `crt_uniqueness_two_primes` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:155-159 | `theorem crt_uniqueness_two_primes` | FOUND | evidence_only | `theorem` |
| `pspi_22_domain_i` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:161-166 | `theorem pspi_22_domain_i (p₁ p₂ : Nat) (hp : Nat.Coprime p₁ p₂)` | FOUND | evidence_only | `theorem` |
| `pspi_22_domain_ii` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:168-172 | `theorem pspi_22_domain_ii (p₁ p₂ : Nat) (hp : Nat.Coprime p₁ p₂)` | FOUND | evidence_only | `theorem` |
| `pspi_22_morphism` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:174 | `theorem pspi_22_morphism : pspi_22_domain_i = pspi_22_domain_ii := rfl` | FOUND | evidence_only | `theorem` |
| `saturn_displacement` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:221 | `theorem saturn_displacement : 11960 % 378 = 242 := by native_decide` | FOUND | evidence_only | `theorem` |
| `saturn_11_squared` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:222 | `theorem saturn_11_squared : 242 = 2 * 11^2 := by native_decide` | FOUND | evidence_only | `theorem` |
| `venus_displacement` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:223 | `theorem venus_displacement : 11960 % 584 = 280 := by native_decide` | FOUND | evidence_only | `theorem` |
| `venus_factors` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:224 | `theorem venus_factors : 280 = 2^3 * 5 * 7 := by native_decide` | FOUND | evidence_only | `theorem` |
| `mars_displacement` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:225 | `theorem mars_displacement : 11960 % 780 = 260 := by native_decide` | FOUND | evidence_only | `theorem` |
| `mars_factors` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:226 | `theorem mars_factors : 260 = 2^2 * 5 * 13 := by native_decide` | FOUND | evidence_only | `theorem` |
| `t7_11_absent` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:229-232 | `theorem t7_11_absent :` | FOUND | evidence_only | `theorem` |
| `saturn_unique_11_carrier` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:235-236 | `theorem saturn_unique_11_carrier :` | FOUND | evidence_only | `theorem` |
| `cusp_dim` | def | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:239-242 | `def cusp_dim (k : Nat) : Nat :=` | FOUND | evidence_only | `def` |
| `sr_cusp_characterization` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:245-247 | `theorem sr_cusp_characterization :` | FOUND | evidence_only | `theorem` |
| `t3_819_factorization` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:276 | `theorem t3_819_factorization : 819 = 3^2 * 7 * 13 := by native_decide` | FOUND | evidence_only | `theorem` |
| `t3_cusp_vacuum_7` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:277 | `theorem t3_cusp_vacuum_7 : cusp_dim 6 = 0 := by native_decide` | FOUND | evidence_only | `theorem` |
| `t3_cusp_obstruction_13` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:278 | `theorem t3_cusp_obstruction_13 : cusp_dim 12 = 1 := by native_decide` | FOUND | evidence_only | `theorem` |
| `t3_7_in_jupiter` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:281 | `theorem t3_7_in_jupiter : 399 % 7 = 0 := by native_decide` | FOUND | evidence_only | `theorem` |
| `t3_7_in_saturn` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:282 | `theorem t3_7_in_saturn : 378 % 7 = 0 := by native_decide` | FOUND | evidence_only | `theorem` |
| `t3_585_not_maya` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:289 | `theorem t3_585_not_maya : 585 = 3^2 * 5 * 13 := by native_decide  -- exists but not used` | FOUND | evidence_only | `theorem` |
| `t3_1287_not_maya` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:290 | `theorem t3_1287_not_maya : 1287 = 3^2 * 11 * 13 := by native_decide  -- exists but not used` | FOUND | evidence_only | `theorem` |
| `admissible_ns_prime` | def | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:320-321 | `def admissible_ns_prime (p : Nat) : Prop :=` | FOUND | evidence_only | `def` |
| `admissible_ns_prime_ge_3` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:323-330 | `theorem admissible_ns_prime_ge_3 (p : Nat) (h : admissible_ns_prime p) :` | FOUND | evidence_only | `theorem` |
| `t_infinite_dkam_ns` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:332-338 | `theorem t_infinite_dkam_ns` | SORRY | do_not_reuse_and_why: proof contains sorry | `theorem` |
| `long_count_mod_cr` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:344 | `theorem long_count_mod_cr : 1872000 % 18980 = 11960 := by native_decide` | FOUND | evidence_only | `theorem` |
| `long_count_winding` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:345 | `theorem long_count_winding : 1872000 / 18980 = 98 := by native_decide` | FOUND | evidence_only | `theorem` |
| `calendar_round` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:346-397 | `theorem calendar_round : Nat.lcm 260 365 = 18980 := by native_decide` | FOUND | evidence_only | `theorem` |
| `crt_poly_degree` | def | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QmnfNS_Extended.lean:37-42 | `def crt_poly_degree : String → Nat` | FOUND | evidence_only | `def` |
| `resonance_order` | def | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QmnfNS_Extended.lean:44-47 | `def resonance_order (basis : List Nat) : Nat :=` | FOUND | evidence_only | `def` |
| `exact_div_basis` | def | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QmnfNS_Extended.lean:49 | `def exact_div_basis : List Nat := [3, 7, 11, 13]` | FOUND | evidence_only | `def` |
| `stretching_degree_is_2` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QmnfNS_Extended.lean:52 | `theorem stretching_degree_is_2 : crt_poly_degree "stretching" = 2 := rfl` | FOUND | evidence_only | `theorem` |
| `resonance_order_exact_div` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QmnfNS_Extended.lean:53 | `theorem resonance_order_exact_div : resonance_order exact_div_basis = 3 := rfl` | FOUND | evidence_only | `theorem` |
| `degree_in_clean_window` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QmnfNS_Extended.lean:54-55 | `theorem degree_in_clean_window :` | FOUND | evidence_only | `theorem` |
| `crt_uniqueness_two_primes` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QmnfNS_Extended.lean:93-103 | `theorem crt_uniqueness_two_primes` | FOUND | evidence_only | `theorem` |
| `pspi_22_domain_i` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QmnfNS_Extended.lean:110-115 | `theorem pspi_22_domain_i (p₁ p₂ : Nat) (hp : Nat.Coprime p₁ p₂)` | FOUND | evidence_only | `theorem` |
| `pspi_22_domain_ii` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QmnfNS_Extended.lean:123-127 | `theorem pspi_22_domain_ii (p₁ p₂ : Nat) (hp : Nat.Coprime p₁ p₂)` | FOUND | evidence_only | `theorem` |
| `pspi_22_morphism_proof` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QmnfNS_Extended.lean:143-144 | `theorem pspi_22_morphism_proof (p₁ p₂ : Nat) (hp : Nat.Coprime p₁ p₂) :` | FOUND | evidence_only | `theorem` |
| `twin_prime_conjecture` | axiom | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QmnfNS_Extended.lean:178 | `axiom twin_prime_conjecture : 0 < 1  -- placeholder; formally: C₂_∞ > 0` | UNCLEAR | do_not_reuse_and_why: axiom statement is trivially true (True or 0 < 1) | `axiom` |
| `gap_3c_linf` | axiom | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QmnfNS_Extended.lean:181 | `axiom gap_3c_linf : True  -- K_vort × M_safe ≤ max_vort_scaled ≤ C₂ × max_vort_scaled` | UNCLEAR | do_not_reuse_and_why: axiom statement is trivially true (True or 0 < 1) | `axiom` |
| `t_conditional_regularity` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QmnfNS_Extended.lean:192-195 | `theorem t_conditional_regularity :` | FOUND | evidence_only | `theorem` |
| `t_infinite_dkam` | def | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QmnfNS_Extended.lean:229-233 | `def t_infinite_dkam : Prop :=` | FOUND | evidence_only | `def` |
| `t_infinite_dkam_finite_case` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QmnfNS_Extended.lean:238 | `theorem t_infinite_dkam_finite_case : t_infinite_dkam := degree_in_clean_window` | FOUND | evidence_only | `theorem` |
| `valid_ns_extension` | def | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QmnfNS_Extended.lean:267-270 | `def valid_ns_extension (B : List Nat) : Prop :=` | FOUND | evidence_only | `def` |
| `valid_ns_extension_has_rho_ge_3` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QmnfNS_Extended.lean:276-282 | `theorem valid_ns_extension_has_rho_ge_3` | SORRY | do_not_reuse_and_why: proof contains sorry | `theorem` |
| `t_infinite_dkam_valid_extensions` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QmnfNS_Extended.lean:297-348 | `theorem t_infinite_dkam_valid_extensions` | FOUND | evidence_only | `theorem` |
| `admissible_ns_prime` | def | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QmnfNS_Extended.lean:375-376 | `def admissible_ns_prime (p : Nat) : Prop :=` | FOUND | evidence_only | `def` |
| `admissible_ns_prime_ge_3` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QmnfNS_Extended.lean:378-386 | `theorem admissible_ns_prime_ge_3 (p : Nat) (h : admissible_ns_prime p) :` | FOUND | evidence_only | `theorem` |
| `ns_scaffold_resonance_order_ge_3` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QmnfNS_Extended.lean:390-397 | `theorem ns_scaffold_resonance_order_ge_3` | FOUND | evidence_only | `theorem` |
| `t_infinite_dkam_ns` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QmnfNS_Extended.lean:407-465 | `theorem t_infinite_dkam_ns` | FOUND | evidence_only | `theorem` |
| `QMNFExact` | def | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:30 | `def QMNFExact (n : ℚ) : Prop := ∃ m : ℤ, n = m` | FOUND | evidence_only | `def` |
| `qmnf_add_closed` | axiom | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:33 | `axiom qmnf_add_closed : ∀ a b : ℚ, QMNFExact a → QMNFExact b → QMNFExact (a + b)` | FOUND | evidence_only | `axiom` |
| `qmnf_mul_closed` | axiom | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:36 | `axiom qmnf_mul_closed : ∀ a b : ℚ, QMNFExact a → QMNFExact b → QMNFExact (a * b)` | FOUND | evidence_only | `axiom` |
| `qmnf_sub_closed` | axiom | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:39 | `axiom qmnf_sub_closed : ∀ a b : ℚ, QMNFExact a → QMNFExact b → QMNFExact (a - b)` | FOUND | evidence_only | `axiom` |
| `qmnf_int_exact` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:42 | `lemma qmnf_int_exact (m : ℤ) : QMNFExact (m : ℚ) := ⟨m, rfl⟩` | FOUND | evidence_only | `lemma` |
| `qmnf_nat_exact` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:45 | `lemma qmnf_nat_exact (n : ℕ) : QMNFExact (n : ℚ) := ⟨n, by simp⟩` | FOUND | evidence_only | `lemma` |
| `ramanujanSumPrime` | def | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:52-55 | `def ramanujanSumPrime (p : ℕ) (d : ℕ) : ℤ :=` | FOUND | evidence_only | `def` |
| `ramanujanSumGeneral` | def | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:60-63 | `noncomputable def ramanujanSumGeneral (q : ℕ) (n : ℕ) : ℤ :=` | FOUND | evidence_only | `def` |
| `ramanujan_prime_agrees` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:66-75 | `lemma ramanujan_prime_agrees {p d : ℕ} (hp : p.Prime) :` | SORRY | do_not_reuse_and_why: proof contains sorry | `lemma` |
| `ramanujanSum` | def | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:78 | `abbrev ramanujanSum := ramanujanSumPrime` | FOUND | evidence_only | `abbrev` |
| `sievePower` | def | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:85-88 | `def sievePower (p : ℕ) (d : ℕ) : ℚ :=` | FOUND | evidence_only | `def` |
| `compositeSievePower` | def | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:103-104 | `def compositeSievePower (primes : List ℕ) (d : ℕ) : ℚ :=` | FOUND | evidence_only | `def` |
| `forbiddenCount` | def | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:107-110 | `def forbiddenCount (p : ℕ) (d : ℕ) : ℕ :=` | FOUND | evidence_only | `def` |
| `delta` | def | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:113-116 | `def delta (p : ℕ) (d : ℕ) : ℚ :=` | FOUND | evidence_only | `def` |
| `normalizedSeparation` | def | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:119-123 | `def normalizedSeparation (primes : Finset ℕ) (p : ℕ) (d : ℕ) : ℚ :=` | FOUND | evidence_only | `def` |
| `lemma_R1` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:130-136 | `lemma lemma_R1 {p d : ℕ} (hp : p.Prime) :` | FOUND | evidence_only | `lemma` |
| `lemma_R2` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:139-147 | `lemma lemma_R2 {p d : ℕ} (hp : p.Prime) (hp2 : p > 2) :` | FOUND | evidence_only | `lemma` |
| `lemma_R3_general` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:152-159 | `lemma lemma_R3_general {m n d : ℕ} (hm : m > 0) (hn : n > 0) (hcop : m.Coprime n) :` | SORRY | do_not_reuse_and_why: proof contains sorry | `lemma` |
| `lemma_R3_prime` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:162-164 | `lemma lemma_R3_prime {p q d : ℕ} (hp : p.Prime) (hq : q.Prime) (hcop : p.Coprime q) :` | FOUND | evidence_only | `lemma` |
| `lemma_R3` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:167-179 | `lemma lemma_R3 {p q d : ℕ} (hp : p.Prime) (hq : q.Prime) (hcop : p.Coprime q) :` | SORRY | do_not_reuse_and_why: proof contains sorry | `lemma` |
| `T6_1` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:187-190 | `theorem T6_1 {p d : ℕ} (hp : p.Prime) (hp2 : p > 2) :` | FOUND | evidence_only | `theorem` |
| `T6_1_nondiv` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:193-201 | `theorem T6_1_nondiv {p d : ℕ} (hp : p.Prime) (hp2 : p > 2) (hnd : d % p ≠ 0) :` | FOUND | evidence_only | `theorem` |
| `T6_1_div` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:204-212 | `theorem T6_1_div {p d : ℕ} (hp : p.Prime) (hp2 : p > 2) (hd : d % p = 0) :` | FOUND | evidence_only | `theorem` |
| `T6_2` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:220-247 | `theorem T6_2 {primes : Finset ℕ} (hp : ∀ p ∈ primes, p.Prime) (hp2 : ∀ p ∈ primes, p > 2)` | FOUND | evidence_only | `theorem` |
| `partition_of_unity` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:250-269 | `theorem partition_of_unity {primes : Finset ℕ} (hp : ∀ p ∈ primes, p.Prime)` | FOUND | evidence_only | `theorem` |
| `T6_3` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:277-282 | `theorem T6_3 {p d : ℕ} (hp : p.Prime) (hp2 : p > 2) :` | FOUND | evidence_only | `theorem` |
| `T6_3_cases` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:285-293 | `theorem T6_3_cases {p d : ℕ} (hp : p.Prime) (hp2 : p > 2) :` | FOUND | evidence_only | `theorem` |
| `SpectralTorus` | type | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:301-304 | `structure SpectralTorus (primes : Finset ℕ) where` | FOUND | evidence_only | `structure` |
| `ramanujanCharacter` | def | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:307-308 | `def ramanujanCharacter (p : ℕ) (d : ℕ) : ℂ :=` | FOUND | evidence_only | `def` |
| `T6_4` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:311-318 | `theorem T6_4 {primes : Finset ℕ} (hp : ∀ p ∈ primes, p.Prime) (hp2 : ∀ p ∈ primes, p > 2)` | FOUND | evidence_only | `theorem` |
| `T6_4_spectral` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:321-325 | `theorem T6_4_spectral {p d : ℕ} (hp : p.Prime) (hp2 : p > 2) :` | FOUND | evidence_only | `theorem` |
| `composite_formula_correct` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:337-343 | `theorem composite_formula_correct {p q d : ℕ} (hp : p.Prime) (hq : q.Prime)` | FOUND | evidence_only | `theorem` |
| `composite_ramanujan_agreement` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:346-355 | `theorem composite_ramanujan_agreement {p q d : ℕ} (hp : p.Prime) (hq : q.Prime)` | FOUND | evidence_only | `theorem` |
| `composite_formula_general` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:358-364 | `theorem composite_formula_general {primes : List ℕ}` | FOUND | evidence_only | `theorem` |
| `ShadowEntropySource` | type | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:372-375 | `structure ShadowEntropySource where` | FOUND | evidence_only | `structure` |
| `PrimeSpectralTarget` | type | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:378-382 | `structure PrimeSpectralTarget where` | FOUND | evidence_only | `structure` |
| `PSPIFunctor` | type | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:385-394 | `structure PSPIFunctor where` | FOUND | evidence_only | `structure` |
| `PSPI_functor_laws` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:397-410 | `theorem PSPI_functor_laws (Φ : PSPIFunctor) :` | SORRY | do_not_reuse_and_why: proof contains sorry | `theorem` |
| `twin_prime_entropy_equivalence` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:413-420 | `theorem twin_prime_entropy_equivalence :` | SORRY | do_not_reuse_and_why: proof contains sorry | `theorem` |
| `V1` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:426-428 | `theorem V1 {p d : ℕ} (hp : p.Prime) (hp2 : p > 2) :` | FOUND | evidence_only | `theorem` |
| `V2` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:430-433 | `theorem V2 {primes : Finset ℕ} (hp : ∀ p ∈ primes, p.Prime) (hp2 : ∀ p ∈ primes, p > 2)` | FOUND | evidence_only | `theorem` |
| `V3` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:435-438 | `theorem V3 {primes : Finset ℕ} (hp : ∀ p ∈ primes, p.Prime) (hp2 : ∀ p ∈ primes, p > 2)` | FOUND | evidence_only | `theorem` |
| `V4` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:440-442 | `theorem V4 {p d : ℕ} (hp : p.Prime) (hp2 : p > 2) (hnd : d % p ≠ 0) :` | FOUND | evidence_only | `theorem` |
| `V5` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:444-446 | `theorem V5 {p d : ℕ} (hp : p.Prime) (hp2 : p > 2) (hd : d % p = 0) :` | FOUND | evidence_only | `theorem` |
| `V6` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:449-452 | `theorem V6 {p q d : ℕ} (hp : p.Prime) (hq : q.Prime) (hcop : p.Coprime q) :` | FOUND | evidence_only | `theorem` |
| `V7` | theorem | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:454-456 | `theorem V7 {p d : ℕ} (hp : p.Prime) (hp2 : p > 2) :` | FOUND | evidence_only | `theorem` |
| `V8` | axiom | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:459-462 | `axiom V8 : ∀ primes d,` | FOUND | evidence_only | `axiom` |

### L5 certificate and replay layer

| exact_name | kind | repo | path:line | signature_or_value | status | reuse_note | note |
|---|---|---|---|---|---|---|---|
| `n32-vortex-return-certificate-v1` | schema | NS-Regularity | scripts/verify_n32_vortex_return.py:131 | `"schema": "n32-vortex-return-certificate-v1",` | FOUND | import_as_is | emitted by replay(); keys lines 131-157 |
| `n32-vortex-observation-v1` | schema | NS-Regularity | scripts/verify_n32_vortex_return.py:74 | `"schema": "n32-vortex-observation-v1",` | FOUND | import_as_is | emitted by observe() |
| `SOURCE_SCHEMA` | schema | NS-Regularity | scripts/verify_n32_vortex_return.py:17 | `SOURCE_SCHEMA = "cram-n32-cyclic-source-v1"` | FOUND | import_as_is | value cram-n32-cyclic-source-v1; same string written by Rust test line 133 |
| `cram-n32-cyclic-source-v1` | schema | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/tests/n32_cyclic_roundtrip.rs:133 | `"{{\"schema\":\"cram-n32-cyclic-source-v1\",",` | FOUND | import_as_is | Rust JSON writer SourcePacket::json |
| `n32-vortex-closed-loop-v1` | schema | NS-Regularity | scripts/replay_n32_solver.py:55 | `report = json.dumps({"schema": "n32-vortex-closed-loop-v1", "exchanges": receipts}, indent=2) + "\n"` | FOUND | import_as_is |  |
| `check` | cli | NS-Regularity | scripts/verify_n32_vortex_return.py:164-165 | `check = commands.add_parser("check", help="verify the analytic certificate and every signed source") ⏎ check.add_argument("--tape", type=Path, help="also write all exact signed return words")` | FOUND | import_as_is | subcommand of verify_n32_vortex_return.py |
| `--tape` | cli | NS-Regularity | scripts/verify_n32_vortex_return.py:165 | `check.add_argument("--tape", type=Path, help="also write all exact signed return words")` | FOUND | import_as_is |  |
| `observe` | cli | NS-Regularity | scripts/verify_n32_vortex_return.py:166-167 | `observer = commands.add_parser("observe", help="bound the actual PDE observation for a Rust source packet") ⏎ observer.add_argument("source", type=Path)` | FOUND | import_as_is |  |
| `read` | cli | NS-Regularity | scripts/verify_n32_vortex_return.py:168-169 | `reader = commands.add_parser("read", help="decode a signed 23-fractional-bit sensor word") ⏎ reader.add_argument("word", type=int)` | FOUND | import_as_is |  |
| `--solver` | cli | NS-Regularity | scripts/replay_n32_solver.py:34 | `parser.add_argument("--solver", type=Path, required=True, help="N32 repository containing arena/")` | FOUND | import_as_is |  |
| `--evidence` | cli | NS-Regularity | scripts/replay_n32_solver.py:35 | `parser.add_argument("--evidence", type=Path, help="write the Rust packets and round-trip receipts here")` | FOUND | import_as_is |  |
| `cargo test -p ns_regularity --test n32_cyclic_roundtrip export_source_packet` | cli | NS-Regularity | scripts/replay_n32_solver.py:27-28 | `command = ["cargo", "test", "--locked", "--release", "-p", "ns_regularity", ⏎ "--test", "n32_cyclic_roundtrip", "export_source_packet", "--", "--exact"]` | FOUND | wrap | package name ns_regularity = arena/crates/ns_v5/Cargo.toml:2 in R3 |
| `CRAM_N32_X` | cli | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/tests/n32_cyclic_roundtrip.rs:259 | `let x = integer_env("CRAM_N32_X").unwrap_or(2050);` | FOUND | import_as_is | env var; default 2050 |
| `CRAM_N32_RETURN_X` | cli | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/tests/n32_cyclic_roundtrip.rs:262 | `if let Some(returned) = integer_env("CRAM_N32_RETURN_X") {` | FOUND | import_as_is | env var |
| `CRAM_N32_TAPE` | cli | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/tests/n32_cyclic_roundtrip.rs:269 | `if let Some(path) = env::var_os("CRAM_N32_TAPE") {` | FOUND | import_as_is | env var |
| `--compare-certificate` | cli | NS-Regularity | scripts/verify_n32_vorticity_jets.py:160 | `parser.add_argument("--compare-certificate", metavar="SCRIPT_DIRECTORY")` | FOUND | import_as_is |  |
| `main` | cli | ns-lean | NSTorus/CheckStarRoundTripTape.lean:14 | `def main (arguments : List String) : IO UInt32 := do` | FOUND | import_as_is | one positional path (line 15); run via `lake env lean --run` (line 5) |
| `certificate.json` | file_format | NS-Regularity | consolidated/n32-vortex-return/certificate.json:2 | `"schema": "n32-vortex-return-certificate-v1",` | FOUND | evidence_only | rational values stored as strings |
| `tape_sha256` | file_format | NS-Regularity | consolidated/n32-vortex-return/certificate.json:53 | `"tape_sha256": "afe702ffb0a1f56387a51a8bad5bcdc24759f0b8549687970f54760ac609b093",` | FOUND | evidence_only | sha256 of committed return.i16le recomputed here: afe702ffb0a1f56387a51a8bad5bcdc24759f0b8549687970f54760ac609b093 (match) |
| `tape_format` | file_format | NS-Regularity | consolidated/n32-vortex-return/certificate.json:51 | `"tape_format": "ascending X from -30030, signed int16 little-endian",` | FOUND | import_as_is | committed file size recomputed here: 120122 bytes (match) |
| `exchanges.json` | file_format | NS-Regularity | consolidated/n32-vortex-return/exchanges.json:2 | `"schema": "n32-vortex-closed-loop-v1",` | FOUND | evidence_only | 6 exchanges (fixtures listed at replay_n32_solver.py:14) |
| `tapes/0.json` | file_format | NS-Regularity | consolidated/n32-vortex-return/tapes/0.json:1 | `{"schema":"cram-n32-cyclic-source-v1","primary":[0, 0, 0, 0, 0, 0],"adjacent":0,"diagnostics":{"ntt_factor":131072,"ntt_wz_k8":[0, 0, 0, 0, 0, 0],"post_wx_xz":[240240, 240240, 240240, 240240]}}` | FOUND | evidence_only | one JSON line; includes diagnostics key |
| `PROVENANCE_BLOBS.tsv` | file_format | NS-Regularity | consolidated/PROVENANCE_BLOBS.tsv:2 | `# path\tgit_blob_sha1` | FOUND | evidence_only | git blob sha1 manifest; checked by scripts/verify_ns_source_blobs.py:8,21 |
| `certify_fourier_flow.py` | cli | NS-Regularity | scripts/certify_fourier_flow.py:391 | `def main():` | FOUND | wrap | flags lines 393-412 |

### L6 decoder and tape

| exact_name | kind | repo | path:line | signature_or_value | status | reuse_note | note |
|---|---|---|---|---|---|---|---|
| `BITS` | const | NS-Regularity | scripts/verify_n32_vortex_return.py:15 | `BITS = 23` | FOUND | import_as_is | fractional bits of the sensor word |
| `SCALE` | const | NS-Regularity | scripts/verify_n32_vortex_return.py:16 | `SCALE = 1 << BITS` | FOUND | import_as_is | 2^23 |
| `nearest` | fn | NS-Regularity | scripts/verify_n32_vortex_return.py:26 | `def nearest(value):` | FOUND | import_as_is | ⌊(2n+d)/(2d)⌋ — half rounds toward +∞ (lines 27-28) |
| `encode_source` | fn | NS-Regularity | scripts/verify_n32_vortex_return.py:31 | `def encode_source(x):` | FOUND | import_as_is | primary = [x % p], adjacent = x % (M+1) |
| `lift` | fn | NS-Regularity | scripts/verify_n32_vortex_return.py:35 | `def lift(packet):` | FOUND | import_as_is | winding=(a−adjacent) mod (M+1), M↦−1, x=a+M·winding (lines 42-46) |
| `observe` | fn | NS-Regularity | scripts/verify_n32_vortex_return.py:68-71 | `def observe(cert, packet): ⏎ x = lift(packet) ⏎ lo, hi = cert.refined_enclose(Q(x, M)) ⏎ first, last = nearest(SCALE * lo), nearest(SCALE * hi)` | FOUND | import_as_is | QUANTIZATION: word = nearest(2^23 · enclosure endpoint) of the refined enclosure at b=x/M (line 71); both endpoints must give the same word (line 72) |
| `decode` | fn | NS-Regularity | scripts/verify_n32_vortex_return.py:57 | `def decode(cert, word):` | FOUND | import_as_is | DECODER: x = nearest(M·word / (2^23 · gain)) (line 59), then enclosure check (lines 61-64) |
| `linear_gain` | const | NS-Regularity | consolidated/n32-vortex-return/certificate.json:15 | `"linear_gain": "49939711/12884901888",` | FOUND | import_as_is | gain used by decode; 12884901888 = 2^23·1536 |
| `maximum_integer_decoding_error` | const | NS-Regularity | consolidated/n32-vortex-return/certificate.json:28 | `"maximum_integer_decoding_error": "567909253639/1227318337536",` | FOUND | import_as_is | same rational appears in Lean CertifiedWordError (StarRoundTrip.lean:210) |
| `certified_signed_word_range` | const | NS-Regularity | consolidated/n32-vortex-return/certificate.json:29 | `"certified_signed_word_range": [` | FOUND | import_as_is | values on lines 30-31: ±32513 |
| `fixed_width_signed_payload_bits` | const | NS-Regularity | consolidated/n32-vortex-return/certificate.json:33 | `"fixed_width_signed_payload_bits": 16,` | FOUND | import_as_is |  |
| `coarse_collision` | const | NS-Regularity | consolidated/n32-vortex-return/certificate.json:60 | `"coarse_collision": {` | FOUND | evidence_only | COLLISION WITNESS: sources [−30030, −30029] → word −16256 at 22 fractional bits (lines 60-66); computed by verify_n32_vortex_return.py:115-121 |
| `first_collision` | fn | NS-Regularity | scripts/verify_n32_vortex_return.py:119 | `first_collision = {"sources": [coarse_counts[left], x], "word": left}` | FOUND | import_as_is | collision search at BITS−1 |
| `struct.pack` | file_format | NS-Regularity | scripts/verify_n32_vortex_return.py:126 | `tape = struct.pack(f"<{len(words)}h", *words)` | FOUND | import_as_is | TAPE RECORD: little-endian signed int16, ascending x from −M |
| `roundScaled` | def | ns-lean | NSTorus/StarRoundTrip.lean:167 | `def roundScaled (n scale : Int) : Int := (2*n + scale) / (2*scale)` | FOUND | import_as_is | Lean Int `/` (Int.div = ediv; floor for positive divisor) — same rule as Python nearest |
| `wordNumerator` | def | ns-lean | NSTorus/StarRoundTrip.lean:203 | `def wordNumerator (q : Int) : Int := 30030*q*1536` | FOUND | import_as_is | docstring lines 201-202 states gain 49939711/12884901888 |
| `decodeWord` | def | ns-lean | NSTorus/StarRoundTrip.lean:205 | `def decodeWord (q : Int) : Int := roundScaled (wordNumerator q) 49939711` | FOUND | import_as_is | DECODER (Lean): roundScaled(30030·q·1536, 49939711) |
| `CertifiedWordError` | def | ns-lean | NSTorus/StarRoundTrip.lean:209-210 | `def CertifiedWordError (q x : Int) : Prop := ⏎ Within (1227318337536 * (wordNumerator q - 49939711*x)) 0 (567909253639*49939711)` | FOUND | import_as_is |  |
| `decodeSource` | def | ns-lean | NSTorus/StarRoundTrip.lean:33 | `def decodeSource (p s : Int) : Option Int :=` | FOUND | import_as_is | case-split signed lift (lines 34-39) |
| `primary` | def | ns-lean | NSTorus/StarRoundTrip.lean:15 | `def primary (x : Int) : Int := x % 30030` | FOUND | import_as_is |  |
| `sister` | def | ns-lean | NSTorus/StarRoundTrip.lean:17 | `def sister (x : Int) : Int := x % 30031` | FOUND | import_as_is | adjacent modulus 30031 |
| `calibrated_round_trip` | theorem | ns-lean | NSTorus/StarRoundTrip.lean:226 | `theorem calibrated_round_trip {q x : Int} (lo : -30030 ≤ x) (hi : x ≤ 30030)` | FOUND | import_as_is | no sorry in file (checked) |
| `recorded_words` | theorem | ns-lean | NSTorus/StarRoundTrip.lean:238 | `theorem recorded_words :` | FOUND | evidence_only | decide on 5 words, lines 239-240 |
| `signedWord` | def | ns-lean | NSTorus/CheckStarRoundTripTape.lean:10 | `private def signedWord (tape : ByteArray) (i : Nat) : Int :=` | FOUND | import_as_is | 16-bit LE two's complement (lines 11-12) |
| `tape size check` | file_format | ns-lean | NSTorus/CheckStarRoundTripTape.lean:17 | `unless tape.size == 120122 do` | FOUND | import_as_is | 60061 records × 2 bytes |
| `observations` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/tests/n32_cyclic_roundtrip.rs:54 | `fn observations(x: i64) -> ([i64; 6], i64) {` | FOUND | import_as_is | rem_euclid (non-negative) residues |
| `coordinate` | fn | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/tests/n32_cyclic_roundtrip.rs:49 | `fn coordinate(raw_origin: i64) -> Option<i64> {` | FOUND | import_as_is | x = wz[0][0][0]/8 with exactness check |
| `FOUR_SITES` | const | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/tests/n32_cyclic_roundtrip.rs:32 | `const FOUR_SITES: [[usize; 3]; 4] = [[0, 0, 0], [2, 0, 0], [0, 0, 2], [2, 0, 2]];` | FOUND | import_as_is | matches Lean sampleXZ (StarRoundTrip.lean:78) |
| `sampleXZ` | def | ns-lean | NSTorus/StarRoundTrip.lean:77-78 | `def sampleXZ (f : Fin 32 → Fin 32 → Fin 32 → α) : Samples α := ⏎ ⟨f 0 0 0, f 2 0 0, f 0 0 2, f 2 0 2⟩` | FOUND | import_as_is |  |
| `TIME` | const | NS-Regularity | scripts/n32_vortex_certificate.py:15 | `TIME = Q(1, 256)` | FOUND | import_as_is | normalized time 1/256 |
| `certificate` | fn | NS-Regularity | scripts/n32_vortex_certificate.py:205 | `def certificate():` | FOUND | import_as_is | Fraction-only (no float) — import on line 9 |
| `refinement` | fn | NS-Regularity | scripts/n32_vortex_certificate.py:236 | `def refinement():` | FOUND | import_as_is |  |

Rust `pub` items, tests and Python defs/flags outside the rows above: 12150 rows in inventory.json (`layer: "auto"`).

## Step 4 — GAPS

| repo | path:line | token | enclosing declaration | note |
|---|---|---|---|---|
| ns-lean | NSTorus/Compactness.lean:36 | sorry | `weakCompactness` |  |
| ns-lean | NSTorus/Compactness.lean:60 | sorry | `strongCompactnessAubinLions` |  |
| ns-lean | NSTorus/Compactness.lean:80 | sorry | `nonlinearPassageToLimit` |  |
| ns-lean | NSTorus/Compactness.lean:110 | sorry | `continuumBridge` |  |
| ns-lean | NSTorus/DKAM.lean:87 | sorry | `windingEnergyBound` |  |
| ns-lean | NSTorus/DKAM.lean:111 | sorry | `discreteRegularityFromSubcriticality` |  |
| ns-lean | NSTorus/Lemmas.lean:33 | sorry | `exactEnergyIdentity` |  |
| ns-lean | NSTorus/Lemmas.lean:60 | sorry | `uniformL2H1Bounds` |  |
| ns-lean | NSTorus/Lemmas.lean:84 | sorry | `timeDerivativeBound` |  |
| NS-Regularity | consolidated/formal/ns_lean/NSTorus/Compactness.lean:36 | sorry | `weakCompactness` |  |
| NS-Regularity | consolidated/formal/ns_lean/NSTorus/Compactness.lean:60 | sorry | `strongCompactnessAubinLions` |  |
| NS-Regularity | consolidated/formal/ns_lean/NSTorus/Compactness.lean:80 | sorry | `nonlinearPassageToLimit` |  |
| NS-Regularity | consolidated/formal/ns_lean/NSTorus/Compactness.lean:110 | sorry | `continuumBridge` |  |
| NS-Regularity | consolidated/formal/ns_lean/NSTorus/DKAM.lean:87 | sorry | `windingEnergyBound` |  |
| NS-Regularity | consolidated/formal/ns_lean/NSTorus/DKAM.lean:111 | sorry | `discreteRegularityFromSubcriticality` |  |
| NS-Regularity | consolidated/formal/ns_lean/NSTorus/Lemmas.lean:33 | sorry | `exactEnergyIdentity` |  |
| NS-Regularity | consolidated/formal/ns_lean/NSTorus/Lemmas.lean:60 | sorry | `uniformL2H1Bounds` |  |
| NS-Regularity | consolidated/formal/ns_lean/NSTorus/Lemmas.lean:84 | sorry | `timeDerivativeBound` |  |
| NS-Regularity | lean/NSRegularity/DKAM/Stretching.lean:41 | sorry | `contraction_bound` | source docstring (lines 33-38) flags the first conjunct as 720 ≤ 90 (false) |
| NS-Regularity | lean/NSRegularity/HSquared.lean:41 | sorry | `sobolev_embedding` |  |
| NS-Regularity | lean/NSRegularity/HSquared.lean:52 | sorry | `h2_seminorm_per_component` |  |
| NS-Regularity | lean/NSRegularity/ThreeStream.lean:53 | sorry | `ultrametric_nonexpansion` | source docstring (lines 44-49) flags the hypothesis shape as wrong |
| NS-Regularity | lean/NSRegularity/ThreeStream.lean:68 | sorry | `ultrametric_nonexpansion_intended` |  |
| NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QMNF_Remediated.lean:338 | sorry | `t_infinite_dkam_ns` |  |
| NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/QmnfNS_Extended.lean:282 | sorry | `valid_ns_extension_has_rho_ge_3` |  |
| NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:75 | sorry | `ramanujan_prime_agrees` |  |
| NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:159 | sorry | `lemma_R3_general` |  |
| NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:179 | sorry | `lemma_R3` |  |
| NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:405 | sorry | `PSPI_functor_laws` |  |
| NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:410 | sorry | `PSPI_functor_laws` |  |
| NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:418 | sorry | `twin_prime_entropy_equivalence` |  |
| NS-3D-solver_n32-ntt6 | arena/qmnf_unified/lean/RamanujanHydra_v2_1_2.lean:420 | sorry | `twin_prime_entropy_equivalence` |  |

Gap ID tags (comments/docstrings) in ns-lean:

| gap_id | path:line | text |
|---|---|---|
| D-016 | NSTorus.lean:17 | `D-016: full discrete regularity induction` |
| D-016 | NSTorus/DKAM.lean:95 | `## D-016: Subcriticality → Discrete Regularity` |
| D-016 | NSTorus/DKAM.lean:102 | `[GAP D-016]: Requires connecting dkam_subcriticality to L1 energy identity,` |
| D-024 | NSTorus.lean:14 | `D-024: uniform bound transfer to continuum` |
| D-024 | NSTorus/Compactness.lean:101 | `• D-024: Continuum limit bridge (uniform bound transfer) — OPEN` |
| D-024 | NSTorus/Compactness.lean:115 | `-- [GAP D-024]: OPEN — uniform bound transfer to continuum` |
| D-026 | NSTorus.lean:15 | `D-026: ω_crt = ω_phys identification` |
| D-026 | NSTorus/Compactness.lean:102 | `• D-026: ω_crt = ω_phys (CRT vorticity = physical vorticity) — OPEN` |
| D-026 | NSTorus/Compactness.lean:116 | `-- [GAP D-026]: OPEN — ω_crt = ω_phys identification` |
| D-030-A | NSTorus.lean:16 | `D-030-A/B: curl definition and discrete Cauchy-Schwarz` |
| D-030-A | NSTorus/DKAM.lean:76 | `[GAP D-030-A]: omega = curl(u_init) on CRT torus needs formal def.` |
| D-030-B | NSTorus/DKAM.lean:77 | `[GAP D-030-B]: Discrete Cauchy-Schwarz: \|ω(j)\| ≤ ‖ω‖₂ ≤ √E(0).` |

## Step 5 — DISCREPANCIES

**X1 — NTT prime set bound to identifier NTT_PRIMES (and companions NTT_ROOTS, I_MOD, N_INV_3D, NTT_MODULUS)**

- NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d.rs:66` — `pub const NTT_PRIMES: [u64; 4] = [73, 89, 97, 113];`
- NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:16` — `pub const NTT_PRIMES: [u64; 4] = [769, 929, 1153, 1217];`
- NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n16.rs:13` — `pub const NTT_PRIMES: [u64; 4] = [577, 593, 641, 673];`
- NS-3D-solver_n32-ntt6 `arena/crates/qcid_ns_bridge/src/h2_closure.rs:293` — `const PRIMES: [u64; 4] = [17, 19, 23, 29];`
- detail: same identifier, different values per module (N=8, N=16, N=32); a fourth set under a different identifier in qcid h2_closure

**X2 — 4-prime NTT modulus value**

- NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:20` — `pub const NTT_MODULUS: u64 = 1_002_448_197_601;`
- NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/cram_div.rs:87` — `pub const M_NTT: u128 = 769 * 929 * 1153 * 1217; // 1_002_568_584_801`
- NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/cram_div.rs:92` — `pub const M_NTT_HALF: u128 = M_NTT / 2; // 501_284_292_400`
- detail: the cram_div.rs comment states 1_002_568_584_801; the product 769·929·1153·1217 recomputed here is 1_002_448_197_601. The expression itself evaluates to the latter; the M_NTT_HALF comment (line 92) halves the commented value

**X3 — discrete_stretching difference widening**

- NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:365` — `raw += w.wx[i][j][k] as i128 * (ul[ip][j][k] - ul[im][j][k]) as i128;`
- NS-Regularity `NS_REGULARITY_COMPLETE (1)/crates/ns_v5/src/ns3d_n32.rs:363` — `raw += w.wx[i][j][k] as i128 * ((ul[ip][j][k] as i128) - (ul[im][j][k] as i128));`
- detail: R3 subtracts in i64 then casts; the R2 copy casts each operand to i128 before subtracting (overflow behaviour differs)

**X4 — Lean toolchain / Mathlib pin**

- ns-lean `lean-toolchain:1` — `leanprover/lean4:v4.14.0`
- NS-Regularity `lean/lean-toolchain:1` — `leanprover/lean4:v4.31.0-rc1`
- ns-lean `lakefile.toml:8` — `rev = "v4.14.0"`
- NS-Regularity `lean/lake-manifest.json:11` — `"inputRev": "master",`
- detail: ns-lean pins v4.14.0 (Mathlib rev v4.14.0, lakefile.toml:8); NS-Regularity/lean pins v4.31.0-rc1 with Mathlib unpinned in lakefile (lean/lakefile.toml:5-7)

**X5 — ns-lean root module contents vs the copy in NS-Regularity**

- ns-lean `NSTorus.lean:25` — `import NSTorus.StarRoundTrip`
- NS-Regularity `consolidated/formal/ns_lean/NSTorus.lean:23` — `import NSTorus.DKAM`
- detail: the R2 copy (pinned SHA) has no StarRoundTrip import and no StarRoundTrip.lean / CheckStarRoundTripTape.lean files; other five .lean files are byte-identical

**X6 — advection operator and Biot–Savart used inside ns_step**

- NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d.rs:712` — `let adv = discrete_advection(&u, wl);`
- NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:400` — `let adv = discrete_advection_skew(&u, wl);`
- NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d.rs:708` — `let u  = biot_savart_n8(w);`
- NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:397` — `let u = biot_savart(w);`
- detail: N=8 step calls discrete_advection with biot_savart_n8; N=32 step calls discrete_advection_skew with biot_savart

**X7 — Biot–Savart reconstruction width**

- ns-lean `NSTorus/Axioms.lean:36-37` — `/-- **A4 (Exact Biot-Savart).** Two-prime NTT + CRT recovers ⏎ (G_raw ★ ω)[j] exactly as i128; max error = 0. -/`
- NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:190` — `pub fn garner4(r: [u64; 4]) -> i64 {`
- NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32_ntt6.rs:222` — `pub fn garner6_centered_i128(r: [u64; 6]) -> i128 {`
- detail: Lean docstring: two-prime NTT + CRT, exact as i128. Rust N32: four-prime garner4 → i64 then `/ n6`; six-prime garner6_centered_i128 → i128 exists separately

**X8 — discrete Laplacian / diffusion stencil dimension**

- ns-lean `NSTorus/Axioms.lean:47-49` — `f j * (f ⟨(j.val + 1) % N, Nat.mod_lt _ (Nat.pos_of_ne_zero (NeZero.ne N))⟩ ⏎ - 2 * f j ⏎ + f ⟨(j.val + N - 1) % N, Nat.mod_lt _ (Nat.pos_of_ne_zero (NeZero.ne N))⟩))`
- NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:306` — `- 6 * f[i][j][k] as i128;`
- detail: Lean A5 states non-positivity for a 1-D 3-point stencil over Fin N; Rust discrete_laplacian is the 3-D 7-point stencil

**X9 — energy functional used for the D-030 bound E(0)**

- ns-lean `NSTorus/DKAM.lean:86` — `(p - 1) + isqrt (discreteEnergy N u_init).toNat := by`
- NS-Regularity `NS_REGULARITY_COMPLETE (1)/crates/ns_v5/src/ns3d_n32.rs:558` — `let e0 = l2_sq(&w0);`
- NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:287` — `pub fn l2_sq(w: &Vort3D) -> i128 {`
- detail: Lean bound uses discreteEnergy of a velocity field (Σ|u|², Definitions.lean:43-48); the R2 Rust D-030 test feeds l2_sq of the vorticity field

**X10 — signed source lift formula**

- NS-Regularity `scripts/verify_n32_vortex_return.py:43-46` — `winding = (a - adjacent) % (M + 1) ⏎ if winding == M: ⏎ winding = -1 ⏎ x = a + M * winding`
- ns-lean `NSTorus/StarRoundTrip.lean:35-38` — `if s = p then some p ⏎ else if s = p+1 then some (p-30030) ⏎ else if p = 0 ∧ s = 30030 then some 30030 ⏎ else none`
- detail: Python computes a winding from (a − adjacent) mod (M+1); Lean case-splits on s = p, s = p+1, (p = 0 ∧ s = 30030). Agreement on [−M, M] is asserted by Python replay (line 102) and proved by Lean decodeSource_correct (line 41); outside the window Python raises, Lean returns none

**X11 — ns_v5 module set**

- NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/lib.rs:695` — `pub mod ns3d_n32_crt_v4;  // u128 substrate solver with widened 2^63 / 5^25 lanes`
- NS-Regularity `NS_REGULARITY_COMPLETE (1)/crates/ns_v5/src/lib.rs:691` — `pub mod ns3d_d030;`
- detail: R2 copy declares ns3d_d030; R3 lib.rs (pinned) has no ns3d_d030 module

**X12 — decoder enclosure check**

- NS-Regularity `scripts/verify_n32_vortex_return.py:64` — `require(first <= word <= last, "word outside the certified observation enclosure")`
- ns-lean `NSTorus/StarRoundTrip.lean:205` — `def decodeWord (q : Int) : Int := roundScaled (wordNumerator q) 49939711`
- detail: Python decode rejects a word outside the certified enclosure; Lean decodeWord is the bare rounding rule, the margin is checked separately by CertifiedWordError in CheckStarRoundTripTape.lean:22

**COPY DRIFT — same file name, different bytes**

| file | repo | path | sha1 | lines |
|---|---|---|---|---|
| ns3d_n32.rs | NS-Regularity | NS_REGULARITY_COMPLETE (1)/crates/ns_v5/src/ns3d_n32.rs | `e8cfbbd71a70` | 996 |
| ns3d_n32.rs | NS-Regularity | fp2_nttns/ns3d_n32.rs | `0b6a518ca1b7` | 1299 |
| ns3d_n32.rs | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n32.rs | `d3e6bf857de8` | 962 |
| ns3d_n32.rs | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/crates/ns_v5/src/ns3d_n32.rs | `da227a55e440` | 848 |
| ns3d.rs | NS-Regularity | NS_REGULARITY_COMPLETE (1)/crates/ns_v5/src/ns3d.rs | `75d76cbb92f1` | 1336 |
| ns3d.rs | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d.rs | `debcb9b8b868` | 1326 |
| ns3d.rs | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/crates/ns_v5/src/ns3d.rs | `debcb9b8b868` | 1326 |
| ns3d_n16.rs | NS-Regularity | NS_REGULARITY_COMPLETE (1)/crates/ns_v5/src/ns3d_n16.rs | `16cdc095414c` | 621 |
| ns3d_n16.rs | NS-3D-solver_n32-ntt6 | arena/crates/ns_v5/src/ns3d_n16.rs | `50f2e9cfcd30` | 590 |
| ns3d_n16.rs | NS-3D-solver_n32-ntt6 | arena/qmnf_unified/crates/ns_v5/src/ns3d_n16.rs | `e9c31c7ee57e` | 582 |

## Step 6 — CORRECTIONS

| claim | status | citations | note |
|---|---|---|---|
| a function named `garner4` performing 4-prime CRT reconstruction to signed i64 | FOUND | NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:190-191`: `pub fn garner4(r: [u64; 4]) -> i64 { ⏎ let (p0, p1, p2, p3) = (NTT_PRIMES[0], NTT_PRIMES[1], NTT_PRIMES[2], NTT_PRIMES[3]);`<br>NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:204`: `if x_unsigned <= half_m { x_unsigned as i64 } else { (x_unsigned as i128 - NTT_MODULUS as i128) as i64 }` | signature takes [u64; 4] returns i64; centred at ⌊M/2⌋. Same name with other prime sets: ns3d.rs:335, ns3d_n16.rs:190; private fn in qcid_ns_bridge/src/h2_closure.rs:343 |
| `NTT_PRIMES = [769, 929, 1153, 1217]` | FOUND | NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:16`: `pub const NTT_PRIMES: [u64; 4] = [769, 929, 1153, 1217];` | value matches; arithmetic re-checked. The same identifier holds different values in ns3d.rs (N=8) and ns3d_n16.rs (N=16): DISCREPANCY X1 |
| `NTT_ROOTS = [251, 701, 286, 540]` | FOUND | NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:17`: `pub const NTT_ROOTS: [u64; 4] = [251, 701, 286, 540]; // primitive 32nd roots` | value matches; arithmetic re-checked. The same identifier holds different values in ns3d.rs (N=8) and ns3d_n16.rs (N=16): DISCREPANCY X1 |
| `I_MOD = [707, 605, 140, 78]` | FOUND | NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:18`: `pub const I_MOD: [u64; 4] = [707, 605, 140, 78]; // sqrt(-1) mod p` | value matches; arithmetic re-checked. The same identifier holds different values in ns3d.rs (N=8) and ns3d_n16.rs (N=16): DISCREPANCY X1 |
| `N_INV_3D = [18, 694, 617, 1110]` | FOUND | NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:19`: `pub const N_INV_3D: [u64; 4] = [18, 694, 617, 1110]; // 32^{-3} mod p` | value matches; arithmetic re-checked. The same identifier holds different values in ns3d.rs (N=8) and ns3d_n16.rs (N=16): DISCREPANCY X1 |
| `NTT_MODULUS = 1_002_448_197_601` | FOUND | NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:20`: `pub const NTT_MODULUS: u64 = 1_002_448_197_601;` | value matches; arithmetic re-checked. The same identifier holds different values in ns3d.rs (N=8) and ns3d_n16.rs (N=16): DISCREPANCY X1 |
| `G_C01=749, G_C012=839, G_C0123=720` | FOUND | NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:23-25`: `const G_C01: u64 = 749;   // 769^{-1} mod 929 ⏎ const G_C012: u64 = 839;  // (769*929)^{-1} mod 1153 ⏎ const G_C0123: u64 = 720; // (769*929*1153)^{-1` | private consts (no `pub`); values re-checked as modular inverses |
| `NS_SCALE = 10000` | FOUND | NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:13`: `pub const NS_SCALE: i64 = 10000;`<br>NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d.rs:51`: `pub const NS_SCALE: i64 = 10_000;` | i64; spelled 10_000 in ns3d.rs |
| file `arena/crates/ns_v5/src/ns3d_n32.rs` | FOUND | NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:1`: `//! N=32 exact-integer Navier-Stokes solver.` | present in NS-3D-solver_n32-ntt6 (962 lines). Absent at that path in NS-Regularity and ns-lean (git ls-files); differing copies listed under COPY DRIFT |
| types `Field3D`, `Vort3D`, `Vel3D` with the stated shapes | FOUND | NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:57`: `pub type Field3D = [[[i64; N]; N]; N];`<br>NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:62`: `pub struct Vort3D { pub wx: Field3D, pub wy: Field3D, pub wz: Field3D }`<br>NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:63`: `pub struct Vel3D { pub ux: Field3D, pub uy: Field3D, pub uz: Field3D }`<br>NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:11`: `pub const N: usize = 32;` | names FOUND. The brief as received does not list the claimed shapes, so only the source shapes can be reported: Field3D = [[[i64; N]; N]; N] with N = 32; Vort3D {wx,wy,wz: Field3D}; Vel3D {ux,uy,uz: Field3D}. Shape comparison: INSUFFICIENT_EVIDENCE |
| fn `ntt3d` | FOUND | NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:136`: `pub fn ntt3d(f: &Field3D, p_idx: usize) -> Box<[[[u64; N]; N]; N]> {` | N32 signature quoted |
| fn `intt3d` | FOUND | NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:163`: `pub fn intt3d(fhat: &[[[u64; N]; N]; N], p_idx: usize) -> Box<[[[u64; N]; N]; N]> {` | N32 signature quoted |
| fn `intt1d_unnorm` | FOUND | NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:114`: `pub fn intt1d_unnorm(fhat: &[u64; N], p_idx: usize) -> [u64; N] {` | N32 signature quoted |
| fn `biot_savart` | FOUND | NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:213`: `pub fn biot_savart(w: &Vort3D) -> Vel3D {` | N32 signature quoted. In ns3d.rs (N=8) the Biot–Savart fn is named biot_savart_n8 (line 509); no `biot_savart` in ns3d.rs |
| fn `discrete_laplacian` | FOUND | NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:297`: `pub fn discrete_laplacian(f: &Field3D) -> Field3D {` | N32 signature quoted |
| fn `Vort3D::taylor_green` | FOUND | NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:68`: `pub fn taylor_green(amplitude: i64) -> Self {` | N32 signature quoted (inside `impl Vort3D` at line 65) |
| fn `Vort3D::abc_flow` | FOUND | NS-3D-solver_n32-ntt6 `arena/crates/ns_v5/src/ns3d_n32.rs:82`: `pub fn abc_flow(amplitude: i64) -> Self {` | N32 signature quoted (inside `impl Vort3D` at line 65) |
| Lean axiom `A1_integerPrimacy` | FOUND | ns-lean `NSTorus/Axioms.lean:22`: `axiom A1_integerPrimacy : True` | identifier exists in namespace NSTorus; Lean states `True` by design (ns-lean CLAUDE.md:34: placeholder; content carried by name+docstring, verified outside the file). Content: Int-typed DiscreteVelocityField (ns-lean NSTorus/Definitions.lean:20-21); N32 hot path float-free (NS-3D-solver_n32-ntt6 ns3d_n32.rs: every f64 at line ≥537, inside mod tests starting line 422); certificate is Fraction-only (NS-Regularity scripts/n32_vortex_certificate.py:9). Tension: skew-advection writes back through clamp(i64::MIN, i64::MAX) (ns3d_n32.rs:336), which saturates silently on overflow |
| Lean axiom `A2_crtUniqueness` | FOUND | ns-lean `NSTorus/Axioms.lean:26`: `axiom A2_crtUniqueness : True` | identifier exists in namespace NSTorus; Lean states `True` by design (ns-lean CLAUDE.md:34: placeholder; content carried by name+docstring, verified outside the file). Content: proved for the Safe Basis S6 as Theory-of-the-One adapters/MockThetaAnalytic/SafeBasisCRT.lean:31 unique_address (built 2026-12-09, axioms propext/Classical.choice/Quot.sound); ns-lean StarRoundTrip.lean:23 primaryCRT_correct. Tension: the docstring's basis is the NTT prime set [769,929,1153,1217] (ns3d_n32.rs:16), for which no CRT-uniqueness theorem was found; it is exercised by Rust garner4 (ns3d_n32.rs:190) and tests |
| Lean axiom `A3_skewAdvectionNeutral` | FOUND | ns-lean `NSTorus/Axioms.lean:31-34`: `axiom A3_skewAdvectionNeutral ⏎ (omega : Fin N → Fin N → Fin N → ℤ × ℤ × ℤ) ⏎ (hdivFree : True) :  -- divergence-free hypothesis ⏎ (∑ j₁ : Fin N, ∑ j₂` | identifier exists in namespace NSTorus; Lean states a sum of zeros (hdivFree : True) by design (ns-lean CLAUDE.md:34: placeholder; content carried by name+docstring, verified outside the file). Content: NS-Regularity lean/NSRegularity/ZCheck113.lean:18 zcheck_113 : residual u ω = 0 (no divergence-free hypothesis needed); Rust ZCheck #113 tests assert_eq!(residual, 0) (ns3d_adversarial.rs:84-139). Tension: the Rust rounded operator's division remainders can leave work (ns3d_n32.rs:341-342) |
| Lean axiom `A4_exactBiotSavart` | FOUND | ns-lean `NSTorus/Axioms.lean:38-40`: `axiom A4_exactBiotSavart ⏎ (omega : Fin N → Fin N → Fin N → ℤ × ℤ × ℤ) : ⏎ ∃ (u : Fin N → Fin N → Fin N → ℤ × ℤ × ℤ), True` | identifier exists in namespace NSTorus; Lean states ∃ u, True, a statement skeleton by design (ns-lean CLAUDE.md:48). Content: NS-Regularity carries Biot–Savart as ledgered axioms (lean/NSRegularity/NS/BiotSavart.lean:84,101,112; BiotSavartBound.lean:230; lean/AXIOM_LEDGER.md) — assumed there, not proved; exactness exercised in Rust biot_savart (ns3d_n32.rs:213) via garner4 then `/ n6` truncation (lines 269-271). Tensions: docstring says two-prime → i128, code is four-prime → i64 (DISCREPANCY X7); Garner runs inside ns_step (ns3d_n32.rs:396-397), which the repo frames as the velocity boundary (ns3d_n32_crt.rs:333) |
| Lean axiom `A5_discreteDiffusionNonpos` | FOUND | ns-lean `NSTorus/Axioms.lean:44`: `axiom A5_discreteDiffusionNonpos` | identifier exists in namespace NSTorus; 1D 3-point stencil stated in full (an axiom here). The 3D identity Σ f·Δf = −gradSqForward is proved as NS-Regularity lean/NSRegularity/HSquared/SBP.lean:231 sbp_quadratic |
| Lean axiom `A6_vorticityStretching3D` | FOUND | ns-lean `NSTorus/Axioms.lean:54`: `axiom A6_vorticityStretching3D : True` | identifier exists in namespace NSTorus; Lean states `True` by design (ns-lean CLAUDE.md:34: placeholder; content carried by name+docstring, verified outside the file). Content: NS-Regularity consolidated/n32-vortex-return/whitepaper.tex:86-90 (∂t of the four-site functional at t=0 equals b; only stretching contributes) with its Fraction certificate; StretchingBound.lean:115 bounds stretching above. Tension: Rust stretching_nonzero_abc_n32 (ns3d_n32.rs:508) prints but asserts nothing |
| Lean def `DiscreteVelocityField` | FOUND | ns-lean `NSTorus/Definitions.lean:20`: `def DiscreteVelocityField (N : ℕ) :=` | identifier exists in namespace NSTorus |
| Lean def `liftingOperator` | UNCLEAR | ns-lean `NSTorus/Definitions.lean:30`: `noncomputable def liftingOperator` | the docstring (line 29) says the map uses sorry, but the body has none. The tuple on line 36 has no enclosing parentheses. The same syntax, reproduced in isolation on Lean 4.14.0, fails with `unexpected token ','; expected command`, and the parenthesized control passes. The file itself was not compiled: it needs Mathlib at v4.14.0 |
| Lean def `discreteEnergy` | FOUND | ns-lean `NSTorus/Definitions.lean:43`: `def discreteEnergy (u : DiscreteVelocityField N) : ℤ :=` | ½ factor dropped (comment line 48) |
| Lean def `discreteDissipation` | UNCLEAR | ns-lean `NSTorus/Definitions.lean:55`: `def discreteDissipation (u : DiscreteVelocityField N) : ℤ :=` | the docstring sums over the directions d, but the body differences only along j₁ (lines 58-60). A 3-axis form exists in NS-Regularity: lean/NSRegularity/HSquared/SBP.lean:218 gradSqForward |
| Lean def `CurveOfInfiniteDescent` | FOUND | ns-lean `NSTorus/Definitions.lean:69`: `structure CurveOfInfiniteDescent (nu : ℝ) (T : ℝ) where` | the field energyMonotone concludes True: a statement skeleton by convention (ns-lean CLAUDE.md:48), with the open gap [GAP D5-a] at line 74 |
| Lean gap ID D-016 | FOUND | ns-lean `NSTorus.lean:17`: `D-016: full discrete regularity induction`<br>ns-lean `NSTorus/DKAM.lean:95`: `## D-016: Subcriticality → Discrete Regularity`<br>ns-lean `NSTorus/DKAM.lean:102`: `[GAP D-016]: Requires connecting dkam_subcriticality to L1 energy identity,` | present only as comment/docstring tags, not as Lean identifiers |
| Lean gap ID D-024 | FOUND | ns-lean `NSTorus.lean:14`: `D-024: uniform bound transfer to continuum`<br>ns-lean `NSTorus/Compactness.lean:101`: `• D-024: Continuum limit bridge (uniform bound transfer) — OPEN`<br>ns-lean `NSTorus/Compactness.lean:115`: `-- [GAP D-024]: OPEN — uniform bound transfer to continuum` | present only as comment/docstring tags, not as Lean identifiers |
| Lean gap ID D-026 | FOUND | ns-lean `NSTorus.lean:15`: `D-026: ω_crt = ω_phys identification`<br>ns-lean `NSTorus/Compactness.lean:102`: `• D-026: ω_crt = ω_phys (CRT vorticity = physical vorticity) — OPEN`<br>ns-lean `NSTorus/Compactness.lean:116`: `-- [GAP D-026]: OPEN — ω_crt = ω_phys identification` | present only as comment/docstring tags, not as Lean identifiers |
| Lean gap ID D-030-A | FOUND | ns-lean `NSTorus.lean:16`: `D-030-A/B: curl definition and discrete Cauchy-Schwarz`<br>ns-lean `NSTorus/DKAM.lean:76`: `[GAP D-030-A]: omega = curl(u_init) on CRT torus needs formal def.` | present only as comment/docstring tags, not as Lean identifiers |
| Lean gap ID D-030-B | FOUND | ns-lean `NSTorus/DKAM.lean:77`: `[GAP D-030-B]: Discrete Cauchy-Schwarz: \|ω(j)\| ≤ ‖ω‖₂ ≤ √E(0).` | present only as comment/docstring tags, not as Lean identifiers |
| certificate script `scripts/certify_fourier_flow.py` with flags `--amplitude --step --max-steps --output --verify` | FOUND | NS-Regularity `scripts/certify_fourier_flow.py:393`: `parser.add_argument("--amplitude", type=Q, default=Q(1, 33))`<br>NS-Regularity `scripts/certify_fourier_flow.py:398`: `parser.add_argument("--step", type=Q, default=Q(1, 2048))`<br>NS-Regularity `scripts/certify_fourier_flow.py:399`: `parser.add_argument("--max-steps", type=int, default=128)`<br>NS-Regularity `scripts/certify_fourier_flow.py:411`: `parser.add_argument("--output", type=Path)`<br>NS-Regularity `scripts/certify_fourier_flow.py:412`: `parser.add_argument("--verify", type=Path)` | in NS-Regularity. Additional flags not in the claim: --viscosity, --initial, --initial-error, --degree, --cutoff, --bits, --heat-decay (lines 394-410) |
| file `consolidated/CLAIM_AUDIT.md` | FOUND | NS-Regularity `consolidated/CLAIM_AUDIT.md:1`: `# NS proof claim audit and dependency boundaries` | in NS-Regularity (46 lines) |
| file `consolidated/VALIDATION_COMMANDS.md` | FOUND | NS-Regularity `consolidated/VALIDATION_COMMANDS.md:1`: `# Reproducibility checklist and commands` | in NS-Regularity (50 lines) |
| pin: NS-Regularity#24 is an open draft PR | UNCLEAR | NS-Regularity `git: origin/main 551e62c1d46c569bdea8f395a80389b3fcabb442`: `551e62c1d46c569bdea8f395a80389b3fcabb442 Merge pull request #24 from Skyelabz210/codex/n32-positive-time-vortex-return` | PR head 2c66a82e6165dc8abb413e0fda29a69f7a665140 is an ancestor of origin/main; merge commit message quoted. Draft/open flags for all three PRs not readable: GitHub REST API returned 403 for these repos in this session (INSUFFICIENT_EVIDENCE for draft state) |

