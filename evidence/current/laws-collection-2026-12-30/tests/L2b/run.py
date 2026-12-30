# L2b: printed `#print axioms` names against the audits of their owning modules, and the axiom sets of the L1 constants that
# check_proofs.py never queries. Offline exact-integer batch (not a CRAM run): reads files produced by test L2, starts no Lean process.
import hashlib, json, os, re, sys
from collections import Counter, defaultdict

S = "/tmp/claude-0/s/331309591101/scratchpad"
L2 = S + "/tests/L2"
W = L2 + "/work"
R = "/home/user/Theory-of-the-One"
PIN_OUT = "72c6225ee23c2a788fbf07b8ae4efa5261dfd0cf8c9eaa591f4b5eb637eddc8d"
PIN_DATA = "8a48263dc248361f3e3b8f387381cd6576ddb8b61e4788752bd8535fe12b41ff"
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}
AUTO = {"sizeOf_spec", "inj", "injEq"}
VERDICT = {}


def out(*a):
    print(*a, flush=True)


def sec(t):
    out("")
    out("=" * 100)
    out(t)
    out("=" * 100)


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


sec("L2b: offline exact-integer batch (NOT a CRAM run); reads test L2's artifacts only, starts no Lean process")
h1, h2 = sha(L2 + "/out.txt"), sha(W + "/data.json")
out("pinned L2 out.txt sha256 %s -> %s" % (PIN_OUT, "equal" if h1 == PIN_OUT else "DIFFERENT " + h1))
out("pinned L2 data.json sha256 %s -> %s" % (PIN_DATA, "equal" if h2 == PIN_DATA else "DIFFERENT " + h2))
if h1 != PIN_OUT or h2 != PIN_DATA:
    out("REFUSED: the L2 artifacts are not the ones this preregistration pinned")
    sys.exit(1)
d = json.load(open(W + "/data.json"))
l2out = open(L2 + "/out.txt", encoding="utf-8").read()
units = d["units"]
uid_file = {u["uid"]: f for f, u in units.items()}
l1mods = list(d["o5"]["extra_by_module"].keys())
out("units %d (compile logs), L1 modules %d (audit logs)" % (len(units), len(l1mods)))

PRINT_RE = re.compile(r"^'([^\n]+?)' (?:depends on axioms: \[([\s\S]*?)\]|does not depend on any axioms)", re.M)


def printed_of(uid):
    txt = open("%s/logs/%s.compile.log" % (W, uid), encoding="utf-8", errors="replace").read()
    res = []
    for m in PRINT_RE.finditer(txt):
        ax = sorted(a.strip() for a in (m.group(2) or "").replace("\n", " ").split(",") if a.strip())
        res.append((m.group(1), ax))
    return res


def audit_of(path):
    rows = []
    for l in open(path, encoding="utf-8", errors="replace"):
        l = l.rstrip("\n")
        if l.startswith("L2AUDIT\t"):
            q = l.split("\t")
            if len(q) >= 7:
                rows.append({"kind": q[1], "aux": q[2] == "1", "priv": q[3] == "1", "raw": q[4], "user": q[5],
                             "axioms": [] if q[6] in ("-", "") else sorted(a.strip() for a in q[6].split(",") if a.strip())})
    return rows


audits = {}
printed = []
for f, u in sorted(units.items()):
    audits["U:" + u["uid"]] = audit_of("%s/logs/%s.audit.log" % (W, u["uid"]))
    for n, ax in printed_of(u["uid"]):
        printed.append((f, u["uid"], n, ax))
for m in l1mods:
    audits["L1:" + m] = audit_of("%s/logs/l1_%s.audit.log" % (W, m))
out("audit rows read: %d (non-auxiliary %d) in %d audits; printed outputs read: %d" % (
    sum(len(v) for v in audits.values()), sum(1 for v in audits.values() for r in v if not r["aux"]), len(audits), len(printed)))


