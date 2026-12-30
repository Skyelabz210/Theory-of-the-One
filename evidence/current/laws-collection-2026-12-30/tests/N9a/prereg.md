# PREREG N9a: Static AST and repository hygiene gates (nine-phase agenda, Phase 9 item 4)

Test id: N9a. Run kind: **offline exact-integer batch** (not a CRAM run). The object under test is source text, not lane data: there are no sisters, no tray
readings, no X, no K. No CRAM preflight is needed and none is run; out.txt says so in its first lines. Engine: `python3 -I` (3.13.x), standard library only (ast,
tokenize, re, subprocess for `git cat-file --batch` and GNU grep, hashlib). All arithmetic of run.py is integer counting and set algebra; run.py has no float literal,
no `float(`, no `random` (nothing is sampled: every unit is scanned exhaustively, in sorted path order), no Garner / mixed radix / DynCRT, no Fermat inverse. The
bad snippets that the scanner must flag live as string data in tables named MUTANT_* / NEGATIVE_*; they are parsed, never executed. Nothing in the repository is
edited or run: blobs are read byte-exact from the pinned commit; exports and temporary files are written only under tests/N9a/ (work/).

## 0. Provenance, and what was looked at before registration

No earlier N9a attempt existed on disk (tests/N9a/ was created by this engineer; N9a was not in PREREG_LOG.tsv). Before registering, the following was read or run, stated
so that the record is honest. NO rule hit of the scanner defined below was counted before registration (the scanner did not exist).
 - The source (lines 466-469 and 290 of the 5th-operator doc), the brief N9a, TESTSPEC, the cram-spearhead skill section 5 (the three lint recipes, quoted in 3.N9a.4),
   the contract module (AGENTS.md; sha256 8d52b69b92443a948afd5fb85cccf6250daf65c563c605571a22273a9cd8f1ea, identical in the refs copy, the repository and the replay clone).
 - A header-only pilot (_pilot/pilot_headers.py, pilot_roles.py, pilot_roles2.py; not part of the test) that read the docstring or leading comment, the imports and the path
   of the 535 tracked .py files (all parse; 405 have a docstring, 64 a leading comment header, 66 neither) and tried the role rules of section 2.6 WITHOUT counting any
   rule hit. The role rules were refined once after reading the header lists: (a) a title that merely names baseline_ieee754_* functions does not make a whole file a BASELINE file
   (d8_run.py is mostly an exact run); (b) an mpmath header that also states exact integers is not ANALYTIC; (c) CRAM_PATH was widened to all of tools/ and to files named
   check*/verify*/replay*/control*. Pilot role counts with the rules as registered: KERNEL 14, BASELINE 5, ANALYTIC 19, DISPLAY 1, NEG_CONTROL 1, CRAM_PATH 158,
   STATED_EXACT 171, UNSTATED 166 (sum 535; AGENTS.md is the 536th unit and is KERNEL). The run recomputes them; a difference from these pilot counts is not a gate.
 - tokenize works on all 536 units (0 failures; 535,938 OP, 73,756 NUMBER, 396,693 NAME tokens): feasibility only.
 - Reading of three tools by eye: tools/check_instance_contract.py (uses // outside any Fraction code), tools/check_winding_engine.py (uses // heavily, no Fraction),
   tools/check_sister_schedule.py (imports Fraction; functions check_phase and check_roots mention Fraction and contain `half / 3`, `ratio.numerator // ratio.denominator`,
   `stage // order` and `(P // p) * Fraction(x, P)`). This is the basis of the one prediction of N9a.2 (section 5).
 - Reading of the repository's own gates: evidence/current/open-nodes-2026-12-26/edits_at_assembly/checks/ast_hygiene.py (+ its log and the README "Lint notes" numbers),
   d9-codex-numbers/D9_rules_check.py, working-laws-2026-12-22/cram_harness/preflight.py (LINT block) and cram_harness/v3_1/cram_contract_v3_4.py (check_static_compliance).
   `git grep -n FloorDiv` finds 0 files at the pinned commit and `git grep -n "isinstance([^)]*complex" -- '*.py'` finds 0 lines; `ast.Div` is referenced in 16 lines of 14 tracked
   scripts. This is the basis of the prediction of N9a.11.
 - `git grep -n -i -E` counts (lines / files) of the A2 words per non-Python extension at the pinned commit (tracked files 2,458): .sh 15 files, all words 0/0; .rs 0 files;
   .js 3 files: epoch 2/1; .cjs 120 files: epoch 2/1; .mjs 2 files: 0; .c 12 files: garner 2/2, mixed.?radix 2/2, fermat 3/3, prime.?power 1/1, pow(..,-1 1/1;
   .inc 1 file: 0; .lean 251 files: garner 4/4, mixed.?radix 4/4, fermat 8/4, epoch 1/1, prime.?power 9/4; mrc, dyncrt and rollover 0/0 in every extension.
 - The README of open-nodes-2026-12-26 ("Lint notes") states, for ast_hygiene.py over four trees from evidence/current: 166 files, 385 leads outside baseline functions,
   456 inside, 24 extended-Euclid inverses; by kind outside: true division 203, round() 67, float literal 58, float() 27, three-argument pow 17, math.floor 4, numpy.mean 3,
   math.degrees 2, numpy.cos 2, math.atan2 1, math.cos 1; and "48 lines in 34 files" for a forbidden-word grep. These source-stated numbers are the targets of N9a.12; the
   tool itself was not run before registration.

## 1. Source statement, register items, brief

Doc /tmp/claude-0/s/331309591101/scratchpad/uploads_txt/2b252e83-5th_operator_dec_30.txt, Phase 9 item 4, lines 466-469, quoted without TeX:
"Static AST & Repository Hygiene Gates: Run static AST and regex scans enforcing zero float / complex literals, zero ast.Div (/), zero ast.FloorDiv (//) inside Fraction
functions, zero garner / mixed_radix / mrc / dyncrt / epoch / rollover, and zero Fermat inverses pow(x, m-2, m) across all source modules."
Line 290 (table row for Axioms A1, A2, INV-1, INV-2, Immutability) cites "T11-T14, T33, AST zero-float gate". The doc states no hit counts, only "zero": the claimed number of
every rule is 0, and the run prints it beside the observed number. The ledger T01..T49 that the doc cites is not in the repository (carried once as FRICTION; the statement
itself is tested). Register items (S/register/records.jsonl): U03-fifth-operator:0037 (Axiom A1; hint: static scan, zero float/complex literals, zero ast.Div, zero ast.FloorDiv
inside Fraction functions), :0038 (Axiom A2; hint: static scan, zero garner/mixed_radix/mrc/dyncrt/epoch/rollover), :0041 (Axioms A1, A2, INV-1, INV-2, Immutability),
:0042 (retiring Garner/MRC; hint: static scan on all CRAM paths); docs-root-01:0023 (AGENTS.md gate 2) and :0024 (no floats); core-laws-01:0040 (contract.py docstring; the
preflight LINT); U05-fifth2-offbyone:0048 and U06-briefing-cascade:0009 (Axiom A1). Phase 9 item 4 has no register record of its own (the register for U03 stops at 0119).
Brief N9a (work/briefs/N9a.md): N9a.1 run the AST scan with per-file, per-rule counts and file:line for every hit, classify files by stated role; N9a.2 the four named files;
N9a.3 mutation test of the scanner (8 bad snippets, 8 clean); N9a.4 cross-check of the three lint recipes of the cram-spearhead skill section 5. N9a.5 to N9a.12 below are
additions by the test engineer (the claim itself, read two ways; the scanner's own oracle; the definition-sensitivity; shell and Rust; the repository's gate inventory; and a
reproduction of the repository's own stated lint numbers). No connection to the Safe Basis lanes is claimed; the only edges recorded are family edges
"static gate -> Axiom A1 / A2" (family field axiom:A1, axiom:A2).

## 2. Definitions used by every node

### 2.1 Corpus and units
COMMIT = 4f1ea6198712233ea602472cf4925887bbb9adc7 (HEAD, clean). Units: every tracked path ending in .py at COMMIT (`git ls-tree -r`; 535 were counted in the pilot, the run
prints the count it finds) plus AGENTS.md (the contract module is valid Python; it is parsed with ast from its own text and is the 536th unit). Blobs are read with
`git cat-file --batch` and decoded as strict UTF-8. Non-Python source (section 2.7) is read the same way and exported byte-exact under work/src/.

### 2.2 The claim set C6 (rules R1..R6) and what a "hit" is
A hit is one AST node (R1-R4, R6) or one regex match inside one token (R5). Every hit is printed as file:line with the rule, the layer, the enclosing scope and the source text.
 R1  float literal: ast.Constant whose value has type float (a negated literal is one hit: the literal).
 R2  complex literal: ast.Constant whose value has type complex.
 R3  ast.Div inside a Fraction function: ast.BinOp(op=Div) or ast.AugAssign(op=Div) (`/` and `/=`) located inside a Fraction function (2.5, primary definition F1).
 R4  ast.FloorDiv inside a Fraction function: ast.BinOp(op=FloorDiv) or ast.AugAssign(op=FloorDiv) (`//` and `//=`) inside a Fraction function (F1).
 R5  forbidden words. W = (?i)garner|mixed.?radix|(?<![a-z0-9])mrc(?![a-z0-9])|dyncrt|epoch|rollover (python re, ASCII). Layers (a match is assigned to the layer of the token that
     holds it, from tokenize): code (NAME tokens: identifiers, attribute names, def/class/argument/keyword/import names), comment (COMMENT tokens), docstring (the string
     statement that opens a module, class or function), string (every other STRING or f-string literal part). R5c = code-layer matches only; they are the claim's hits. Comment,
     docstring and string matches are recorded (R5t) and are never counted in a gate: the skill itself says comments such as "no Garner" are fine.
 R6  Fermat inverse, structural (as the repository's own check_static_compliance and preflight LINT test it): (a) a call pow(a, E, m) (third argument positional or `mod=`) with
     E = BinOp(Sub, L, Constant 2) and ast.dump(L) == ast.dump(m) ("strict"); (b) numeric form: exponent and modulus are int constants with exponent = modulus - 2 and modulus >= 3;
     (c) operator form a ** (L - 2) % m with ast.dump(L) == ast.dump(m). R6 = strict + numeric + operator. A call with E = L - 2 where L differs from m is recorded as a lead
     (R6l, loose) and is not an R6 hit. pow(a, -1, m) (extended Euclid) is never a hit.
Context rows (recorded, never gated): Cd true division anywhere (BinOp/AugAssign Div) = R3x; Cf floor division anywhere = R4x; Cfl float() calls; Cm attribute calls math.X with X
not in {gcd, lcm, comb, perm, factorial, isqrt, prod}; Cn numpy float names (np/numpy attributes float, float16, float32, float64, double, sqrt, exp, log, log2, log10, sin, cos, tan,
arctan, arctan2, pi, mean, std, var, linspace) and the keyword dtype=float; Cp three-argument pow, split into exponent -1 (extended Euclid) and other.

### 2.3 Two independent implementations (the oracle)
 AST side: the scanner (ast.walk with a parent map). Token side (the oracle, written separately): tokenize NUMBER tokens (float = decimal, not 0x/0o/0b, contains `.` or e/E, not
 ending j/J; complex = ending j/J), OP tokens `/` `/=` `//` `//=` (a bare `/` that is a positional-only marker is removed by counting arguments nodes with posonlyargs), NAME tokens
 for R5c. N9a.7 requires the two to agree file by file.

### 2.4 Layers of non-claim text: see R5; shell, C, JS, Lean text is handled by line (section 2.7).

### 2.5 "Fraction function" (the source does not define it; this is the operational definition, stated before any hit was counted)
FRAC = {Fraction} plus aliases (`from fractions import Fraction as X`, module-level `X = Fraction`, iterated to a fixed point). A node "mentions Fraction" if it is an ast.Name with
id in FRAC or an ast.Attribute with attr == "Fraction" (so `fractions.Fraction` counts). A function-ish node is FunctionDef, AsyncFunctionDef or Lambda.
 F1 (primary, used by R3, R4 and every gate): the hit has an enclosing function-ish node whose whole subtree (arguments, defaults, annotations, decorators, body, nested functions)
    mentions Fraction.
 Sensitivity variants (N9a.8): narrow = the hit's innermost function-ish node mentions Fraction in its own code (excluding nested function-ish nodes); S3' = the hit is inside any
 function of a module that mentions Fraction anywhere; S4 = F1 where "mentions" also counts attributes numerator, denominator, limit_denominator, as_integer_ratio; S5 = the hit is
 anywhere (module level included) in a module that mentions Fraction. Inclusion sanity (a gate of N9a.8): narrow <= F1 <= S3' <= S5 and F1 <= S4, hit by hit.

### 2.6 Roles, scopes, hit classes (stated role comes from the file itself: header, imports, path, text marker; evidence is printed per file)
H = module docstring, else the leading `#` comment block (after an optional shebang; it ends at the first non-comment line or at a blank line once it has started), else "".
Ordered rules, first match wins:
 KERNEL       path is AGENTS.md, or H matches (?i)^\s*(CRAM INSTANCE CONTRACT|\[v3\.|\[SIGNED-WINDOW), or the source contains `class ContractViolation`.
 BASELINE     the base name contains "baseline" (case-insensitive), or the first header line matches (?i)baseline(?!_ieee754).
 ANALYTIC     the file imports mpmath or flint, or H matches (?i)mpmath|python-flint|ball.arithmetic|\barb\b, unless H matches (?i)exact integers?|integers only|no float.
 DISPLAY      H matches (?i)floating[- ]point display.
 NEG_CONTROL  the path has a token matching (^|[_/\-.])(mutant|mutants|negative|red[_-]?team|fixtures?)([_/\-.]|$).
 CRAM_PATH    the path starts with tools/, or the source matches ContractViolation|cram_contract|instance_contract|AGENTS\.md|run_controls|cram_preflight, or H matches
              (?i)\bcram\b|\bcontract\b|\btrays?\b|\bharness\b|\bkernel\b, or the base name matches (?i)^(check|verify|replay|control).
 STATED_EXACT H matches (?i)exact[- ]integers?|exact integers?|integers? only|integer arithmetic|integers? and fractions?|ints?/fractions?|no float|without float|zero float|\bA1\b|
              exact[- ]rationals?|exact arithmetic|python integers|all arithmetic is integral|pure integer|exact finite|exact (check|replay|control|computation|enclosure)|
              fractions? only|integer fixed[- ]point|integer[- ]endpoint.
 UNSTATED     everything else.
Function-level scopes (per hit): baseline scope = an enclosing def or class whose name matches (?i)baseline|ieee; control scope = an enclosing def or class whose name matches
(?i)mutant|negative, or the hit line or either neighbour line matches (?i)mutant|negative control|must fail|must refuse|expected to fail.
Hit classes of a CODE hit (R1, R2, R3, R4, R5c, R6): ALLOWED (file role BASELINE, ANALYTIC, DISPLAY or NEG_CONTROL; or baseline scope; or control scope: "allowed by role", with the
sub-label printed); else CANDIDATE if the file role is KERNEL or CRAM_PATH ("violation candidate": syntactic, operand types not read); else ATTENTION if STATED_EXACT (the file
states an exact discipline); else OWNER if UNSTATED (no stated role: the owner decides). Text-layer R5 matches are class TEXT.
Scopes of counting: A = KERNEL + CRAM_PATH units; B = A + STATED_EXACT units; C = all 536 units. A_strict = KERNEL units + units whose source matches the source regex of the CRAM_PATH rule (ContractViolation|cram_contract|instance_contract|AGENTS\.md|run_controls|cram_preflight).
The gate of N9a.5 is on scope A, class CANDIDATE.

### 2.7 Non-Python sources
Tracked extensions scanned and counted: .sh (15), .rs (0 seen), .js (3), .cjs (120), .mjs (2), .c (12), .inc (1), .lean (251); the run prints what it finds. They are scanned by regex
only (the AST rules R1-R4 are Python rules). Shell: a line whose stripped text starts with `#` is a comment line, every other line is a code line; R5 (W, case-insensitive) and the
Fermat patterns pow\([^,()]*,\s*[^,()]*-\s*2\s*, and \*\*\s*\(\s*[^()]*-\s*2\s*\)\s*% are matched on code lines. Python embedded in shell: the body of a heredoc whose opening line
matches <<\s*'?"?([A-Za-z_]+)'?"? and contains "python" ends at the line equal to the delimiter; each body is parsed with ast and scanned with the full R1-R6 scanner (role CRAM_PATH
when the shell file is named check*/verify*/replay*/control* or is under tools/). C, JS, Lean: counts of W and of the Fermat patterns per file (context rows, not gated).

## 3. Nodes

Status vocabulary for result.json: PASS = gate true; FAIL = gate false (reported with what holds, what is not observed in the window, and the next test, never as a refutation);
BLOCKED(reason) = the machinery could not run; NOT_RUN(reason) = nothing to run. Every number quoted in result.json is copied from out.txt.

### N9a.1 Coverage, parse and role inventory (the brief's N9a.1)
Claim: the scan covers every tracked Python module (and the contract module) and every unit gets one stated role. Test: read all units; ast.parse and tokenize each; assign roles;
print per unit role, evidence line and per-rule counts; print per-role counts, the table file x rule x count for scope A units with at least one nonzero rule count (and a total row),
and all hits of R1-R6 as file:line (annex). Window: all units at COMMIT. Gate PASS iff (i) the unit count equals tracked .py + 1 and the tracked .py count equals 535 (printed
both); (ii) parse failures = 0 and tokenize failures = 0; (iii) every unit has exactly one role, and the per-role counts sum to the unit count; (iv) the number of annex rows equals
the sum of the per-file rule counts. Recorded, not predicted: all counts.

### N9a.2 The four named files (the brief's N9a.2)
Claim: AGENTS.md (parsed from its text), tools/check_instance_contract.py, tools/check_winding_engine.py and tools/check_sister_schedule.py have zero hits of R1-R6 except words in
comments, docstrings or strings and words in controls. Test: the full scan on these four units; print every hit of every rule and every context row with file:line and source text,
and the table unit x rule. Gate PASS iff the number of CANDIDATE hits of R1, R2, R3, R4, R5c and R6 in the four units is 0 (hits inside a baseline scope or a control scope are class ALLOWED, listed apart with their
sub-label; R5t is listed, not counted: these are the brief's "words in comments or in controls"). Context rows (R3x, R4x, Cfl, Cm, Cn, Cp) are listed, not gated.

### N9a.3 Mutation test of the scanner (the brief's N9a.3)
Claim: the scanner flags what it should flag and nothing else. Test: tables of section 4: B1-B8 (bad, the brief's eight), G1-G8 (clean, one near-miss sibling of each), the extended
bad variants X1-X33 and clean variants Y1-Y14, the scanner-mutants SM1-SM8 (a rule or layer deliberately broken in a private copy of the scanner; the harness must detect each),
and the planted-in-real-file tests P1-P8 (each bad snippet appended to a copy of the real AGENTS.md text: the count of its rule rises by exactly the planted count and no other claim
rule changes). Gate PASS iff all of: B 8/8 flagged by the intended rule; G 0/8 flagged by any claim rule; every X flagged exactly as expected and every Y not flagged as expected (the
expectation of each is in section 4); SM 8/8 detected (the broken scanner fails the expectation it breaks); P 8/8 as stated. A failure that is a scanner bug is fixed in run.py and the
run repeated (prereg unchanged); the output of the first run is then kept as out_run1.txt and the failures it showed are named in result.json.

### N9a.4 Lint recipe cross-check (the brief's N9a.4)
Claim: the grep recipes of the skill (leads, not verdicts) and the AST scan agree on what they see; every difference has a reason. The three recipes, exactly as written in the skill
section 5 with SRC = the exported tree (cwd work/src, SRC = `.`), run with LC_ALL=C:
  A1-Py : grep -rnE '\bfloat\(|\bmath\.|np\.float|dtype=float|[0-9]\.[0-9]|[0-9]e-?[0-9]' --include='*.py' SRC
  A1-JS : grep -rnE 'parseFloat|Math\.(sin|cos|tan|exp|log|sqrt|pow|random|atan|hypot)|Float(32|64)Array|[0-9]\.[0-9]' --include='*.js' SRC
  A2    : grep -rniE 'garner|mixed.?radix|\bmrc\b|fermat|pow\([^)]*, *-1|prime.?power|epoch|rollover|dyncrt' SRC
plus two labelled extensions (not in the skill): A1-Py on AGENTS.md alone (the --include='*.py' of the recipe does not match it), and A1-JS over *.cjs and *.mjs (the recipe's
--include='*.js' does not match them: the coverage gap is counted). Each is re-implemented independently with python re on BYTES (so `.` and \b behave like grep in the C locale);
the (path, line) sets and the matched line texts must be equal. Every Python-file hit line is classified by the layer of the token at each match start into the closed list:
A1: code:float-literal, code:call-float, code:math-attr, code:np-float, code:dtype-float, code:name-or-int-token (a match inside an identifier or a non-float number such as 0x1e5),
text:comment, text:docstring, text:string, other. A2: code:identifier, code:pow-neg1, text:comment, text:docstring, text:string, other. Every AST/token-side hit line of R1, R2, R5c and R6
that the matching recipe did not report is classified into the closed list: R1: starts-with-dot, ends-with-dot, uppercase-E-exponent, exponent-plus-sign, dot-then-exponent, other;
R2: complex-literal-not-targeted; R5c: mrc-adjacent-underscore-or-digit (the recipe's \bmrc\b does not see mrc_x), other; R6: fermat-form-without-keyword. Gate PASS iff (a) grep and re
agree exactly on every one of the 5 runs (3 recipes + 2 labelled extensions); (b) `other` = 0 in the hit classification; (c) `other` = 0 in the miss classification; (d) the planted-difference control
works (a copy of the comparison fed one recipe line fewer reports exactly 1 unexplained; a temp file with `.5`, `1E5`, `1e+5`, `5.`, `1.e5` and `def mrc_x()` is classified into the
expected reasons with 0 unexplained). Recorded: counts per recipe, per alternative and per category; the AST R3/R4 line counts that no recipe targets; the number of .py hit lines that
are only text.

### N9a.5 The claim on CRAM-path files, role-scoped (the brief's final report)
Claim: zero R1, R2, R3, R4, R5c and R6 hits in CRAM runtime/harness files. Test: scope A, class CANDIDATE (ALLOWED hits excluded and listed apart with their sub-label; TEXT excluded).
Print per rule the claimed number (0) and the observed number, the table file x rule x count, the "short list of files that need attention and why" (each file with its candidates: rule,
count, first three file:line with source text, the role evidence, and the reading "syntactic candidate, operand types not read"), the ALLOWED hits by role with the reason the role is allowed
(baseline modules compare with IEEE 754 on purpose; analytic scripts use arbitrary precision; display code draws figures; negative controls plant bad code on purpose), scope B ATTENTION
and scope C OWNER lists, and scope A_strict. Gate PASS iff the number of CANDIDATE hits of R1+R2+R3+R4+R5c+R6 in scope A is 0. Gate-logic controls (must behave as stated): a synthetic
corpus with a planted R1 hit in a CRAM_PATH unit makes the gate FAIL; the same hit in a BASELINE unit, inside a function named baseline_ieee754_x, inside a control scope, or only in a
comment leaves it PASS (5 controls, all required).

### N9a.6 The claim read literally on every unit
Claim (literal reading of "across all source modules"): zero R1-R6 hits in all 536 units with no role excusal. Test: scope C, all classes except TEXT. Gate PASS iff the count is 0.
Recorded: counts per rule and per role (so that the role-allowed hits are visible as such).

### N9a.7 The scanner against its own oracle and against the repository's tool
Claim: the scanner counts what it says it counts. Test: (a) AST side vs token side (2.3), per unit: R1 count and line multiset, R2, R3x count (plus posonly markers), R4x count, R5c line
multiset; (b) the repository's ast_hygiene.scan (blob at COMMIT, written to work/repo_gates/ and imported from there) on every unit: its `float literal` count must equal R1 and its `true
division` count must equal R3x; its `word in code` count (ast.Name only, regex garner|mixed.?radix|\bmrc\b|fermat|dyncrt|epoch|rollover) is compared with the scanner's R5c restricted to ast.Name
nodes under the tool's own regex (traversal check, must be equal), and the remaining differences against R5c (attributes, definitions, arguments, keywords, the word fermat, the \bmrc\b boundary) are
listed per category, not gated; (c) the oracle is also run on every snippet of section 4 and must agree there. Gate PASS iff (a) agrees on 536/536 units for every item, (b) R1 and R3x equal on
536/536 units and the Name-restricted R5 equal on 536/536, and (c) agrees on all snippets. Disagreements are listed unit by unit; a disagreement is first treated as a bug of run.py.

### N9a.8 Sensitivity to the definition of "Fraction function"
Claim: the verdict of N9a.5 does not depend on how "Fraction function" is operationalised. Test: counts of R3 and R4 in scope A and scope C under F1, narrow, S3', S4, S5, and the outcome of the N9a.5 gate
(zero CANDIDATE hits of R1+R2+R3+R4+R5c+R6 in scope A, with R3 and R4 taken under the variant) under each. Gate PASS iff inclusion sanity holds for every hit (2.5) AND the N9a.5 outcome is the same under all five
definitions. If the outcomes differ the status is FAIL and out.txt names the definitions on each side (the dependence is then the finding). Recorded: all counts.

### N9a.9 Shell sources and the Python inside them
Claim: the tracked shell scripts contain no R5 word and no Fermat pattern on a code line, and the Python they embed has no R1-R6 candidate. Test: section 2.7 on all tracked .sh files and their
heredoc bodies; controls S1-S8 of section 4. Gate PASS iff shell code-line matches of W and of the Fermat patterns = 0, the embedded-body R1-R6 CANDIDATE count = 0, and the shell controls behave as
expected (8/8). Recorded: file counts, line counts, the number of heredoc bodies extracted, a per-file table.

### N9a.10 Rust sources
Claim: the doc's "all source modules" includes Rust crates; their scan is zero. Test: count tracked .rs files; if there are any, scan them as in N9a.9 (code line = not starting with `//`). If the
count is 0 the status is NOT_RUN(no tracked .rs file in this repository), and the sentence "the Rust crates are not in this repository" is the observation. Gate: PASS iff .rs files exist and the
scan finds 0 code-line matches; FAIL iff they exist and it finds some; NOT_RUN iff there are none.

### N9a.11 Inventory of the repository's own static gates
Claim: the six rules of the doc each have an implementing script in the repository. Test: for every tracked .py unit, by AST: R1 implementer = imports ast and has an isinstance(., float) test (float
as the second argument or inside the tuple); R2 = imports ast and has isinstance with complex; R3 = imports ast and references Div (ast.Div or a name Div); R4 = references FloorDiv; R5 = a non-docstring
string constant that matches at least three of the six words of W; R6 = imports ast and references Sub together with a string constant "pow". Print each implementer with the evidence line, and for
R3/R4 whether the file also mentions Fraction (so whether it scopes to Fraction functions at all). Gate PASS iff every rule R1..R6 has at least one implementer. Scope of detection: this lists scripts
that look for the rule; it does not judge whether they work.

### N9a.12 Reproduction of the repository's own stated lint numbers (source-stated numbers versus observed)
Claim (README of open-nodes-2026-12-26, "Lint notes"): ast_hygiene.py over the four trees open-nodes-2026-12-26, one-series-for-the-seventeen-2026-12-26, ramanujan-solo-checkoff-2026-12-26,
dresden-first-pass-2026-12-26 (run from evidence/current) reports 166 files, 385 leads outside baseline functions, 456 inside, 24 extended-Euclid inverses (per tree 138/321/454/22, 4/2/1/1,
22/60/1/0, 2/2/0/1) and by kind outside 203/67/58/27/17/4/3/2/2/1/1 as listed in section 0; and the forbidden-word grep of the README finds 48 lines in 34 files. Test: run the repository's
ast_hygiene.main on the exported four trees with cwd = export/evidence/current (stdout captured), parse its summary lines, compare with the numbers above and (order-insensitively) with the
recorded edits_at_assembly/checks/ast_hygiene_log.txt block by block; run the README's grep (`grep -rniE 'garner|mixed.?radix|\bmrc\b|fermat|prime.?power|epoch|rollover|dyncrt'
--include='*.py' --include='*.c'` on the four trees) and compare the line set with forbidden_words_grep_log.txt. Gate PASS iff every summary number equals the stated one, every OUTSIDE block of the log
is reproduced with the same lines, and the grep line set equals the recorded set (48 lines, 34 files). A mismatch is reported number by number (the README may describe an earlier state of the tree).

## 4. Tables of the controls that must behave as stated (snippet tables are data in run.py; \n is a newline)

Required eight bad snippets (each must be flagged by its own rule, and the rule count printed):
 B1 R1: `x = 0.5` | B2 R2: `z = 1 + 2j` | B3 R3: `from fractions import Fraction\ndef f(a):\n    return Fraction(a) / 3` | B4 R4: `from fractions import Fraction\ndef g(a):\n    return Fraction(a) // 3`
 B5 R5c: `def garner(a, b):\n    return a` | B6 R5c: `epoch = 0\nepoch += 1` | B7 R5c: `def rollover(x):\n    return x` | B8 R6: `def inv(a, m):\n    return pow(a, m - 2, m)`
Required eight clean snippets (no claim rule may flag them):
 G1 `x = 5\ny = 0x1e5\nz = 1_000` | G2 `z = (1, 2)\nj = 3\nk = 2 * j` | G3 `from fractions import Fraction\ndef f(a):\n    return Fraction(a, 3)` | G4 `def g(a):\n    return a // 3\ndef h(a):\n    return a / 3`
 (R3x and R4x context rows fire, R3 and R4 do not) | G5 `def gather(a, b):\n    return a\ngarnet = 1` | G6 `epic = 0\nepic += 1` | G7 `def roll(x):\n    return x\nrolled_over = 1` | G8 `def inv(a, m):\n    return pow(a, -1, m)`
Extended bad variants X (expected claim-rule counts in brackets; a rule not named has count 0):
 X1 `x = -1.5` [R1 1] | X2 `x = .5` [R1 1] | X3 `x = 5.` [R1 1] | X4 `x = 1e3` [R1 1] | X5 `x = 1E-3` [R1 1] | X6 `s = f"{y * 3.5}"` [R1 1] | X7 `def f(a=0.5):\n    return a` [R1 1]
 X8 `x = 1e3j` [R2 1] | X9 `x = 2.5J` [R2 1] | X10 `from fractions import Fraction\ndef f(a):\n    a = Fraction(a)\n    a /= 3\n    return a` [R3 1] | X11 `from fractions import Fraction\nf = lambda a: Fraction(a) / 3` [R3 1]
 X12 `from fractions import Fraction\ndef outer(a):\n    x = Fraction(a)\n    def inner(b):\n        return b / 3\n    return inner(x)` [R3 1 under F1; narrow 0] | X13 `from fractions import Fraction\nclass C:\n    def m(self, a):\n        return Fraction(a) / 3` [R3 1]
 X14 `import fractions\ndef f(a):\n    return fractions.Fraction(a) / 3` [R3 1] | X15 `from fractions import Fraction as Q\ndef f(a):\n    return Q(a) / 3` [R3 1] | X16 `from fractions import Fraction\nF = Fraction\ndef f(a):\n    return F(a) / 3` [R3 1]
 X17 `from fractions import Fraction\ndef f(a):\n    a = Fraction(a)\n    a //= 3\n    return a` [R4 1] | X18 `from fractions import Fraction\nf = lambda a: Fraction(a) // 3` [R4 1]
 X19 `def f(r):\n    return r.numerator // 2` [R4 0 under F1, 1 under S4: the documented difference between definitions]
 X20 `def f(epoch):\n    return epoch` [R5c 2] | X21 `y = obj.rollover` [R5c 1] | X22 `f(epoch=1)` [R5c 1] | X23 `class MRC:\n    pass` [R5c 1] | X24 `mrc_table = {}` [R5c 1] | X25 `mixed_radix_digits = []` [R5c 1]
 X26 `class MixedRadix:\n    pass` [R5c 1] | X27 `dyncrt = 1` [R5c 1] | X28 `y = pow(x, p - 2, p)` [R6 1] | X29 `y = (lambda x, m: pow(x, m - 2, m))(3, 7)` [R6 1] | X30 `y = x ** (p - 2) % p` [R6 1]
 X31 `y = pow(3, 11, 13)` [R6 1] | X32 `y = pow(x, p - 2, mod=p)` [R6 1] | X33 `y = pow(x, (p - 2), p)` [R6 1]
Extended clean variants Y (expected: all claim-rule counts 0 unless noted):
 Y1 `s = "0.5"\n# 0.5` | Y2 `x = obj.attr5\ny = a1 + b2` | Y3 `s = "2j"\nj = 1` | Y4 `from fractions import Fraction\nHALF = Fraction(1, 2)\ndef f(a):\n    return a / 3` [F1 0; S3' 1; S5 1]
 Y5 `from fractions import Fraction\nx = Fraction(1) / 3` [F1 0 (module level is not inside a function); S5 1] | Y6 `x = "garner"` [R5c 0; R5t string 1] | Y7 `# Garner mixed radix` [R5c 0; R5t comment 2]
 Y8 `def f():\n    """no Garner here"""\n    return 1` [R5c 0; R5t docstring 1] | Y9 `a = pow(x, 2, m)\nb = pow(x, p - 1, m)\nc = pow(x, e, p)` | Y10 `a = pow(x, k - 2, m)` [R6 0; R6l 1]
 Y11 `x = 1 / 3  # a / b` [R3 0; R3x 1] | Y12 `def f(a, /, b):\n    return a + b` [R3x 0; the token oracle sees one `/` that is a posonly marker] | Y13 `s = f"{x:.2f}"` [R1 0] | Y14 `d = {"epoch": 1}` [R5c 0; R5t string 1]
Scanner-mutants SM1-SM8 (the harness must report the mutated scanner as failing the expectation named): SM1 R1 off (B1 unflagged) | SM2 R2 off (B2) | SM3 Fraction-function detection off so R3 never fires (B3)
 | SM4 the same for R4 (B4) | SM5 R5 code layer off (B5, B6, B7) | SM6 R6 off (B8) | SM7 comments counted as code layer (Y7 would be flagged) | SM8 R3 counts `/` anywhere (G4 would be flagged).
Planted P1-P8: for each of B1-B8, the text of the real AGENTS.md followed by a newline and the snippet is scanned; the rule counts differ from those of AGENTS.md alone by exactly the expected counts of the snippet.
Gate-logic controls of N9a.5: GL1 planted R1 in a CRAM_PATH unit (gate FAIL), GL2 the same in a BASELINE unit (PASS), GL3 inside `def baseline_ieee754_x` in a CRAM_PATH unit (PASS), GL4 inside `def negative_control` in a
 CRAM_PATH unit (PASS), GL5 only in a comment (PASS).
Shell controls S1-S8: S1 `garner_decode "$x"` [R5 flagged] | S2 `python3 -c "print(pow(3, p - 2, p))"` [Fermat pattern flagged] | S3 `epoch=$((epoch+1))` [flagged] | S4 `# garner is not used` [not flagged]
 | S5 `echo done` [not flagged] | S6 `python3 -c "print(pow(3, -1, 11))"` [not flagged] | S7 `python3 - <<'PY'\nx = 0.5\nPY` [1 body extracted, R1 1] | S8 `python3 - <<'PY'\nx = 5\nPY` [1 body, R1 0].

## 5. Predictions, and what is recorded but not predicted

Predictions (the only ones; each can be wrong and is then recorded as such):
 - N9a.2 FAIL: tools/check_sister_schedule.py has R3 >= 1 and R4 >= 1 under F1 (seen by reading, section 0). For the other three units only R1 = R2 = R6 = 0 is expected (by reading, not by running).
   The operands may be exact Fractions or ints, so this is a syntactic candidate; the type-aware reading is a DAG node.
 - N9a.5 FAIL as a consequence (check_sister_schedule.py is under tools/ and so in scope A). The number of other candidates, files and rules is NOT predicted.
 - N9a.11 FAIL: R2 and R4 have no implementer (`git grep` finds no FloorDiv and no isinstance(., complex)); the others are expected to have implementers.
 - N9a.3 and N9a.7 are expected to PASS (they test my own scanner; a failure is a bug to fix and is reported).
 - N9a.10 NOT_RUN (no tracked .rs file; 0 seen in the pilot).
Recorded, not predicted: every per-file and per-rule count; the role counts; the count of R5 text-layer matches; which files need attention; the outcome of N9a.1, N9a.4, N9a.6, N9a.8, N9a.9, N9a.12;
how many R3/R4 candidates change status across the variants of 2.5; the numbers of recipe hits by category; the differences between the AST scan and ast_hygiene.

## 6. Hedges that become DAG nodes (status PENDING unless blocked)

D1 type-aware reading of the R3 and R4 candidates (are the operands exact Fractions or ints?): next test = a typed or instrumented replay of each candidate site, in the scratch clone. D2 the ledger T01..T49 (and the
"AST zero-float gate" id) is not in the repository: BLOCKED until the owner exports it. D3 JS-family files (125) are scanned by regex only; an AST scan needs a JS parser (not in this environment): PENDING. D4 for
every code-layer `epoch` hit, whether it names a stored counter or a date / time-scale argument: read by hand, PENDING if any. D5 adding R2 and R4 (and the Fraction-function scoping) to the repository's
ast_hygiene and re-running: the owner's decision, PENDING. D6 the Rust crates named by the doc are in a sibling repository (NINE65_v7): BLOCKED until its checkout is supplied. D7 Python embedded in files that are
not .py/.sh (for example Markdown or JSON) is not scanned: PENDING.

## 7. What a PASS or FAIL does and does not mean

A PASS of N9a.5 would say: in the files that state themselves a CRAM harness or runtime, at this commit, no float or complex literal, no `/` or `//` inside a function that mentions Fraction, no code identifier with one of the six
words, and no Fermat-form pow occurs. It would not say that the arithmetic is exact (a `float()` call, `math.sqrt`, or division of a non-Fraction is outside R1-R4; the context rows show them), and it would not cover Python
that is generated at run time, JS, C, Lean or Rust. A FAIL names the files and lines; every FAIL line is a syntactic candidate whose operand types have not been read (D1). The scan reads the commit's text only; it does not run
any script. R3/R4 are the claim as written ("inside Fraction functions"); the repository's own gates flag `/` anywhere (N9a.11 shows the difference).
