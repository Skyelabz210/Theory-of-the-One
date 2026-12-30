# Cell 34 of the session notebook (notebook.ipynb in this folder).
# Append section 26 (the afternoon's experiments, with their six run logs in full) to the running report
# Run run_2sfhpmmdq71vd7h6anhfk3wavn, admitted 2026-12-29 19:02:15 UTC, 0.0 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, shutil, hashlib
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache')
rep = 'OP2_winding_report.md' if os.path.exists('OP2_winding_report.md') else '/home/claude/results/OP2_winding_report.md'
txt = open(rep, encoding='utf-8').read(); n0 = len(txt)
assert '## 25.' in txt and '## 26.' not in txt
shutil.copyfile(rep, os.path.join(CACHE, 'OP2_winding_report_before_section26.md'))
names = [('26.1 Proof support for the closed form (run_2p7eswrf0sydxhjc7qvvrg50r0)', 'log_closed_form_proof.txt'), ('26.2 Distance law, source, composition: T1, T2, T4 (run_aw4fh17mt6d2hhtmrx7v87nj1j)', 'log_gravity_T1_T2_T4.txt'), ('26.3 The transfer lead on the Safe Basis (run_38pa4vqv6fad8hfgh564hzk1q3)', 'log_ramanujan_transfer.txt'), ('26.4 Cone response and the Schrodinger equation (run_8bgqv0rzsb4ggt7pj7q331bdme)', 'log_T3_and_schrodinger.txt'), ('26.5 Cone response, summed over windings (run_jc6xrahm4trnh1ff70hqq4rhcq)', 'log_T3_fluence.txt'), ('26.6 Archimedes: sections of the cone (run_4591w9f8rka8s4a5tvkatv2q7r)', 'log_archimedes_sections.txt')]
logs = []
for title, nm in names:
    b = open(os.path.join(CACHE, nm), encoding='utf-8').read(); assert len(b) > 1200, nm; logs.append((title, b.rstrip()))
