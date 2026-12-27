#!/usr/bin/env python3
"""d3_prediction.py -- writes the round-4 prediction file for register node D3 (and fixes the rules of D4, D5 that read its output)
BEFORE any array is opened: lattice arithmetic only. Prints the sha256 of the file as stored and writes it beside it.
Usage: python3 d3_prediction.py SCRATCH_DIR DELIVERABLE_DIR      (reads no array; no floating point)"""
import sys, os, hashlib, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d3_lattice import *

SCR, OUT = sys.argv[1], sys.argv[2]
N4 = 4_000_000
LMAX = 1999
REGWIN = {'chi0': 480_000, 'chi1': 480_000}      # register windows: chi stored to q^480000, everything else to q^1,400,000


def regK(l, r, t, F, G):
    return kterms(l, r, t, REGWIN.get(F, 1_400_000), REGWIN.get(G, 1_400_000))


# ---- arithmetic checks against the register's counts (no data) -------------------------------------------------------
pr337 = [p for p in primes_upto(337) if p >= 5]       # l = 2 and 3 are outside the lattice (dilation by l^2 needs gcd(l, 6) = 1)
tot = ab = sfab = 0
kind = {}
for l in pr337:
    for c in combos(l):
        tot += 1
        kind[(c['fam'], 'same' if c['same'] else 'cross')] = kind.get((c['fam'], 'same' if c['same'] else 'cross'), 0) + 1
        if not c['present']:
            ab += 1
            sfab += c['same']
print(f"arithmetic check, primes 5 to 337: combinations of orders 5 and 7 = {tot} (register 1885); at absent primes = {ab} (register 921); same-function among them = {sfab} (register 409)")
print(f"   by family and kind (register: A 260/260, B 260/520, C 130/260, G 195): " + ', '.join(f"{k[0]} {k[1]} {v}" for k, v in sorted(kind.items())))
assert (tot, ab, sfab) == (1885, 921, 409), 'lattice arithmetic does not reproduce the register counts'
assert kind == {('A', 'same'): 260, ('A', 'cross'): 260, ('B', 'same'): 260, ('B', 'cross'): 520, ('C', 'same'): 130, ('C', 'cross'): 260, ('G', 'same'): 195}
fd = fundamental(120)
print(f"fundamental discriminants with |d| <= 120: {len(fd)} (register 75)")
assert len(fd) == 75

# ---- the list of would-be pairs --------------------------------------------------------------------------------------
lines = []
nlist = 0
cnt_fam = {}
nB_nonid = 0
for l in primes_upto(LMAX):
    if l < 5:
        continue
    for c in sorted(combos(l), key=lambda c: (c['fam'], c['F'], c['G'])):
        if not c['same'] or c['present']:
            continue
        F, G = c['F'], c['G']
        K4 = kterms(l, c['r'], c['t'], N4, N4)
        Kr = regK(l, c['r'], c['t'], F, G) if l <= 337 else None
        seen = 'S17' if (l, F, G) in SEEN17 else ('S24' if (l, F, G) in SEEN24 else 'new')
        lines.append(f"l={l:<5d} {F}->{G:<5s} fam {c['fam']}  r={c['r']:<8d} t={c['t']}  K4M={K4:<7d} Kreg={'NA' if Kr is None else Kr:<6}  register status: {seen}")
        nlist += 1
        cnt_fam[c['fam']] = cnt_fam.get(c['fam'], 0) + 1
        if c['fam'] == 'B' and F != G:
            nB_nonid += 1
assert nB_nonid == 0, 'a B pair of type 1->0 is admitted at a B-absent prime: c4 of the file would be false'
n_k4 = sum(1 for s in lines if int(s.split('K4M=')[1].split()[0]) >= 4)
print(f"list: {nlist} same-function pairs at absent primes 5 <= l <= {LMAX}; by family {cnt_fam}; with K4M >= 4: {n_k4}; family B pairs that are not identity pairs: {nB_nonid}")