def classify(prn, aud):
    own, owners = {}, defaultdict(list)
    for key, rows in aud.items():
        mp = {}
        for r in rows:
            if r["aux"]:
                continue
            mp[r["user"]] = r["axioms"]
            mp[r["raw"]] = r["axioms"]
            owners[r["user"]].append((key, r["axioms"]))
        own[key] = mp
    cnt = Counter()
    det = []
    for f, uid, n, ax in prn:
        k = "U:" + uid
        if n in own[k]:
            cls = "OWN_EQUAL" if own[k][n] == ax else "OWN_DIFF"
            det.append((f, uid, n, ax, cls, [(k, own[k][n])]))
        else:
            os_ = [(kk, a) for kk, a in owners.get(n, []) if kk != k]
            cls = "NOWHERE" if not os_ else ("OTHER_EQUAL" if all(a == ax for kk, a in os_) else "OTHER_DIFF")
            det.append((f, uid, n, ax, cls, os_))
        cnt[cls] += 1
    return cnt, det


def e_set(aud):
    es = []
    for m in l1mods:
        for r in aud["L1:" + m]:
            if r["kind"] == "theorem" and not r["aux"] and r["user"] not in RECEIPT[m]:
                es.append((m, r))
    return es


def e_outside(es):
    return [(m, r["user"], [a for a in r["axioms"] if a not in ALLOWED]) for m, r in es if any(a not in ALLOWED for a in r["axioms"])]


rcpt = json.load(open(S + "/tests/L1/receipt/verification.json"))
RECEIPT = {fe["file"][:-5]: {t["name"] for t in fe["theorems"]} for fe in rcpt["files"]}
out("L1 receipt: %d rows in %d modules" % (sum(len(v) for v in RECEIPT.values()), len(RECEIPT)))

# ---------------------------------------------------------------- L2b.1
sec("L2b.1 printed `#print axioms` outputs against the audit of the file itself and, failing that, of the owning modules")
cnt, det = classify(printed, audits)
out("printed outputs %d: OWN_EQUAL %d, OWN_DIFF %d, OTHER_EQUAL %d, OTHER_DIFF %d, NOWHERE %d" % (len(printed), cnt["OWN_EQUAL"], cnt["OWN_DIFF"], cnt["OTHER_EQUAL"], cnt["OTHER_DIFF"], cnt["NOWHERE"]))
other = [x for x in det if x[4] in ("OTHER_EQUAL", "OTHER_DIFF")]
by_owners = Counter(len(x[5]) for x in other)
out("OTHER outputs by number of owners: %s" % dict(sorted(by_owners.items())))
per_file = defaultdict(Counter)
for f, uid, n, ax, cls, os_ in det:
    per_file[f.replace("evidence/current/", "e/")][cls.split("_")[0]] += 1
out("printing files with at least one OTHER output (OWN/OTHER/NOWHERE counts):")
for f, c in sorted(per_file.items()):
    if c["OTHER"] or c["NOWHERE"]:
        out("   %s : OWN %d, OTHER %d, NOWHERE %d" % (f, c["OWN"], c["OTHER"], c["NOWHERE"]))
own_kind = Counter()
for f, uid, n, ax, cls, os_ in other:
    for kk, a in os_:
        own_kind[kk.split(":")[0]] += 1
out("owner entries of OTHER outputs by kind: %s" % dict(own_kind))
owner_mods = Counter()
for f, uid, n, ax, cls, os_ in other:
    for kk, a in os_:
        owner_mods[kk if kk.startswith("L1:") else "U:" + uid_file[kk[2:]].replace("evidence/current/", "e/")] += 1
out("owner entries per owning module or unit: %s" % dict(sorted(owner_mods.items())))
# byte identity of the owners of multi-owner names
distinct = {}
for f, uid, n, ax, cls, os_ in other:
    if len(os_) >= 2:
        distinct[n] = [kk for kk, a in os_]


def src_sha(key):
    if key.startswith("L1:"):
        return sha("%s/lean_build/universal/%s.lean" % (S, key[3:]))
    return sha(R + "/" + uid_file[key[2:]])


nonident = [(n, ks) for n, ks in sorted(distinct.items()) if len({src_sha(k) for k in ks}) > 1]
out("distinct names with two or more owners: %d; owner source files not byte-identical for %d of them" % (len(distinct), len(nonident)))
for n, ks in nonident:
    out("   NON-IDENTICAL OWNERS %s: %s" % (n, ks))
bad1 = [x for x in det if x[4] in ("OWN_DIFF", "OTHER_DIFF", "NOWHERE")]
for f, uid, n, ax, cls, os_ in bad1:
    out("   OFFENDING %s %s %s printed %s audited %s" % (cls, f, n, ax, os_))
