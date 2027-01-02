# StarLift × Dresden: continuation and transfer
**Anthony Diaz — 31 December 2026**  
Independent replay, extended law, manuscript checks, negative controls, and repository integration boundary.

## Executive finding

The paper's core result is valid. The stronger result is an adjacent-closure defect law that covers **every** positive shell P and calendar constraint T (P,T ≥ 2), whether or not the original split condition holds. It distinguishes genuine full split locks from partial locks and yields a normalized, direct read of independent correction and cycle coordinates when the full lock holds. It predicts a third shell, 819, without modifying the Safe Basis. The strongest additional manuscript observation is that 9,360 is explicitly written in the eclipse table (F55b, station 54) as 1.6.0.0; it does not establish that the 9,100 on F24 is a mistake.

### Source and replay audit

- Unpacked 42 ZIP files; all 38 manifest entries passed SHA-256. The standalone paper and ZIP paper matched byte-for-byte.
- The uploaded Codex PDF byte hash is ed6717315f41dea10e3d72d57b5f1e79fb1799030f6ec12ec75c4de85615337b; the report cites a differently packaged PDF. Decoded pixels of pages F24, F30–33, F48 and F50 matched the pack images exactly (zero differing pixels); JPEG file bytes differ due to container/metadata. The F24 raw JPEG extracted here hashes to 58654a8d… (as expected in the paper).
- Re-executed s1–s6 with seed 20261231 for s2. s1, s3, s4 passed; s5 and s6 completed exploratory outputs; s2 reproduced the known Q13 miss (364 is a lock). Important: s2 returned exit zero despite printing one failure; inspect result text, not process status alone. A copy of the original v3.4 contract matched the Theory-of-the-One Git blob aa567f57a0dc42b05f101ec9c434432228633c6d.
- Read repository main trees and relevant files through the GitHub connector: dccms tree b5f33e9143d52fce5d02f058098b3b4abbf8167d; Theory-of-the-One tree 38252c85197d253976c3ac51f7e201ac33d00bc7. The paper refers to the separate 29 December branch; verified its FlankSpacetime source at e9ef6ff3d3f8f8d5a3a1661670b432d3ab325e70. It is not on the inspected main tree. Existing main StarLift.lean, DresdenLifts.lean and ExactObservation.lean anchor the transfer. No remote writes or claim of compiling Lean/Rust.
- The latest main AGENTS.md is an executable no-carried-register reference contract, distinct from the pack's v3.4 carried-37 configuration. On a fresh no-carried configuration, mandatory controls passed, T03f caught 6,390/6,390 mutants, and 48 live signed closure/reversal operations passed. This consumed the main contract unchanged.

## I. Universal adjacent-closure law (new extension)

For P,T ≥2 define s=gcd(P,T), f=gcd(P+1,T), h=T/(sf). Since consecutive numbers are coprime, s and f are coprime, sf divides T, and h is a positive integer.

Let C0=lcm(T,P), C1=lcm(T,P+1), R=lcm(T,P,P+1). By prime valuations, gcd(T,P(P+1))=sf. Consequently:

    C0 = TP/s
    C1 = T(P+1)/f = s h (P+1)
    R = h P(P+1)
    C0 C1 = T R
    lcm(C0,C1) = R
    gcd(C0,C1) = T

The least number of upper-null steps preserving the T phase is T/f = s h. Thus h is the precise missing-factor multiplier; h=1 iff T divides the rung. The paper's identity is the h=1 specialization. No interpretation of ancient intentions is needed for this proof.

| P | s | f | h | seat closure C0 | upper closure C1 | R |
|---:|---:|---:|---:|---:|---:|---:|
| 116 | 4 | 13 | 5 | 7,540 | 2,340 | 67,860 |
| 364 | 52 | 5 | 1 | 1,820 | 18,980 | 132,860 |
| 584 | 4 | 65 | 1 | 37,960 | 2,340 | 341,640 |
| 819 | 13 | 20 | 1 | 16,380 | 10,660 | 671,580 |
| 2,392 | 52 | 1 | 5 | 11,960 | 622,180 | 28,620,280 |

A full lock can be degenerate (a factor s or f equal to 1); retain distinction from a genuine two-sided split. Mars 780 has h=1 but f=1, so no nontrivial two-sided split.

**Proof of the original split.** If h=1, write P=s p and P+1=f q, T=sf. Mod s, Pa+b ≡ b; mod f, Pa+b ≡ b-a. Both vanish iff s|b and f|(a-b). Coprimality joins the two constraints. If h>1 these constraints alone are not sufficient. Example P=116,T=260: a=b=4 gives 468, which is not divisible by 260; a=b=20 gives 2340. This falsifies extrapolation of s steps to the partial case.