sec = """

## 26. The afternoon of 29 December: the proof of the closed form, the gravity experiments T1 to T4, the Schrodinger equation on the cone lift, and the two leads (transfer factors; Archimedes)

Your messages: "Continue and see what can"; then the pasted gravity plan with "Run all the experiments and any you can decern, and see about the Schrodinger"; then two pasted leads (Ramanujan's f in a cyclic algebra with a transfer factor by phase order; Archimedes' sphere, cylinder and cone). The pasted texts were treated as plans to run, not as results. Every number below is from the six logs that follow.

**1. The closed form of section 19 is proved, through Ramanujan's own identity (lost notebook, page 37; proved by Andrews and by Fine).** At a = -1 the identity reads: sum q^n/((1+q)...(1+q^n))^2 = 2 sum chi(m) q^((m^2-1)/24) - ((1-q)(1-q^3)...)^2 sum (-1)^n q^(n(n+1)/2), chi(m) = +1, -1 for m = 1, 5 mod 6. Checked as whole-number series to q^2000. Letting q go to 1/z at odd order h: the left side is (4/3) W_h(z) (each lap a quarter of the last; one lap equals W_h by the reflection (1+z)...(1+z^(h-1)) = 1); the last term dies; the first becomes the regularized value. Result, for EVERY odd h (multiples of 3 included): (4/3) W_h(z) = 2 sum_{m=1..6h} chi(m)(1/2 - m/(6h)) z^(-(m^2-1)/24). A three-case lemma turns this into the window form when 3 does not divide h (checked on 1,503,001 residues). Standing: the three limits are given with their reasons, not written out in full; the statement is checked from the definition on 153 odd orders. This closes node N7b and the odd half of N7c.

**2. Even orders (measured, no proof here).** The compensated value -4 W_h(z) equals the same sum with period 12h: every even h from 2 to 200, 0 failures. So one sum, 2 sum_{m=1..12M} chi(m)(1/2 - m/(12M)) U^(-(m^2-1)/24) with U^M = 1, carries f on the whole Safe Basis ring: 3024 nonzero coefficients; f at the 15015 phases that do not move lane 2, the compensated value at the 15015 that do. Lane 2 is the pole lane.

**3. The transfer lead.** At a phase of odd order d the lap factor of f over N = 15015 is 4^(-N/d) (all 32 orders). Over the unbroken shell M the lap is the winding: T_n = T_g 4^(-(M/d) K), K by one subtraction on a flank, so a term 30028 laps out is read without stepping. phi has 2^(-N/d); chi has 1 unless 3 divides d (lane 3 switches it); psi has a zero factor at every odd order.

**4. T1, the distance law.** Exact: the total outward pull across the box of half-side r around a unit source is 1 whatever the far boundary, so the mean pull is 1/2, 1/(4(2r+1)), 1/(6(2r+1)^2) in 1, 2, 3 open directions. Seven exact solves; on lanes 7, 11, 13 with the background it is 1 - (2r+1)^3/1001 under the real lane steps. With the lift seated at shells 1, 8, 27: three open directions (inverse square) for half-sides 254..1519, two for 1520..15013, one for 15014..405403. NOT settled: the pull at a point. My prediction that the spread of r(r+1)(phi(r)-phi(r+1)) would shrink from boundary 10 to boundary 12 FAILED (814 against 925 hundred-thousandths). The boundary is too near and this exact solver cannot go far enough. Off by one, not wrong: the law holds for the mean; the point values need a larger exact solve.

**5. T2, the source.** W K = [g = M-1] - [g = 0] on 204,000 of 204,000 sources: the winding field obeys the wave law with a source, and the source is the carry (= carry(X,1) - carry(X-1,1)). g, u, v add and multiply on every pair; K adds on 100,136 of 200,000 and its defect is the carry, which obeys the cocycle rule on all triples; g^2 - K^2 composes on 0 of 5,000. So the strength is derived (one unit per wrap), not assigned. Friction: the carry comes in pairs of opposite sign; mass has one sign. Open.

**6. T3, the cone's response.** As the machine stands: none (same edge steps at windings below 5 and above 9 x 10^12). Hypothesis (mine): a disc of sites with shell multiple 2. The beam is displaced, mirror-exact, control exactly zero, larger for the larger disc; but AWAY from the disc (-8.984 steps at one winding; -0.090, -0.451, -2.606 summed over windings on three screens), with a delay (share arriving late at x = 70: 0.498 without, 0.669 with). An abrupt doubling acts as an obstacle. Gravity pulls a beam in. Next test: a multiple that changes gradually.

**7. T4, composition.** Multiplying by a source keeps each edge family of the cone and maps flank fields to flank fields (204,000 of 204,000): a symmetry of the wave law, 884,744,992 invertible scalings, and in whole numbers only (1, 0) has g^2 - K^2 = 1. It belongs to the cone, not to a source.

**8. The Schrodinger equation.** On flank fields (U + U^-1)^k = (U^M + U^-M)^k for k = 1..10: the hop Hamiltonian of the phase equals the hop Hamiltonian of the winding, and the wave law is that equality. The two flanks coupled with the coin 4/5, 3/5 give an exactly unitary walk (probability exactly 1 for 300 windings) inside the cone, each component obeying the wave law with weight 4/5: winding hop = 2/5 + (4/5) phase hop. A weight below the bound is a mass; the slow envelope obeys Schrodinger's equation with mass 3/4 (derived on paper, not tested). One exact Cayley step on a ring of 37 is nonzero on all 37 sites: the exact Schrodinger step has no cone; the lift adds it.

**9. Archimedes.** Whole-number sections of the cone: cone over cylinder (T+1)/(2T+1), (2T^2+4T+3)/(3(2T^2+2T+1)), and 1/4 in the limit for 1, 2, 3 open directions; sphere section = cylinder minus double cone = 4(T(T+1) - t(t+1)), totals tending to 1 : 2 : 3; the total field of a steady source is K(K+1)/2 in every geometry, with running total (T+2)/(3(T+1)); on the trays 36 x 37 x 73 the sections are open to winding 17 and the first wrap is one site short (8472 against 8473); a source is a point of the spiral r = X/M. Exact identities of the cone's geometry; no gravitational law by themselves.

**Not done.** Point values of the potential far from the boundary; the carry as mass; a gradual shell multiple; the Schrodinger limit with an exact error bound; the limits of the proof written out in full; even orders proved; the 17 functions beyond the four third-order ones; nothing rerun on penguin (it has not reconnected).
"""
for title, b in logs: sec += f"\n### {title}\n\n```\n{b}\n```\n"
lead = "\n\n**Section 26 (latest, afternoon of 29 December).** The closed form of section 19 is proved through Ramanujan's lost-notebook identity and extended to every odd order; one sum carries f on the whole Safe Basis ring, with lane 2 as the pole lane. Gravity: the distance law is exact for the mean pull (inverse square in three open directions); the carry is derived as the source of the winding field; the cone does not respond, and an abrupt change of shell multiple pushes a beam away; multiplication is a symmetry of the wave law. Schrodinger: the wave law is the equality of the hop Hamiltonians of phase and winding; coupling the flanks gives a mass. Archimedes' one third and two thirds appear as exact section sums of the cone."
key = 'Results first, 29 December'; i = txt.find(key); assert i >= 0
j = txt.find('\n', i); txt = txt[:j] + lead + txt[j:]
txt = txt.rstrip('\n') + sec
open(rep, 'w', encoding='utf-8').write(txt); chk = open(rep, encoding='utf-8').read()
print('report characters', n0, '->', len(chk), '; sections present:', [k for k in ('## 25.', '## 26.', '### 26.6') if k in chk], '; sha256', hashlib.sha256(chk.encode()).hexdigest()[:16])
