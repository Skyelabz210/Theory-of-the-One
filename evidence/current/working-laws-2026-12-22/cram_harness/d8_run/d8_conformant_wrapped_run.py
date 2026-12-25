"""D8-1 re-expressed as a CONTRACT-CONFORMANT CRAM run (22 Dec 2026 corrected contract; kernel = owner's cram_contract_v3_2.py).
Every row: the written state (signed Q:X coefficient) is loaded INDEPENDENTLY (T08) into S6 + sisters via State.ingest -> admit()
(T05 / O8 SameSource+event / T03f defect, all fail-closed). Then S6 lane readings are compared with the independent mod-30030
regeneration, and K is read lazily at the declared boundary (K_star on A_ADJ for the signed round trip; transduce to 323 and 509).
No floats, no Garner/mixed-radix in the row loop, no stored K/counters, no X += step. numpy only decodes the source files.
Usage: d8_conformant.py [--rows N]   (N limits rows per series for timing; omitted = full 0..1,400,000)"""
import sys, os, json, time, hashlib, subprocess, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); H = os.path.dirname(HERE); sys.path.insert(0, H)
import numpy as np
from math import gcd
import contract as C
LAWS = os.path.dirname(H) + "/"
GENDIR = LAWS + "agents/gen/data1400k/"; REGEN = LAWS + "agents2/d8/regen30030/"
SERIES = ['f','phi','psi','chi','f0','f1','F0','F1','phi0','phi1','psi0','psi1','chi0','chi1','G0','G1','G2']
P1, P2 = 2147145001, 2147024881
V32 = H + "/v3_1/cram_contract_v3_2.py"; V32_SHA = "8457b0e8e2c99d8279ce5ed6ccc44b7f6b4711cd0e7a8e6e7ef3eddac396b4f1"
START_SRC = "Q:X coefficient index n=0 of the generator window q^0..q^1,400,000 (agents/gen/MANIFEST.json, gen.c); every row loaded independently (T08), nothing carried between rows"
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()

def load_v32():
    spec = importlib.util.spec_from_file_location("cram_contract_v3_2", V32)
    K = importlib.util.module_from_spec(spec); sys.modules["cram_contract_v3_2"] = K; spec.loader.exec_module(K); return K

def stop(msg): print("STOP (gate not met): " + msg); sys.exit(4)

ROWS = int(sys.argv[sys.argv.index("--rows") + 1]) if "--rows" in sys.argv else None
assert sha(V32) == V32_SHA, "v3_2 kernel hash mismatch"
K = load_v32()
cfg32 = K.Config(sisters=(3570, 2717), carried=(), extension=())
cfg = C.Config(overlap_moduli=(3570, 2717), star_modulus=30031, small_moduli=(), carried_primes=(), required_carried=(),
               hooks={"time": 1, "parity": 2, "shadow": 11}, splits=(), start_offset_source=START_SRC)

