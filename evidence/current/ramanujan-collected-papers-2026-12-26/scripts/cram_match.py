"""CRAM run and pattern matching for every integer sequence at the heart of Ramanujan's results.
Machine: Theory-of-the-One AGENTS.md contract module (main 0433d10, sha256 8d52b69b...), copied verbatim as
cram_contract.py. Integers only. Every value enters as a written state (Update Law, independent rows): State.ingest,
fail-closed admission, lazy K, transduction (fifth operator) to each target. Pattern scans run on the CRAM readings.
The number-line value is used only as the external oracle for the fidelity count."""
import sys, os, json, hashlib, time
from math import gcd
ROOT = sys.argv[1]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cram_contract as C

PREREG = r"""
PREREGISTERED SIGNATURES (written before the run; Claude's harness design, built from Theory-of-the-One parts)
Configuration: primary S6 = (2,3,5,7,11,13), M = 30030, unbroken. Sisters, all composite and phase-locked to lanes 2 and 11
 (gcd with M contains 2*11): 1650=2*3*5^2*11, 1078=2*7^2*11, 242=2*11^2, 4862=2*11*13*17, 15202=2*11*691,
 9614=2*11*19*23, 792=2^3*3^2*11, 2750=2*5^3*11, 7546=2*7^3*11, 2662=2*11^3. The contract adds 30031 and 30029.
Targets read by transduction: 2,3,5,7,11,13,4,8,9,24,25,49,121,125,343,1331,17,19,23,437,691,30030.
SIG-L  progression congruence: a(L*n+c) = 0 (mod b) for every term in range, >= 20 terms, at least half of them nonzero
       integers; b in {2,3,5,7,11,13,4,8,9,25,49,121,125,343,17,19,23,691}; L in {2..13,16,17,19,23,24,25,49,121}.
       Dropped: b divides every a(n), n>=1 (global); a coarser L' | L with the same class already matched.
       Control: the same scan on a fixed integer shuffle of the values; a hit present in the shuffle is an artifact.
SIG-P  index period: smallest L <= N/3 (three full periods, from n=1) with a(n+L) = a(n) (mod b), b a primary lane;
       tagged primary-readable when L | 30030, sister-needed otherwise.
SIG-S  lane separability: exact values periodic with L | 30030, L with >= 2 lane primes, and a(n) a product (or sum)
       of one function per lane of the index's primary address. Tested by lane-swap on every pair of indices.
SIG-11 lane isolation: per lane p, category of p | a(n) over n>=1 in range: always / never / mixed. A lane is isolated
       when the other five share one category and it has another. Reported for every lane; 11 flagged.
SIG-STAR adjacency: count of n with |a(n)| > 1 and a(n) = +-1 (mod 30030), read from the shell reading. Flagged when
       >= 3 hits and >= 10 x the 2/30030 rate.
Kill criteria: any oracle disagreement of a CRAM reading = harness wrong (stop). Any SIG-L hit also present in the
shuffle control is not reported as structure.
"""
SISTERS = (1650, 1078, 242, 4862, 15202, 9614, 792, 2750, 7546, 2662)
TARGETS = (2, 3, 5, 7, 11, 13, 4, 8, 9, 24, 25, 49, 121, 125, 343, 1331, 17, 19, 23, 437, 691, 30030)
CONG_B = (2, 3, 5, 7, 11, 13, 4, 8, 9, 25, 49, 121, 125, 343, 17, 19, 23, 691)
LSET = tuple(range(2, 14)) + (16, 17, 19, 23, 24, 25, 49, 121)
S6 = C.S6

def shuffle(vals, seed=20261226):
    v = list(vals); s = seed
    for i in range(len(v) - 1, 0, -1):
        s = (s * 6364136223846793005 + 1442695040888963407) % (1 << 64)
        j = s % (i + 1); v[i], v[j] = v[j], v[i]
    return v

def sig_L(R, vals):
    N = len(vals); hits = []
    for b in CONG_B:
        r = R[b]
        if all(r[n] == 0 for n in range(1, N)):
            continue
        for L in LSET:
            for c in range(L):
                idx = list(range(c, N, L))
                if len(idx) < 20: continue
                if any(r[i] for i in idx): continue
                if 2 * sum(1 for i in idx if vals[i] != 0) < len(idx): continue
                if any((b, Lp, c % Lp) in hits for Lp in LSET if Lp < L and L % Lp == 0): continue
                hits.append((b, L, c))
    return hits

