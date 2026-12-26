"""Isolate the CRAM matches: filter the preregistered scan output, attach each match to the result it came from,
and count the static lane content of every stated modulus in the catalogue. Integers only."""
import sys, os, json, glob, collections
from math import gcd
ROOT = sys.argv[1]
R = json.load(open(os.path.join(ROOT, "outputs", "cram_match.json")))["sequences"]
Q = json.load(open(os.path.join(ROOT, "outputs", "sequences.json")))
S6 = (2, 3, 5, 7, 11, 13)
def prime_set(n):
    s, p = set(), 2
    while p * p <= n:
        while n % p == 0: s.add(p); n //= p
        p += 1
    if n > 1: s.add(n)
    return s
out = {"filters": "drop shuffle-present hits; drop eventual-global hits (b divides a(n) for every n >= n0 with n0 <= N/10)"}
kept = collections.defaultdict(list); dropped_eg = 0
for sid, r in R.items():
    if "SIG_L" not in r: continue
    vals = [int(v) for v in Q[sid]["values"]]; N = len(vals)
    for h in r["SIG_L"]:
        if h["in_shuffle"]: continue
        b = h["b"]
        bad = [n for n in range(1, N) if vals[n] % b]
        if bad and bad[-1] <= N // 10: dropped_eg += 1; continue
        kept[sid].append(h)
out["eventual_global_dropped"] = dropped_eg
out["kept_hits"] = sum(len(v) for v in kept.values()); out["sequences_with_kept_hits"] = len(kept)
# self-lane congruences: b's prime equals the progression prime, prime >= 5 (Ramanujan type)
self_lane = []
for sid, hs in kept.items():
    for h in hs:
        pb, pl = prime_set(h["b"]), prime_set(h["L"])
        if len(pb) == 1 and pb == pl and min(pb) >= 5: self_lane.append((sid, h["b"], h["L"], h["c"], h["read_by"]))
out["self_lane_congruences_prime_ge_5"] = self_lane
# which lanes host a self-lane congruence for p(n) itself
pn = [k for k in R if k.endswith("p(n)")]
out["p(n) sequences"] = pn
out["p(n) lanes with p | p(p*n+c)"] = sorted({h["b"] for k in pn for h in kept.get(k, []) if h["b"] in S6 and h["L"] == h["b"]})
# sister-read matches (target not dividing 30030)
sis = collections.Counter(); sis_list = []
for sid, hs in kept.items():
    for h in hs:
        if h["read_by"] != "primary":
            sis[h["b"]] += 1
            if h["b"] in (25, 49, 121, 125, 343, 17, 19, 23, 691): sis_list.append((sid, h["b"], h["L"], h["c"], h["read_by"]))
out["sister_read_hits_by_target"] = dict(sis); out["sister_read_hits_prime_power_or_coprime_targets"] = sis_list
# lane isolation
iso = collections.defaultdict(list)
for sid, r in R.items():
    for p in r.get("SIG_11", {}).get("isolated", []): iso[p].append(sid)
out["lane_isolation"] = {p: v for p, v in sorted(iso.items())}
# static catalogue content
lanes = collections.Counter(); outside = collections.Counter(); n_with = 0; inside_only = 0
for f in sorted(glob.glob(os.path.join(ROOT, "catalog", "*.json"))):
    for e in json.load(open(f)):
        mods = [m for m in e.get("moduli_in_statement") or [] if isinstance(m, int) and m > 1]
        if not mods: continue
        n_with += 1; ps = set().union(*[prime_set(m) for m in mods])
        for p in ps: (lanes if p in S6 else outside)[p] += 1
        inside_only += ps <= set(S6)
out["catalogue_results_with_explicit_moduli"] = n_with
out["of_which_all_primes_in_safe_basis"] = inside_only
out["results_per_lane_prime"] = {p: lanes[p] for p in S6}
out["results_per_outside_prime_top"] = outside.most_common(12)
json.dump(out, open(os.path.join(ROOT, "outputs", "isolated_matches.json"), "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in out.items() if k not in ("sister_read_hits_prime_power_or_coprime_targets", "lane_isolation")}, indent=1, default=str)[:6000])
print("SISTER LIST"); [print(x) for x in sis_list]
