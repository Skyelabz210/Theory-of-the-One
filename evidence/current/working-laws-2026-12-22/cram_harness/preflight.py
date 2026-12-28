"""Mandatory fail-closed pre-flight. Prints setup + all four negative controls on every run.
Usage: python3 -I preflight.py      (exit 0 only if ALL gates pass; otherwise STOP and name the gate)"""
import ast, hashlib, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from math import gcd
from dataclasses import fields
import contract as C
from contract import *
from oracle import CFG, make_state, bump

SRC = open(C.__file__).read()
X1, X2 = 123456789, 456789123
assert X1 < M * 30031 and X2 < M * 30031
results = []
def rec(name, ok, detail): results.append((name, ok)); print(f"  [{'PASS' if ok else 'FAIL'}] {name}: {detail}")

# ---------------- setup ----------------
print("== SETUP ==")
print("contract.py sha256:", hashlib.sha256(SRC.encode()).hexdigest())
print("S6 =", S6, " M =", M, " only split =", ONLY_SPLIT, " fixture X1 =", X1, "(window M*30031 = %d)" % (M * 30031))
for A in CFG.overlap_moduli:
    d = gcd(M, A); print(f"  overlap sister A={A}: d=gcd(M,A)={d}  m=M/d={M//d}  a=A/d={A//d}  gcd(m,a)={gcd(M//d, A//d)}  guards lanes (primes of d)={sorted(C._primes(d))}  K read: K mod a={A//d} via pow(m,-1,a)")
print("  starting offset source:", CFG.start_offset_source or "UNDECLARED")
print(f"  star sister A={CFG.star_modulus} (=1*M+1, e=+1, c=1; composite {CFG.star_modulus} = 59*509); d=1 guards no lane; K read: K = e*c*(r-s) mod A = (r-s) mod A")
print("  coprime small sisters a =", CFG.small_moduli, " (59 divides A: tests that A^-1 mod a is never used)")
cov = set()
for A in CFG.overlap_moduli: cov |= C._primes(gcd(M, A))
print("  coverage = union primes(d_i) =", sorted(cov), " carried primes =", CFG.carried_primes or "none declared")
print("  hooks: Lane 1 time = modulus 1 (x mod 1 = 0, trivially covered); Lane 2 parity/overflow = prime 2; Lane 11 shadow = prime 11 ->", CFG.hooks)
ok_r, R = readable(CFG, 8); print("  R = lcm(A_i/d_i) =", R, "; b=8 readable:", ok_r)

# ---------------- static lint of contract.py (prohibitions A1/A2/INV) ----------------
print("== LINT (A1/A2/INV) ==")
def lint(src):
    bad = []
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.Div): bad.append("true-division/float")
        if isinstance(n, ast.Constant) and isinstance(n.value, float): bad.append("float literal")
        if isinstance(n, ast.Name) and n.id in ("float", "Fraction", "Decimal"): bad.append("float-ish type " + n.id)
        if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "pow" and len(n.args) == 3:
            e = n.args[1]
            if isinstance(e, ast.BinOp) and isinstance(e.op, ast.Sub) and isinstance(e.right, ast.Constant) and e.right.value == 2:
                bad.append("Fermat inverse pow(x,m-2,m)")
        if isinstance(n, ast.AugAssign) and isinstance(n.target, ast.Name) and n.target.id.upper() == "X":
            bad.append("scalar accumulation X op=")
        if isinstance(n, ast.Compare) and any(isinstance(o, (ast.GtE, ast.Gt)) for o in n.ops):
            for side in [n.left] + n.comparators:
                if isinstance(side, ast.BinOp) and isinstance(side.op, ast.Add) and any(isinstance(m, ast.Mod) for m in ast.walk(side)):
                    bad.append("lane-wrap carry trigger")
    if any(w in src.lower() for w in ("garner", "dyncrt", "mixed radix", "mixed-radix")) and False: pass
    return bad
