"""CY0: replay of the owner's verifier (verify_starlift_prime_spectrum.py) number by number against the paper. Offline exact-integer batch (not a CRAM run).
The owner's script is copied byte for byte into fresh empty directories and run with `python3 -I`; mutated copies (one change each) are run in their own directories.
Exact integers only; no floats, no random; every inverse-free check uses positive exponents."""
import ast, hashlib, json, os, shutil, subprocess, sys
from collections import Counter
from math import gcd, isqrt
HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
SCRATCH = os.path.dirname(TESTS)
sys.path.insert(0, TESTS)
from gatekit import Run
from nt import primes_upto

R = Run("CY0", "offline exact-integer batch (replay of the owner's verifier)")
WANT_SHA = "49d0ff1bb1b710638304b358dcd992fbe53f478b00fb6c924cff8aa86106c503"
CAND = [SCRATCH + "/new_uploads_20261231/0f3b639a-verify_starlift_prime_spectrum.py", SCRATCH + "/uploads_txt/0f3b639a-verify_starlift_prime_spectrum.txt"]
SCRIPT = "verify_starlift_prime_spectrum.py"
RUNS = HERE + "/verifier_runs"

# ---- CY0.1
R.node("CY0.1", "The script file is the one the paper names (sha256, 8,220 bytes, 198 lines)", "the uploaded file")
path = next((c for c in CAND if os.path.exists(c) and hashlib.sha256(open(c, "rb").read()).hexdigest() == WANT_SHA), None) or next(c for c in CAND if os.path.exists(c))
data = open(path, "rb").read()
src = data.decode("utf-8")
R.eq("sha256", hashlib.sha256(data).hexdigest(), WANT_SHA)
R.eq("bytes", len(data), 8220)
R.eq("lines", data.count(b"\n"), 198)
R.obs("file %s: sha256 %s, %d bytes, %d lines" % (os.path.basename(path), hashlib.sha256(data).hexdigest(), len(data), data.count(b"\n")))

# ---- CY0.2
R.node("CY0.2", "Static check of the script: standard library only, no float literal, no division operator, no banned call", "the whole file (AST)")
tree = ast.parse(src)
mods = sorted({a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
              | {n.module.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)})
consts = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Constant) and type(n.value) in (float, complex)]
bytes_consts = sorted({repr(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant) and type(n.value) is bytes})
divs = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Div)]
calls = sorted({n.func.id for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)})
banned = sorted(set(calls) & {"float", "open", "eval", "exec", "compile", "__import__", "input", "complex"})
R.eq("imports", mods, ["collections", "json", "math"])
R.eq("float or complex constants", consts, [])
R.eq("true-division operators", divs, [])
R.eq("banned calls", banned, [])
R.rec("the only non-int, non-str constants are bytes literals %s (bytearray sieve flags), not numbers" % bytes_consts)
R.obs("imports %s; calls used %s; 0 float constants, 0 '/' operators" % (mods, calls))

# ---- launch every run at once
def launch(name, body):
    d = "%s/%s" % (RUNS, name)
    if os.path.isdir(d):
        shutil.rmtree(d)
    os.makedirs(d)
    open("%s/%s" % (d, SCRIPT), "wb").write(body)
    po = subprocess.Popen([sys.executable, "-I", SCRIPT], cwd=d, stdout=open(d + "/stdout.txt", "w"), stderr=open(d + "/stderr.txt", "w"))
    return po, d


def mutate(old, new):
    assert data.count(old.encode()) == 1, old
    return data.replace(old.encode(), new.encode())


