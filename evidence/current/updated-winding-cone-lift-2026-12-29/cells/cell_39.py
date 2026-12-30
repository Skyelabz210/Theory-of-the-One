# Cell 39 of the session notebook (notebook.ipynb in this folder).
# Append section 28 (the 30-squares paste rerun and the squares lines as full chains) with its log to the running report
# Run run_amk0jzxajmp5b9ezwh9nf7w4hy, admitted 2026-12-29 19:41:22 UTC, 0.0 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, shutil
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache')
log = open(os.path.join(CACHE, 'log_squares_chain.txt'), encoding='utf-8').read()
assert 'KILL conditions hit: 0 []' in log
rep = 'OP2_winding_report.md' if os.path.exists('OP2_winding_report.md') else '/home/claude/results/OP2_winding_report.md'
txt = open(rep, encoding='utf-8').read(); n0 = len(txt); assert '### 27.2' in txt and '## 28.' not in txt
shutil.copyfile(rep, os.path.join(CACHE, 'OP2_winding_report_before_section28.md'))
sec = """

## 28. The 30-squares paste rerun, and every squares line as a chain of steps (29 December, 13:33)

Your message: the pasted "30-squares line" results (items 1 to 5) and an attached note on the move behind them. The pasted items were rerun on the independent exact judge, in the form that can fail, and the line was then carried past its second coefficient.

**The pasted items.** Items 1, 2 and 4 reproduce: K1 = 5980796664, K2 = -42401497344, V(2) = 172907182560, and the upper flank 37 reads 3. The lower flank 35 reads 24. Items 1 and 4 are one equation written twice, and item 2 follows from it on tray 37.

**Item 3 in the form that can fail.** As pasted, item 3 uses the true first coefficient, and then it holds on every tray as soon as the integer relation holds; no single tray can fail it. With a supplied first coefficient q (your coefficient_step_iff), the reading is right exactly when q = K1 modulo b/gcd(36, b): exact on every class of all 13 pasted trays, 62,910 wrong classes, none reads right. Trays 2, 3 and 36 read right for every q. Tray 36 is the multiplier itself: it sees nothing of the first coefficient, and both of its flanks read it.

**Item 5 with planted errors.** 40 planted errors on 13 trays, 520 cases: the inherited second coefficient reads wrong exactly when the period does not divide the error, 520 of 520. "Always invisible on lanes 2 and 3" is true of the second coefficient; the slip in the first coefficient itself still shows there unless 2 or 3 divides it.

**The line past its second coefficient.** The line for 2s squares has floor((s-1)/4) coefficients, and product j has exponents 4s - 24j and 24j - 2s (the rule of your repo's algorithm file for Table VI; Ramanujan's section 25 says the form can be shewn by the theory of elliptic functions, and his table stops at 24 squares). The 30-squares line has three: K3 = 1224439808, with multipliers 36, 12, -12. The second step reads K2 on lanes 11 and 13 (3 and 2), the third reads K3 on lanes 11 and 13 (9 and 7), and address 4, which fixed nothing, gives -12 K3 exactly.

**Every line, 18 to 64 squares.** 24 lines; 192 addresses after the ones that fix the coefficients, 0 mismatches; 108 of 108 lines with one coefficient moved by 1 are caught; the last coefficient is read on both flanks of the last multiplier from an address the fit never used, 46 of 46.

**The printed 22-squares pair.** It reproduces the judge at address 2 only, of addresses 1 to 10. The step carried the slip through that one address and nowhere else.

**The 37 in the left factors, second route.** By exact Bernoulli numbers from tangent numbers (the tower run used power sums): for weights 32 + 36 j the readings are 1, 22, 6, 27, 11, 32, 16, 0, 21 = 1 + 21 j mod 37, nine consecutive laps. The left factor of the line for 64, 136, ..., 496 and 640 squares carries 37 once, and that of the 568-squares line twice. Lift 2 readings at weights 284 and 1616 are 4 and 25, as in the tower log.

**Friction.** The form beyond 24 squares is tested at 8 addresses per line, not proved here. Lines above 64 squares were not run. Seen and not tested: the last coefficient is a pure power of 2 on the lines for 18, 20, 24, 26, 28 and 32 squares and not on 22 and 30. The attached note's history (Watson, Zwegers, Folsom, Ono and Rhoades) was not tested here; in this record only Ramanujan's own statements were checked. The note states the inverse-square law as settled; in this record the mean pull over a box is exact (section 26) and point values are open. The note's word "finite" for the machine is its author's and is not used in this record.

### 28.1 Log (run_wprz17jep4ewmmbwexescjj77f)

```
""" + log.rstrip() + "\n```\n"
lead = "\n\n**Section 28 (latest).** The pasted 30-squares results reproduce; in the form that can fail, 62,910 wrong classes on the pasted trays, none reads right, and tray 36 itself is blind while both flanks read. The line has a third coefficient (1224439808; steps 36, 12, -12, the last two read on lanes 11 and 13). Every line from 18 to 64 squares holds at 192 later addresses with 0 mismatches. The tower's first two lifts are confirmed by exact Bernoulli numbers."
key = 'Results first, 29 December'; i = txt.find(key); j = txt.find('\n', i); txt = txt[:j] + lead + txt[j:]
open(rep, 'w', encoding='utf-8').write(txt.rstrip('\n') + sec)
chk = open(rep, encoding='utf-8').read(); print('report characters', n0, '->', len(chk), '; section 28 present:', '## 28.' in chk)
