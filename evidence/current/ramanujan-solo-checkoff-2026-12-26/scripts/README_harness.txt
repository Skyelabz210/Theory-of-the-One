Harness for "Ramanujan's solo equations on the CRAM trays" (25 Dec 2026).  Integers only; the contract module is the repo's AGENTS.md, run as written.

Run order (one Python session; paths at the top of each file):
 1. extract_equations.py   the 30 fetched pages -> ramanujan_solo_equations.csv, ramanujan_solo_papers.csv
 2. classify.py            adds the form of each row
 3. run_core.py            loads cram_ramanujan.py and tests_core.py, runs the contract controls, registers papers 25, 26, 28, 29, 30
 4. tests_wide.py          papers 1, 3, 4, 5, 6, 17, 18, 20, 21, 24 and the digit reads
 5. tests_more.py          three integrals by moments; the non-residue lock on every lane
 6. atlas.py               lock atlas of every sequence, 2,000 addresses
 7. wide_window.py         the same on 20,000 addresses for tau and the named products (no judge)
 8. d1_paper18_part1.py    second pass: paper 18, Tables I-III, (31), (34), (22), (28), (15), (16), (19), (20)   -> run_part1(B)
 9. d1_paper18_part2.py    second pass: E(r,s), the Psi formulas, the table of sums of 2s squares   -> run_part2_E(B), run_part2_psi(B), run_part2_squares(B)
10. d1_paper21.py          second pass: paper 21, the finite identities for c_q(n)   -> run_paper21(B)
11. d1_squares_chain.py     third pass: the squares table of paper 18, each coefficient read at the boundary before the next step   -> run_chain(B)
12. d1_squares_transduce.py third pass: the same by the multiply-add on the trays alone, coefficients read once at the end; the lane criterion   -> run_native(B)
13. d2_weight_shell_trays.py   fourth pass: the weight on a shell of 36 by lane, Table I at weight 36, line 16 at each winding on lane 37   -> run_weight_shell(B)
14. d2_weight_shell_36_37.py   fourth pass, run alone, exact integers: the winding that keeps the lock on lane 37   python3 -I d2_weight_shell_36_37.py <out.json>
15. checkoff.py, checkoff_build.py   pattern match against the repo, branches, bundle and session files; the check-off table
16. resume_state.py        after a restart: rebuilds what the report reads from the saved rows and tables
17. write_report.py        the report, from the tables in memory
18. verify_headlines.py    second route, plain integers, run alone:  python3 -I verify_headlines.py <folder with the tables> [expected counts]
19. SquaresStep.lean       the squares step as the repo theorem transduction_lane_iff, and its star read.  Put it in formal/universal, add "SquaresStep" to the roots in lakefile.toml, then: lake build SquaresStep
