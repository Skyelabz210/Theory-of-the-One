# Cell 18 of the session notebook (notebook.ipynb in this folder).
# Fold the correction into the report: reading line, results block, new section 23 with the recorded output
# Run run_5tavttfhn03xt8md1vf48113t6, admitted 2026-12-29 13:57:39 UTC, 0.0 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, hashlib
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache')
REP = 'OP2_winding_report.md'; t = open(REP).read()
assert '## 23.' not in t and '## 22. Not done, 29 December' in t
open(os.path.join(CACHE, 'OP2_winding_report_before_section23.md'), 'w').write(t)
lg = open(os.path.join(CACHE, 'log_space_between.txt')).read().rstrip('\n')

a = '- "Drop the 36/37/73 star lift": three sister trays of modulus 36, 37 and 73, each holding X mod its modulus for the same source X as the Safe Basis, beside lane 17.'
assert t.count(a) == 1
t = t.replace(a, a + ' [Corrected by you on 29 December: it was never 36 and 37 as two trays; it was the space between them. This reading was mine and it was wrong. Section 23.]')

b = '## Results first, 29 December (sections 15 to 22)\n'
assert t.count(b) == 1
add = b + r'''
**Correction received 29 December, 07:53, and what it turned up (section 23).** The object was never 36 and 37 as two trays. It was the space between them. Tested exactly: crossing from a shell M to its upper neighbour M+1 turns the whole carry chain into the complement flip, a pure reversal; crossing to M-1 turns it into the identity. Neither neighbour sees a current. The current sits in the shell and its size carries both neighbours, (M-1)(M+1): 35 x 37 = 1295 at 36, and 30029 x 30031 at the Safe Basis shell. Sections 8, 10 and 17 are arithmetic about trays of sizes 36, 37, 73; they are not about your object.
'''
t = t.replace(b, add)

S23 = r'''
## 23. The space between 36 and 37 (your correction of 29 December, 07:53)

Your words: "It actually never supposed to be 36 and 37 it was the space between 36 and 37 which happened to sit right between a star prime and a star number I saw when research various known number pattern not recognized by science , that where we found the arrow".

**What I had, and it was mine.** 36, 37 and 73 as three sister trays (the reading line at the top of this report), then as three directions (sections 10 and 17). That reading of the object was wrong. The numbers in sections 8, 10 and 17 are still correct arithmetic about trays of those sizes; they are not about your object. Two of today's own results were already pointing there: on the Safe Basis tray 36 is not a direction of its own, and the bare drop does not pass the coverage gate.

**What your record says** (June 2026, the chats "acids arrow" and "Dresden Codex explorer skill development"; recomputed in the block below). The star numbers are 1, 13, 37, 73, 121, 181. The gaps between them are 12, 24, 36. So 36 is itself a space: the ring between the star numbers 37 and 73. And 37 = 36 + 1. The arrow was first seen there as the carry: the reading on 37 goes 36 -> 0 at the step from 36 to 37. I am reading "a star prime and a star number" as 37 and 73; the test below does not depend on that.

**What the space is, exactly (new).** N is the carry chain's count matrix in base M (whole numbers; the transition matrix is N / M^n), F the complement flip.

1. Crossing from the shell M to its upper neighbour M+1 is the substitution M = -1. Read modulo M+1, N is (-1)^n F: a pure reversal of the carry, nothing else.
2. Crossing to the lower neighbour M-1 is M = 1. Read modulo M-1, N is the identity: nothing moves.
3. Neither neighbour sees a current. The current sits in the shell between them, and its size carries both: J = (M-1)(M+1) q / (n! M^(n-1)). At 36 that is 35 x 37 = 1295, and the current on 0 -> 2 at four summands is 1295/6718464. At the Safe Basis shell it is 30029 x 30031 = 901800899.
4. The neighbour reads cleanly exactly when n! is prime to it: 184 of 184 chains inside that condition, 0 of 465 outside it, on each side. 37 is prime, so it reads the flip for every n up to 36. 35 = 5 x 7 reads the identity only up to n = 4. At the Safe Basis shell 30029 is prime and 30031 = 59 x 509: clean reads for n = 2..58, and the flip fails at n = 59.

These are the M = 1 and M = -1 zeros of section 15, now seen as reads. They agree with your statement of 3 August that the anchors M+1 and M-1 realize the two orientations, and they sharpen it for the carry chain: the lower one reads rest, the upper one reads reversal, and the one-way current is what neither of them can see.

Proof of 1 and 2 inside the condition. N_ij is a sum of binomials C(n-1-i+(j+1-r)M, n). When n! has an inverse modulo the neighbour, a binomial depends only on its top modulo the neighbour, so M may be replaced by -1 or by 1. Section 20 shows the polynomial chain at M = -1 is (-1)^n F and at M = 1 is the identity for n = 2..40; the run below checks the Safe Basis shell directly to n = 58.

The mirror. In base ten the two neighbours are 9 and 11: casting out nines and the alternating-sum test for eleven are these two reads on single numbers. What is yours on this axis: the pair of neighbours as the two orientations, and the space between as where the carry fires and the arrow shows.

**What it changes going forward (my proposal; your call).** Nothing more gets built on trays 36, 37, 73. The same space exists at every shell, since M = -1 modulo M+1 for every M. On the Safe Basis it is 30030 -> 30031 and the star anchors cM + 1, which is where section 17 had already ended.

| Node | Claim | Test | Gate | Status |
|---|---|---|---|---|
| N14 | A neighbour reads cleanly only when n! is prime to it | The "if" half is proved above; the "only if" half is measured, 465 of 465 on each side | A proof of "only if" | PENDING |
| N15 | The gravity question on the space, not on trays | Put section 10's question to the shell and its anchors cM + 1 | Your construction | WAITING on you |

Exact output (run_qzsebd83wby1k0rhxnfb73jf2k, cloud copy):

'''
t = t.rstrip('\n') + '\n' + S23 + '```\n' + lg + '\n```\n'
open(REP, 'w').write(t)
print(len(t), hashlib.sha256(t.encode()).hexdigest())
print([l for l in t.split('\n') if l.startswith('## ')][-3:])
i = t.index('**Correction received'); print(t[i:i+900])
