#!/usr/bin/env python3
"""Generate REPORT.md of the laws-collection package from the files of the run (exact integers only; nothing is typed by hand except the three
curated files in report_src/: findings.md, frictions_carried.md, owner_decisions.md).
Usage: python3 -I make_report.py [--out PATH | --print]
Reads (relative to the scratch root, the parent of this script's directory): tests/*/result.json, tests/PREREG_LOG.tsv, tests/replay/results.jsonl,
connections/*.jsonl, collect/*.jsonl, work/shards_all.json, work/t2/packets.json, register/*.json when present.
The text carries no timestamp, so an idle checkpoint produces no new commit. Every table says where its numbers come from."""
import collections, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
T, C, COL, REG, SRC = S + "/tests", S + "/connections", S + "/collect", S + "/register", HERE + "/report_src"
SHARDS = next((q for q in (S + "/work/shards_all.json", HERE + "/shards_all.json") if os.path.exists(q)), S + "/work/shards_all.json")
PACKETS = next((q for q in (S + "/work/t2/packets.json", HERE + "/t2/packets.json") if os.path.exists(q)), S + "/work/t2/packets.json")
COMMIT = "4f1ea6198712233ea602472cf4925887bbb9adc7"
PLANNED_T1 = ["N0", "N1", "N2", "N3", "N4", "N5", "N6", "N7", "N8", "N9a", "N9b"] + ["P%d" % i for i in range(1, 9)]
CYL = "Cylinder frame (the StarLift cylinder at the 36 | 37 star)"
PLANNED_CY = ["CY%d" % i for i in range(0, 11)]


def jload(p, default=None):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return default


def jlines(p):
    out = []
    try:
        for l in open(p, encoding="utf-8"):
            l = l.strip()
            if l:
                try:
                    out.append(json.loads(l))
                except Exception:
                    pass
    except Exception:
        pass
    return out


def cell(s, n=None):
    s = " ".join(str(s if s is not None else "").split()).replace("|", "\\|")
    if n and len(s) > n:
        s = s[:n - 1].rstrip() + "…"
    return s


def head(status):
    return str(status).split("(")[0].strip()


def curated(name):
    try:
        return open(SRC + "/" + name, encoding="utf-8").read().strip()
    except Exception:
        return "(%s not found)" % name


def prereg_order():
    seen, order = set(), []
    try:
        for l in open(T + "/PREREG_LOG.tsv", encoding="utf-8"):
            r = l.rstrip("\n").split("\t")
            if len(r) >= 3 and r[1] not in seen:
                seen.add(r[1]); order.append(r[1])
    except Exception:
        pass
    return order


def load_tests():
    order = prereg_order()
    res = {}
    for p in glob.glob(T + "/*/result.json"):
        tid = os.path.basename(os.path.dirname(p))
        r = jload(p)
        if isinstance(r, dict) and isinstance(r.get("criteria"), list):
            res[tid] = r
    ids = [t for t in order if t in res] + sorted(t for t in res if t not in order)
    return ids, res, order


def group_of(tid):
    if tid.startswith("C-"):
        return "Connection tests (one per packet of the register)"
    if re.match(r"^CY\d", tid):
        return CYL
    if re.match(r"^[NP]\d", tid):
        return "Independent tests of the nine-phase agenda and of the prime-family claims"
    if tid.startswith("L"):
        return "Lean: the repository's own gate, the sweep outside it, and follow-ups"
    return "Replays and regeneration"