bad = lint(SRC); rec("lint contract.py", not bad, "clean" if not bad else bad)
mutants = {"float": "x = 1.5", "div": "y = a / b", "fermat": "z = pow(x, m-2, m)", "accum": "X += 1", "carry": "c = (r + (s % p)) >= p"}
caught = {k: bool(lint(v)) for k, v in mutants.items()}
rec("lint catches its own mutants", all(caught.values()), caught)
names = {f.name for f in fields(State)}
rec("State holds no K / counters", not (names & {"K", "k", "kappa", "epoch", "counter", "winding"}), sorted(names))

# ---------------- positive control ----------------
print("== POSITIVE CONTROL ==")
good = make_state(X1)
rec("valid state accepted", validate_state(good, CFG) == set(), validate_state(good, CFG))
rec("negative states accepted as written", all(validate_state(make_state(x), CFG) == set() for x in (-1, -5, -84, -X1, -M * 30031)), "E = -1 for [-M*A, 0)")
rec("coupled step accepted", check_step(good, make_state(X1 + 1)) == set(), "all trays +1")   # fixture oracle builds X1+1 readings

# ---------------- the four mandatory negative controls (each must fire ONLY its own code) ----------------
print("== MANDATORY NEGATIVE CONTROLS (each isolated: exact code set must equal the expected one) ==")
# T05: incompatible pair, s !== r (mod d), everything else consistent
for i, s in enumerate(good.overlap):
    assert (s.value + 1) % s.modulus != 0
    bad_ov = list(good.overlap); bad_ov[i] = bump(s, 1)
    got = validate_state(State(good.primary, tuple(bad_ov), good.star, good.small), CFG)
    rec(f"T05 incompatible pair on A={s.modulus} (d={gcd(M, s.modulus)})", got == {OVERLAP}, sorted(got))
# T08b: step ONE tray alone; must fail the coupled-step check on a d>1 sister
coupled_ok = check_step(good, make_state(X1 + 1))
solo_primary = State(bump(good.primary, 1), good.overlap, good.star, good.small)
got = check_step(good, solo_primary); rec("T08b S6 stepped +1 alone", got == {STEP}, sorted(got))
solo_sister = State(good.primary, (bump(good.overlap[0], 1),) + good.overlap[1:], good.star, good.small)
got = check_step(good, solo_sister); rec("T08b sister A=3570 stepped +1 alone", got == {STEP}, sorted(got))
# O8: foreign-source splice on the d=1 star sister. Numeric checks cannot see it (gcd=1) -> only SameSource may catch it
g1 = make_state(X1, "S1", "e0"); g2 = make_state(X2, "S2", "e0")
spliced = State(g1.primary, (), g2.star, ())            # valid reading of ANOTHER source on A=30031
off = validate_state(spliced, CFG, check_binding=False); on = validate_state(spliced, CFG)
rec("O8 splice invisible without binding (proves gcd=1 passes foreign integers)", off == set(), sorted(off))
rec("O8 SameSource binding rejects the splice", on == {SOURCE}, sorted(on))
spliced_tag = State(g1.primary, g1.overlap, make_state(X1, "S1", "e1").star, ())   # same source, different event epoch
rec("O8b event-epoch binding rejects same-source/other-epoch splice", validate_state(spliced_tag, CFG) == {SOURCE}, sorted(validate_state(spliced_tag, CFG)))
# T03f: perturb r_a by +1 -> D_a != 0 (kappa_full computed directly; a=59 divides A so A^-1 mod a would not exist)
for j, a in enumerate(good.small):
    sm = list(good.small); sm[j] = bump(a, 1)
    got = validate_state(State(good.primary, good.overlap, good.star, tuple(sm)), CFG)
    rec(f"T03f r_a+1 at a={a.modulus}" + (" (a | A, no inverse exists)" if CFG.star_modulus % a.modulus == 0 else ""), got == {DEFECT}, sorted(got))

# in-lock overlap corruption (+d keeps s = r mod d, so T05 is blind): only the defect check can see it
for i, s in enumerate(good.overlap):
    ov = list(good.overlap); ov[i] = bump(s, gcd(M, s.modulus))
    got = validate_state(State(good.primary, tuple(ov), good.star, good.small), CFG)
    rec(f"T03f in-lock overlap shift +d on A={s.modulus}", got == {DEFECT}, sorted(got))
