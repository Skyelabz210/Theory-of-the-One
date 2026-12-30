# Cell 21 of the session notebook (notebook.ipynb in this folder).
# Add section 24 (the flank lift, definition, seating, exact output, test nodes) to the report
# Run run_chjtpb1g4256eq6c9p49xtn2da, admitted 2026-12-29 14:16:19 UTC, 0.0 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, hashlib
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache')
REP = 'OP2_winding_report.md'; t = open(REP).read()
assert '## 24.' not in t and '## 23. The space between 36 and 37' in t
open(os.path.join(CACHE, 'OP2_winding_report_before_section24.md'), 'w').write(t)
lg = open(os.path.join(CACHE, 'log_flank_lift.txt')).read().rstrip('\n')
ck = open(os.path.join(CACHE, 'log_flank_lift_checks.txt')).read().rstrip('\n')

b = '**Correction received 29 December, 07:53, and what it turned up (section 23).**'
assert t.count(b) == 1
top = r'''**The corrected lift, 29 December 08:05 and 08:10 (section 24).** Working name: flank lift, the shell with the space on both of its sides. Two reads of K, one subtraction each, opposite signs, no inverse: K = c (s_lo - g) on the lower flank cM - 1 and K = c (g - s_up) on the upper flank cM + 1. Tested in CRAM under the instance contract: 1,600,000 of 1,600,000 reads exact; the two reads check each other; any fault in the shell value makes them disagree and a single wrong lane is located and corrected from them (700,000 of 700,000). Your seating, each flank a composite sister with a lane (5 below, 13 above, each its own tray), leaves the read unchanged and gives each tray an arithmetic lock: no sister needs a source tag any more.

'''
t = t.replace(b, top + b)