def section_tests(ids, res):
    out = ["## 1. Results at a glance", "",
           "Source: `tests/<id>/result.json` (exact output in `tests/<id>/out.txt`; the claim of every criterion and its observed numbers in `tests/INDEX.md`). "
           "A FAIL names what did not hold in the registered window; it is not a verdict on a law or on the program.", ""]
    tot = collections.Counter()
    for g in ["Replays and regeneration", "Lean: the repository's own gate, the sweep outside it, and follow-ups",
              "Independent tests of the nine-phase agenda and of the prime-family claims", CYL, "Connection tests (one per packet of the register)"]:
        rows = [t for t in ids if group_of(t) == g]
        if g.startswith("Independent"):
            rows.sort(key=lambda t: (t[0], int(re.match(r"[NP](\d+)", t).group(1)), t))
        elif g == CYL:
            rows.sort(key=lambda t: (int(re.match(r"CY(\d+)", t).group(1)), t))
        if not rows:
            continue
        out += ["### " + g, "", "| test | what | kind | PASS | FAIL | BLOCKED | NOT_RUN |", "|---|---|---|---|---|---|---|"]
        for t in rows:
            c = collections.Counter(head(x.get("status")) for x in res[t]["criteria"])
            tot.update(c)
            out.append("| [%s](tests/%s/) | %s | %s | %d | %d | %d | %d |" % (t, t, cell(res[t].get("title"), 110), cell(res[t].get("run_kind")).replace("offline exact-integer batch", "batch").replace("CRAM run", "CRAM run"),
                                                                       c["PASS"], c["FAIL"], c["BLOCKED"], c["NOT_RUN"]))
        out.append("")
    done = [t for t in PLANNED_T1 if t in res]
    out += ["**Totals over %d finished tests (excluding the replay table below):** PASS %d, FAIL %d, BLOCKED %d, NOT_RUN %d criteria." % (len(ids), tot["PASS"], tot["FAIL"], tot["BLOCKED"], tot["NOT_RUN"]), "",
            "Independent agenda tests finished: %d of %d planned (%s); not yet finished: %s." % (len(done), len(PLANNED_T1), ", ".join(done) or "none", ", ".join(t for t in PLANNED_T1 if t not in res) or "none"),
            "Cylinder frame (36 | 37) tests finished: %d of %d planned (%s); not yet finished: %s." % (len([t for t in PLANNED_CY if t in res]), len(PLANNED_CY), ", ".join(t for t in PLANNED_CY if t in res) or "none", ", ".join(t for t in PLANNED_CY if t not in res) or "none"), ""]
    return out


def section_replay():
    rows = jlines(T + "/replay/results.jsonl")
    out = ["### The repository's own checkers, replayed (R01 to R26, fresh clone of commit %s)" % COMMIT[:7], "",
           "Source: `tests/replay/results.jsonl` and `tests/replay/<id>.out`. A rerun id (`b` suffix) is a second attempt after a harness problem, not a new test.", ""]
    if not rows:
        return out + ["(no replay results found)", ""]
    base = collections.OrderedDict()
    for r in sorted(rows, key=lambda r: (re.sub(r"[a-z]$", "", r["id"]), r["id"])):
        base.setdefault(re.sub(r"[a-z]$", "", r["id"]), []).append(r)
    final = collections.Counter()
    lines = ["| id | script | first run | after rerun | cause when a run failed (last line of its output) |", "|---|---|---|---|---|"]
    for b, rs in base.items():
        first, rest = rs[0], rs[1:]
        last = (rest[-1] if rest else first)
        final[last["status"]] += 1
        cause = ""
        failing = [x for x in rs if x["status"] != "PASS"]
        if failing:
            cause = " / ".join("%s: %s" % (x["id"], (x["tail"][-1] if x.get("tail") else "").strip()) for x in failing)
        lines.append("| %s | `%s` | %s (%d ms) | %s | %s |" % (b, cell(first["script"], 70), first["status"], first["ms"],
                                                           ("%s %s (%d ms)" % (rest[-1]["id"], rest[-1]["status"], rest[-1]["ms"])) if rest else "-", cell(cause, 230)))
    out += ["%d scripts: %s after reruns; %d passed on the first run." % (len(base), ", ".join("%d %s" % (v, k) for k, v in sorted(final.items())),
                                                                       sum(1 for rs in base.values() if rs[0]["status"] == "PASS")), ""] + lines + [""]
    return out


def section_nonpass(ids, res):
    out = ["### Every criterion that is not PASS, with its cause", "",
           "Source: `result.json` of each test; text cut at 300 characters, the full text is in the file.", ""]
    n = 0
    for t in ids:
        for c in res[t]["criteria"]:
            if head(c.get("status")) != "PASS":
                n += 1
                out.append("- **%s** `%s`  \n  claim: %s  \n  observed: %s%s" % (c.get("id"), cell(c.get("status"), 160), cell(c.get("claim"), 300), cell(c.get("observed"), 300),
                                                                            ("  \n  note: " + cell(c.get("note"), 300)) if c.get("note") else ""))
    if not n:
        out.append("(none)")
    return out + [""]