# ---------------- extra configuration gates ----------------
print("== CONFIG GATES ==")
def cfg_with(**kw):
    d = dict(overlap_moduli=CFG.overlap_moduli, star_modulus=CFG.star_modulus, small_moduli=CFG.small_moduli,
             carried_primes=(), required_carried=(), hooks={"time": 1, "parity": 2, "shadow": 11}, splits=(),
             start_offset_source=CFG.start_offset_source); d.update(kw); return Config(**d)
rec("declared hooks (time=1, parity=2, shadow=11) -> config passes", check_config(cfg_with()) == [], check_config(cfg_with()))
for nm, kw, exp in (("Lane 1 hook declared as a prime (2) refused", dict(hooks={"time": 2, "parity": 2, "shadow": 11}), [HOOKS]),
                    ("Lane 2 hook missing refused", dict(hooks={"time": 1, "shadow": 11}), [HOOKS]),
                    ("Lane 2 hook wrong prime (3) refused", dict(hooks={"time": 1, "parity": 3, "shadow": 11}), [HOOKS]),
                    ("Lane 11 hook wrong prime (13) refused", dict(hooks={"time": 1, "parity": 2, "shadow": 13}), [HOOKS]),
                    ("undeclared starting-offset source refused", dict(start_offset_source=""), [OFFSET])):
    g = check_config(cfg_with(**kw)); rec(nm, g == exp, g)
rec("split 210x143 refused", check_config(cfg_with(splits=((210, 143),))) == [SPLIT], check_config(cfg_with(splits=((210, 143),))))
rec("split 2730x11 allowed", check_config(cfg_with(splits=(ONLY_SPLIT,))) == [], check_config(cfg_with(splits=(ONLY_SPLIT,))))
rec("coverage gap refused", COVER in check_config(cfg_with(overlap_moduli=(3570,))), check_config(cfg_with(overlap_moduli=(3570,))))
rec("undeclared carried prime 23 refused", check_config(cfg_with(required_carried=(23,))) == [CARRIED], check_config(cfg_with(required_carried=(23,))))
rec("declared carried prime 23 accepted", check_config(cfg_with(required_carried=(23,), carried_primes=(23,))) == [], "")
# lazy K / transduction vs oracle: for EVERY divisor b>=2 of L = M*R, readable(b) must be True AND transduce(b) must equal X mod b;
# for non-divisors with readable False, transduce must refuse.
from itertools import product
R_all = readable(CFG, 2)[1]; L = M * R_all
fac = {}
for q in sorted(C._primes(L)):
    e_, n_ = 0, L
    while n_ % q == 0: n_ //= q; e_ += 1
    fac[q] = e_
divs = [1]
for q, e_ in fac.items(): divs = [d * q ** k for d in divs for k in range(e_ + 1)]
divs = sorted(d for d in divs if d >= 2)
bad_read = [b for b in divs if not readable(CFG, b)[0]]
mism = []; refused = []
SRCS = (X1, X2, 0, 1, M * 30031 - 1, 5000000, -1, -84, -X1, -M * 30031)
for X in SRCS:
    stx = make_state(X)
    for b in divs:
        try:
            if transduce(stx, b) != X % b: mism.append((X, b))
        except ValueError: refused.append((X, b))
rec("every divisor b of L = M*R is readable", not bad_read, f"{len(divs)} divisors of L={L}; unreadable: {bad_read[:5]}")
rec("transduce == X mod b for all divisors b | L, 10 sources (4 negative)", not mism and not refused, f"mismatches={len(mism)} refused={len(refused)} of {len(divs) * len(SRCS)} checks")
nd = [b for b in (8, 24, 4, 25, 49, 121, 16) if not readable(CFG, b)[0]]
ref_ok = True
for b in nd:
    try: transduce(good, b); ref_ok = False
    except ValueError: pass
rec("non-readable b is refused (no guessing)", ref_ok and bool(nd), nd)
b323 = transduce(good, 323); rec("b=323 (17*19) via pairwise combination", b323 == X1 % 323, (b323, X1 % 323))

