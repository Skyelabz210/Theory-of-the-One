# natalEngine — MANIFEST

Agent `natalEngine`; nodes N1, N2, N3, N4, N5, N8, N10, N12 of the natal run. Sizes are bytes as listed by the cell "list of every deliverable file with its size in bytes". Every file is under 2 MB.
The folder `hold/` carries the chart's birth data or numbers derived from it (instant, lap, address, cusps). **It is not to be pushed.** Everything outside `hold/` contains no birth value: the public logs are on the synthetic charts in `synthetic_charts.json`, and the code loads the chart from `hold/birth_input.json` only when asked for the chart.
Kinds: source, data, log, report.

## Outside hold/ (public)

| file | kind | size | what it is |
|---|---|---|---|
| `REPORT.md` | report | about 40 kB | results first, scaling tables, setup report, Claude's choices with undo, friction as tests, the eight test nodes with statuses; no birth values |
| `MANIFEST.md` | report | this file | the list |
| `natal_lib.py` | source | 30,248 | contract loader (AGENTS.md run as written), the model as exact integers, the engine `E`, judge / hint / engine kernels, series and rational providers, clock layer |
| `natal_systems.py` | source | 21,007 | eight house systems, integer-arctangent hint, two-edge certificate, semi-arc roots, polar rule, the run record |
| `natal_nodes.py` | source | 39,751 | drivers of the eight nodes; loads the chart from `hold/birth_input.json` for the name `HOLD` |
| `natal_baseline_ieee754.py` | source | 7,349 | baseline (IEEE 754): own float port, the app runner, root counts, spreads; every function named `baseline_ieee754_*` |
| `c/natal_replay.c` | source | 25,007 | N10: the contract-side state machine in C on GMP, tape replay, four controls and oracle |
| `app_copy/app_probe.mjs` | source | 1,100 | node driver for the app's house code on supplied clocks |
| `app_copy/houses_probe.mjs` | source | 47,618 | copy of the app's `houses.js` with the sidereal angle and obliquity supplied by the caller |
| `app_copy/timescale.js` | source | 18,430 | identical copy of the app's `timescale.js` (hash equal to the original, cell "delivered code against the scratch code by hash, and the app copy against its original") |
| `synthetic_charts.json` | data | 523 | the three synthetic charts S1, S2, S3 |
| `log_n1_systems_synthetic.txt` | log | 11,278 | N1 per system, S1 S2 S3, 1 degree and 1 arcsecond, against both baselines |
| `log_n1_scaling_synthetic.txt` | log | 1,826 | N1 all eight systems in one run, four resolutions |
| `log_n2_hint_synthetic.txt` | log | 6,091 | N2 five resolutions, eight systems, perturbed candidates |
| `log_n3_rational_brackets_synthetic.txt` | log | 3,563 | N3 five resolutions, bits by layer, perturbed witnesses |
| `log_n4_bound_synthetic.txt` | log | 9,455 | N4 four lifting variants on S1, S2, S3 |
| `log_n5_native_clocks_synthetic.txt` | log | 8,935 | N5 five resolutions on S1, S2 and S3, setup report with sisters, d and controls |
| `log_n8_polar.txt` | log | 19,085 | N8 scan of latitudes, cost near the polar circle, baseline root counts above it |
| `log_n10_compiled_synthetic.txt` | log | 2,730 | N10 six tapes, C against the Python contract replay |
| `log_n12_trace_synthetic.txt` | log | 5,239 | N12 lap read and the trace of a cusp to the instant (S1, S2) |
| `log_combined_synthetic.txt` | log | 3,324 | all nodes together against the first run's route, five resolutions, S1 |
| `log_baseline_ieee754_app_vs_port.txt` | log | 1,169 | baseline (IEEE 754) agreement of the app's code with the own float port, eight systems |

## Inside hold/ (birth-derived; not pushed)

| file | kind | size | what it is |
|---|---|---|---|
| `hold/birth_input.json` | data | 117 | the chart's input (date, time, place as exact fractions) |
| `hold/natal_cusps_eight_systems_chart.txt` | data | 5,532 | the chart's twelve cusps in eight systems to 1 arcsecond, from the all-nodes route |
| `hold/REPORT_natal_values.md` | report | 39,419 | the chart's numbers: instant, lap, address, cusps, results on the chart, and the hold logs verbatim |
| `hold/log_n1_systems_chart.txt` | log | 4,000 | N1 per system on the chart (costs and comparator counts) |
| `hold/log_n2_hint_chart.txt` | log | 4,606 | N2 on the chart |
| `hold/log_n3_rational_brackets_chart.txt` | log | 3,034 | N3 on the chart |
| `hold/log_n4_bound_chart.txt` | log | 3,247 | N4 on the chart |
| `hold/log_n5_native_clocks_chart.txt` | log | 5,534 | N5 on the chart with its setup report |
| `hold/log_n10_compiled_chart.txt` | log | 1,907 | N10 on the chart (the tape was written to a temporary folder and removed) |
| `hold/log_n12_trace_chart.txt` | log | 4,688 | N12 on the chart: lap value and address |
| `hold/log_combined_chart.txt` | log | 2,865 | all nodes together on the chart, five resolutions |

## Cells that wrote the files (descriptions as run)

- N1 logs (public and hold): "N1 eight systems on three synthetic charts, scaling table and the chart, baseline labels, logs rewritten"
- `log_n2_hint_synthetic.txt`: "N2 hint plus two edge reads at five resolutions, eight systems, perturbed candidates; log written"; `hold/log_n2_hint_chart.txt`: "N2 hint plus two edge reads on the chart at five resolutions, eight systems, perturbed candidates; hold log written"
- `log_n3_rational_brackets_synthetic.txt`: "N3 rational half-angle brackets at five resolutions, bits by layer, perturbed witnesses; log written"; hold: "N3 rational brackets and N5 native clocks on the chart, five resolutions each; hold logs written"
- N4 logs: "N4 four lifting variants on three synthetic charts and the chart, logs rewritten"
- `log_n5_native_clocks_synthetic.txt`: "N5 native clocks on three synthetic charts, setup report with sisters and controls; log written"
- `log_n8_polar.txt`: "N8 polar scan with baseline labels, cost on the approach to the circle, root counts above it; log rewritten"
- `log_n10_compiled_synthetic.txt`: "N10 compiled replay of the recorded tray steps against the interpreted contract, six tapes; log written"
- `log_n12_trace_synthetic.txt` and `hold/log_n12_trace_chart.txt`: "N12 trace rerun with exact per-day counts on the synthetic charts and the chart; logs rewritten"
- `log_combined_synthetic.txt`: "all nodes together against the first run's route at five resolutions on synthetic chart S1; log written"; hold: "N12 trace, N10 compiled replay and the combined table on the chart; hold logs written, console shows counts only"
- `hold/natal_cusps_eight_systems_chart.txt`: "the chart's twelve cusps in eight systems on all nodes together against the first run's route; hold file written, console shows checks only"
- `hold/REPORT_natal_values.md`: "hold report of the chart's values assembled from the hold logs and the cusp table, console shows sizes only"
- `log_baseline_ieee754_app_vs_port.txt`: "baseline (IEEE 754) spread of the app's code against the own float port for eight systems; module copy refreshed, log written"
- code copies: "copy the code, C source, app probe and synthetic chart specs into the deliverable folder, smoke test the copy" (the baseline module was refreshed by the baseline spread cell)

Run any driver from a cell that starts in `/home/claude/results`: `sys.path.insert(0, '/home/claude/results/natalEngine'); import natal_nodes as nn; text, data = nn.n2_hint(nn.chart_of('S1'))`.