def section_findings():
    return ["## 2. Verified findings (curated; each cites its test)", "", curated("findings.md"), ""]


def section_collection():
    out = ["## 3. The collection (every law, theorem, rule, gate, control, result, decision and retraction)", "",
           "Source: `collect/<shard>.records.jsonl` (one verbatim-anchored record per item) and `collect/<shard>.ledger.jsonl` (one line per assigned file); "
           "the file lists are in `workbench/shards_all.json`.", ""]
    sh = jload(SHARDS, {})
    if not sh:
        return out + ["(shard list not found)", ""]
    kinds = collections.Counter()
    rows, tf, tl, tr, done, started = [], 0, 0, 0, 0, 0
    for sid in sorted(sh):
        files = len(sh[sid]["files"])
        led = len(jlines("%s/%s.ledger.jsonl" % (COL, sid)))
        rec = jlines("%s/%s.records.jsonl" % (COL, sid))
        for r in rec:
            kinds[str(r.get("kind"))] += 1
        state = "complete" if led >= files and files else ("in progress" if led else "not started")
        done += state == "complete"; started += state != "not started"
        tf += files; tl += led; tr += len(rec)
        rows.append("| %s | %d | %d | %d | %s |" % (sid, files, led, len(rec), state))
    out += ["**%d of %d shards started, %d ledger-complete; %d records; %d ledger lines of %d assigned files.**" % (started, len(sh), done, tr, tl, tf), ""]
    if kinds:
        out += ["Records by kind: " + ", ".join("%s %d" % (k, v) for k, v in kinds.most_common(14)) + (", ..." if len(kinds) > 14 else ""), ""]
    st, detail = register_state(tr)
    out += ["Consolidated register (duplicates folded, named ids, Lean declarations, coverage ledger; built by `workbench/consolidate.py` after the collectors finish): **%s**." % detail, ""]
    out += ["<details><summary>Per shard</summary>", "", "| shard | files | ledger lines | records | state |", "|---|---|---|---|---|"] + rows + ["", "</details>", ""]
    return out


def register_state(total_records):
    """('current'|'stale'|'absent', text). The register is current only when it was built from exactly the records that are in collect/ now."""
    cov = jload(REG + "/coverage.json")
    if not isinstance(cov, dict) or "records" not in cov:
        return "absent", "not built yet"
    if cov.get("records") == total_records:
        return "current", "current: built from %d records and %d ledger lines" % (cov.get("records"), cov.get("ledger_lines", 0))
    return "stale", "not current: the last build used %d records and %d ledger lines, the collection now holds %d records; it is rebuilt after the collectors finish" % (
        cov.get("records"), cov.get("ledger_lines", 0), total_records)


def lane_label(x):
    return str(x)


