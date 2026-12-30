# Cell 37 of the session notebook (notebook.ipynb in this folder).
# Check the 22-squares line against the repo's 1927 print text, derive the tower digit from one reading, and append both to report section 27
# Run run_k69395q36bexnmcmv8sjk3b5cq, admitted 2026-12-29 19:24:22 UTC, 0.0 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, shutil
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache')
out = []
def P(s=''):
    print(s); out.append(s)
src = '/home/claude/w/repo/Theory-of-the-One-main/evidence/current/ramanujan-collected-papers-2026-12-26/source/by_paper/P18.txt'
try:
    L = open(src, encoding='utf-8', errors='replace').read().split('\n')
    for i in (1655, 1657, 1659):
        P(f'repo 1927 print text, P18.txt line {i}: {L[i-1].strip()}')
    P(f"line 1657 holds 1103272 and 821888: {'1103272' in L[1656] and '821888' in L[1656]}")
except Exception as e:
    P(f'repo file not readable from the cell: {type(e).__name__}')
jk1, jk2, pk1, pk2, m = 1109416, -944768, 1103272, -821888, 20
P(f'judge - printed first coefficient: {jk1 - pk1} = 2^13 - 2^11 = {2**13 - 2**11}: {jk1 - pk1 == 2**13 - 2**11}')
P(f'printed - judge second coefficient: {pk2 - jk2} = 20 x 6144 = {20*6144}: {pk2 - jk2 == 20*6144}')
P(f'V(2) from the printed pair {pk2 + m*pk1}; from the judge pair {jk2 + m*jk1}; equal: {pk2 + m*pk1 == jk2 + m*jk1}')
P(f"repo's exact identity (2218832, -1889536) = 2 x judge pair: {(2218832, -1889536) == (2*jk1, 2*jk2)}")
P(f'21 x 30 mod 37 = {21*30 % 37}; -30 mod 37 = {-30 % 37}')
first = [1, 4, 3, 36, 27, 13, 9]; dig = [(7*r) % 37 for r in first]
P(f'tower digits from the first reading alone, 7 x reading mod 37: {first} -> {dig}; equal to 7, 28, 21, 30, 4, 17, 26: {dig == [7, 28, 21, 30, 4, 17, 26]}')
rep = 'OP2_winding_report.md' if os.path.exists('OP2_winding_report.md') else '/home/claude/results/OP2_winding_report.md'
txt = open(rep, encoding='utf-8').read(); n0 = len(txt)
assert '## 27.' in txt and '### 27.2' not in txt
shutil.copyfile(rep, os.path.join(CACHE, 'OP2_winding_report_before_27_2.md'))
add = """

### 27.2 The 22-squares line in the repo's 1927 print text, and the tower digit from one reading

The text of the 1927 Collected Papers in your Theory-of-the-One repo carries the same pair as the web copy. The catalog note beside it (catalog/P18.json; algorithms/P18.py line 2069) says the coefficients "do not match 1/2 of the exact values (1109416, 944768) and may be garbled". The step test answers that note: the two printed numbers are tied to each other by the step with the same V(2), and two copies agree, so this is no scan error. The first coefficient has 2^13 where 2^11 belongs and the second was derived from it by a correct step. The judge's pair is half of the exact identity already in the repo's checks of this paper.

Because the step per lap is 21 at every lift, each tower digit is 7 times the first reading modulo 37. The second observation is then needed only to confirm the 21.

Open: the 1916 first printing was not checked; other tables were not searched for the same inherited pattern; for 26 squares and more the error term has more than two terms, so the step is tested at the first two addresses only; the step 21 is measured at lifts 1 to 7 and not proved for every lift.

```
""" + '\n'.join(out) + "\n```\n"
open(rep, 'w', encoding='utf-8').write(txt.rstrip('\n') + add)
chk = open(rep, encoding='utf-8').read()
print('report characters', n0, '->', len(chk), '; 27.2 present:', '### 27.2' in chk)
