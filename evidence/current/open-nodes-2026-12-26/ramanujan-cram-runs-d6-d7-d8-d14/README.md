# Ramanujan nodes D6, D7, D8 and D14 on the CRAM trays: the agent's report and its second pass

Record date: 27 December 2026. Written by Claude (the coordinator) at assembly. The agent's own documents are `REPORT.md` and `MANIFEST.md`, kept as the agent wrote them (no file of this folder was edited at assembly). They were written before a second pass of two closing tests that the agent ran afterwards (files `ramB2_*`, written 20:37 to 20:39 UTC on 26 December 2026, after `REPORT.md` and `MANIFEST.md`); neither document lists them, and `REPORT.md` still shows both nodes as pending. This README gives their results. The node names are the Ramanujan record's (D6, D7, D8, D14), not the working-laws register's.

## Results of the report, in one table

| node | result (from `REPORT.md` section 1) | status |
|---|---|---|
| D6 | 30 forced pairs (9 products x 11 lanes), 1,000,000 addresses: 0 non-zero readings at multiples; smallest live count 146 (Psi_4, lane 29); 0 pairs under 100 live; live counts on lanes 23 to 31: 4 to 19 at 20,000 addresses, 146 to 589 at 1,000,000 | PASS under the definition of section 6.3 of the earlier record. The pass line's literal wording ("at least 100 live addresses per lane") differs on lane 3 of Psi_2, Psi_4, Psi_8, which read 0 at every multiple with 0 live addresses; the agent applied 6.3 and asks for a ruling. The first verdict line printed FAIL through a coding slip of the agent's (it counted lane 3 of Psi_2, Psi_4, Psi_8 as forced pairs, 33 instead of 30, and added a criterion that is not in the pass line); the agent classes it "off by one" and not "wrong", sections 3 and 8 of its report |
| D7 | 23 of the 25 thin rows lock (live at least 100, smallest 146, 0 non-zero readings in their classes); 2 dropped (one series under two names, Psi_6 and chi); 12 atlas rows of the nine products are window artifacts | PASS |
| D8 | 266,666 of 266,666 integers past the first lift read by the contract at lifts 2, 3, 4 (143,664 / 110,359 / 12,643; largest 107 digits); 152 of 152 tests; 0 reads differ from the judge; 272.2 s | PASS |
| D14 | the left side E_21 = 370371188237525, last coefficient 1048576; the line holds on 23 trays x 2,000 addresses with 0 non-zero residues | PASS |

The setup of every contract run (primary, sisters with d and the lane each guards, starting offset, declared dependent registers, the four controls first) is printed in the report's section 2 and in the log of each cell; the controls read `{"distinct primary tuples": 30030, "T05 incompatible pair refused": true, "T08b single-tray step refused": true, "O8 foreign splice refused": true, "T03f off-by-one caught": "8486/8486", "oracle (transduction, boundary read)": "agree"}`.

## Second pass

| node | gate written before the run | exact output | status now |
|---|---|---|---|
| H-keys closing test: the harness registry holds every test key of the earlier run that has integers past the first lift | pass: 152 of 152 keys found, after the two missing variants are added | lookup without the two added tests: 150 of 152 (missing 2: the two R18-0299 [f_22] variants); after adding them to a copy of the harness file (20 lines added, 0 removed; the unmodified file kept, sha256 `d7cf5cb2eaf66455697dd40363a19ae94980a407b783b3ff3b55c85ef359e084`, the edited copy `592233e801b6f6a75f5dd92c504a5de5b1caaf07f5d6432da2305e226ed1bd65`): 152 of 152 (missing 0). Added test R18-0299 [f_22] as the web copy prints it: integers past the first lift 1972, the earlier run 1972, equal; the judge finds 1998 non-zero coefficients of left minus right (the earlier run's `holds` is False). Added test R18-0299 [f_22] with 1109416 and -944768 (the key is longer in the log): 1972, equal, judge 0 non-zero (`holds` True). `152 of 152 keys found; counts of the two added tests equal the earlier run: True => PASS`; contract controls printed first, 24.4 s (`ramB2_hkeys_log.txt`) | PASS; the report lists it as PENDING |
| D14b: the line for s = 25 (n = 6, 50 squares), judge half | pass: the last coefficient is -(-16)^6 = -16777216 and the second-last is 244140625000000389120, with E_25 = 15514534163557086905 on the left (the prediction file `ramB2_d14b_prediction.txt`, sha256 `a9dae21d84cbbb8353c09a4559c9aebcfd9b12ab2837959653a68e1fd84234ac`, unchanged since it was written) | the judge (exact integers by its own route, Miller's log-derivative recurrence, outside the tray path) first reproduces the s = 21 line equal to the first-pass judge integers; at s = 25 it prints `after taking off the 6 terms, non-zero coefficients left of 2000 addresses: 0`, the line `15514534163557086905 f_50(q) = 775726708177820790816 f^76(-q) f^-26(q^2) + -20944621683749470606080 f^52(-q) f^-2(q^2) + 133415546317838119976960 f^28(-q) f^22(q^2) + -79770615401724357672960 f^4(-q) f^46(q^2) + 244140625000000389120 f^-20(-q) f^70(q^2) + -16777216 f^-44(-q) f^94(q^2)`, and `prediction: last coefficient -16777216: True ...; second-last 244140625000000389120: True ...; left side E_25 15514534163557086905: True` (`ramB2_d14b_judge_log.txt`, 3.0 s) | judge half PASS. The tray and contract half, which the prediction file also names (the line checked at every address of every tray, coefficients past the first lift read at the next lift), has no log in this folder: PENDING |

The coordinator's separate recomputation of the same line (`../coordinator-independent-checks/`, `coord_indep_d14_extended.py`) covers s = 5, 9, 13, 17, 21, 25 and 29 by a different script and found the same values.

## What stays open here

| node | claim | test | gate | status |
|---|---|---|---|---|
| D14b, tray half | the s = 25 line holds on every tray | the contract run of the s = 25 line, four controls first, K derived at each read, a coefficient past the first lift read at the next lift | 0 non-zero residues over the trays and addresses | PENDING |
| D14c | the five products of s = 21 span the part of S_21(Gamma_0(4), chi_-4) with equal orders at infinity and at 0 (dimension 5), and f_42 lies in it | exact q-expansion linear algebra for s = 9, 13, 17, 21 | dimensions 2, 3, 4, 5 and membership | PENDING |
| D7b | the support rows of the 21 sequences outside the nine products include window artifacts of the kind found for Psi_2 | the same run at 1,000,000 addresses for those sequences, same classification | each row is a support row at the wider window or is listed as gone with its first non-zero address | PENDING |
| H-int64 | the harness tray class carries trays above lift 1 unchanged | the unpatched class on the lift-2 trays | residues equal | PENDING (the agent replaced the class with Python-integer arrays) |
| H-estimate | a slice scaled linearly estimates the full job's time | compare with the main run | within a factor of 2 | FAIL: the linear figure is 11.6 times the main run (the slice carries each lift's one-time namespace build, per the report) |
| D6 pass line | which wording governs | a ruling by the researcher | n/a | OPEN |

The agent ended on the account's five-hour usage limit; the files in this folder are what it had written.
