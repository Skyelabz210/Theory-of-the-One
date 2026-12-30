#!/usr/bin/env python3
"""Checker for S/connections/<pid>.jsonl against S/work/t2/<pid>.records.jsonl. Prints OK or NOT OK with reasons.
Usage: python3 -I check_connections.py <pid> [<pid> ...]"""
import glob, json, os, re, sys

S = "/tmp/claude-0/s/331309591101/scratchpad"
BASIS = {"STATED", "COMPUTED", "MENTIONED", "HYPOTHESIS"}
CLASSES = {"REPLAYED", "LEAN_CHECKED", "NEW_TEST", "CROSS_REF", "STATED_ONLY", "NOT_TESTABLE_HERE", "BLOCKED"}
NEEDS_IDS = {"REPLAYED", "LEAN_CHECKED", "NEW_TEST", "CROSS_REF"}
NEEDS_DAG = {"NOT_TESTABLE_HERE", "BLOCKED"}
LAWLIKE = {"law", "theorem", "rule", "identity", "invariant", "gate", "axiom", "proposition", "lemma", "corollary", "control", "prediction", "conjecture"}
STATSONLY_OK = {"definition", "decision", "correction", "open_question", "retraction", "observation", "test_node", "result"}
STATUS = re.compile(r"^(PASS|FAIL|NONE|BLOCKED\(.+\)|NOT_RUN\(.+\))$", re.S)
LANES = {"1", "2", "3", "5", "7", "11", "13"}
DAGST = {"PENDING", "BLOCKED"}


def known_ids(pid):
    ids = set()
    ix = S + "/tests/INDEX.json"
    if os.path.exists(ix):
        j = json.load(open(ix))
        for t in j.get("tests", {}).values():
            for c in t.get("criteria", []) or []:
                ids.add(str(c.get("id")))
        for r in j.get("replay", []):
            ids.add(str(r.get("id")))
    for f in glob.glob(S + "/tests/*/result.json"):
        try:
            for c in json.load(open(f)).get("criteria", []):
                ids.add(str(c.get("id")))
        except Exception:
            pass
    ids.add("L1")
    ids.update("R%02d" % i for i in range(1, 28))
    return ids


REPO = "/home/user/Theory-of-the-One"
LEAN_RESULTS = {"holds", "untested", "not_observed", "blocked"}


def check_lean_edges(pid):
    """The Lean sweep (test L2) writes file-level edges, one per Lean file and basis: {rid: "lean:<file>", edge: {lanes}, basis, test, result, window, note}.
    Lean declarations have no record ids in the register, so these edges are not tied to a packet (T2SPEC section 4)."""
    cf = "%s/connections/%s.jsonl" % (S, pid)
    if not os.path.exists(cf):
        return ["no connections file " + cf]
    errs, ids = [], known_ids(pid)
    for n, l in enumerate(open(cf, encoding="utf-8"), 1):
        if not l.strip():
            continue
        try:
            c = json.loads(l)
        except Exception as e:
            errs.append("line %d does not parse: %s" % (n, e)); continue
        rid = str(c.get("rid", ""))
        if not rid.startswith("lean:") or len(rid) <= 5:
            errs.append("line %d: rid must be lean:<file>, got %r" % (n, rid))
        elif not os.path.exists(os.path.join(REPO, rid[5:])):
            errs.append("line %d: %s is not a file of the repository checkout" % (n, rid[5:]))
        lanes = (c.get("edge") or {}).get("lanes") or []
        if not lanes or not {str(x) for x in lanes} <= LANES:
            errs.append("line %d: edge.lanes must be a non-empty subset of %s, got %r" % (n, sorted(LANES), lanes))
        if c.get("basis") not in BASIS:
            errs.append("line %d: bad basis %r" % (n, c.get("basis")))
        if c.get("test") not in ids:
            errs.append("line %d: unknown test id %r" % (n, c.get("test")))
        if c.get("result") not in LEAN_RESULTS:
            errs.append("line %d: bad result %r" % (n, c.get("result")))
        if c.get("basis") == "MENTIONED" and c.get("result") != "untested":
            errs.append("line %d: a MENTIONED edge is untested (its lane role is not computed), got %r" % (n, c.get("result")))
        if c.get("basis") == "COMPUTED" and c.get("result") == "untested":
            errs.append("line %d: a COMPUTED edge cannot be untested" % n)
        if not str(c.get("window") or "").strip():
            errs.append("line %d: window missing" % n)
    return errs


