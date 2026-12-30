# Cell 45 of the session notebook (notebook.ipynb in this folder).
# Two addendum checks (what inversion and winding reversal do to flank fields), then append section 30 with both intake logs to the running report and qualify the lane-2 sentence of section 29.3
# Run run_kbzh6a820d8gezpb3v9r4h4m4a, admitted 2026-12-30 00:43:44 UTC, 0.2 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, shutil, random
from math import gcd
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache')
L1 = os.path.join(CACHE, 'log_intake_other_sessions.txt'); L2 = os.path.join(CACHE, 'log_intake_fresh_results.txt')
log1 = open(L1, encoding='utf-8').read(); log2 = open(L2, encoding='utf-8').read()
assert 'claims failed: none' in log1 and "claims failed: ['F4 shell 6', 'F4 shell 30']" in log2
add = []
def P(s): print(s); add.append(s)
rng = random.Random(20261229)
P('ADDENDUM (after the run; why my prediction F4 failed, and what does exchange the flanks)')
for Mm in (6, 30):
    A1 = Mm - 1; A2 = Mm + 1; N = A1*A2; Fv = [rng.randrange(-50, 50) for _ in range(A1)]
    units = [X for X in range(N) if gcd(X, N) == 1]; psi = {X: Fv[pow(X, -1, N) % A1] for X in units}
    f1 = all(psi[X] == psi[Y] for X in units for Y in units if (X - Y) % A1 == 0)
    f2 = all(psi[X] == psi[Y] for X in units for Y in units if (X - Y) % A2 == 0)
    P(f'shell {Mm}: a lower-flank field after X -> X^-1 is still a function of X mod {A1}: {f1}; a function of X mod {A2}: {f2}')
