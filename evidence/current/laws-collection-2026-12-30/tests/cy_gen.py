"""Generate prereg.md and the mk.py spec of a cylinder test CYn from cy_spec.T (one source for the text that is hashed, the nodes the run prints and the claims result.json carries).
Exact text only; no numbers are produced here."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cy_spec, glob, importlib


class _Specs:
    FRAME = cy_spec.FRAME
    T = dict(cy_spec.T)


for _f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cy_spec[0-9]*.py"))):
    _m = importlib.import_module(os.path.basename(_f)[:-3])
    _Specs.T.update(_m.T)
cy_spec_all = _Specs


def prereg_text(tid):
    t = cy_spec_all.T[tid]
    L = ["# PREREG %s: %s (written before run.py exists)" % (tid, t["title"]), "", "Run kind: %s." % t["kind"], "", cy_spec_all.FRAME.strip(), "", t["frame_note"], "",
         "## Nodes. Each is judged by its gate alone. A FAIL is reported as what holds, what is not observed in the window, and the next test, never as a refutation.", ""]
    for nid, claim, window, gate, pred, edge, laws in t["nodes"]:
        tail = "Predicted PASS." if pred == "PASS" else "Outcome not predicted (OPEN): the hedge is converted into this test; the run reports what holds, what does not, and classifies every exception."
        L.append("- **%s** %s Window: %s. Gate: %s. %s" % (nid, claim, window, gate, tail))
    L += ["", "## DAG (hedges and open questions turned into tests)", ""]
    for d in t["dag"]:
        L.append("- %s: %s Test: %s. Gate: %s. Status: PENDING. Next: %s." % (d[0], d[1], d[2], d[3], d[5]))
    L += ["", "## Frictions known before the run", ""]
    L += ["- %s" % f for f in t["frictions"]]
    L += ["", "## Output format", "",
          "First line names the run kind. Every node prints `== <id> ==`, its window, `GATE <label> ok|MISMATCH | got | want`, `observed:` and `RESULT <id> PASS|FAIL|NOT_RUN(...)`; exit status 1 iff a node is FAIL. "
          "result.json is assembled from the printed RESULT lines (mkresult.build), so no number in it is typed by hand.", ""]
    return "\n".join(L)


def mk_spec(tid, rid_lookup=None):
    t = cy_spec_all.T[tid]
    sp = {}
    for nid, claim, window, gate, pred, edge, laws in t["nodes"]:
        rids = rid_lookup(laws) if rid_lookup else []
        sp[nid] = dict(claim=claim, rids=rids, window=window, edge=edge, note=("hedged node: outcome not predicted" if pred != "PASS" else ""))
    dag = [{"id": d[0], "claim": d[1], "test": d[2], "inputs": t["title"], "gate": d[3], "status": "PENDING" if d[4] == "OPEN" else d[4], "next": d[5]} for d in t["dag"]]
    return t["title"], t["kind"], sp, dag, list(t["frictions"])


if __name__ == "__main__":
    tid = sys.argv[1]
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), tid, "prereg.md"), "w").write(prereg_text(tid))
    print("wrote", tid, "prereg.md")