**Checked:** 139,101 pairs (2≤T≤200, 2≤P≤700), 10,535 full locks, 128,566 partial cases correctly refused by the full-lock-only decoder, and 63,210 signed witnesses. Null step order independently searched. This is an exact mathematical identity, not an empirical frequency claim.

## II. Direct dual-closure coordinate read (new)

For a full-lock shell let A=P/s, B=(P+1)/f. A and B are coprime. Hence C0=T A and C1=T B; R=T A B. On the T-zero coset X≡0 mod T write X≡n C0-j C1 mod R.

With admitted same-source observations g=X mod P, v=X mod(P+1),

    j = -(g/s) mod A
    n = -(v/f) mod B

The divisions are exact by known shared factors. Proof: X≡-j s(P+1)≡-j s mod P and X≡n fP≡-n f mod(P+1). Division by s or f gives the identities. The range of (n,j) has AB points; uniqueness follows because n A-j B=0 mod AB implies n=0 mod B and j=0 mod A. For a nonzero calendar epoch, first subtract authenticated epoch residues; do not treat unshifted actual dates as T-zero offsets.

| P | n modulus B | j modulus A | distinct coordinate pairs verified |
|---:|---:|---:|---:|
| 364 | 73 | 7 | 511 |
| 584 | 9 | 146 | 1,314 |
| 819 | 41 | 63 | 2,583 |

The 819 read is a concrete extension of the paper's 584 read. It is not a claim about the ancient use of 10,660. Exact-coordinate tests refuse a wrong phase, and the full-lock decoder refuses partial locks. The two normalized coordinates are query results, not stored K. Primary Safe Basis remains S6. No Garner, Fermat inverses, floating arithmetic, or reconstructed integer in the query. A calling CRAM implementation must first admit same-event phase-locked sisters and respect the single-sister read rule; the direct coordinates are individual tray queries.

## III. Hidden carry / shadow witness

Use Euclidean decomposition X=g+P K, 0≤g<P. For a downward null displacement d(P+1),

    g'=(g-d) mod P
    v'=v
    u'=(u-2d) mod(P-1)
    K'-K=-d+floor((g-d)/P).

The final term is the hidden boundary carry. It is derivable from the old seat and known displacement, not a persistent winding field. For d=1, starting g=0 produces K'−K=−2; elsewhere it is −1. Thus “pure seat” on 584 means an invariant upper-flank reading, not invariant Euclidean K. By contrast, dropping 2340 on shell 36 leaves its seat unchanged and changes K by exactly −65.

An upper-adjacent read resolves quotient modulo P+1 only. For X and X+P(P+1), their seat and upper trays collide, but the lower tray differs by 2 mod P−1 (except the tiny degeneracy P=3). On 584 this is a direct counterexample at X=0 and 341,640. On shell 30030 the shadow tray is 30029; the same one-rung alias produces a change of 2. The lower read is a witness, not unlimited recovery. Three trays recur with lcm(P−1,P,P+1); for odd P the flanks share factor 2.

For signed exact K, observe a public window of width ≤P+1, choose its unique upper class representative, and refuse if outside the window or if the lower witness disagrees. This is implemented in theory/closure.py and tested on 37,480 signed steps plus wrong-witness and too-wide-window controls. A separate combined-tray reconstruction is not required or introduced.

## IV. Codex mechanics and observations

### F24 and F55b: the number that should not be overwritten

The supplied F24 image shows one dot, one bar, one bar, a red zero: 1.5.5.0 = 9100. On the supplied scan (684×1350), the three independent RGB channel renderings show no decisive extra dot or erased bar. The largest archival scan remains necessary for the exact F1 test. Retain 9100 as written, 9360 as a separate proposed reading. Both preserve 260, so the ritual phase does not discriminate. Their Haab displacement differs by 260 modulo 365.

A stronger cross-table check: F55b (WDL PDF page 58, station 54, fourth lower-register numeral) clearly shows 1.6.0.0 — top dot, dot and bar, two red zeros. The existing dccms eclipse CSV records both transcribed and corrected upper as 9360. This is an independent actual occurrence of 9360 in the manuscript, not merely a reconstruction from the Venus table. It is exactly 16×585, 4×2340, 36×260 and the interval connecting alternative Venus bases in the reported model. The eclipse record's last transcribed upper is 11958, the dccms date-lane audit reports 11959, and the canonical cycle is 11960. Preserve these three different evidence fields; do not silently replace one with another.

### F30c–F33c and 819: the third closure

The visible first layout shows 4 columns ×5 signs with the repeated 11 coefficient, and the subsequent black 13 sequence is the pack's observational input. The sequence of 180 13-day stations closes in 2340 days. Generalize to N stations with 5 rows and 4 columns: total 260N. Set H=4N. For fixed row r, phase at station i, column c is

    13(i+N(r+5c)) mod (4N).