def check(pid):
    if pid == "L2":
        return check_lean_edges(pid)
    errs = []
    rf = "%s/work/t2/%s.records.jsonl" % (S, pid)
    cf = "%s/connections/%s.jsonl" % (S, pid)
    if not os.path.exists(rf):
        return ["no packet " + rf]
    if not os.path.exists(cf):
        return ["no connections file " + cf]
    recs = {}
    for l in open(rf, encoding="utf-8"):
        if l.strip():
            r = json.loads(l)
            recs[r["rid"]] = r
    ids = known_ids(pid)
    own = set()
    rj = "%s/tests/C-%s/result.json" % (S, pid)
    if os.path.exists(rj):
        try:
            own = {str(c.get("id")) for c in json.load(open(rj)).get("criteria", [])}
        except Exception:
            errs.append("C-%s/result.json does not parse" % pid)
    seen = {}
    for n, l in enumerate(open(cf, encoding="utf-8"), 1):
        if not l.strip():
            continue
        try:
            c = json.loads(l)
        except Exception as e:
            errs.append("line %d does not parse: %s" % (n, e))
            continue
        rid = c.get("rid")
        if rid not in recs:
            errs.append("line %d: rid %r not in packet" % (n, rid))
            continue
        if rid in seen:
            errs.append("rid %s appears twice" % rid)
        seen[rid] = c
        r = recs[rid]
        text = " ".join(str(r.get(k) or "") for k in ("statement", "anchor", "lane_quote", "note", "label"))
        for e in c.get("lanes", []) or []:
            if str(e.get("lane")) not in LANES:
                errs.append("%s: bad lane %r" % (rid, e.get("lane")))
            if e.get("basis") not in BASIS:
                errs.append("%s: lane edge bad basis %r" % (rid, e.get("basis")))
            if not e.get("how"):
                errs.append("%s: lane edge lacks how" % rid)
            if e.get("basis") == "STATED" and str(e.get("how", "")).strip() and str(e.get("how")).strip() not in text:
                errs.append("%s: STATED lane %s quote not found in the record text" % (rid, e.get("lane")))
            if e.get("basis") == "COMPUTED" and not any(i.strip() in ids or i.strip() in own for i in re.findall(r"[A-Za-z0-9\-]+\.\d+[a-z]?|L1|R\d\d", str(e.get("how", "")))):
                errs.append("%s: COMPUTED lane %s cites no existing criterion id (how=%r)" % (rid, e.get("lane"), str(e.get("how"))[:60]))
        for e in c.get("family", []) or []:
            if e.get("basis") not in BASIS:
                errs.append("%s: family edge bad basis %r" % (rid, e.get("basis")))
            if not e.get("family") or not e.get("how"):
                errs.append("%s: family edge lacks family or how" % rid)
        for m in c.get("moduli", []) or []:
            if not isinstance(m.get("modulus"), int) or not isinstance(m.get("gcd_with_M"), int):
                errs.append("%s: modulus entry needs integer modulus and gcd_with_M" % rid)
            elif m["modulus"] > 0:
                from math import gcd
                if gcd(30030, m["modulus"]) != m["gcd_with_M"]:
                    errs.append("%s: gcd(30030, %d) is %d, not %s" % (rid, m["modulus"], gcd(30030, m["modulus"]), m["gcd_with_M"]))
        t = c.get("test") or {}
        cl = t.get("class")
        if cl not in CLASSES:
            errs.append("%s: bad test class %r" % (rid, cl))
            continue
        if not STATUS.match(str(t.get("status", ""))):
            errs.append("%s: bad test status %r" % (rid, t.get("status")))
        if cl in NEEDS_IDS:
            if not t.get("ids"):
                errs.append("%s: class %s needs ids" % (rid, cl))
            for i in t.get("ids") or []:
                if i not in ids and i not in own:
                    errs.append("%s: unknown test id %s" % (rid, i))
            if not t.get("observed") or not t.get("window"):
                errs.append("%s: class %s needs window and observed" % (rid, cl))
        if cl in NEEDS_DAG or cl == "STATED_ONLY" and r.get("kind") in LAWLIKE:
            d = c.get("dag")
            if not d or not all(d.get(k) for k in ("id", "claim", "test", "inputs", "gate", "status", "next")) or d.get("status") not in DAGST:
                errs.append("%s: class %s needs a complete dag node" % (rid, cl))
        if r.get("kind") in LAWLIKE and cl == "STATED_ONLY":
            errs.append("%s: kind %s may not be STATED_ONLY" % (rid, r.get("kind")))
        if cl == "STATED_ONLY" and r.get("kind") not in STATSONLY_OK:
            errs.append("%s: STATED_ONLY not allowed for kind %s" % (rid, r.get("kind")))
    missing = [rid for rid in recs if rid not in seen]
    if missing:
        errs.append("%d records have no connection line, e.g. %s" % (len(missing), ", ".join(missing[:5])))
    return errs


bad = 0
for pid in sys.argv[1:]:
    e = check(pid)
    if e:
        bad += 1
        print("NOT OK", pid)
        for x in e[:40]:
            print("  -", x)
        if len(e) > 40:
            print("  ... and %d more" % (len(e) - 40))
    else:
        print("OK", pid)
sys.exit(1 if bad else 0)
