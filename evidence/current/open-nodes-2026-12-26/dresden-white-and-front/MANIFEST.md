# whiteFront: manifest (26 December 2026)

One line per deliverable: path (under `/home/claude/results/whiteFront/`), kind (source | data | log | report), size in bytes, what it is. Every file is under 2 MB. Files under `hold/` are birth-derived and are named here on purpose; nothing else in the folder holds a birth value.

## Reports

- `REPORT.md` — report, 50,325 B — results first, printed output behind every number, setup of the contract runs, friction as tests, my choices with undo, BLOCKED list. No birth value in it.
- `PREREG.md` — report, 18,227 B — pass and fail of every node written before its run, plus the amendments recorded after the first runs (labelled as such).
- `MANIFEST.md` — report, this file.

## Follow-the-front nodes

- `wf_f1_lifts67.py` — source — WF-F1: all 37 candidates at lifts 1 to 7 of the lock on lane 37 (5,395 B).
- `wf_f1_lifts67_log.txt` — log — printed output of the rerun (3,181 B).
- `wf_f1_lifts67.json` — data — per-lift records (key `front`), winding digits, gate (2,052 B).
- `wf_f6_sigma_step.py` — source — WF-F6: the step 21 from sigma readings on lane 37 (9,433 B).
- `wf_f6_sigma_step_log.txt` — log — printed output (1,462 B).
- `wf_f6_sigma_step.json` — data — sigma-route and Bernoulli-route readings at lifts 1 and 2, pivots mod 37, gate (528 B).
- `wf_t1_star_tower.py` — source — WF-T1: star tower, pair reads on the contract, tray 1333, atlas lanes (12,774 B).
- `wf_t1_star_tower_log.txt` — log — printed output, including the contract setup and the four controls (10,010 B).
- `wf_t1_star_tower.json` — data — sections A to D of the log as data, controls, verdict (5,199 B).
- `wf_t1b_irregular_index.py` — source — WF-T1b: irregular index of 253,651 by exact series inversion (3,111 B).
- `wf_t1b_irregular_index_log.txt` — log — printed output (1,012 B).
- `wf_t1b_irregular_index.json` — data — controls and the results for 253,651 and 86,197 (63 B).

## White report nodes

- `wf_t2_orderings.py` — source — WF-T2: all 5,040 and 120 orderings (4,480 B).
- `wf_t2_orderings_log.txt` — log — printed output, both tails, three statistics, calibration (2,656 B).
- `wf_t2_orderings.json` — data — counts and distributions for the digits and the readings at 0, calibration (1,459 B).
- `wf_t3_lock_tables.py` — source — WF-T3: lock-lane tables against 10,000 relabelings on the contract (7,401 B).
- `wf_t3_lock_tables_log.txt` — log — printed output, setup and controls first (11,789 B).
- `wf_t3_lock_tables.json` — data — D values, relabeling counts, verdicts per pair (11,434 B).
- `wf_t456_natal.py` — source — WF-T4, T5, T6 on the contract; reads its inputs by path from `hold/`, prints counts and chart-independent constants only (9,870 B).
- `hold/natal_inputs.json` — data, birth-derived (HOLD) — 632 B — the stored cusp cells and body places the code reads.
- `hold/wf_t456_natal_detail.json` — data, birth-derived (HOLD) — 3,263 B — per-pair and per-cusp detail of the natal run.
- `hold/wf_t456_natal_log.txt` — log, from a birth-derived run (HOLD) — 4,004 B — printed output of the natal run (counts and booleans; kept under `hold/` with its inputs).
- `wf_t7_controls.py` — source — WF-T7: chance controls for H3, H6, H8, H11 (5,122 B).
- `wf_t7_controls_log.txt` — log — printed output (1,626 B).

## Dresden measurements

- `wf_measure.py` — source — the measuring transform TONE5_v1 rebuilt with every threshold a parameter (3,593 B).
- `wf_d1_family.py` — source — WF-D1: reproduction check against the earlier ledger and the one-at-a-time family, H1 to H11 (11,634 B).
- `wf_d1_family_log.txt` — log — printed output, 52 points and the stability summary (10,828 B).
- `wf_d1_family.csv` — data — one row per family point with pass flags and counts (10,865 B).
- `wf_d2_slub.py` — source — WF-D2: the second-imaging gate on the 78 SLUB pages (14,072 B).
- `wf_d2_slub_log.txt` — log — printed output, gate, thresholds, controls (5,030 B).
- `wf_d2_slub_pages.csv` — data — per page: side letters, white centres, white pixels in both imagings, closest facsimile page (4,756 B).
- `wf_d2_slub_sources.tsv` — data — the 78 SLUB URLs with sha256, bytes, size, colour profile (20,171 B).
- `wf_d2b_why.py` — source — WF-D2b: the line case and the ink calibration (5,686 B).
- `wf_d2b_why_log.txt` — log — printed output (1,909 B).
- `wf_d3_edges.py` — source — WF-D3 first step: three leaf-edge rules on the 41 long-run pages, and the evidence copies (7,101 B).
- `wf_d3_edges_log.txt` — log — printed output, status BLOCKED before the split (1,962 B).
- `wf_d3_edges.csv` — data — per page and rule, the gap runs found (1,688 B).

## Evidence (source images, byte-identical copies, no crop, nothing drawn on them; sidecar `.json` beside each with source, sha256 and size)

- `evidence/wdl_pdf032_p-037.jpg` — source image — 285,194 B — facsimile (WDL 11621 PDF) page 32, sha256 `268a1e0a5c7d075b804bb115083bb89255eba210abecd942aa6a91cd2daaa7f5`.
- `evidence/wdl_pdf032_p-037.jpg.json` — data — 611 B — its sidecar.
- `evidence/wdl_pdf056_p-061.jpg` — source image — 277,996 B — facsimile page 56.
- `evidence/wdl_pdf056_p-061.jpg.json` — data — 611 B — its sidecar.
- `evidence/slub_032.jpg` — source image — 441,093 B — SLUB canvas 32 (same photograph as facsimile page 32, different framing and colour rendering).
- `evidence/slub_032.jpg.json` — data — 750 B — its sidecar (URL, sha256).

Scratch (not deliverables, outside this folder): `/home/claude/agents/whiteFront/` holds the extracted WDL page images, the 78 SLUB downloads, the OEIS b-file (`oeis/b000928.txt`, sha256 `a784507d53314aacdd4b3f17d2088e456d791c94a0894bc28ba4bc15f8b3dbf8`) and the page map.
