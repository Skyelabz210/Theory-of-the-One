"""Small recorder shared by the tests written after PR #35: every gate prints one line, every node one RESULT line, and nodes.json keeps the
printed text so that result.json is assembled from what the run printed (make_result_from_nodes.py), not retyped. Exact integers only."""
import json, os, sys


class Run:
    def __init__(self, tid, kind):
        self.tid, self.kind, self.nodes, self.cur = tid, kind, [], None
        print("%s [%s]" % (tid, kind), flush=True)

    def node(self, nid, claim, window):
        self.cur = {"id": nid, "claim": claim, "window": window, "gates": 0, "bad": [], "obs": [], "status": None}
        self.nodes.append(self.cur)
        print("\n== %s ==\n  claim: %s\n  window: %s" % (nid, claim, window), flush=True)

    def gate(self, label, ok, text=""):
        self.cur["gates"] += 1
        if not ok:
            self.cur["bad"].append(label)
        print("  GATE %s %s | %s" % (label, "ok" if ok else "MISMATCH", text), flush=True)
        return ok

    def eq(self, label, got, want):
        return self.gate(label, got == want, "got %s | want %s" % (short(got), short(want)))

    def mutant(self, label, caught, text=""):
        return self.gate("mutant " + label, caught, ("refused as it must be: " if caught else "NOT refused: ") + text)

    def rec(self, text):
        print("  recorded: " + text, flush=True)

    def obs(self, text):
        self.cur["obs"].append(text)
        print("  observed: " + text, flush=True)

    def blocked(self, why):
        self.cur["status"] = "BLOCKED(%s)" % why

    def not_run(self, why):
        self.cur["status"] = "NOT_RUN(%s)" % why

    def finish(self):
        print("\n##### SUMMARY #####")
        bad = 0
        for n in self.nodes:
            if n["status"] is None:
                n["status"] = "FAIL" if n["bad"] or not n["gates"] else "PASS"
            bad += n["status"] == "FAIL"
            print("RESULT %s %s | gates %d, mismatches %s | %s" % (n["id"], n["status"], n["gates"], n["bad"] or 0, " ; ".join(n["obs"])))
        json.dump(self.nodes, open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "nodes.json"), "w"), indent=1)
        print("nodes %d, FAIL %d" % (len(self.nodes), bad))
        sys.exit(1 if bad else 0)


def short(x, n=220):
    s = str(x)
    return s if len(s) <= n else s[:n] + "... (%d chars)" % len(s)
