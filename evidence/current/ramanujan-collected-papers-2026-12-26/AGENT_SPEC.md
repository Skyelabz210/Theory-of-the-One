# Cataloguing spec: Ramanujan's own results -> exact-integer algorithms

Source: the 1927 Cambridge volume "Collected Papers of Srinivasa Ramanujan" (Hardy, Seshu Aiyar, Wilson eds.),
OCR text from archive.org item pli.kerala.rare.28155 (Kerala State Library scan, public).
Full text: source/collected_papers_1927_ocr.txt (sha256 da0bb624...). One file per paper: source/by_paper/PXX.txt.
Page numbers: cite the printed 1927 page number from the running heads (e.g. a line "16 On Question 330 of
Professor Sanjana" means printed page 16). Give the section / equation number as printed, e.g. "(3.1)".

Scope: RAMANUJAN'S OWN TEXT ONLY. Read each assigned paper file IN FULL, every line. Do not use the editors'
notes (Appendix I) or later literature as the source of a statement. Where the OCR garbles a formula, reconstruct it
from the surrounding text and your own knowledge of the paper, then CONFIRM the reconstruction by exact computation
(an identity that holds exactly to high order is confirmed). Mark every reconstruction in "transcription_note".
Papers P31-P37 are joint with Hardy: catalogue them, and set "joint_with_hardy": true.

For every stated result (theorem, identity, congruence, formula, inequality, asymptotic, integral evaluation,
approximation, conjecture, numerical table claim) write one catalogue entry. Do not skip results because they
are analytic. Every result gets an entry, even when no exact-integer core exists (then say why).

## Hard rules for the code (the researcher's axioms; non-negotiable)
- A1: NO floating point anywhere. No float(), no math.sqrt/log/exp/pi/sin, no numpy floats, no decimal literals like 1.5,
  no 1e-9. Exact integers only; rationals only as fractions.Fraction or (num, den) integer pairs.
- No rounding, no truncation of values, no normalization. (Truncating a q-series at a declared order is fine: it is
  the exact coefficient list up to q^N.)
- No Garner, no mixed-radix, no CRT reconstruction loops, no Fermat inverses (pow(x, p-2, p)). Use pow(a, -1, m) if an
  inverse is needed.
- Analytic results: find the exact-integer core. Examples: an integral with a closed form -> the exact rational /
  integer coefficient identity behind it (series expansions compared coefficient by coefficient as Fractions); an
  asymptotic formula -> the exact integer sequence it describes, computed exactly, plus a certified exact-integer
  inequality check where one exists (e.g. compare a^2 with b exactly instead of sqrt); a pi approximation -> exact
  integer check of the digits via certified rational bounds for pi (e.g. Machin's formula with exact Fractions and
  an explicit remainder bound); an irrational closed form -> say "partial" and check the rational/integer part.
- Python 3 standard library only. Every check must run in under ~60 s total per module.

## Files you write (only inside /mnt/project-files/ramanujan_collected/)
1. catalog/PXX.json  (one file per paper, a JSON list of entries)
2. algorithms/PXX.py (one module per paper) exposing:
     CHECKS    = {result_id: function() -> dict(holds=bool, tested=str, detail=...)}
     SEQUENCES = {result_id: (function n -> int, N_default)}   # integer sequences at the heart of a result, n = 0..N-1
                                                              # (coefficients, counts, values). Include every one you can.
   and a  `if __name__ == "__main__":` that runs every check and prints one JSON line per result.
3. outputs/PXX_checks.json : the output of running the module (list of {id, holds, tested, detail}).

## Catalogue entry fields
{
 "id": "P25-R03",                     # paper id + running result number
 "paper": "P25", "paper_title": "...", "joint_with_hardy": false,
 "page_1927": "210", "where": "section 3, eq (3.1)",
 "statement_as_written": "his statement, in his notation as near as plain text allows",
 "transcription_note": "",             # how the OCR was read / reconstructed
 "kind": "identity|congruence|recurrence|inequality|asymptotic|integral|approximation|conjecture|table|definition",
 "his_status": "proved in the paper|stated without proof|conjectured|stated as known",
 "integer_convertible": "full|partial|none",
 "exact_core": "plain words: what the integer algorithm computes and compares",
 "reason_if_not_full": "",
 "algorithm": {"module": "algorithms/PXX.py", "check": "r03", "sequence": "r03_seq or null"},
 "moduli_in_statement": [list of every explicit modulus / prime / period in the statement, e.g. [5, 7, 11, 25]],
 "check_result": {"holds": true, "tested": "n <= 5000", "detail": "..."}
}
Do NOT call any mcp__hearthbot__ tool. Do not commit to git. Do not edit files other agents own.
At the end, return: number of entries, how many full/partial/none, every check that FAILED (with your diagnosis:
transcription, his statement, or your code), and the list of SEQUENCES you exposed.