S24 = r'''
## 24. The corrected lift: the flank lift (your messages of 29 December, 08:05 and 08:10)

Your words, 08:05: "Correct my star lift with this mechanic used to correct it , you can even name it something else so we don't hit a naming collision then test it in CRAM". And 08:10: "What if we added them in as composites in sister treys with 5 and 13, each with its own Trey , if I was reality and building with the atoms of the universe this us how I'd do it".

**Name.** Flank lift: the shell and both of its flanks. A working name, mine; rename it freely. I searched your chats for flank lift, gap lift, between lift, straddle lift and span lift and found none. It does not reuse star lift, mirror anchor, mirror tower or doubling tower, which are in your record.

**What is corrected.** The star lift as it has been written and run is a shell and one neighbour, the +1 side: one read of K, one sign. Your own description of it is a lift that wraps to 0 +- 1. The flank lift takes the space on both sides of the shell as the object. Nothing in it is a pair of numbers; it exists at every multiple of the shell.

**Definition.** M is the Safe Basis shell, 30030, and cM any multiple of it. The lower flank is cM - 1, the upper flank cM + 1. With g the primary reading and s_lo, s_up the readings on the two flank trays:

    K = c (s_lo - g)   modulo cM - 1
    K = c (g - s_up)   modulo cM + 1

Why: X = g + M K. On the lower flank cM = 1, so c X = c g + K. On the upper flank cM = -1, so c X = c g - K. These are your contract's star-anchor read, K = e c (r - s), taken with both signs e at the same c and held as one object. One subtraction each; the only multiplier is c; no inverse and no stored constant.

**Seating, as you proposed.** I read "them" as the two flanks. Each goes in as a composite sister with a lane, in its own tray: 5 x (cM - 1) and 13 x (cM + 1). Run beside the bare seating (each flank its own coprime tray) and the swapped one (13 below, 5 above):

| | bare | yours: 5 below, 13 above | swapped |
|---|---|---|---|
| The two reads of K | exact | exact, identical | exact, identical |
| Inverse needed by the contract's overlapping-sister read | none | -e c p, by inspection | -e c p, by inspection |
| Sisters that need a source tag | 8 | 0 | 0 |
| Flank tray stepped alone by 1: refused by the gates | 0 of 200,000 | 200,000 | 200,000 |
| Foreign reading on the lower tray: refused by arithmetic | 0 | 160,070 (4/5) | 184,560 (12/13) |
| Foreign reading on the upper tray: refused by arithmetic | 0 | 184,560 (12/13) | 160,070 (4/5) |
| The same faults caught by the two reads disagreeing | 199,994 | 199,994 | 199,994 |

So your seating changes nothing in the read and adds a lock. A composite tray holds the same X mod flank, plus X mod its lane, and the lane part must match the primary. No flank is a coprime sister any more, so the source tag and the coprime defect formula are not needed for them, and the lift's own trays guard lanes 5 and 13. Which lane sits below and which above only moves the stronger lock (12/13) from one side to the other. At the place you first saw it the same seating is already in your record: 35 = 5 x 7 lies inside lanes 5 and 7, and 37 with 13 is 481, one of your standard seven.

**What the two flanks give that one neighbour cannot** (seating: yours; 200,000 sources each at its own offset, all trays stepped together, K read only at the boundary).

1. Two reads that check each other. Inside the common window (windings below the lower flank) the two reads are equal: 200,000 of 200,000. A stale reading or a foreign one on either flank shows as a disagreement: 200,000 and 199,994 of 200,000 (the 6 are chance agreements, 1 in 30029).
2. The shell is checked too. A fault d in the shell value moves the lower read to K - c d and the upper to K + c d. Their mean is still K and half their difference is c d. So any fault in the shell value makes the two reads disagree, and a single wrong lane is located and corrected from the two flank reads alone: 700,000 of 700,000 over all 35 single-lane faults, and 20,000 of 20,000 by separate code. No two of the 36 candidates can agree on both flanks.
3. Steps. The shell step leaves g alone, moves c s_lo by +1 and c s_up by -1, and both reads of K go up by one. The engine step moves every reading by +1.
4. Reversal. Reversing the winding (the source g - K M) reflects every sister reading about the shell reading, s -> 2g - s, on all 15 trays, and changes the sign of both reads. On the flanks s (2g - s) = g^2 - K^2, and M^2 = 1 on both.
5. It does not stop at one size. The same two reads hold around c = 2, 8, 27, around the product of the three neighbours (M-1) M (M+1), whose flanks have 14 digits, and around the next one, with 41 digits. Each step cubes the shell. All inverses stay by inspection.
6. Nothing is lost. At shell 36 over the whole window 35 x 36 x 37 = 46,620 every state has its own triple of readings. Drop the lower flank and 35 states share each reading; drop the upper, 37; drop both, 1295 = 35 x 37, the same factor the arrow's current carries (section 23).

Three mutants fail as they must: signs swapped, multiplier c + 1, a flank at distance 2 (each exact on at most 7 of 200,000, by chance).

My reading, not a result: at c = 1 the lower flank holds g + K and the upper holds g - K, and their product is g^2 - K^2. With the phase as position and the winding as time that is the shape of an interval, and M is a square root of 1 on both sides. It is a node below, for the temporal work.

**Friction, as tests.**

| Node | Claim or friction | Test | Gate | Status |
|---|---|---|---|---|
| N16 | The two reads can be compared only inside the common window; outside it each flank holds its own class of K, and comparing classes needs a join, which your second axiom excludes | Choose c so the window covers the sources (it grows with c: 14 digits at c = M^2 - 1), or find a comparison that stays a subtraction | An agreement check exact for every source in a declared window | HOLDS inside the window; the window is a dial |
| N17 | A flank tray stepped alone by a multiple of its lane passes the lane lock (0 of 200,000 refused) | The two reads disagree | 200,000 of 200,000 caught | MEASURED: caught by the disagreement only |
| N18 | The contract's coprime defect formula on a lower flank | As written (sign +1) it passes every valid source only on lane 2; with the flank's own sign e it passes on all six | Passes every valid source | MEASURED; matters only in the bare seating; your ruling |
| N19 | The mirror: one wrong residue corrected by two extra moduli is a known count for redundant check moduli | Axis: single-lane correction with two extra trays. Conditions: sources inside the common window, 35 fault kinds. Where the difference lives: both check trays are read by one subtraction with opposite signs and no inverse, the same two trays are the K reads, and in your seating they are lane locks as well | Stated in full | SCOPED |
| N20 | g + K and g - K on the two flanks as the two light-cone readings of the cylinder | Carry it into the exact Schrodinger and cylindrical-time work and see whether the Cayley step or the winding sum is simpler in those two readings | A statement that is shorter there | HYPOTHESIS_ACTIVE |
| N15 | The gravity question on the space, not on trays | Unchanged from section 23 | Your construction | WAITING on you |

Exact output (run_dzzgted8366p2p7qr4ja9pemj4, cloud copy):

'''
t = t.rstrip('\n') + '\n' + S24 + '```\n' + lg + '\n```\n\nSecond route, separate code in a fresh kernel (run_eezhct6hfbw7aneh3xb6gtt0np):\n\n```\n' + ck + '\n```\n'
open(REP, 'w').write(t)
print(len(t), hashlib.sha256(t.encode()).hexdigest())
print([l for l in t.split('\n') if l.startswith('## ')][-2:])
