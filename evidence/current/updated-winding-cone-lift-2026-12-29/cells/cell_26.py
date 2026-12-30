# Cell 26 of the session notebook (notebook.ipynb in this folder).
# Append section 25 (the updated winding, with the three run logs in full) to the running report
# Run run_06b5r4zn78r0nb761hgjpqw1jv, admitted 2026-12-29 14:48:12 UTC, 0.0 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, shutil, hashlib
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache')
rep = 'OP2_winding_report.md' if os.path.exists('OP2_winding_report.md') else '/home/claude/results/OP2_winding_report.md'
txt = open(rep, encoding='utf-8').read(); n0 = len(txt)
assert '## 24.' in txt or '24. ' in txt, 'section 24 not found'
assert '## 25.' not in txt, 'section 25 already present'
shutil.copyfile(rep, os.path.join(CACHE, 'OP2_winding_report_before_section25.md'))
logs = {}
for nm in ('log_winding_laws.txt', 'log_ramanujan_flanks.txt', 'log_gravity_on_the_cone.txt'):
    b = open(os.path.join(CACHE, nm), encoding='utf-8').read(); assert len(b) > 1500, nm; logs[nm] = b
sec = f"""

## 25. The updated winding: both flanks held together, the laws they give, Ramanujan's f on them, and gravity (29 December, after section 24)

Your message of 08:24: Ramanujan deserves the attribution and the name should know its context (the tail of gravity); a white paper on the updated winding; whether the winding is still derived by the modular subtraction; what other observables, functions, truths or laws appear; what about gravity.

**Name.** Working name: **Ramanujan cone lift**. It replaces my working name "flank lift" of section 24. "Lower flank" and "upper flank" stay as my words for the two neighbours of a shell. The name is yours to change; alternates I offered: Ramanujan interval lift, Ramanujan winding.

**White paper.** "The updated winding: white paper" (a doc in this conversation). This section is the record behind it: the three run logs follow in full.

**The subtraction.** Still one modular subtraction, on each side: K = u - g mod (M-1) on the lower flank, K = g - v mod (M+1) on the upper flank (g primary reading, u and v flank readings). These are the predecessor and successor cases of your adjacent-anchor read (canon: `formal/universal/StarLift.lean`, positive_adjacent_congruence, negative_adjacent_congruence, adjacent_orientations). I applied the read; I did not re-test K-Elimination. Your canon's own check scripts passed 14 of 14 and 17 of 17 (run_cr6kvfk76nc9r5v1s9h5107bqg).

**What appears with the second flank (each line is in the logs below).**

1. Midpoint: inside the window K <= g <= M-2-K the flanks alone give g = (u+v)/2 and K = (u-v)/2.
2. Null steps: step M+1 leaves the upper flank reading fixed; step M-1 leaves the lower one fixed.
3. Wave law: every field F[u] + H[v] satisfies field(X+1) + field(X-1) = field(X+M) + field(X-M). It is the identity U + U^-1 - U^M - U^-M = -U^-M (U^(M-1) - 1)(U^(M+1) - 1) in the step U.
4. Cone: under the wave law a disturbance moves at most one phase step per winding.
5. Energy: an exact conserved whole number for the wave law.
6. Composition: multiplying sources multiplies each flank reading; g^2 - K^2 multiplies; the ratio winding/phase combines by (x+y)/(1+xy).
7. The mirror: the lower flank reading is the digit sum of the source in base M and the upper is the alternating digit sum (in base ten: casting out nines and elevens). What is not in that old check is what the two give held together on locked trays: 3, 4, 5.
8. Ramanujan's f on the flanks: its exact value (the closed form of section 19, measured, proof open) carries the flank's own sign, because every shell is a multiple of 3. His own letter of 12 January 1920 says f is bounded at the odd orders; the flanks are odd orders.
9. His 1919 condition 24 lambda = 1 (mod delta) says delta divides the lower flank of the shell 24 lambda; Euler's product is nonzero exactly where the upper flank 24n+1 is a square.
10. Each lane has its own flank trays M - e_p and M + e_p (e_p the lane idempotent); they overlap the Safe Basis and read classes of K: lane 2: K mod 3; lane 3: K mod 5; lane 5: K mod 4 and 6; lane 7: K mod 13; lane 11: K mod 5 and 17; lane 13: K mod 10 and 16.
11. The shell multiple c is the slope of the cone: c windings per phase step.
12. Open directions: with both flanks seated at shells 1, 8, 27, exactly three are open for half-sides 254 to 1519 (36 to 74 with upper flanks alone, section 20).

**Gravity.** Supplied by the update: the cone; a field equation that is not chosen (the wave law is an identity; section 18 had to assume locality); the potential equation as the winding-independent case; the pull of a switched-on source arriving at the cone speed and then equal to the static pull; a condition on direction weights (bounded only when they sum to at most 1: at weight 1 in three directions the field has 57 digits by winding 60, at 1/3 it never exceeds 0.333). Not supplied: a source law; the inverse-square fall-off (one direction gives a pull that does not weaken with distance; three open directions are needed, and the solve on them is not done); a cone that responds to a source. In one phase direction plus winding Einstein's equations have no content, and a potential on a fixed cone attracts without bending light. My hypothesis, not a result: the shell multiple c varying with position is the candidate for the cone's response.

**Friction, as test nodes.**

| Node | Claim | Pass / fail | Status |
|---|---|---|---|
| T1 | In three open directions the static potential of a point source falls as 1 over distance | distance x potential stays inside a band stated before the run, exact fractions / it drifts out | PENDING |
| T2 | One named reading of the machine acts as the source | one coupling for every source / coupling set per source | PENDING, needs your construction |
| T3 | The shell multiple c varies with position near a source | a null path bends / it stays straight | HYPOTHESIS (mine) |
| T4 | Multiplying by a source with g^2 - K^2 = 1 maps cone edges to cone edges | both edge steps kept / either not | PENDING |
| T5 | The closed form for f holds at every odd order prime to 3 | a proof / one order where it breaks | PENDING |
| T6 | The three logs reproduce on penguin | equal hashes / any difference | BLOCKED (penguin has not reconnected) |

**Sources read for the attribution.** Ramanujan, Some properties of p(n), 1919 (https://ramanujan.sirinudi.org/Volumes/published/ram25.html); Ramanujan's letter to Hardy of 12 January 1920 (https://www.imsc.res.in/~rao/ramanujan/newnow/lastletter.pdf).

### 25.1 Log: the laws (run_23w206nynbyb96ts1wnq6tnzw0)

```
{logs['log_winding_laws.txt'].rstrip()}
```

### 25.2 Log: Ramanujan's f on the flanks, and the two flanks of 24n (run_kqbay3c4bpnm74x8y7b68e736x)

```
{logs['log_ramanujan_flanks.txt'].rstrip()}
```

### 25.3 Log: gravity checks (run_herxhf70xz87xbfep32pgpxm6n)

```
{logs['log_gravity_on_the_cone.txt'].rstrip()}
```
"""
lead = "\n\n**Section 25 (latest, 29 December): the updated winding.** The winding is still one modular subtraction, now on each side of the shell (your adjacent-anchor read in both orientations). Held together the two flanks give a cone, a wave law, an exact energy, a composition law, and a flank pair for every lane; Ramanujan's f carries the flank's own sign on each flank. For gravity the update supplies the cone, the wave law and the potential equation; the source law, the inverse-square fall-off and a cone that responds are not supplied. Working name: Ramanujan cone lift."
key = 'Results first, 29 December'
i = txt.find(key)
if i >= 0:
    j = txt.find('\n', i); txt = txt[:j] + lead + txt[j:]; print('lead paragraph inserted after the line that holds:', key)
else:
    print('lead marker not found; lead paragraph not inserted')
txt = txt.rstrip('\n') + sec
open(rep, 'w', encoding='utf-8').write(txt)
chk = open(rep, encoding='utf-8').read()
print('report:', rep, '; characters', n0, '->', len(chk), '; sections present:', [k for k in ('## 23.', '## 24.', '## 25.', '### 25.3') if k in chk], '; sha256', hashlib.sha256(chk.encode()).hexdigest()[:16])
print('log sizes:', {k: len(v) for k, v in logs.items()})