# INCONSISTENT-RESIDUE negative control (bypasses validate_state/admit on purpose: transduce must defend itself).
# small sister 59 divides the star modulus 30031 = 59*509, so K mod 59 is read twice; perturb ONE reading and they contradict.
from dataclasses import replace as _rep
inc_good = make_state(X1)
i59 = [i for i, sm in enumerate(inc_good.small) if sm.modulus == 59][0]
inc_bad = _rep(inc_good, small=tuple(bump(sm, 1) if sm.modulus == 59 else sm for sm in inc_good.small))
rec("bypass: contradicting state really is rejected by validate_state (so the test below is bypassing a live gate)", validate_state(inc_bad, CFG) == {DEFECT}, sorted(validate_state(inc_bad, CFG)))
inc_bs = [b for b in divs if b // gcd(M, b) != 1]
inc_ok = 0; inc_leak = []
for b in inc_bs:
    try: transduce(inc_bad, b); inc_leak.append(b)
    except ValueError as ex:
        if str(ex).startswith("INCONSISTENT_K"): inc_ok += 1
        else: inc_leak.append(b)
rec("INCONSISTENT_K: transduce refuses every b with h_b>1 on a contradicting state (incl. single-sister fast-path b)", not inc_leak and inc_ok == len(inc_bs), f"{inc_ok}/{len(inc_bs)} refused; leaked={inc_leak[:6]}")
b_free = [b for b in divs if b // gcd(M, b) == 1][:3]
rec("h_b=1 reads no K: still answered on the same state (no over-refusal)", all(transduce(inc_bad, b) == X1 % b for b in b_free), b_free)
rec("same b on the unperturbed state is NOT refused (guard has no false positives on valid input)", all(transduce(inc_good, b) == X1 % b for b in inc_bs), f"{len(inc_bs)} b")

# ---------------- WIRED KERNEL: owner's cram_contract_v3_3.py (active kernel from 22 Dec 2026) ----------------
# fail-closed: pinned hash, its own static gate, its own four controls (gate-tag asserting), then a VALUE-FOR-VALUE cross-check
# of transduce(b) against this harness over every b tested, including the b that BOTH must refuse.
import hashlib, importlib.util
V33_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "v3_1", "cram_contract_v3_3.py")
V33_SHA = "d7b758f3417cd8185ba92ab6c5740e1ef22e9be69235610649655697e76b1f50"
print("  -- wired kernel: " + V33_PATH)
try:
    _src32 = open(V33_PATH, encoding="utf-8").read()
    _sha32 = hashlib.sha256(_src32.encode("utf-8")).hexdigest()
except OSError as ex:
    _src32, _sha32 = None, "MISSING (%s)" % ex
rec("v3_3 kernel present and hash-pinned (v3_2 + signed window, transduce guard, implied targets)", _sha32 == V33_SHA, _sha32[:16] + "...")
if _sha32 == V33_SHA:
    _spec = importlib.util.spec_from_file_location("cram_contract_v3_3", V33_PATH)
    K33 = importlib.util.module_from_spec(_spec); sys.modules["cram_contract_v3_3"] = K33; _spec.loader.exec_module(K33)
    rec("v3_3 passes its own static gate (A1 floats, banned names, Fermat inverse)", K33.check_static_compliance(_src32) is True, "check_static_compliance")
    cfg32 = K33.Config(sisters=(3570, 2717), carried=(37, 73, 59), extension=())
    try: rep32 = K33.run_controls(cfg32)       # raises ContractViolation if any control fails or fires on the wrong gate
    except K33.ContractViolation as ex:
        rep32 = None; rec("v3_3 run_controls (T05, T08b, O8, T03f + oracle)", False, str(ex)[:160])
    print("     v3_3 setup: primary S6 M=%d; sisters %s (d=%s); carried d=1 rails %s; extension %s; A_ADJ=%d" % (K33.M, cfg32.sisters, [gcd(K33.M, a) for a in cfg32.sisters], cfg32.carried, cfg32.extension, K33.A_ADJ))
    for k_ in ("T05_incompatible_pair", "T08b_single_tray_step", "O8_foreign_coprime_splice", "T03f_off_by_one_defect"):
        if rep32 is not None: rec("v3_3 control " + k_, True, rep32[k_])
    rec("v3_3 R equals this harness's R (same K moduli: 17,19,37,73,59,30031)", cfg32.R == R_all, f"{cfg32.R} vs {R_all}")
    # readable() agreement over every b in 2..6000 plus every divisor of L
    Bset = sorted(set(range(2, 6001)) | set(divs))
    dis_r = [b for b in Bset if bool(cfg32.readable(b)) != bool(readable(CFG, b)[0])]
    rec("readable(b) agrees on every b in 2..6000 and all %d divisors of L" % len(divs), not dis_r, f"{len(Bset)} b tested; disagreements={dis_r[:6]}")
    # value-for-value transduce
    Xs = sorted({0, 1, 29, 30, 12345, 5000000, K33.M * K33.A_ADJ - 1} | {(i * 1000003 * 97 + 12345) % (K33.M * K33.A_ADJ) for i in range(1, 34)} | {-1, -5, -84, -30030, -30031, -123456789, -K33.M * K33.A_ADJ} | {-1 - (i * 1000003 * 89 + 777) % (K33.M * K33.A_ADJ) for i in range(1, 34)})
    agree_val = agree_ref = dis = bad_oracle = 0; dis_ex = []
    for Xv in Xs:
        mine = make_state(Xv, source="xchk", tag="e0"); st32 = K33.State.ingest(cfg32, Xv, "xchk", 0)
        for b in Bset:
            try: ma = transduce(mine, b)
            except ValueError: ma = None
            try: va = st32.transduce(b)
            except K33.ContractViolation: va = None
            if ma is None and va is None: agree_ref += 1
            elif ma == va:
                agree_val += 1
                if ma != Xv % b: bad_oracle += 1
            else:
                dis += 1; dis_ex.append((Xv, b, ma, va))
    rec("transduce(b) agrees VALUE-FOR-VALUE (answers equal, refusals equal)", dis == 0, f"{len(Xs)} X x {len(Bset)} b = {len(Xs) * len(Bset)} pairs: both answer & equal={agree_val}, both refuse={agree_ref}, disagree={dis} {dis_ex[:3]}")
    rec("every jointly-answered value equals X mod b (oracle)", bad_oracle == 0, f"{agree_val} answered values, {bad_oracle} wrong")
    # direct transduce() on a contradicting state, admit() bypassed by the caller: must fail closed
    bad32 = K33.State.ingest(cfg32, X1, "xchk", 0)
    bad32.car[59] = K33.Reading(59, bad32.car[59].val + 1, "xchk", 0)
    adm = bad32.violations()
    ans32 = []; ref32 = 0
    for b in inc_bs:
        try: ans32.append((b, bad32.transduce(b)))
        except K33.ContractViolation: ref32 += 1
    wrong32 = sum(1 for b, v in ans32 if v != X1 % b)
    rec("v3_3 admit() flags the contradicting state (gate T03f)", "T03f" in {t for t, _ in adm}, sorted({t for t, _ in adm}))
    rec("v3_3 transduce() called directly on that state refuses every b with h_b>1", ref32 == len(inc_bs) and not ans32, f"refused {ref32}/{len(inc_bs)}; wrong values {wrong32}")
    sgn = [x for x in Xs]; rec("v3_3 boundary_X returns the authentic signed integer", all(K33.State.ingest(cfg32, x, "xchk", 0).boundary_X() == x for x in sgn), f"{len(sgn)} X, {sum(x < 0 for x in sgn)} negative")

# ---------------- verdict ----------------
print("== REAL-CONFIG GATE (CFG as declared in oracle.py) ==")
real = check_config(CFG)
print("  check_config(CFG) ->", real, "  <-- Lane 1 (time) / Lane 2 (parity/overflow) prime mapping is UNDECLARED" if HOOKS in real else "")
fails = [n for n, ok in results if not ok]
print("== VERDICT ==")
print(f"  {sum(ok for _, ok in results)}/{len(results)} checks passed;", "controls+lint OK" if not fails else "FAILED: " + "; ".join(fails))
if fails: print("  STOP: failed gate(s):", fails); sys.exit(2)
if real: print("  STOP: real-config gate failed:", real, "-- no real data accepted until declared"); sys.exit(3)
print("  READY"); sys.exit(0)