ok1 = cnt["OWN_DIFF"] == 0 and cnt["OTHER_DIFF"] == 0 and cnt["NOWHERE"] == 0
VERDICT["L2b.1"] = ("PASS" if ok1 else "FAIL", "printed %d: own equal %d, other-owner equal %d (1 owner %d, 2 owners %d, 3 owners %d), own diff %d, other diff %d, nowhere %d"
                    % (len(printed), cnt["OWN_EQUAL"], cnt["OTHER_EQUAL"], by_owners.get(1, 0), by_owners.get(2, 0), by_owners.get(3, 0), cnt["OWN_DIFF"], cnt["OTHER_DIFF"], cnt["NOWHERE"]))
out("L2b.1 -> %s  (%s)" % VERDICT["L2b.1"])

# ---------------------------------------------------------------- L2b.2
sec("L2b.2 axiom sets of the user-level theorem constants of the 42 L1 modules that are not among the 581 receipt rows (set E)")
E = e_set(audits)
cat = Counter()
for m, r in E:
    cat["private" if r["priv"] else ("auto-generated" if r["user"].split(".")[-1] in AUTO else "other")] += 1
out("|E| = %d: %s" % (len(E), dict(cat)))
hist = Counter(tuple(r["axioms"]) for m, r in E)
out("axiom-set histogram of E:")
for k, v in sorted(hist.items(), key=lambda kv: (-kv[1], kv[0])):
    out("   %4d  [%s]" % (v, ", ".join(k)))
per_mod = Counter(m for m, r in E)
out("E per module: %s" % dict(sorted(per_mod.items())))
outside = e_outside(E)
out("constants of E with an axiom outside {propext, Classical.choice, Quot.sound}: %d" % len(outside))
for x in outside:
    out("   OUTSIDE", x)
out("constants of E with an empty axiom set: %d" % sum(1 for m, r in E if not r["axioms"]))
ok2 = not outside
VERDICT["L2b.2"] = ("PASS" if ok2 else "FAIL", "|E| %d (private %d, auto-generated %d, other %d); outside the three %d" % (len(E), cat["private"], cat["auto-generated"], cat["other"], len(outside)))
out("L2b.2 -> %s  (%s)" % VERDICT["L2b.2"])

# ---------------------------------------------------------------- L2b.3 controls
sec("L2b.3 mutant controls (in-memory copies; the gates must fail on them)")
ctl = {}
i1 = next(i for i, x in enumerate(printed) if x[3])
p1 = list(printed)
p1[i1] = (p1[i1][0], p1[i1][1], p1[i1][2], p1[i1][3][1:])
c1, _ = classify(p1, audits)
ctl["K1 drop one axiom from one printed set"] = c1["OWN_DIFF"] + c1["OTHER_DIFF"] >= 1
out("K1 printed set of %s in %s loses its first element: OWN_DIFF %d, OTHER_DIFF %d -> %s" % (printed[i1][2], printed[i1][0].split("/")[-1], c1["OWN_DIFF"], c1["OTHER_DIFF"], "caught" if ctl["K1 drop one axiom from one printed set"] else "NOT CAUGHT"))
p2 = list(printed)
p2[0] = (p2[0][0], p2[0][1], p2[0][2] + "_x", p2[0][3])
c2, _ = classify(p2, audits)
ctl["K2 rename one printed name"] = c2["NOWHERE"] >= 1
out("K2 first printed name gets the suffix _x: NOWHERE %d -> %s" % (c2["NOWHERE"], "caught" if ctl["K2 rename one printed name"] else "NOT CAUGHT"))
n3 = other[0][2]
aud3 = {k: [r for r in rows if r["user"] != n3] for k, rows in audits.items()}
c3, _ = classify(printed, aud3)
ctl["K3 delete the owning audit rows of one cross-module name"] = c3["NOWHERE"] >= 1
out("K3 every audit row of %s deleted: NOWHERE %d -> %s" % (n3, c3["NOWHERE"], "caught" if ctl["K3 delete the owning audit rows of one cross-module name"] else "NOT CAUGHT"))
E4 = list(E)
E4[0] = (E4[0][0], dict(E4[0][1], axioms=sorted(E4[0][1]["axioms"] + ["sorryAx"])))
o4 = e_outside(E4)
ctl["K4 add sorryAx to one constant of E"] = len(o4) >= 1
out("K4 first constant of E (%s) gets sorryAx: outside-the-three %d -> %s" % (E4[0][1]["user"], len(o4), "caught" if ctl["K4 add sorryAx to one constant of E"] else "NOT CAUGHT"))
out("unmutated data: L2b.1 %s, L2b.2 %s" % (VERDICT["L2b.1"][0], VERDICT["L2b.2"][0]))
ok3 = all(ctl.values()) and ok1 and ok2
VERDICT["L2b.3"] = ("PASS" if ok3 else "FAIL", "mutants caught %d of 4; unmutated gates %s / %s" % (sum(1 for v in ctl.values() if v), VERDICT["L2b.1"][0], VERDICT["L2b.2"][0]))
out("L2b.3 -> %s  (%s)" % VERDICT["L2b.3"])