now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')
T = []
w = T.append
w("PREDICTION FILE FOR NODE D3 (ROUND 4 OF PART VII), WITH THE RULES OF D4 AND D5 THAT READ ITS OUTPUT")
w("Register: \"Working laws: mock theta closure structure and the star lattice\" (Anthony Diaz, 19 Dec 2026), Part VI node D3 \"Registered predictions\".")
w(f"Written by sub-agent postD3 on {now}. The sha256 of this file as stored (final newline included) is printed and saved before anything it predicts is read.")
w("")
w("STATE OF THE DATA WHEN THIS FILE WAS WRITTEN")
w("- No coefficient of the 4,000,000-term arrays had been read by this agent. The generation log of node D1 records:")
w("    ser_2147145001_4000000.bin  sha256 9d4989c8d0aad010fde54507efa6820de6696d180e75bb0608b34027538e93c0")
w("    ser_2147024881_4000000.bin  sha256 b60b2a8efe6bd7a46cb42d4ff3c93f672e65582d09ac0251e538fa4c0d05072d")
w("    and that all 23 rows of both lanes equal the 1,400,000-term arrays on q^0 .. q^1,400,000.")
w("- Those arrays hold (q;q), the ten order-5 Q:series (f0 f1 psi0 psi1 F0 F1 chi0 chi1; no phi0, phi1) and the three order-7 Q:series, plus eleven pieces.")
w("  They hold no order-3 series. Q:phi0, Q:phi1 (family C) and Q:f, Q:psi (order 3) had not been built when this file was written.")
w("- Treated as already seen: everything the register publishes for windows up to q^1,400,000 (chi: q^480,000) and primes 5 to 337.")
w("  This file is about what the 4,000,000 window adds: positions above 1,400,000, and primes above 337 up to 1999 (l^2 <= 4,000,000).")
w("")
w("1. THE REGISTER'S ROWS, WORD FOR WORD (text of pages 30 and 31 of the register, line wraps removed)")
w("D3 Registered predictions. Test: \"Hash, then read: ψ first fails at M = 581, 621, 749 for ℓ = 59, 61, 67 (ε = +, −, +) with difference +1, and f at ℓ = 61 at M = 621 (ℓ²M = 2,022,461, 2,310,741 and 3,362,261, inside 4,000,000); every new would-be-pair break has a difference of absolute value at most 3; G2→G2 at ℓ = 251 breaks with a difference of absolute value at most 3 or holds to n = 63\".")
w("   Needs: \"D1\". Pass: \"All three hold\". Fail: \"A miss names its item: the clock (T2) gets a second term, the defect range (P2) widens, or G2→G2 at 251 becomes a law and L4 gets a clause\".")
w("D4 Order-5 sign. Test: \"Test −κ·ε5(ℓ)·(s/ℓ) on every new absent-prime same-function pair with at least 3 nonzero terms\". Needs: \"D1, D3\". Pass: \"At least 6 new primes, all agreeing (chance 1/64)\". Fail: \"Any disagreement: P3 is cut back to the seven primes seen and the new primes are fitted afresh\".")
w("D5 Order-7 sign. Test: \"Repeat the scan of the 75 characters (fundamental discriminants of absolute value at most 120) on the new set of absent-prime pairs\". Needs: \"D1, D3\". Pass: \"One character separates at least 12 primes exactly (chance for 75 characters is 0.037)\". Fail: \"None does: P4 closes as no character law, and ℓ mod 7, the pair type and c are tried next\".")
w("")
w("2. DEFINITIONS TAKEN FROM THE REGISTER (quoted, not mine)")
w("P1 would-be pairs: \"At a prime where the presence rule of order 5 or 7 (L2 to L4, C1) says the family is absent, the same-function pairs that L1 admits can still match on an initial run of n. Same-function means source and target are components of one mock theta function (f0 and f1, ψ0 and ψ1, F0 and F1, χ0 and χ1, φ0 and φ1, G0 to G2); L1 admits the identity pairs at ℓ ≡ ±1 mod 5 or c = 1 and the shifted pairs of L5 and L6 otherwise.\" The 17 combinations of P1 are those matching on at least 4 nonzero terms (Section 4 of the exact output).")
w("P2 defect at the break: \"At the first failing n the difference Q:F(ℓ²n + r) − sign·Q:G(n + t) is a small integer, equal in both lanes.\"")
w("P3 order-5 sign: \"At absent primes the sign of a same-function pair is −κ·ε5(ℓ)·(s/ℓ), with s = 10 for family A and s = 5 for family B and κ as in L7.\"  L7: \"sign = κ·ε5(ℓ mod 5), with κ = −1 only for f1→f0 and ψ1→ψ0, +1 for every other pair including B\". ε5(ℓ) = + if ℓ ≡ 1, 2 mod 5 and − if ℓ ≡ 3, 4.")
w("P4 order-7 sign: \"No sign law is claimed. The L8 sign holds at ℓ = 19, 53 and 199 and is reversed at ℓ = 109 and 251, all absent primes.\" L8: \"sign = κ·ε7(ℓ mod 7), with κ = −1 only for G1→G2 and G2→G1\". ε7(ℓ) = + if ℓ ≡ 1, 3, 5 mod 7 and − if ℓ ≡ 2, 4, 6.")
w("Presence rules (absent = the rule says no law): A present iff (10/ℓ) = −1 (L2); B present iff (5/ℓ) = −1 (L3); G present iff (7/ℓ) = −1 (L4); C present iff (5/ℓ) = −1 and ℓ mod 24 is not 7 or 13 (C1). The family of a pair is the family of its source.")
w("Exponent law L1 and offsets d (register table): r = ℓ²(t + d_G) − d_F must be an integer, 0 <= r < ℓ², t in {0, 1}; d = 1/40 (f0, ψ0), 9/40 (f1, ψ1), 1/30 (F0, χ0, φ0), 19/30 (F1, χ1), −11/30 (φ1), 1/28 (G0), −3/28 (G1), 9/28 (G2).")
w("Arithmetic check run before writing this file (no array read): primes 5 to 337 give 1885 admissible pairs of orders 5 and 7, 921 at absent primes, 409 of them same-function, and the family counts of the register's Section 4 -- all equal to the register's numbers.")
w("")
w("3. CLAUDE'S READINGS OF THOSE WORDS (each is my choice, each can be undone by scoring the same data with the other reading)")
w("c1. \"New\" for D3 clause 2: a same-function pair at an absent prime with at least 4 nonzero matched terms on the 4,000,000 window (the register's P1 threshold) that is not one of the 17 combinations of P1. Undo: use the threshold 3 or 5; the table keeps every pair, so any threshold can be read from it.")
w("c2. \"New\" for D4 and D5: a same-function absent-prime pair with at least 3 nonzero matched terms on the 4,000,000 window that is not one of the 24 same-function absent-prime combinations that had at least 3 nonzero terms in the register's data (22 in its sign tables of Section 5 plus the two C pairs phi1->phi1 at 251 and 311). A \"new prime\" for D4 is a prime outside the seven of P3 (71, 151, 157, 179, 191, 251, 311).")
w("c3. Primes: all primes 5 <= ℓ <= 1999 (ℓ² <= 4,000,000), not only 5 to 337, because pairs at ℓ <= 337 whose window was already long enough cannot change; new primes can only come from ℓ above 337. Pairs with fewer than 3 terms cannot reach 3 nonzero terms and are in the list but cannot score.")
w("c4. D4 is scored on families A and B only (P3 names s = 10 and s = 5); C pairs are reported beside it. κ in D4 is L7's wording: −1 only for f1→f0 and ψ1→ψ0. No B pair of type 1→0 is admitted at a B-absent prime (checked: 0 in the list), so the question whether κ = −1 for F1→F0, χ1→χ0 (my own record) does not arise in D4.")
w("c5. D4 verdict per prime: a prime agrees when every new qualifying pair at it has the observed sign equal to −κ·ε5(ℓ)·(s/ℓ); D4 PASSES when at least 6 new primes carry a new qualifying pair and no new qualifying pair disagrees; it FAILS when any new qualifying pair disagrees; with fewer than 6 new primes and no disagreement its status stays PENDING (not enough primes), and I say how many there are.")
w("c6. D5 set: the order-7 same-function absent-prime pairs with at least 3 nonzero matched terms (old and new). A prime's verdict is \"same\" when every such pair at it has the observed sign equal to the L8 sign, \"opposite\" when every one has the other sign, \"mixed\" otherwise. A discriminant d separates exactly when (d/ℓ) is non-zero and constant on the \"same\" primes, non-zero and constant on the \"opposite\" primes, and the two constants differ; mixed primes are excluded from the scan and listed. D5 PASSES when one of the 75 discriminants separates at least 12 primes exactly; it FAILS when the set holds at least 12 primes without mixed ones and none of the 75 separates them; with fewer than 12 primes it stays PENDING. The same scan on the set with at least 2 nonzero terms is reported beside it as a second reading, not as the node's verdict.")
w("c7. The third clause of D3 (G2→G2 at ℓ = 251, r = 20250, t = 0, K = 64 terms n = 0..63): MET when it breaks with |difference| <= 3 or when it holds on all 64 terms (\"holds to n = 63\"); MISSED when it breaks with |difference| > 3. If it holds on all 64 terms that is also the event the Fail column calls \"becomes a law\"; I will report it under both headings and say that 64 terms are all this window holds.")
w("c8. Difference at a break: the integer in (−P/2, P/2] congruent to Q:F(ℓ²n* + r) − s·Q:G(n* + t) modulo the lane's prime, per lane; \"at most 3\" is scored on both lanes; a pair whose two lanes give different integers is listed.")
w("")
w("4. THE RULE APPLIED TO EACH LISTED PAIR (exact integers modulo the two primes; no floating point)")
w("R1. Window: every series to q^4,000,000 in both lanes (primes P1 = 2147145001, P2 = 2147024881). For a listed pair (ℓ, F→G, r, t): K = number of n >= 0 with ℓ²n + r <= 4,000,000 and n + t <= 4,000,000.")
w("R2. For s = +1 and s = −1: the pair matches at n when Q:F(ℓ²n + r) ≡ s·Q:G(n + t) modulo P1 and modulo P2. L(s) = the first n < K at which it does not match in at least one lane, or K if there is none. The pair's sign is the s with the larger L (+1 on a tie, where the nonzero count below is 0); L = L(s).")
w("R3. If L < K the break is n* = L; if L = K there is no break (the pair holds on all K terms). nz = number of n < L with Q:F(ℓ²n + r) non-zero (lane 1).")
w("R4. D3 clause 2: every new would-be pair (c1) that has a break has |difference| <= 3 in both lanes.")
w("R5. D3 clause 3 as in c7. Also scored by the same rule (my extension, not in the register's text): χ1→χ1 at ℓ = 179 (r = 20292, t = 0, K = 125 terms), the other pair of P2 that showed no break; it is MET when it breaks with |difference| <= 3 or holds on all 125 terms.")
w("R6. D3 clause 1 (order 3): for ℓ = 59, 61, 67 with K3 = floor(4,000,000/ℓ²) + 1 terms, M = 0..K3−1: Q:ψ(ℓ²M) against ε·Q:ψ(M), ε = (−2/ℓ); the first M at which it fails in either lane, and the difference Q:ψ(ℓ²M) − ε·Q:ψ(M). Predicted by the register: ℓ = 59, ε = +, first failure M = 581 (ℓ²M = 2,022,461), difference +1; ℓ = 61, ε = −, M = 621 (2,310,741), difference +1; ℓ = 67, ε = +, M = 749 (3,362,261), difference +1. And Q:f(ℓ²M) against Q:f(M) (sign +) at ℓ = 61: first failure M = 621. The clause is met when all four statements hold. (T3 of the register adds, not in D3's words and scored separately: f fails at M = 2 at ℓ = 59 and 67, which are 3 mod 4.)")
w("R7. D4 as in c2, c4, c5; D5 as in c6.")
w("R8. T2 of my own record (one_series_for_the_seventeen.md, section 4), tested on the 4,000,000 window beside D3: Q:F1(ℓ²n + r) = −ε5(ℓ)·(Q:F0(n) − (q;q)(n)) and Q:χ1(ℓ²n + r) = −ε5(ℓ)·(Q:χ0(n) − 2(q;q)(n)), r = (ℓ² − 19)/30, t = 0, at every prime ℓ >= 7 with (5/ℓ) = −1 and ℓ <= 1999. Prediction: holds on every available term in both lanes at every such prime (pairs with at least 8 terms and 6 nonzero terms are the ones that count as evidence; the controls with the other sign, with the constant left on, and with both must fail there).")
w("R9. P1 on primes it has not seen (my supplement; tests the \"FITTED\" status of P1 on new data): population = every admissible pair of orders 5 and 7, same-function and cross, at absent primes 337 < ℓ <= 1999 with K >= 4. Statistic: among the pairs with nz >= 3 (and separately >= 2, >= 4), the number that are same-function, against the population's same-function share, by the exact hypergeometric tail. Pass: the one-sided tail at nz >= 3 is below 1/20.")
w("")
w("5. WHAT IS PREDICTED (scored when the arrays are read)")
w("P-a. D3 clause 1: the four order-3 statements of R6.")
w("P-b. D3 clause 2: every new would-be-pair break has |difference| <= 3 (R4).")
w("P-c. D3 clause 3: G2→G2 at ℓ = 251 breaks with |difference| <= 3 or holds on all 64 terms (c7).")
w("P-d. D4: at least 6 new primes, no disagreement with −κ·ε5(ℓ)·(s/ℓ) (c5).")
w("P-e. D5: one of the 75 characters separates at least 12 primes of the order-7 set exactly (c6).")
w("P-f. T2: holds at every prime of R8.")
w("P-g. P1 on new primes: tail below 1/20 at nz >= 3 (R9).")
w("If a statement is missed, the register's Fail column names the item (clock, defect range, G2→G2, P3, P4) and the miss is written up as a test node with a next test; nothing is edited to fit.")
w("")
w(f"6. THE LIST OF EVERY WOULD-BE PAIR TESTED: {nlist} same-function pairs at absent primes 5 <= ℓ <= {LMAX} (by family: " + ', '.join(f"{k} {v}" for k, v in sorted(cnt_fam.items())) + f"; {n_k4} of them have K4M >= 4)")
w("Columns: prime, source->target, family of the source, r, t, K4M (terms on the 4,000,000 window), Kreg (terms the register's windows hold: q^1,400,000, chi q^480,000; NA above 337), register status (S17 = one of the 17 of P1, S24 = one of the 24 with at least 3 nonzero terms, new = neither).")
w("Cross pairs (source and target components of different functions) at absent primes are scanned by the same rule for R9 and the supplement tables; they are not would-be pairs and are not enumerated here.")
T.extend(lines)
w("END OF LIST")
text = '\n'.join(T) + '\n'
for d in (SCR, OUT):
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'd3_prediction_file.txt'), 'w', encoding='utf-8') as f:
        f.write(text)
h = hashlib.sha256(text.encode('utf-8')).hexdigest()
for d in (SCR, OUT):
    with open(os.path.join(d, 'D3_prediction_sha256.txt'), 'w') as f:
        f.write(f"{h}  d3_prediction_file.txt\n")
print(f"file bytes: {len(text.encode('utf-8'))}, lines: {len(T)}")
print(f"sha256 of d3_prediction_file.txt as stored: {h}")
