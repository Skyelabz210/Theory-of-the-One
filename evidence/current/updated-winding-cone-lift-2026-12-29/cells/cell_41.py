# Cell 41 of the session notebook (notebook.ipynb in this folder).
# Append section 29 (independent audit of the flanked shell, and the map of where the mechanism is shared) with its log to the running report
# Run run_786xsr42n46epdgwsvqggywthp, admitted 2026-12-29 23:20:25 UTC, 0.0 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, shutil
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache')
log = open(os.path.join(CACHE, 'log_flank_audit.txt'), encoding='utf-8').read()
assert 'KILL conditions hit: 0 []' in log
rep = 'OP2_winding_report.md' if os.path.exists('OP2_winding_report.md') else '/home/claude/results/OP2_winding_report.md'
txt = open(rep, encoding='utf-8').read(); n0 = len(txt); assert '## 28.' in txt and '## 29.' not in txt
shutil.copyfile(rep, os.path.join(CACHE, 'OP2_winding_report_before_section29.md'))
sec = """

## 29. Independent audit of the flanked shell, and where the mechanism is shared (29 December, 17:10)

Your message: pick up the trail of the other session. Its first step: audit the flanked-shell construction itself (the two K-congruences, the composite-sister seating, the 700,000 of 700,000 single-lane fault claim), independently. The route here is new code written from the equations, new seeds, full windows, other shells, computed blind sets, and a short proof for each claim. Nothing was reused from the morning run (section 24).

### 29.1 The two congruences: hold

X = g + M K with 0 <= g < M. Because cM = 1 modulo cM - 1 and cM = -1 modulo cM + 1, K = c (s_lo - g) on the lower flank and K = c (g - s_up) on the upper. This is your canon's adjacent-anchor read in both orientations. Checked on every X of the full window for every shell from 2 to 120 at c = 1, 2, 3 (3,477,537 lower and 3,521,091 upper reads, all exact), on the Safe Basis shell at c = 1, 2, 8, 27, 36 and 30030 (300,000 sources each over the full window, all exact), and on the edge rows at c = 1 (210,207 of 210,207). The three mutants fail on 3.4 million sources each.

### 29.2 The composite seating: holds

Trays 5 (cM - 1) and 13 (cM + 1) at c = 1, 2, 8, 27 share exactly lane 5 and lane 13 with the Safe Basis. The inverses read by inspection (5c and -13c) equal extended Euclid. With every tray stepped together, the canon overlapping read and the one-subtraction read both equal the judge on 50,000 of 50,000 sources at each multiple. A tray stepped alone by 1 is always refused; stepped alone by its lane it passes the lock and the two reads disagree, always; a foreign reading is refused by the lock in 4/5 and 12/13 of cases. Friction: the two lift trays hook lanes 5 and 13 only. The contract's coverage gate (all six lanes, lanes 2 and 11 by name) is met by the standard seven sisters, not by the lift's trays alone.

### 29.3 The fault claim: holds inside its condition, and is stronger than stated

Proof. If the two reads agree on a shell value g', with common value K', then g' + M K' is below M (cM - 1) and equals X modulo both flanks. The flanks are coprime because M is even, and their product c^2 M^2 - 1 exceeds the window. So g' + M K' = X and g' = g. Hence every wrong shell value, on any number of lanes, makes the reads disagree, and the true value is the only one of all M shell values on which they agree.

Checked: every source and every wrong value at even shells 6 to 210 (0 undetected of 10,311,426 cases); on the Safe Basis shell 840,000 of 840,000 single-lane faults located and corrected over the full common window at c = 1, 2, 8, 27 (the morning run used windings below 1000 at one multiple); all 30,030 shell values scanned on 200 sources; 200,000 arbitrary wrong shell values all detected.

**Lane 2 is what makes it work.** At an odd shell the flanks share the factor 2 and the claim fails: the blind shifts are exactly (M - 1)/2 and (M + 1)/2 at shells 15, 21, 35, 105, and on the Safe Basis with lane 2 removed (15015) the shifts 7507 and 7508 pass undetected on 99,998 of 200,000 cases. This prediction was mine and was written before the run.

### 29.4 Where the claim stops: off by one, not wrong

The morning's sentence says a wrong lane is located and corrected "from the two flank reads alone". That is true when the fault is in the shell. If a flank reading is the wrong unit, the reads still disagree (always detected), but a decoder that assumes a shell fault blames a shell lane for 34 or 35 of the 30,028 wrong lower readings (10,497 of 9,008,400 over 300 sources) and likewise above. In your composite seating, 23 of the 150,144 wrong values of the lower tray are blamed on a lane. With the standard seven sisters seated as arbiters this closes: every single-unit fault among the six lanes and the two flank trays is located and corrected, 20,000 of 20,000 for each of the eight units, and the clean case is passed 20,000 of 20,000. The missing piece was the unstated condition, not the technique.

The mirror: three pairwise coprime moduli M - 1, M, M + 1 over a window equal to the product of the two smallest is the known count for detecting one wrong unit. Axis: single-unit fault detection and correction with two extra trays. Conditions: sources inside the common window, M even. Where the difference lives: both checks are one-subtraction reads with opposite signs and no inverse; the same two trays are the K reads; the shell's lanes are sub-units, which is what allows a lane to be corrected; and in your seating the trays are lane locks as well.

### 29.5 Where the flank mechanism is shared, from this record (my map; the other session's own five-author map could not be recovered)

| Program | Where the flanks appear | Evidence in this record | Same object? |
|---|---|---|---|
| Arrow of time (carry chain) | every carry current carries the factor M^2 - 1, the product of the two flanks | theorem for every base M (section 15) | the lift's own flanks at c = 1 |
| Ramanujan's f at roots of unity | the sign of the closed form at order cM -+ 1 is the flank sign; laps are windings | 30 of 30 at ten flanks; closed form proved in outline at odd orders | the lift's own flanks |
| Ramanujan's squares table | both flanks of each multiplier read the preceding coefficient | 46 of 46 reads; 192 later addresses, 0 mismatches | same read, another shell (the multiplier 4s - 24j) |
| Lane-37 tower | unit case of the same read; one inverse for every lift | 7 lifts, second route by exact Bernoulli numbers | same read, shell 36 = 37 - 1 |
| Archimedes' sections | the winding is the height of the cone | closed forms and section identity exact | the cone, not the flank read |
| Schrodinger | on flank fields the hop in phase equals the hop in winding | 50,000 of 50,000 for k = 1..10; walk exactly unitary | the lift's own flanks |
| Gravity | the wave law factors as (U^(M-1) - 1)(U^(M+1) - 1); the carry is the source | flux law exact; source derived | the lift's own flanks |

Where the shared algebra stops short of physics, as test nodes:
- S1 distance law. The mean pull over a box is exact; point values of the potential are open, and my boundary prediction failed (814 against 925). The flux law holds on any lattice, so the part that belongs to this machine is the count of open directions.
- S2 source. The carry is a source of the winding field in plus and minus pairs. A mass needs one sign. Test: a construction whose total source over a winding is not zero.
- S3 response. An abrupt doubling of the shell multiple moves the beam away from the disc. Test: a gradual change (27 to 28) and the sign of the displacement.
- S4 Schrodinger limit. The hop equality is exact; the mass 3/4 comes from my choice of coin (4/5, 3/5), and the limit has no exact error bound yet.
- S5 arrow. Clean CRAM is reversible; the current exists for four or more summands, and the entropy production as defined diverges for 2 <= M <= n - 2.
- S6 scale. The algebra fixes ratios and counts. Nothing in this record fixes a length, a time or a mass.

### 29.6 Log (run_0tntmse2jz3zhak119rq6sz2b1)

```
""" + log.rstrip() + "\n```\n"
lead = "\n\n**Section 29 (latest).** Independent audit of the flanked shell: the two congruences hold (every X of every window at shells 2 to 120; Safe Basis at six multiples); the composite seating holds; the fault claim holds and is proved for any wrong shell value, 840,000 of 840,000 single-lane faults over the full window. Lane 2 is what makes the flanks coprime: with it removed, two shifts go undetected half the time. The claim's unstated condition is that the fault is in the shell; with the seven sisters as arbiters every single-unit fault among six lanes and two flank trays is located, 20,000 of 20,000 each."
key = 'Results first, 29 December'; i = txt.find(key); j = txt.find('\n', i); txt = txt[:j] + lead + txt[j:]
open(rep, 'w', encoding='utf-8').write(txt.rstrip('\n') + sec)
chk = open(rep, encoding='utf-8').read(); print('report characters', n0, '->', len(chk), '; section 29 present:', '## 29.' in chk)