# ---------------------------------------------------------------- L2b.4 reconciliation
sec("L2b.4 reconciliation with the numbers printed by L2 (read from L2's out.txt)")
m6 = re.search(r"O6 `#print axioms` outputs in compile logs: (\d+); missing in audit (\d+); differing axiom set (\d+)", l2out)
m5 = re.search(r"audit finds (\d+) further user-level theorem constants in the L1 modules that the receipt does not list \(private or non-`theorem`-line declarations: (\d+) private\)", l2out)
assert m6 and m5
t6, miss6, diff6 = int(m6.group(1)), int(m6.group(2)), int(m6.group(3))
e5, priv5 = int(m5.group(1)), int(m5.group(2))
out("L2 out.txt: printed %d, missing in own audit %d, differing %d; extra theorem constants %d of which private %d" % (t6, miss6, diff6, e5, priv5))
own_hits = cnt["OWN_EQUAL"] + cnt["OWN_DIFF"]
out("L2b: printed %d, own-audit hits %d (= %d - %d expected), differing %d, |E| %d, private %d" % (len(printed), own_hits, t6, miss6, cnt["OWN_DIFF"] + cnt["OTHER_DIFF"], len(E), cat["private"]))
ok4 = len(printed) == t6 and own_hits == t6 - miss6 and (cnt["OWN_DIFF"] + cnt["OTHER_DIFF"]) == diff6 and len(E) == e5 and cat["private"] == priv5
VERDICT["L2b.4"] = ("PASS" if ok4 else "FAIL", "printed %d = %d; own hits %d = %d - %d; differing %d = %d; |E| %d = %d; private %d = %d"
                    % (len(printed), t6, own_hits, t6, miss6, cnt["OWN_DIFF"] + cnt["OTHER_DIFF"], diff6, len(E), e5, cat["private"], priv5))
out("L2b.4 -> %s  (%s)" % VERDICT["L2b.4"])

sec("Predictions of the preregistration, checked")
P = {"P1 504 printed; 431 own equal; 73 other equal (1 owner 32, 2 owners 26, 3 owners 15); no diff, no nowhere":
     (len(printed), cnt["OWN_EQUAL"], cnt["OTHER_EQUAL"], by_owners.get(1, 0), by_owners.get(2, 0), by_owners.get(3, 0), cnt["OWN_DIFF"], cnt["OTHER_DIFF"], cnt["NOWHERE"]) == (504, 431, 73, 32, 26, 15, 0, 0, 0),
     "P2 |E| 152 (88 private, 40 auto-generated, 24 other), all within the three": (len(E), cat["private"], cat["auto-generated"], cat["other"], len(outside)) == (152, 88, 40, 24, 0),
     "P3 all four mutants caught": all(ctl.values()),
     "P4 all four reconciliation numbers reproduce": ok4}
for k, v in P.items():
    out("  %s -> %s" % (k, "holds" if v else "DOES NOT HOLD"))

sec("VERDICTS")
for k in sorted(VERDICT):
    out("VERDICT %s %s :: %s" % (k, VERDICT[k][0], VERDICT[k][1]))
json.dump({"verdicts": {k: list(v) for k, v in VERDICT.items()}, "counts": dict(cnt), "by_owners": dict(by_owners), "E": len(E), "E_cat": dict(cat),
           "E_hist": {",".join(k) or "NONE": v for k, v in hist.items()}, "E_outside": outside, "nonidentical_owner_names": len(nonident), "multi_owner_names": len(distinct),
           "controls": ctl, "predictions": {k: bool(v) for k, v in P.items()}}, open(os.path.dirname(os.path.abspath(sys.argv[0])) + "/work_data.json", "w"), indent=1, default=str)
sys.exit(1 if any(v[0] != "PASS" for v in VERDICT.values()) else 0)