Because 65N≡N mod 4N, the four columns span the four multiples of N. The N stations visit every residue mod N iff gcd(13,N)=1. Thus each row covers all 4N seats exactly once iff gcd(13,N)=1. Verified 650 row/size cases N=1..130. The controls 7 and 11 also achieve coverage; 9 is special here because its column is 585, not because coverage alone selects it.

There is a transposition linking the two original shells:
- N=7: 7×13=91, 4×91=364 (seat), 5×364=1820.
- N=9: 9×13=117, 5×117=585 (upper flank), 4×585=2340.
- lcm(91,117)=819; lcm(1820,2340)=20×819=16380.
- 819 steps keep the coefficient mod 13 fixed and advance day sign by −1 mod20. Four steps close the mod4 role, twenty close all day signs. The 20-cycle closure is consistent with Linden and Bricker's published 819-day analysis, but not evidence that the authors or scribes use this StarLift formalism.
- The 819 upper-flank step 820 has order 13 on T=260. Its predicted closure 10660 is a distinct, falsifiable hypothesis. No exact 10660 interval was found in the deduplicated same-site date-pair scan below.

### F46–F50: identify the operators, not just the numbers

Directly inspected the F50 upper black cumulative and bottom red interval rows. Red numerals encode 236,90,250,8; black cumulative totals encode 2572,2662,2912,2920. These satisfy X_next=X_prev+red_step; white/blue/red numeral coloration by itself does not establish independently stored residue lanes. Model the other four pages with the same increments (earlier dccms reading supplies several observed black totals).

| F page | black cumulative totals | seat on 584 | upper at last column | lower at last column |
|---|---|---|---:|---:|
|46|236,326,576,584|236,326,576,0|584|1|
|47|820,910,1160,1168|236,326,576,0|583|2|
|48|1404,1494,1744,1752|236,326,576,0|582|3|
|49|1988,2078,2328,2336|236,326,576,0|581|4|
|50|2572,2662,2912,2920|236,326,576,0|580|5|

Thus page number is encoded oppositely in adjacent flank residuals at the final station: −n mod585 and +n mod583. At fixed station seat is page-invariant. The red intervals are operators/increments; the black totals are magnitude/observation sources. Not all 20 glyph values were independently retranscribed at highest resolution in this pass. The table computes predictions for all 20; use them for a blinded transcription test. The repository's older 72/73 read is compatible with this, but distinct.

### 364/584/819 and source significance

The revised 2012 Van Stone table (a separate published compilation, not blinded) supplies 48 day-valued numbers from its visible lines; excludes entries in years and lunations, retains speculative annotations. Scanning shells 100..1000 against this wider list gave only 364 and 584 with both T=260 closures present. The recurrence survives a list change, but this is still not a historical probability: the list includes known calendar-related numbers and is correlated with the paper's cited sources. A blinded Thompson-derived list is still needed.

F7: 116 has partial h=5 and order 20 on 117, explaining why 5 rows supply the missing 5. 2392 has h=5 but 5×2392=11960 is the **seat** closure, not an adjacent 2393 closure. Search every minimal multiple up to 260 for each candidate; 116×14=1624, 117×7=819, 2392×2=4784 are first full-lock shell multiples, but not automatically documented periods. 378/399 first locks both yield 14364 from different multiples; no historical evidence asserted. See complete receipt.

## V. Friction status (F1–F8)

| Test | Result | Remaining |
|---|---|---|
| F1 | Partial: F24 9100 retained; RGB inspection inconclusive; actual 9360 at F55b verified separately | Higher-res archival scan, blind palaeographic review |
| F2 | Partial: repository interval ledger only 19 rows, with duplicated records and mixed contexts; six distinct positive T-multiples. Does not decide 9100. | Complete independently transcribed distance-number corpus, fixed selection rule |
| F3 | Sensitivity passed: published alternate list yielded only 364,584 | Independent blinded Thompson 1972 compilation |
| F4 | Conjunction surrogate: 86 overlapping windows, mean sky−model +0.360d, range −2.586 to +2.254, 31/86 within one day. No short-block placement kept *all intermediate* errors within one day. Best mean worst loss was short block in position 3: 4.037d. | First morning visibility with site, horizon, extinction, thresholds fixed, held-out dates. Not supplied in CSV |
| F5 | The Haab positions reproduce j=0,2,3,4 under the model; dates alone only identify differences mod 18,980, not the choice of actual interval | Independently dated observations/chronological anchor; do not infer 4:1 schedule from this alone |
| F6 | Förstemann 1906 source directly corroborates attribution 7×18,980=132,860 on F48, and midpoint 130520/135200. Modern study documents the table layout but does not verify this particular glyph reading | Contemporary glyph catalogue/epigrapher |
| F7 | Partial/general resolution as above; candidate multiples enumerated | Compare against literal page-linked multiples, reject unattested candidates |
| F8 | No exact 10,660 among 136 dedup same-site Codex date pairs or 228 monument date pairs; one Codex pair multiple of 10,660, no monument pairs. Dates are not a vetted list of 819 stations; cannot make a valid enrichment p-value. | Independently transcribed dated 819 stations; predefine null model |