P('so the inverted field is again a lower-flank field, and every lower-flank field obeys the wave law: the gate of test Gamma passes for any map that stays inside the flank, and tells nothing about a mirror')
M = 30030; n = 100000; ok = 0
for _ in range(n):
    K = rng.randrange(0, M//2 - 1); g = rng.randrange(K, M - 1 - K); X = g + M*K; Y = g - M*K
    ok += (Y % (M - 1) == X % (M + 1) and Y % (M + 1) == X % (M - 1))
P(f'winding reversal K -> -K at the same phase, {n} sources inside the midpoint window: the lower reading of the reversed source equals the upper reading of the source and the reverse, on {ok} of {n}')
if 'ADDENDUM (after the run' not in log2:
    open(L2, 'a', encoding='utf-8').write('\n' + '\n'.join(add) + '\n'); log2 += '\n' + '\n'.join(add) + '\n'

rep = 'OP2_winding_report.md' if os.path.exists('OP2_winding_report.md') else '/home/claude/results/OP2_winding_report.md'
txt = open(rep, encoding='utf-8').read(); n0 = len(txt); assert '## 29.' in txt and '## 30.' not in txt
shutil.copyfile(rep, os.path.join(CACHE, 'OP2_winding_report_before_section30.md'))
old = '**Lane 2 is what makes it work.** At an odd shell the flanks share the factor 2 and the claim fails:'
new = '**Lane 2 is what makes it work at c = 1.** At an odd shell with c = 1 the flanks share the factor 2 and the claim fails (at every multiple c >= 2 the check is complete at every shell; section 30.2):'
patched = old in txt; txt = txt.replace(old, new)
sec = """

## 30. Intake of eleven attachments from other sessions, rerun by a separate route and applied to the winding (29 December, 18:25 and 18:37)

Your messages: eight attachments ("separate runs I'm on with other agents on various platforms; analyze it, gain insight and apply it to the focus of our work"), then three more ("fresh results"). Mode: intake and audit under your cram-lens-harvest skill. Nothing in them counts as a result here until run; the load-bearing claims were rerun with new code written from the equations, new printed seeds, full windows, other shells, computed sets and a short reason per claim.

Readings I used (mine; say so if wrong): "the focus of our work" is the updated winding (the cone lift on the flanked shell) and its open nodes; "apply" means rerun what bears on it and write what holds into this record.

### 30.1 What came in, and how each stands

| Attachment | What it is | As received | Rerun here | Verdict |
|---|---|---|---|---|
| Record section 29 assimilation (test 4 of the skill) | another Claude session baking section 29 into the skill, with new checks | run by the route there | the exact condition of the check | holds; it qualifies my sentence in 29.3 |
| 54 open questions in four buckets | another agent; "proved by exact algebra", no run | claims | carry-chain flank reads; currents; the cusp argument for the squares ladder | hold on every case run |
| Archimedean stacking note | another agent; "checked by hand", no run | claims | all its arithmetic; its search; the seats | arithmetic holds; "R = 6 alone" is true only inside 6..30; 109 is not a star number |
| Skill summary; tests 1, 2, 3 (iteration 2) | another Claude session, run by the route | audited there | not rerun (your rule: read the report); test 3's closed-space obstruction applied to the source seam | used |
| Lambda replaced by 1/V (six tests) | another agent, no run | claims | ring levels, the difference identity | core holds; the audit note's corrections hold |
| Audit of that note | another agent | claims | its three corrections | hold |
| Elevation of that note | another agent | claims, a Lean sketch with a sorry | its level claim, its Beta identity, its mirror, its Gamma test, its Lean statement | one claim half right, three do not hold as written |

### 30.2 The exact condition of the two-flank check (qualifies 29.3)

The check is complete exactly when the window M(cM - 1) does not exceed the lcm of the flanks. It fails only at c = 1 with M odd, on exactly (M - 1)^2 pairs. At every multiple c >= 2 it is complete at every shell: the shell 15015 at c = 2 has the Safe Basis's own flanks 30029 and 30031 and accepts no wrong value. So "lane 2 is what makes it work" is true at c = 1, the seating you use; at c >= 2 the multiple does that job. Section 29.3's sentence is qualified accordingly.

### 30.3 The carry chain on both flanks (your "space between")

The count matrix of n summands in base M is the identity on M - 1 exactly when n! is prime to M - 1, and the signed reversal on M + 1 exactly when n! is prime to M + 1: 553 of 553 pairs each way, n = 2..8, M = 2..80. The "only if" half was open in this record. For n >= 4 every base has a nonzero current, on the edges the other agent names: 111 of 111, of which 21 are one-way edges. The current on (0, n - 2) is (M^2 - 1) q(M) / (n! M^(n-1)) with q of degree n - 4 and the leading coefficient that agent gives, n = 4..9. These are checks of its conclusions, not of its proofs line by line (the paste lost its displayed formulas).

### 30.4 The squares lines are read from both ends

The basis of a line collapses to theta^(2s) x^j with x = q (E(q^2)/E(-q))^24, so a line is a polynomial of degree J in x. The first addresses read it from the constant end (sections 27, 28). The other agent's cusp argument reads it from the top end: for odd s the J coefficients satisfy J equations whose right sides are -4 e times the sum over d | m of chi4(d) d^(s-1). Against the judge: 623 of 623 equations on the 47 odd lines from 18 to 202 squares, and 188 of 188 further equations that include the theta term.

Every rung then has a closed form, generated and not fitted. They equal the other session's fitted P_2 and P_3; P_4 has the predicted coefficients 1 on 17^(s-1) and 4s - 78 on 13^(s-1); the second-last coefficient on s = 4n + 3 lines, which that session had open, is K_(n-1) = (-1)^n 2^(s-19) (7^(s-1) + (4s - 18) 3^(s-1) - 4s + 17). All rungs k = 0..6 equal the judge on 299 of 299 (line, rung) pairs. The s = 4n + 3 form returns 1109416 for the first coefficient of 22 squares, the judge's value, where the 1927 print has 1103272.

This settles my node of section 28: the last coefficient is a pure power of 2 on every line except s = 3 mod 4, where it is 2^(s-7) (3^(s-1) - 1). On even lines the same sum equals minus the numerator of the Eisenstein constant times the sum of d^(s-1) over d | m/2 with (m/2)/d odd: measured on 12 lines in each class, not derived.

### 30.5 Star numbers, pentagonal numbers and the stacking fork

A star number 6n(n - 1) + 1 is 1 mod 36 exactly when n is not 2 mod 3, and then it is 36k + 1 with k a generalized pentagonal number and 24k + 1 = (2n - 1)^2 (n = 1..5000). So the shells 36k whose upper flank is a star number are k = 1, 2, 5, 7, 12, 15, ...: 37, 73, 181, 253, 433, 541. The stacking note continues 37, 73 with k = 3, the number 109; 109 is not a star number and 3 is not pentagonal. The two continuations agree only at 37 and 73. The exponents (m^2 - 1)/24 in the closed form of Ramanujan's f are those same k, and 36k + 1 = (3m^2 - 1)/2. The identity and the fork are mine; what the fork means for the lift is your call.

The note's arithmetic holds, and its seats read K by one subtraction with the multiplier read off the flank (37: -8, 73: -27, 109: 2, 71: -24, 107: 26), 20,000 of 20,000 each. Its "R = 6 alone" holds inside the range it checked; to 6000 there are 13 such radii, the next 36, 156, 240.

The shell M^2 (multiple c = M) has lower flank M^2 - 1 = 30029 x 30031, the product of the two flanks at c = 1 and the arrow's factor, and upper flank M^2 + 1 = 73 x 12353437, which carries the quarter turn (M = 27 on 73).

### 30.6 The source seam: the carry as a one-signed source

On a closed ring the wave operator sums to zero on every field, so a one-signed source alone has no field. That is the closed-space obstruction of the other session's test 3, and it is why the record's source came in plus and minus pairs. With the uniform background the carry is a one-signed source: W h = carry - 1/M has the exact solution h(g) = t(M - t)/(2M), t = (g + 1) mod M, at every one of the 30,030 phases; h is zero only at the wrap; the pull across an interval of half-side r around the wrap is 1 - (2r + 1)/M, the record's mean-pull form in one open direction. With Einstein's form on shells 6, 30, 66 the mean is -1/(M lambda) and the flux 1 + lambda sum_B phi, exactly, and phi minus its mean tends to h minus its mean.

The mirror: this is the potential of a point source on a ring with a neutralising background, a known object. What belongs to the machine is the source (its own carry), the operator (its own wave law on phase fields) and the background (forced by closedness, not chosen).

### 30.7 The lambda notes, sized

- Holds: no potential for a point source on a closed tray; the background 1/V; flux 1 - |B|/V; with a free lambda the mean -1/(V lambda).
- "1/V is never a level": true, for every integer Laplacian (a rational non-integer is not an algebraic integer); det nonzero on rings 3..60.
- "It sits in the gap": not on a ring from V = 40 on; on the Safe Basis ring 27 double levels lie below 1/V. The audit note's repair holds: on a square torus R x R none does, R = 2..1200. With the sign used here (W - lambda) the operator has one sign for every lambda > 0, so nothing resonates either way.
- The difference identity at lambda = 1/V is W(phi - G) = lambda (phi - mean phi), the audit note's form, at every site; the elevation's form holds at no site.
- The multiplier c is the inverse of M on a flank, the K read's two orientations. Put into the rational equation as lambda = -c it gives a singular operator exactly when 6, 4, 3 or 2 divides V (c = 1..4) and an operator with both signs otherwise. The audit note's split holds.
- The elevation's mirror: X -> -X does not exchange the flanks (a lower-flank field stays one). Its test Gamma: I predicted the inverted field would break the wave law; it did not, at any site. The reason: an inverted lower-flank field is again a lower-flank field, and every such field obeys the wave law, so that gate passes for any map inside the flank. My prediction was wrong. What does exchange the two readings is winding reversal at the same phase, inside the midpoint window: 100,000 of 100,000.
- The elevation's first Lean statement is false as written (row sums zero and symmetric do not give a solution: two triangles, or L = 0); it needs "only constants in the kernel".
- Not supported by anything run: that lambda has the value 1/V, that 1/M = 1/R^2 is Einstein's value (a value match at V = R^2; his 1917 paper is not yet read in full), that the two read signs are the origin of a metric signature, or that anything about general relativity is proved. In this record the two flank readings are the two null coordinates g + K and g - K; that is the exact content.

### 30.8 Friction, as test nodes

| Node | Claim | Gate | Status |
|---|---|---|---|
| N-proofs | the other agent's proofs of the carry-chain results, line by line | the full text with its displayed formulas, each step checked | OPEN: conclusions checked, proofs not read |
| N-even | the even-line sum derived, not measured | a derivation at the cusp 1/2 | OPEN |
| N-fork | which continuation of 37, 73 the lift takes: 109 (stacking) or 181 (star numbers) | your ruling, then both seated and read | OPEN |
| N-lambda | a value of lambda fixed by the machine | an equation of the machine that selects it; the 1917 paper read in full | OPEN |
| S1 | point values on the star torus | exact rationals there have about 70,000 digits; a finite field gives the identities, not the sizes | OPEN: needs a big-number run |
| S3 | a cone that responds | the weight has to come from the machine, not be put in by hand | OPEN |

### 30.9 Lens patch (lines for the skill's lens file; not applied by me)

- Self-check: "the exact condition: window M(cM - 1) at most lcm(cM - 1, cM + 1); fails only at c = 1, M odd, on (M - 1)^2 pairs [AUDITED: record section 30.2, run_rj35228zpfy4ddy6vbthh0rws9]".
- The space between: "identity on M - 1 iff gcd(n!, M - 1) = 1; signed reversal on M + 1 iff gcd(n!, M + 1) = 1 [MEASURED: 553 of 553 each]".
- The coefficient step: "a line is a polynomial of degree J in x = q (E(q^2)/E(-q))^24 and is read from both ends; every rung has a generated closed form [MEASURED: 623 + 188 equations, 299 rungs; the cusp argument is another agent's, HYPOTHESIS as a proof]".
- Map: "star numbers that are upper flanks of 36k: k generalized pentagonal [PROVED, three lines; Claude's]".
- Physics: "the carry is a one-signed source with the uniform background; potential t(M - t)/(2M) [MEASURED at every phase; Claude's]".

### 30.10 Logs (run_rj35228zpfy4ddy6vbthh0rws9 and run_2kcnpe6c58b6am8jhf57pa86mw)

```
""" + log1.rstrip() + "\n```\n\n```\n" + log2.rstrip() + "\n```\n"
lead = "\n\n**Section 30 (latest).** Eleven attachments from other sessions taken in and their load-bearing claims rerun. The two-flank check is complete exactly when the window does not exceed the flanks' lcm (so lane 2 matters at c = 1 only). The squares lines are read from both ends, every rung has a generated closed form, and the power-of-2 question of section 28 is settled. The carry is a one-signed source once the uniform background is in, with potential t(M - t)/(2M). Star numbers that are upper flanks of 36k have k pentagonal: 37, 73, then 181, not 109. One prediction of mine failed."
key = 'Results first, 29 December'; i = txt.find(key); j = txt.find('\n', i); txt = txt[:j] + lead + txt[j:]
open(rep, 'w', encoding='utf-8').write(txt.rstrip('\n') + sec)
chk = open(rep, encoding='utf-8').read(); print('report characters', n0, '->', len(chk), '; section 30 present:', '## 30.' in chk, '; 29.3 sentence qualified:', patched)
