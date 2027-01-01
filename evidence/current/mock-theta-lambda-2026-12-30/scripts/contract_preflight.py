"""The instance contract's preflight (AGENTS.md, sections 3, 4 and 6) for the records in this folder and the one beside it.
Loads the repository's AGENTS.md reference module unchanged and read only. For each shell multiple c it declares the standard sisters
260, 365, 584, 819, 242 beside the two seated flanks 5(cM - 1) and 13(cM + 1), passes the coverage gate and runs the four negative
controls T05, T08b, O8 and T03f, before any data. trays() then reads a source only through an admitted state: SameSource and event
binding, every lock and the defect check pass first. Exact integers only."""
import hashlib, os
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader

STANDARD = (260, 365, 584, 819, 242)


def contract_path():
    env = os.environ.get("CRAM_AGENTS_MD")
    if env:
        if not os.path.exists(env):
            raise SystemExit("CRAM_AGENTS_MD points to a file that does not exist")
        return env
    d = os.path.dirname(os.path.abspath(__file__))
    while True:
        p = os.path.join(d, "AGENTS.md")
        if os.path.exists(p):
            return p
        up = os.path.dirname(d)
        if up == d:
            raise SystemExit("AGENTS.md not found: run from a checkout of the repository, or set CRAM_AGENTS_MD")
        d = up


def load_contract():
    loader = SourceFileLoader("instance_contract", contract_path())
    mod = module_from_spec(spec_from_loader("instance_contract", loader))
    loader.exec_module(mod)
    return mod


def seated(C, c):
    return 5 * (c * C.M - 1), 13 * (c * C.M + 1)


class Contract:
    def __init__(self, label, shells):
        C = self.C = load_contract(); self.cfg = {}
        print(f"=== contract preflight (AGENTS.md sha256 {hashlib.sha256(open(contract_path(), 'rb').read()).hexdigest()}): {label} ===")
        for c in shells:
            sis = STANDARD + seated(C, c)
            cfg = C.Config(sis)                                   # gate 3: coverage, lanes 2 and 11 hooked (fails closed)
            rep = C.run_controls(cfg)                             # section 6: raises on any failed control
            ran = [n for n in ("T05", "T08b", "O8", "T03f") if any(k.startswith(n) for k in rep)]
            if ran != ["T05", "T08b", "O8", "T03f"]:
                raise SystemExit(f"PREFLIGHT FAIL at shell {c}M: controls that ran: {ran}")
            print(f"  shell {c}M: sisters {list(sis)}; lanes guarded {cfg.guarded}")
            print("    " + "; ".join(f"{k}: {v}" for k, v in rep.items()))
            self.cfg[c] = cfg
        print("  all four controls ran and passed on every configuration, before any data\n")

    def state(self, X, c, event=0):
        return self.C.State.ingest(self.cfg[c], X, ("source", X), event)   # admit() runs inside ingest

    def trays(self, X, c):
        st = self.state(X, c); lo, up = seated(self.C, c)
        return st.g.val, st.sis[lo].val, st.sis[up].val

    def splice_refused(self, X, c):
        """O8 on the seated flanks: the same value, taken from another source, is refused at the binding gate."""
        st = self.state(X, c); ok = True
        for a in seated(self.C, c):
            bad = st.but(sis={**st.sis, a: self.C.Reading(a, st.sis[a].val, "foreign", st.event)})
            try:
                bad.admit(); ok = False
            except self.C.ContractViolation as v:
                ok &= "(O8)" in str(v)
        return ok