MUT = {
    "a": ("P = 1332 -> 1331", "M, A, P = 36, 37, 1332", "M, A, P = 36, 37, 1331", "cubic closure"),
    "b": ("StarLift (r-s) -> (r+s)", "require((r-s) % A == k, 'StarLift')", "require((r+s) % A == k, 'StarLift')", "StarLift"),
    "c": ("Mordell point (4,12) -> (4,13)", "(4,12)", "(4,13)", "point substitution"),
    "d": ("len(hits)==32 -> 33", "len(hits)==32 and", "len(hits)==33 and", "four-prime search"),
    "e": ("depth digit == k -> == k+1", "(delta//q)%A==k,'depth digit'", "(delta//q)%A==(k+1)%A,'depth digit'", "depth digit"),
    "f": ("ladder [0,1,1,1,1,1] -> [...,2]", "tower==[0,1,1,1,1,1]", "tower==[0,1,1,1,1,2]", "adjacent ladder depth"),
}
procs = {"run1": launch("run1", data), "run2": launch("run2", data)}
for k, (lab, old, new, msg) in MUT.items():
    procs["mut_" + k] = launch("mut_" + k, mutate(old, new))
rc = {n: p.wait() for n, (p, d) in procs.items()}


def out_of(n):
    return open(procs[n][1] + "/stdout.txt").read()


def err_last(n):
    t = open(procs[n][1] + "/stderr.txt").read().strip().splitlines()
    return t[-1] if t else ""


# ---- CY0.3
R.node("CY0.3", "The script runs to completion in a fresh directory with python3 -I, prints status PASS with the three ranges, and a second run is byte-identical", "two full runs")
rec = json.loads(out_of("run1"))
R.eq("exit status of the two runs", (rc["run1"], rc["run2"]), (0, 0))
R.eq("status", rec["status"], "PASS")
R.eq("ranges", rec["ranges"], {"prime_upper_inclusive": 10000000, "square_index_upper_inclusive": 100000, "cubic_shell_upper_inclusive": 1000000000})
h1, h2 = hashlib.sha256(out_of("run1").encode()).hexdigest(), hashlib.sha256(out_of("run2").encode()).hexdigest()
R.eq("sha256 of the two outputs", h1, h2)
shutil.copyfile(procs["run1"][1] + "/stdout.txt", HERE + "/receipt.json")
R.obs("status %s; receipt sha256 %s (both runs); the receipt is saved as receipt.json" % (rec["status"], h1))

# ---- CY0.4
R.node("CY0.4", "joint_states, cubic_solutions and the eight Mordell points", "receipt fields")
pts = [tuple(p) for p in rec["verified_mordell_points"]]
R.eq("joint_states", rec["joint_states"], 1332)
R.eq("cubic_solutions", rec["cubic_solutions"], [[1, 2, 1], [36, 37, 11]])
R.eq("eight points", sorted(pts), sorted([(-4, 4), (-4, -4), (1, 9), (1, -9), (4, 12), (4, -12), (44, 292), (44, -292)]))
R.eq("points substituted again (y^2 = x^3 + 80)", [p for p in pts if p[1] ** 2 != p[0] ** 3 + 80], [])
R.rec("mordell_completeness field says: %s" % rec["mordell_completeness"])
R.obs("joint_states %d; cubic solutions %s; %d Mordell points, all substitute; completeness is external (as the field says)" % (rec["joint_states"], rec["cubic_solutions"], len(pts)))

# ---- CY0.5
R.node("CY0.5", "Safe Basis spectrum table", "receipt prime_orders")
po = rec["prime_orders"]
col = lambda key: [row[key] for row in po]
R.eq("primes", col("prime"), [2, 3, 5, 7, 11, 13])
R.eq("log2 mod 36", col("log2"), [1, 26, 23, 32, 30, 11])
R.eq("anchor orders mod 37", col("anchor_order"), [36, 18, 36, 9, 6, 36])
R.eq("Euler signs", col("quadratic_sign"), [-1, 1, -1, 1, 1, -1])
R.eq("joint orders mod 1332", col("joint_order"), [None, None, 36, 18, 6, 36])
R.eq("half-turns mod 1332", col("joint_half_turn"), [None, None, 73, 667, 1331, 73])


def order(a, m):
    if gcd(a, m) != 1:
        return None
    x, n = a % m, 1
    while x != 1:
        x, n = x * a % m, n + 1
    return n


own = []
lg = {}
x = 1
for e in range(36):
    lg[x] = e
    x = x * 2 % 37
