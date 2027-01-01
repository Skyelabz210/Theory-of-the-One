# PREREG P4b: Sophie Germain flags for p <= 10^6 with the partner 2p + 1 searched through 2,000,003 (follow-up to P4.3b; written before run.py exists)

Run kind: offline exact-integer batch (not a CRAM run). Exact integers only: no floats, no `random`, no stored carries.

## 0. Why this test exists (a correction added to P4, not an edit of it)
The automated reviewer of PR 40 (comment on tests/P4/run.py line 142) observed that P4's prime table is sieved to X + 100 = 1,000,100. For a prime p <= 10^6 whose partner 2p + 1 lies above 1,000,100 the predicate
`2 * p + 1 <= X + 100 and isp(2 * p + 1)` is false, so the recorded "flags ... 'SG': 4324" is a pair count (2p + 1 <= 10^6, plus the 100 slack), not the flag count that P4's own section 1 defines ("SG (2p + 1 prime)").
I read the code before writing this file: line 141 to 142 define the flags, line 144 counts them, line 148 prints them as "recorded", and the only gates that touch the SG flag (P4.3c, p <= 23, so 2p + 1 <= 47) and the SG pairs (P4.3d, P4.4c, 2p + 1 <= 10^6) are not affected. The finding is correct and small.
P4 is NOT edited and its result.json stands (its observed text says "SG 4324 pairs", which is right for pairs). This test adds the flag count in the window P4's preregistration defines, and compares it with P5.2b, which sieved to 2 * 10^6 + 10 and found 7,742 on W = primes 17 <= p <= 10^6.

## 1. Window and definitions
- Prime table: sieve to 2,000,003 (contains 2 * 10^6 + 1). X = 10^6. A flag of a prime p <= X asks whether a partner (p + 2, p - 2, p + 4, p - 4, p + 6, p - 6, 2p + 1, or q with p = 2q + 1) is prime, with the partner anywhere in the table.
- "SG pair" = (p, 2p + 1) with both prime and 2p + 1 <= X. "Safe prime" flag: p = 2q + 1 with q prime (q = (p - 1) / 2 < p, so always inside the table).
- W = primes 17 <= p <= X (P5's association window). Small primes below 17: SG flags at p = 2, 3, 5, 11 (4 of them); twin-lower at 3, 5, 11; cousin-lower at 3, 7, 13; sexy-lower at 5, 7, 11, 13; safe at 5, 7, 11.

## 2. Nodes. Each is judged by its gate alone. A FAIL is reported as what holds, what is not observed in the window, and the next test.
- **P4b.1** Oracle: the sieve agrees with trial division for every n <= 20,000 and with deterministic Miller-Rabin (bases 2, 3, 5, 7, exact below 3,215,031,751) for every n in range(20001, 2000004, 61) (32,787 numbers). Gate: 0 disagreements. Predicted PASS.
- **P4b.2** The SG flag count for all primes p <= 10^6 with the partner searched in the whole table is 7,746 = 7,742 (P5.2b, on W) + 4 (p = 2, 3, 5, 11). A second count by lookup in an independently built set (nt.primes_upto(2,000,010) as a set) agrees. Gate: both equal 7,746. Predicted PASS.
- **P4b.3** The window effect named by the reviewer: SG flags with 2p + 1 <= 1,000,100 number 4,324 (P4's recorded value; it equals the number of safe primes <= 10^6, P4.3b 'safe': 4324), so the flags whose partner lies above 1,000,100 number 7,746 - 4,324 = 3,422. Gate: the three numbers. Recorded: the largest SG prime p <= 10^6 and its partner. Predicted PASS.
- **P4b.4** The other seven flags of P4.3b recomputed in the full table equal P4's recorded values {'twin-lower': 8169, 'twin-upper': 8169, 'cousin-lower': 8144, 'cousin-upper': 8144, 'sexy-lower': 16386, 'sexy-upper': 16386, 'safe': 4324}. Gate: equal. So only the SG flag was affected. Predicted PASS.
- **P4b.5** Agreement with P5.2b on W: the eight flags counted on 17 <= p <= 10^6 equal {'twin-lower': 8166, 'twin-upper': 8166, 'cousin-lower': 8141, 'cousin-upper': 8142, 'sexy-lower': 16382, 'sexy-upper': 16384, 'SG': 7742, 'safe': 4321}. Gate: equal. Predicted PASS.
- **P4b.6** The forcing statements of P4.3d over all SG flags (not only the pairs inside 10^6): every SG prime p > 3 has p = 2 mod 3, and every SG prime p > 5 has p mod 5 in {1, 3, 4}. Gate: 0 exceptions among the 7,746. Predicted PASS (p = 3 is the one SG prime with p = 0 mod 3; for 2p + 1 prime and p > 3, p = 1 mod 3 would give 3 | 2p + 1).

## 3. DAG
- P4b-D1 P4's recorded SG flag count (4,324) is the pair count; the flag count is 7,746. Test P4b.2 to P4b.4. Next: none; P4's erratum file points here.

## 4. Output format
First line names the run kind; every node prints "== P4b.x ==", its window, `GATE label ok|MISMATCH | got | want`, `observed:` and `RESULT P4b.x PASS|FAIL`; exit status 1 iff a node is FAIL.
