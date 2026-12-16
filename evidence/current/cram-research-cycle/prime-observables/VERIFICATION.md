# Integration replay

## Initial archive integration

- Original bundle: all nine SHA-256 file checks passed before and after `python3 verify.py`. Regenerated traces, receipt and pole CSV are byte-identical to the upload.
- Parameterized prime-11 gate: both tracks match 2,063 complete trace rows each (step 0 through 2062), then refuse output 2063.
- Independent rerun of the original pulse at prime 29, capacity 252 and target 6: `CRAM_P=29 python3 -IB sweep.py pulses 252 6 3500 320 8 0`. Refusal 3276, zero exact-prefix, field, or scale mismatches; agrees with the archived larger requested horizon because this run had already refused.
- Independent rerun of the same pulse at prime 13: `CRAM_P=13 python3 -IB sweep.py pulses 252 6 12000 320 8 0`. Completed the horizon 12000, zero exact-prefix, field, or scale mismatches; 251 certified digits. That is a horizon stop, not an observed refusal.
- Independent local theorem replay: run `node replay.cjs`. See the checks in [proof notes](PROOFS.md).

Only these selections of the supplementary sweeps were re-run on integration; the other source logs are imported evidence. A targeted build passed for the two new Lean modules; see [the retained axioms](lean-axioms.txt). No full-project, broader spatial-mesh, or hosted CI result is claimed.

## Polynomial comparison and the full sweep replay

The two current uploads are byte-identical to the archives in revision `fe840faf5d00934b39771d5a7bb271426c8b743a`. Each of the core manifest's nine checks passed before and after regeneration. The parameterized chart reproduced both traces through output 2,062. Rebuilding `pchart.py` from the core chart gave the same file. [Archive hashes](archives/SHA256SUMS) · [Core hashes](bundle/SHA256SUMS)

The polynomial producer starts independently from the integer pulse with 1,100 base-11 digits. It matched all 24,756 field coordinates and 8,248 contrasts of the two fixed-capacity charts. At the next collision, enumeration of eleven states in each enclosure established sharp individual widths (5, 7) and (143, 145). The partial reader takes its input from the chart's own fields. [Proof and observation](README.md#individual-pressures-at-output-2063) · [Exact output](../../../../.agents/skills/cram-fluid-prime-power/assets/prime11-step2063.json)

| Replayed experiments | Scope and outcome |
|---|---|
| 91 standard pulses and 15 additional prime-specific seeds | 954 exact-rational prefix states and 991,574 six-field states checked against the reference runs. Zero recorded field, scale or exact-prefix mismatches. Seventy-seven runs completed 12,000 transitions. Twenty-nine stopped for insufficient depth. |
| 125 capacity and 11 paired capacity/width cases | 135 stops below target depth and one unresolved valuation. With capacity 247 and width one the chart reaches input 2,052, where the next advance refuses. |
| Four scans at 7, 13, 17 and 19 | 441 seeds per prime at horizon 1,000. Positive final exponents occur in 431, 435, 425 and 438 cases, respectively. Each maximum is at most five. The comparison also checks every recorded top-six entry. |

The field reference uses two integer rings of widths 320 and 336. Their common digits measure numerical agreement. The exact-rational comparison covers states 0 through 8. The capacity series and scans use the chart alone. The nondefault-background regression uses 9,974 and two seeds. The archived driver reported 21 and 22 field mismatches because its references used 10,000. The working driver passes the chart's background to both reference implementations and checks both scale tags. The same control now has zero field, scale and exact-prefix mismatches.

The initial rest shortcut also needs the exact seed momentum. At prime 11, capacity eight, background 11¹⁷ and seed (0, 1, 11⁸, 0), both momentum registers initially read zero. The actual plane-0 pressure is 1/(2·11). The archived parameterized chart emitted a state at scale zero. The corrected chart refuses the unresolved valuation at input zero. The same densities with exactly zero momenta still advance. All archived sweep seeds have momentum magnitudes below their ring modulus and have nonzero initial densities, so the old and corrected seed tests coincide on that corpus.

Run these commands from this directory with Python 3.10 or newer and assertions enabled. The polynomial producer and the skill's earlier replays use the skill's pinned dependency. The fixed-capacity bundle and supplementary sweeps use the Python standard library.

~~~sh
python3 -m pip install -r ../../../../.agents/skills/cram-fluid-prime-power/requirements.txt
python3 -B replay_packet.py
python3 -B replay_sweeps.py --jobs 4
~~~

The results above used Python 3.12.14 and gmpy2 2.2.2. The original local prime-observable Node replay also passed 161,280 signed-exponent and 2,551,878 full-collision comparisons. The skill's separate checks rerun the three earlier carrier groups, the seven prime-power groups and supplied F–K programs. Its inventory matches all ten session inputs and identifies the repeated census receipt. [Skill and commands](../../../../.agents/skills/cram-fluid-prime-power/SKILL.md)

To rebuild the paper, run `pdflatex -halt-on-error white-paper.tex` twice from the skill's `references` directory.