for q in (2, 3, 5, 7, 11, 13):
    j = order(q, 1332)
    own.append(dict(prime=q, log2=lg[q], anchor_order=order(q, 37), quadratic_sign=1 if pow(q, 18, 37) == 1 else -1, joint_order=j,
                    joint_half_turn=(pow(q, j // 2, 1332) if j and j % 2 == 0 else None)))
R.eq("own recomputation of the whole table equals the receipt", own, po)
R.obs("log2 %s; orders mod 37 %s; joint orders %s; half-turns %s; own recomputation equal" % (col("log2"), col("anchor_order"), col("joint_order"), col("joint_half_turn")))

# ---- own prime tables (independent of the script's sieve)
LIM = 10 ** 7
PR = primes_upto(LIM)
IS = bytearray(LIM + 1)
for p in PR:
    IS[p] = 1

# ---- CY0.6
R.node("CY0.6", "Ordinary-prime control: 664,567 primes, 432 cells, 1,490 to 1,595 per cell, quadratic signs 332,041 and 332,526", "receipt prime_control; primes 37 < p <= 10^7")
pc = rec["prime_control"]
R.eq("count", pc["count"], 664567)
R.eq("occupied cells", pc["occupied_cells"], 432)
R.eq("min and max cell count", (pc["min_cell_count"], pc["max_cell_count"]), (1490, 1595))
R.eq("sign counts as a multiset", sorted(pc["sign_counts"].values()), [332041, 332526])
cells = Counter(); sg = Counter()
qr = {k * k % 37 for k in range(1, 37)}
for p in PR:
    if p > 37:
        cells[(p % 36, (p // 36) % 37)] += 1
        sg["quadratic_residue" if p % 37 in qr else "quadratic_nonresidue"] += 1
R.eq("own recount (cells, min, max, signs)", (sum(cells.values()), len(cells), min(cells.values()), max(cells.values()), dict(sg)),
     (pc["count"], pc["occupied_cells"], pc["min_cell_count"], pc["max_cell_count"], pc["sign_counts"]))
R.rec("labels: receipt quadratic_residue = %d, quadratic_nonresidue = %d; the paper's 'positive' 332,041 and 'negative' 332,526 %s" % (
    pc["sign_counts"]["quadratic_residue"], pc["sign_counts"]["quadratic_nonresidue"],
    "map to residue and nonresidue" if pc["sign_counts"]["quadratic_residue"] == 332041 else "are swapped relative to the receipt's labels (a label difference, not a number difference)"))
R.obs("%d primes, %d cells occupied, per-cell %d to %d, signs %s" % (pc["count"], pc["occupied_cells"], pc["min_cell_count"], pc["max_cell_count"], pc["sign_counts"]))

# ---- CY0.7
R.node("CY0.7", "Twin products: 58,979 pairs, 18 phases, phase 36 has 1,679, the 17 two-root phases 3,292 to 3,464", "receipt twin_products; 6k -+ 1 <= 10^7")
tp = rec["twin_products"]
ph = {int(k): v for k, v in tp["phase_counts"].items()}
want_ph = [0, 2, 3, 6, 8, 9, 10, 11, 15, 20, 24, 25, 26, 27, 29, 32, 33, 36]
R.eq("count", tp["count"], 58979)
R.eq("phase set", sorted(ph), want_ph)
R.eq("phase 36 count", ph[36], 1679)
two = [v for k, v in ph.items() if k != 36]
R.eq("two-root range", (len(two), min(two), max(two)), (17, 3292, 3464))
mine = Counter()
for k in range(1, (LIM - 1) // 6 + 1):
    if IS[6 * k - 1] and IS[6 * k + 1]:
        mine[(k * k - 1) % 37] += 1
R.eq("own recount of the phase histogram", dict(mine), ph)
R.obs("%d twin pairs; 18 phases; phase 36: %d; the 17 others between %d and %d; own recount equal" % (tp["count"], ph[36], min(two), max(two)))


def mr(n):
    if n < 2:
        return False
    for q in (2, 3, 5, 7, 11, 13, 17):
        if n % q == 0:
            return n == q
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 3, 5, 7, 11, 13, 17):
        y = pow(a, d, n)
        if y == 1 or y == n - 1:
            continue
        for _ in range(s - 1):
            y = y * y % n
            if y == n - 1:
                break
        else:
            return False
    return True


# ---- CY0.8
R.node("CY0.8", "Four-prime square shells: 2,005 wheel survivors, 32 alignments, first four k, fifth row", "receipt square_shells; 1 <= k <= 100,000")
sq = rec["square_shells"]
mt = sq["matches"]
R.eq("wheel survivors and matches", (sq["wheel_survivors"], len(mt)), (2005, 32))
R.eq("first four k", [m["k"] for m in mt[:4]], [1, 6, 629, 4489])
R.eq("first four K mod 37", [m["K_mod37"] for m in mt[:4]], [1, 36, 0, 33])
R.eq("fifth row", (mt[4]["k"], mt[4]["H"], mt[4]["K_mod37"], mt[4]["anchor"], mt[4]["double_anchor"], mt[4]["twin"]), (5854, 1233695376, 27, 1233695377, 2467390753, [1233695381, 1233695383]))
bad = [m["k"] for m in mt if not (m["H"] == 36 * m["k"] ** 2 and m["anchor"] == m["H"] + 1 and m["double_anchor"] == 2 * m["H"] + 1 and m["twin"] == [m["H"] + 5, m["H"] + 7]
                                  and m["K_mod37"] == m["k"] ** 2 % 37 and all(mr(v) for v in (m["anchor"], m["double_anchor"], *m["twin"])) and m["H"] % 5 == 1 and (4 * m["H"] + 1) % 5 == 0)]
R.eq("every reported hit: fields consistent, four values prime (own Miller-Rabin), H = 1 mod 5, 5 | 4H + 1", bad, [])
R.obs("%d alignments, %d wheel survivors; first k %s with K mod 37 %s; fifth k = %d, H = %d, K mod 37 = %d; all %d hits re-verified" % (
    len(mt), sq["wheel_survivors"], [m["k"] for m in mt[:4]], [m["K_mod37"] for m in mt[:4]], mt[4]["k"], mt[4]["H"], mt[4]["K_mod37"], len(mt)))

# ---- CY0.9
R.node("CY0.9", "Depth: 1,036 digit checks and the adjacent-ladder valuations [0,1,1,1,1,1]", "receipt; t = 0..6")
R.eq("depth_checks", rec["depth_checks"], 1036)
R.eq("ladder valuations", rec["adjacent_ladder_37_valuations"], [0, 1, 1, 1, 1, 1])
vals, shell = [], 36
for _ in range(6):
    v, t = 0, shell
    while t % 37 == 0:
        t //= 37
        v += 1
    vals.append(v)
    shell *= shell + 1
R.eq("own ladder", vals, [0, 1, 1, 1, 1, 1])
R.eq("count by construction 7 x 37 x 4", 7 * 37 * 4, rec["depth_checks"])
R.obs("%d digit checks; ladder valuations %s; own ladder %s" % (rec["depth_checks"], rec["adjacent_ladder_37_valuations"], vals))

# ---- CY0.10
R.node("CY0.10", "The verifier fails closed: the four registered mutants (a to d) are refused with AssertionError at the check they break", "four mutant runs (two more, e and f, are recorded only)")
for k in "abcd":
    lab, old, new, msg = MUT[k]
    R.mutant("(%s) %s" % (k, lab), rc["mut_" + k] != 0 and err_last("mut_" + k) == "AssertionError: " + msg, "rc %d, last stderr line: %s" % (rc["mut_" + k], err_last("mut_" + k)))
for k in "ef":
    lab, old, new, msg = MUT[k]
    R.rec("extra, not preregistered: (%s) %s -> rc %d, last stderr line: %s %s" % (k, lab, rc["mut_" + k], err_last("mut_" + k), "(refused at the named check)" if err_last("mut_" + k) == "AssertionError: " + msg else "(NOT refused at the named check)"))
R.obs("mutants a to d refused at the check they break; extras e and f: rc %d and %d" % (rc["mut_e"], rc["mut_f"]))

R.finish()
