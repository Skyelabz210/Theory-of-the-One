"""Pre-run setup print and the four mandatory negative controls (contract section 6) for any script that loads S6 or sisters.
Loads the repo's AGENTS.md reference module unchanged (read only), builds the named configuration, runs run_controls(cfg) and
refuses (SystemExit) if any gate or control fails. Exact integers only; no floats; no K stored."""
import hashlib, os, sys
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from math import gcd

sys.dont_write_bytecode = True
SCRATCH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # <scratch>/tests/cram_preflight.py -> <scratch>
BASE_AGENTS_SHA256 = "8d52b69b92443a948afd5fb85cccf6250daf65c563c605571a22273a9cd8f1ea"   # AGENTS.md at the base commit 4f1ea61


def contract_path():
    """The contract module this run loads: $CRAM_AGENTS_MD, else the replay checkout, else the repository checkout (first that exists)."""
    env = os.environ.get("CRAM_AGENTS_MD")
    if env:                                            # an explicit setting that is wrong stops the run (fail closed)
        if not os.path.exists(env):
            raise SystemExit("CRAM_AGENTS_MD points to %s, which does not exist" % env)
        return env
    for p in (SCRATCH + "/replay/repo/AGENTS.md", "/home/user/Theory-of-the-One/AGENTS.md"):
        if os.path.exists(p):
            return p
    raise SystemExit("contract module AGENTS.md not found: set CRAM_AGENTS_MD or restore <scratch>/replay/repo (RESUME.md section 2)")


try:
    AGENTS = contract_path()
except SystemExit:
    AGENTS = "/home/user/Theory-of-the-One/AGENTS.md"


def load_contract():
    loader = SourceFileLoader("instance_contract", contract_path())
    mod = module_from_spec(spec_from_loader("instance_contract", loader))
    loader.exec_module(mod)
    return mod


def lanes_of(C, a):
    d = gcd(C.M, a)
    return d, sorted(p for p in C.S6 if d % p == 0)


def preflight(label, sisters=(260, 365, 584, 819, 242), extension=(), carried=(), reads=()):
    C = load_contract()
    cfg = C.Config(sisters, extension)                       # gate 3 coverage runs here (fails closed)
    print("=== CRAM setup: %s ===" % label)
    _p = contract_path(); _h = hashlib.sha256(open(_p, "rb").read()).hexdigest()
    print("contract module: %s sha256 %s%s" % (_p, _h, "" if _h == BASE_AGENTS_SHA256 else "  (DIFFERS from the base commit's AGENTS.md: results below are for this file)"))
    print("primary tray S6 = %s, M = %d (closed; only internal split 2730 x 11)" % (list(C.S6), C.M))
    for a in cfg.sisters:
        d, ln = lanes_of(C, a)
        print("  sister %-6d d = gcd(M, a) = %-5d guards lanes %-18s reduced modulus a/d = %d" % (a, d, ln, a // d))
    for p in cfg.extension:
        print("  extension lane %d (rides on S6, gcd(M,%d) = %d)" % (p, p, gcd(C.M, p)))
    print("  coverage: union of guarded primes = %s (lane 2 and lane 11 hooked: %s)" % (cfg.guarded, 2 in cfg.guarded and 11 in cfg.guarded))
    print("  readability: R = lcm(A_i/d_i) = %d" % cfg.R)
    print("  starting offset: the written state of each source row (x as written); no lane starts at 0 by choice")
    print("  declared carried registers: %s" % (list(carried) or "none"))
    print("  K reads / transductions this script runs: %s" % (list(reads) or "none (arithmetic checks only)"))
    report = C.run_controls(cfg)                              # raises ContractViolation on any failed control
    for k, v in report.items():
        print("  control/check: %-40s %s" % (k, v))
    names = [n for n in ("T05", "T08b", "O8", "T03f") if any(k.startswith(n) for k in report)]
    if names != ["T05", "T08b", "O8", "T03f"]:
        raise SystemExit("PREFLIGHT FAIL: controls that ran: %s" % names)
    print("  all four controls ran and passed: %s" % names)
    return C, cfg

if __name__ == "__main__":
    preflight("standard sister set (260, 365, 584, 819, 242)")