def section_connections():
    out = ["## 4. Connections to the Safe Basis lanes and to the prime family", "",
           "Source: `connections/*.jsonl`. An edge links one register item (or one Lean file, for L2) to a lane or a family with a **basis**: STATED (the source says it, quoted), COMPUTED (a test in this package computed it), "
           "MENTIONED (the item names the numeral or modulus; its role is not interpreted) or HYPOTHESIS. The lane labels are 1 (time), 2, 3, 5, 7, 11, 13 and M (the shell 30,030).", ""]
    files = sorted(glob.glob(C + "/*.jsonl"))
    if not files:
        return out + ["(no connection files yet)", ""]
    lane_basis = collections.defaultdict(collections.Counter)
    lane_result = collections.defaultdict(collections.Counter)
    fam_basis = collections.defaultdict(collections.Counter)
    per_file = []
    nlines = 0
    for p in files:
        rows = jlines(p)
        nlines += len(rows)
        per_file.append((os.path.basename(p), len(rows), collections.Counter(str(r.get("basis") or "packet") for r in rows)))
        for r in rows:
            if isinstance(r.get("edge"), dict) or "edge" in r:
                e = r.get("edge") or {}
                b = r.get("basis")
                res = str(r.get("result") or "").split(":")[0].split(" ")[0].lower() or "-"
                for ln in (e.get("lanes") or []):
                    lane_basis[lane_label(ln)][b] += 1
                    if b == "COMPUTED":
                        lane_result[lane_label(ln)][res] += 1
                fam = e.get("family")
                for f in ([fam] if isinstance(fam, str) else (fam or [])):
                    fam_basis[cell(f, 70)][b] += 1
            else:                                                    # packet shape written by the CONNECT stage
                for e in (r.get("lanes") or []):
                    lane_basis[lane_label(e.get("lane"))][e.get("basis")] += 1
                for e in (r.get("family") or []):
                    fam_basis[cell(e.get("family"), 70)][e.get("basis")] += 1
    order = ["1", "2", "3", "5", "7", "11", "13", "M"]
    bases = ["STATED", "COMPUTED", "MENTIONED", "HYPOTHESIS"]
    out += ["**%d connection lines in %d files.**" % (nlines, len(files)), "", "### By lane", "", "| lane | " + " | ".join(bases) + " | COMPUTED results |", "|---|" + "---|" * (len(bases) + 1)]
    for ln in sorted(lane_basis, key=lambda x: (order.index(x) if x in order else 99, x)):
        out.append("| %s | %s | %s |" % (ln, " | ".join(str(lane_basis[ln][b]) for b in bases), ", ".join("%s %d" % kv for kv in sorted(lane_result[ln].items())) or "-"))
    out += [""]
    if fam_basis:
        out += ["### By prime-family attribute or protocol label", "", "| family or label | " + " | ".join(bases) + " |", "|---|" + "---|" * len(bases)]
        for f in sorted(fam_basis):
            out.append("| %s | %s |" % (f, " | ".join(str(fam_basis[f][b]) for b in bases)))
        out += [""]
    out += ["<details><summary>Per file</summary>", "", "| file | lines | by basis |", "|---|---|---|"]
    for n, k, c in per_file:
        out.append("| %s | %d | %s |" % (n, k, ", ".join("%s %d" % kv for kv in sorted(c.items()))))
    out += ["", "</details>", ""]
    return out


def section_dag(ids, res):
    nodes = collections.OrderedDict()
    for t in ids:
        for n in (res[t].get("dag") or []):
            nid = n.get("id")
            if nid in nodes:
                nodes[nid]["history"].append((nodes[nid]["tid"], nodes[nid]["status"]))
                prev = nodes[nid]["history"]
            else:
                prev = []
            nodes[nid] = {"tid": t, "status": n.get("status"), "claim": n.get("claim"), "next": n.get("next"), "gate": n.get("gate"), "history": prev}
    out = ["## 5. Testing DAG (every hedge is a node with a test, a gate and a next action)", "",
           "Source: the `dag` list of each `result.json`. When a later test updates a node, the latest status is shown with the earlier one in parentheses.", ""]
    cnt = collections.Counter(v["status"] for v in nodes.values())
    out += ["**%d nodes: %s.**" % (len(nodes), ", ".join("%d %s" % (cnt[s], s) for s in ("PASS", "FAIL", "BLOCKED", "PENDING") if cnt[s])), ""]
    for st in ("PENDING", "BLOCKED", "FAIL", "PASS"):
        sel = [(k, v) for k, v in nodes.items() if v["status"] == st]
        if not sel:
            continue
        out += ["<details%s><summary>%s: %d nodes</summary>" % (" open" if st in ("PENDING", "BLOCKED") else "", st, len(sel)), "", "| node | test | claim | next action |", "|---|---|---|---|"]
        for k, v in sel:
            h = (" (was %s in %s)" % (v["history"][-1][1], v["history"][-1][0])) if v["history"] else ""
            out.append("| %s%s | %s | %s | %s |" % (cell(k), h, v["tid"], cell(v["claim"], 190), cell(v["next"], 190)))
        out += ["", "</details>", ""]
    return out


def section_frictions(ids, res):
    out = ["## 6. Points of tension and friction", "",
           "Friction is information about where a claim, a document and a measurement press on each other; it is recorded as a test or a decision, not as an objection.", "",
           "### Carried from the collection and the first tests", "", curated("frictions_carried.md"), "",
           "### Recorded by each test (`frictions` in its result.json)", ""]
    n = 0
    for t in ids:
        fr = res[t].get("frictions") or []
        if fr:
            n += len(fr)
            out += ["<details><summary>%s: %d</summary>" % (t, len(fr)), ""] + ["- " + cell(f, 900) for f in fr] + ["", "</details>", ""]
    out.append("(%d test-recorded frictions in total)" % n)
    return out + [""]


