# Dresden Codex, first pass: the white and the front, the lock on lane 37 followed out, and the Venus pages against the sky (26 December 2026)

README added 27 December 2026. Three records came out of the first pass; the second round continued the Venus one in `../open-nodes-2026-12-26/dresden-venus-table/` and the white and front one in `../open-nodes-2026-12-26/dresden-white-and-front/`.

## Source

The Dresden Codex as the World Digital Library item 11621 (`hdl.loc.gov/loc.wdl/wdl.11621`), the PDF attached to the chat on 26 December 2026: sha256 `ed6717315f41dea10e3d72d57b5f1e79fb1799030f6ec12ec75c4de85615337b`, 78 pages, one 684 x 1350 JPEG per page, used unchanged. Six page images (F24 and F46 to F50) were sent to the researcher as files with their hashes; those hashes are in `dresden_page_images_source.txt`. The images themselves are not in this repository: they are the PDF's own pages, and each is rewritten byte for byte by `pdfimages -j` on that PDF, which the hashes check. Every claim about a page below is a measurement of that unaltered image, by a transform that is named in the record and fixed for every page.

## What is here

| file | what it is |
|---|---|
| `white_gradient_follow_out.md`, `white_gradient_follow_out.csv` | the white and the gradient from red earthy to beige followed through the pages in his connected order, as integer measurements, with controls (page order shuffled 10,000 times inside each run, seeded) and three white thresholds (190, 200, 210). Section "Insight to test" lists seven proposed tests; none was run in this record |
| `white_field_ledger.csv`, `scripts/white_field.py` | every page in the connected order: class shares, the white's centre, row and column profiles, warmth left and right; the script that measures them |
| `follow_the_front_report.md`, `follow_the_front_log.txt`, `scripts/d3_follow_the_front.py` | the test the front suggested, run on the Ramanujan work (node D15 of `../ramanujan-solo-checkoff-2026-12-26/`): the lock on lane 37 followed out lift after lift; and the pages F24 and F46 to F50 on the contract |
| `venus_table_against_sky.md`, `venus_table_against_sky.csv` | the Venus pages (F24, F46 to F50) as exact integers against the actual sky, sky side by PyEphem, IEEE 754 baseline, every sky number labelled so; 1,062 rows |
| `dresden_page_images_source.txt` | the source and the sha256 of the PDF and of the six page images |

## Results, as the records state them

- **The test run (node D15).** Written before the run: third digit 21, weight 1,072,544. Run: 21, weight 1,072,544. Winding digits in base 37 (lift 1 upward): [7, 28, 21, 30, 4, 17, 26]. At each of lifts 3 to 7 every lap of the shell moves the lane-37 reading by 21, and each winding is read from two readings by one subtraction and one inverse. Lifts 3, 4, 5: all 37 candidates read, 0 only at the K-read. Lifts 6 and 7: read at six candidates each, 0 at the K-read only; the other 31 were not read (friction F1 of the record, a test). The weight at which lane 37 reads 0 eight digits deep on the numerator of B_w/w: 2,444,284,077,476. The low base-37 digits agree with the fully formed integers at weights 284 and 37580.
- **The white (MEASURED; what it is taken to mean is his hypothesis).** On three long runs of the connected order the white's centre changes side at every fold: 16 of 16 on F29 to F45, 13 of 13 on F61 to F74, 9 of 9 on F51 to F60, at white thresholds 190, 200 and 210. On F46 to F50 it keeps the left half at 190 and 200 (0 of 4 folds change side) and changes side at 2 of 4 folds at 210 (LLLRL). On F1 to F24 it changes side at 13 of 23 folds at 200 and is not stable across thresholds. The largest white field crosses the join of the two strips (F23, F24, F46).
- **The Venus pages against the sky.** From the start 10.5.6.4.0 with C = 584285 the cycle start falls on the day of the actual first morning appearance at the 5.5 degree rule (+1 day at 4.5, -1 at 6.5). The start written on F24, 9.9.9.16.0, falls 16 days before it with C = 584283 and 14 days with C = 584285. Over 65 cycles the table moves 4 days later against the sky from 9.9.9.16.0 and 6 days from 10.5.6.4.0. The record is a tabulation: its scope line says that nothing in it was read from the page images, the station totals and signs are the standard reading handed to the run as fixed facts, and nothing was stepped on the Safe Basis.

## What the second round did with the open tests

- **Venus** (`../open-nodes-2026-12-26/dresden-venus-table/`). Tests 1, 3 and 4 of `venus_table_against_sky.md` were run against the pass conditions written before the run, and pass. Second ephemeris (JPL DE441 against PyEphem): 775 of 775 conjunctions matched, least separations within 1.621 arcsec, 16 of 16 middle station offsets equal on both clocks. Other sites (Copan, Tikal, Mayapan against Chichen Itza): largest difference of a middle offset 1 day. Day boundary (sunrise, sunset): largest move 1 day. Test 2, the visibility model, was not run. The first-pass record was not changed; the second-round evidence sits beside it. Its sky side is a baseline (IEEE 754) by design.
- **White and front** (`../open-nodes-2026-12-26/dresden-white-and-front/`). F1: all 37 candidates read at lifts 1 to 7, 0 only at the K-read, step 21 at every lift (PASS, ARITHMETIC). F6: the step 21 from sigma readings on lane 37 alone, without Bernoulli numbers: PASS at lifts 1 and 2; lifts 3 and up are blocked on compute. F3: the lock followed along the star tower's own anchors (1333, then 1,775,557): FAIL as written, since tray 1333 never reads 0 and the first stop is the first pair (1332, 1333); that record proposes the lock tower's own pairs as the next test, and has not run it. These three are tests of the lock on lane 37, not statements about the pages.

## Notes

- Row F7 of `follow_the_front_report.md` points to `natal_houses_and_cusps_on_the_engine.md`. That file carries the chart's own values and is not in this repository; the public runs of the same nodes, on synthetic charts, are in `../open-nodes-2026-12-26/natal-engine-nodes/` and `natal-instant-and-ledgers/`.
- The report's file list also names the six page images and `ramanujan_cram_harness.zip`; neither is committed (the scripts are in `scripts/`).
- The scripts name the work machine's paths. `scripts/d3_follow_the_front.py` prints wall-clock seconds from `time.time()` as run; the reading never enters a result.