def sig_P(R, N):
    out = {}
    for p in S6:
        r = R[p][1:]
        if len(set(r)) <= 1: continue
        for L in range(1, len(r) // 3 + 1):
            if all(r[i] == r[i + L] for i in range(len(r) - L)):
                if L > 1: out[p] = (L, 30030 % L == 0)
                break
    return out

def sig_S(vals):
    N = len(vals)
    for L in range(2, N // 3 + 1):
        if all(vals[i] == vals[i + L] for i in range(N - L)): break
    else:
        return None
    if 30030 % L: return dict(period=L, lane_readable=False)
    lanes = [p for p in S6 if L % p == 0]
    if len(lanes) < 2: return dict(period=L, lane_readable=True, lanes=lanes, separable="single lane")
    addr = {tuple(n % p for p in lanes): n for n in range(L)}      # enumeration of the index address, no CRT
    T = {k: vals[n] for k, n in addr.items()}
    def swap(x, y, k):
        return tuple(y[i] if i == k else x[i] for i in range(len(lanes)))
    prod_ok = add_ok = True
    keys = list(T)
    for x in keys:
        for y in keys:
            for k in range(len(lanes)):
                u, v = swap(x, y, k), swap(y, x, k)
                if T[x] * T[y] != T[u] * T[v]: prod_ok = False
                if T[x] + T[y] != T[u] + T[v]: add_ok = False
            if not (prod_ok or add_ok): break
        if not (prod_ok or add_ok): break
    return dict(period=L, lane_readable=True, lanes=lanes, product=prod_ok, additive=add_ok)

def sig_11(R, N):
    cat = {}
    for p in S6:
        z = [R[p][n] == 0 for n in range(1, N)]
        cat[p] = "always" if all(z) else ("never" if not any(z) else "mixed")
    iso = [p for p in S6 if sum(1 for q in S6 if q != p and cat[q] != cat[p]) == 5 and len({cat[q] for q in S6 if q != p}) == 1]
    return dict(categories=cat, isolated=iso)

def main():
    prereg_hash = hashlib.sha256(PREREG.encode()).hexdigest()
    open(os.path.join(ROOT, "outputs", "PREREGISTRATION.txt"), "w").write(PREREG + "\nsha256=" + prereg_hash + "\n")
    cfg = C.Config(SISTERS)
    t0 = time.time(); controls = C.run_controls(cfg)
    print("contract controls:", controls, f"({time.time()-t0:.0f}s)", flush=True)
    seqs = json.load(open(os.path.join(ROOT, "outputs", "sequences.json")))
    report = dict(prereg_sha256=prereg_hash, contract_sha256=hashlib.sha256(open(C.__file__, "rb").read()).hexdigest(),
                  config=dict(primary=S6, sisters=SISTERS, guarded=cfg.guarded, readable={b: cfg.readable(b) for b in TARGETS}),
                  controls=controls, sequences={})
    total_reads = agree = 0
    for sid, rec in seqs.items():
        vals = [int(v) for v in rec["values"]]
        N = len(vals)
        if N < 30:
            report["sequences"][sid] = dict(N=N, skipped="fewer than 30 values"); continue
        R = {b: [] for b in TARGETS}; star = 0
        for n, x in enumerate(vals):
            st = C.State.ingest(cfg, x, sid, n)
            for b in TARGETS:
                v = st.transduce(b); R[b].append(v)
                total_reads += 1; agree += (v == x % b)
            g = st.g.val
            if abs(x) > 1 and g in (1, 30029): star += 1
        if agree != total_reads:
            raise SystemExit(f"KILL: oracle disagreement in {sid}")
        L = sig_L(R, vals)
        Rs = {b: [x % b for x in shuffle(vals)] for b in CONG_B}   # control readings (shuffle of the same values)
        Lsh = set(sig_L(Rs, shuffle(vals)))
        report["sequences"][sid] = dict(
            N=N, module=rec["module"],
            SIG_L=[dict(b=b, L=Lp, c=c, h_b=b // gcd(30030, b), read_by=("primary" if b // gcd(30030, b) == 1 else cfg.covering(b)),
                        in_shuffle=(b, Lp, c) in Lsh) for (b, Lp, c) in L],
            SIG_P={str(p): v for p, v in sig_P(R, N).items()},
            SIG_S=sig_S(vals), SIG_11=sig_11(R, N),
            SIG_STAR=dict(hits=star, expected_x30030=2 * N, flagged=star >= 3 and star * 30030 >= 10 * 2 * N))
        print(f"{sid[:58]:58s} N={N:4d} L={len(L):3d} P={len(report['sequences'][sid]['SIG_P'])} star={star}", flush=True)
    report["fidelity"] = dict(reads=total_reads, agree=agree)
    json.dump(report, open(os.path.join(ROOT, "outputs", "cram_match.json"), "w"), indent=1, default=str)
    print("reads", total_reads, "agree", agree)
if __name__ == "__main__":
    main()