def stage_table(ids, res):
    sh = jload(SHARDS, {})
    done = 0
    for sid, d in (sh or {}).items():
        if len(jlines("%s/%s.ledger.jsonl" % (COL, sid))) >= len(d["files"]) and d["files"]:
            done += 1
    packets = jload(PACKETS)
    npk = len(packets) if isinstance(packets, (list, dict)) else 0
    cfiles = [p for p in glob.glob(C + "/*.jsonl") if not re.match(r"^(L2|[NP]\d)", os.path.basename(p))]
    ctests = [t for t in ids if t.startswith("C-")]
    t1 = [t for t in PLANNED_T1 if t in res]
    nrec = sum(len(jlines("%s/%s.records.jsonl" % (COL, sid))) for sid in (sh or {}))
    reg_state, reg_text = register_state(nrec)
    adv = len(glob.glob(S + "/adversarial/*.json"))
    side = [t for t in ids if not re.match(r"^[NPC]", t)]
    return ["## 7. Where the run stands", "",
            "| stage | state |", "|---|---|",
            "| COLLECT (every law in the repository and the uploads) | %d of %d shards ledger-complete |" % (done, len(sh or {})),
            "| CONSOLIDATE (register, duplicates, coverage ledger) | %s |" % reg_text,
            "| Replays, regeneration, Lean gate and sweep | %d tests finished (%s) and the replay table |" % (len(side), ", ".join(side)),
            "| Independent agenda tests (N0 to N9b, P1 to P8) | %d of %d finished |" % (len(t1), len(PLANNED_T1)),
            "| Cylinder frame at the 36 | 37 star (CY0 to CY10; shard U08) | %d of %d finished |" % (len([t for t in PLANNED_CY if t in res]), len(PLANNED_CY)),
            "| CONNECT (edges to lanes and prime family, one test per packet) | %s |" % ("%d packets, %d connection tests finished" % (npk, len(ctests)) if npk else "not started (needs the consolidated register)"),
            "| ADVERSARIAL (independent re-derivation, completeness critic) | %s |" % ("%d result files" % adv if adv else "not started"), ""]


def main():
    ids, res, order = load_tests()
    out = ["# Laws collection of 2026-12-30: report", "",
           "**Status: interim.** This file is regenerated from the files of the run at every checkpoint (`workbench/make_report.py`); the counts below are read from them, not typed. "
           "Section 7 says which stages are finished. `RESUME.md` says how to continue after an interruption.", "",
           "Task: collect every law in the repository and in the attached documents, connect each to the Safe Basis S6 = {2,3,5,7,11,13} (M = 30,030) and to the prime family, and test the items. "
           "Repository state read: commit `%s` (nothing outside this folder was changed). Conventions followed: exact integers only; K is derived, never carried; the Safe Basis is not reopened; "
           "a result at one lane, prime, family or window is reported for that criterion and is not a refutation of a law; every hedge is a testing-DAG node; statuses are copied and never strengthened." % COMMIT, ""]
    out += section_tests(ids, res) + section_replay() + section_nonpass(ids, res) + section_findings() + section_collection() + section_connections() + section_dag(ids, res) \
        + section_frictions(ids, res) + stage_table(ids, res)
    out += ["## 8. Open decisions that belong to the owner", "", curated("owner_decisions.md"), "",
            "## 9. Reproduce", "",
            "`RESUME.md` (this folder) gives the restore steps, the resume commands for each stage, and the rules every test follows (preregistration hashed before the run, `check_result.py`, exact integers). "
            "Each test folder has `prereg.md`, `run.py`, `out.txt` and `result.json`; `python3 -I workbench/check_result.py <id>` validates one.", ""]
    text = "\n".join(out)
    if "--print" in sys.argv:
        print(text)
        return 0
    path = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE + "/pkg_root/REPORT.md"
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)   # work/pkg_root is not in the package; restore.py seeds it, but never rely on that
    old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
    if old != text:
        open(path + ".tmp", "w", encoding="utf-8").write(text)
        os.replace(path + ".tmp", path)
    print("REPORT.md: %d lines, %d bytes (%s)" % (text.count("\n") + 1, len(text.encode("utf-8")), "rewritten" if old != text else "unchanged"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