The manuscript interpretation should distinguish source-state, transition amount, reference epoch, readout resolution and closure. Post-hoc p-values in the original report do not correct for selection of candidate shells, periods or intervals. Use exploratory counts as design clues, not statistical proof of intent.

## VI. Engineering transfer — two tracks

### dccms (archaeological and astronomical mechanics)
- Keep raw transcriptions immutable and store normalized residues, conjectural amendments and source coordinates separately.
- Use dccms/venus_mechanics.py as a reference candidate for the existing VenusTable::correction_schedule in dccms_atlas/src/engines/venus_table.rs. The existing tuple sequence (61,-4),(122,-4),(183,-4),(305,-8) is calendar-compatible, but if indices are cumulative and days incremental it is exactly five long 61-round blocks, with two combined in its last interval. It is **not** four long and one short. The proposed 4:1 model is (61,-4),(122,-4),(183,-4),(244,-4),(301,-8), producing 175760 days. Keep model variants explicit. No claim that scribe used this order. Regression checks sum intervals, T closure, cumulative index and total correction independently.
- Ingest the F46–50 table as typed source-state and red transition; derive residues only after transcription. Authenticate page/column/epoch. Add F55b station 54 to cross-table evidence, preserving F24 as written.
- Build a complete distance-number and station-marker corpus before F2, F5, F6, F8 conclusions.

### Theory-of-the-One (generalized non-historical mathematics)
- Add theory/closure.py as an exact reference for closure_defect, split-coordinate read and public-window shadow check. General proofs belong alongside formal/universal/StarLift.lean and the FlankSpacetime branch; use ExactObservation.lean's fiber-constancy criterion for the alias theorem.
- Candidate theory/AdjacentClosure.lean contains explicit witness proof sketches, no sorry, but **not compiled** (Lean/Lake not present). Do not promote into the trusted package until the pinned compiler checks it; general gcd/lcm theorems still need formal encoding. Rust not present either; Python candidate/reference tests do not certify Rust.
- Current main no-carried contract tested as-is. Keep M=30030, internal split 2730×11, sisters phase locked and no stored K. Do not promote 36/584/819 to primary basis. Treat them as domain sister observations. Query n/j independently with one declared rail per target; a joint coordinate tuple is an observation certificate, not a mixed-radix reconstruction.
- The shadow-prime result is a bounded alias witness, not unbounded uniqueness. The kernel already has a source and event gate; keep these protections (same numeric residues do not authenticate provenance).

### Test receipt / reproducibility
Run from unpacked bundle root: python3 verify.py. All assertions in the final run pass. Original replay logs are under receipts; new_verification.txt includes the exact counts. Included inputs are snapshots of the relevant repository tables and no-carried reference and the supplied conjunction CSV. Scan crops are analytical enlargements, not restored evidence; original manuscript pixels remain unaltered at source.

## Sources
- User paper, *Two Shells, Four Rounds: the Venus Correction on the Star Lift*, and companion ZIP, 31 Dec 2026.
- User-uploaded World Digital Library item 11621, WDL PDF pages 24, 33–36, 49–53, 58.
- dccms: https://github.com/Skyelabz210/dccms ; relevant files research/dresden_theory_of_one_reading/READING.md and data/stations_from_his_halfcycle_zip.csv, research/dresden_monuments_registers/data/{codex_values,monument_values,integers_and_periods}.csv, dccms_atlas/src/engines/venus_table.rs.
- Theory-of-the-One: https://github.com/Skyelabz210/Theory-of-the-One ; formal/universal/{StarLift,DresdenLifts,ExactObservation}.lean and AGENTS.md; FlankSpacetime.lean on claude/updated-winding-cone-lift-2026-12-29.
- Mark Van Stone (2012), numerical periods compilation: https://www.famsi.org/research/vanstone/2012/NumericalFactors.html
- Linden & Bricker (2023), 819-day count: https://doi.org/10.1017/S0956536122000323
- Aldana (2016), Venus Table corrections and calendar anchoring: https://escholarship.org/uc/item/6cr1s6jd
- Förstemann (1906), pp. 195–196: https://www.gutenberg.org/files/43519/43519-h/43519-h.htm
- Juárez and Castellanos, modern Venus table layout: https://scielo.org.mx/j/ecm/a/7Q457grhY64mrDVGYnM3C9p/?format=html&lang=en
- SLUB official calendar context: https://www.slub-dresden.de/en/explore/manuscripts/the-dresden-maya-codex/calendar