def run_series(task):
    mode, s = task
    t0 = time.time()
    a1 = np.fromfile(GENDIR + f"{s}.P1.u32", dtype='<u4').astype(np.int64); a2 = np.fromfile(GENDIR + f"{s}.P2.u32", dtype='<u4').astype(np.int64)
    l1 = np.where(a1 > P1 // 2, a1 - P1, a1); l2 = np.where(a2 > P2 // 2, a2 - P2, a2)   # declared decode of the source's own residues (symmetric lift; two lanes must agree)
    rg = np.fromfile(REGEN + f"{s}.P1.u32", dtype='<u4')
    if ROWS: l1, l2, rg = l1[:ROWS], l2[:ROWS], rg[:ROWS]
    lane_dis = int((l1 != l2).sum()); mx = int(max(l1.max(), -l1.min()))
    xs, rs = l1.tolist(), rg.tolist()
    MA = K.M * K.A_ADJ
    viol_nonneg = 0
    mis_g = 0; mis_p = [0] * 6; mis_rt = 0; mis_t323 = 0; mis_t509 = 0; viol = 0; wit = []
    for n in range(len(xs)):
        a = xs[n]; r = rs[n]
        x = a if mode == 'raw' else a % MA                 # raw: the written signed value as is.  window: DECLARED signed representation = residue class mod M*A
        try: st = K.State.ingest(cfg32, x, s, n)       # admit(): T05 / O8 / T03f all enforced on THIS row
        except K.ContractViolation as ex:
            viol += 1
            if a >= 0: viol_nonneg += 1
            if len(wit) < 3: wit.append((n, a, str(ex)[:70]))
            continue
        if st.g.val != r:
            mis_g += 1
            if len(wit) < 3: wit.append((n, x, "S6 shell %d vs regen %d" % (st.g.val, r)))
        for i, p in enumerate(K.S6):
            if st.lanes[p].val != r % p: mis_p[i] += 1
        v = st.boundary_X(); sx = v if 2 * v <= MA else v - MA        # declared signed boundary: centered lift in (-MA/2, MA/2]
        if sx != a: mis_rt += 1                       # centered lift must give back the WRITTEN signed value
        if st.transduce(323) != x % 323: mis_t323 += 1                       # X mod b of the LOADED integer x
        if st.transduce(509) != x % 509: mis_t509 += 1
    return dict(mode=mode, series=s, rows=len(xs), refused_nonneg=viol_nonneg, admitted=len(xs) - viol, lane_mismatch_P1P2=lane_dis, maxabs=mx, violations_admit=viol, mism_S6_shell_vs_regen=mis_g,
                mism_by_prime=dict(zip(K.S6, mis_p)), mism_signed_roundtrip=mis_rt, mism_transduce_323=mis_t323, mism_transduce_509=mis_t509,
                witnesses=wit[:3], seconds=round(time.time() - t0, 1))

if __name__ == "__main__":
    print("=== STEP 0: fail-closed pre-flight (full output, exit must be 0) ===")
    pf = subprocess.run([sys.executable, "-I", H + "/preflight.py"], capture_output=True, text=True)
    print(pf.stdout[-3600:]);
    if pf.returncode != 0: stop("preflight exit %d" % pf.returncode)
    print("=== STEP 1: setup (contract skill addendum) ===")
    codes = C.check_config(cfg)
    print("  primary tray S6 = %s, M = %d (not split; only internal split 2730x11 not used)" % (list(C.S6), C.M))
    for A in cfg.overlap_moduli: print("  sister A=%d: d=gcd(M,A)=%d guards lanes %s; K mod a=%d read via K_overlap" % (A, gcd(C.M, A), sorted(C._primes(gcd(C.M, A))), A // gcd(C.M, A)))
    print("  coprime star sister A=%d=59*509 (d=1): SameSource/event binding + defect D_a=0; K read via K_star (e=+1,c=1)" % cfg.star_modulus)
    print("  hooks: Lane 1 time = modulus 1, Lane 2 parity = prime 2, Lane 11 shadow = prime 11 -> check_config = %s" % codes)
    print("  starting offset and its source: n=0; " + START_SRC)
    print("  declared carried registers: none (this domain needs none; 23 is Dresden-only)")
    print("  K reads per row: boundary_X (K_star on 30031); transductions per row: b=323 (17*19 pairwise via sisters 3570,2717), b=509 (star fast path)")
    print("  signed domain: |a| <= 84 << M*A/2; signed boundary = centered lift of X mod M*A; decode of source = symmetric lift of P1 residue, P2 must agree")
    if codes: stop("check_config -> %s" % codes)
    print("  v3_2 controls on THIS config: " + str(K.run_controls(cfg32)))
    print("=== STEP 2: rows ===")
    todo = [(m, s) for m in ('raw', 'window') for s in SERIES]
    from multiprocessing import Pool
    t0 = time.time(); out = {}
    with Pool(4) as pool:
        for r in pool.imap_unordered(run_series, todo):
            out[r["mode"] + ":" + r["series"]] = r
            print("  [%-6s] %-5s rows=%d admitted=%d refused=%d (of which a>=0: %d) P1/P2 lane mism=%d max|a|=%d | on admitted rows: S6==regen mism=%d by_p=%s roundtrip=%d t323=%d t509=%d (%ss)" % (
                r["mode"], r["series"], r["rows"], r["admitted"], r["violations_admit"], r["refused_nonneg"], r["lane_mismatch_P1P2"], r["maxabs"], r["mism_S6_shell_vs_regen"],
                list(r["mism_by_prime"].values()), r["mism_signed_roundtrip"], r["mism_transduce_323"], r["mism_transduce_509"], r["seconds"]), flush=True)
    for mode in ('raw', 'window'):
        sub = [r for k, r in out.items() if k.startswith(mode + ":")]
        tot = lambda k: sum(r[k] for r in sub)
        print("TOTAL [%s] rows=%d admitted=%d refused=%d (a>=0 refused: %d) | on admitted rows: S6 shell vs regen mism=%d, per-prime mism=%d, signed round-trip mism=%d, transduce323 mism=%d, transduce509 mism=%d" % (
            mode, tot("rows"), tot("admitted"), tot("violations_admit"), tot("refused_nonneg"), tot("mism_S6_shell_vs_regen"), sum(sum(r["mism_by_prime"].values()) for r in sub),
            tot("mism_signed_roundtrip"), tot("mism_transduce_323"), tot("mism_transduce_509")))
    print("wall %.0fs" % (time.time() - t0))
    prov = dict(contract_py=sha(H + "/contract.py"), preflight_py=sha(H + "/preflight.py"), oracle_py=sha(H + "/oracle.py"), v3_2=sha(V32), this_script=sha(__file__),
                data_sha256={s: (sha(GENDIR + f"{s}.P1.u32"), sha(GENDIR + f"{s}.P2.u32"), sha(REGEN + f"{s}.P1.u32")) for s in SERIES}, rows_limit=ROWS)
    json.dump(dict(results=out, provenance=prov), open(HERE + ("/d8_conformant_sample.json" if ROWS else "/d8_conformant.json"), "w"), indent=1)
