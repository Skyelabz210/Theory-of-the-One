"""Audit (does not modify the owner's file): for each control in run_controls, capture WHICH gate fired."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cram_contract_v3_1 as K
from cram_contract_v3_1 import *

def gate(exc): 
    m = re.match(r"(gate \d+ \([^)]*\)|gate \d+ \w+)", str(exc)); return (m.group(1) if m else str(exc))[:40]
def fire(st):
    try: st.admit(); return "ADMITTED"
    except ContractViolation as e: return gate(e) + " :: " + str(e)[:70]

def controls(cfg):
    out = {}
    base = State.ingest(cfg, 12345, "ctl", 0)
    a = next(a for a in cfg.sisters if gcd(M, a) > 1)
    out["T05"] = fire(State(cfg, base.lanes, base.g, {**base.sis, a: Reading(a, base.sis[a].val + 1, "ctl", 0)}, base.car, base.adj, base.tower_readings, "ctl", 0))
    moved = base.step_add(1, 1)
    out["T08b(as coded: sister lags)"] = fire(State(cfg, moved.lanes, moved.g, {**moved.sis, a: Reading(a, base.sis[a].val, "ctl", 1)}, moved.car, moved.adj, moved.tower_readings, "ctl", 1))
    # T08b variant: S6 shell+lanes step alone, sisters/adj/carried stay
    lone = State(cfg, moved.lanes, moved.g, base.sis, base.car, base.adj, base.tower_readings, "ctl", 0)
    out["T08b(S6 steps alone)"] = fire(lone)
    other = State.ingest(cfg, 54321, "foreign", 0)
    out["O8(A_ADJ foreign)"] = fire(State(cfg, base.lanes, base.g, base.sis, base.car, other.adj, base.tower_readings, "ctl", 0))
    # O8 on a carried rail with SAME source label but a different valid integer (what binding cannot see by tag if tag is forged)
    if cfg.carried:
        c = cfg.carried[0]; oc = State.ingest(cfg, 54321, "ctl", 0)
        out["O8(carried, tag forged same)"] = fire(State(cfg, base.lanes, base.g, base.sis, {**base.car, c: oc.car[c]}, base.adj, base.tower_readings, "ctl", 0))
    mut = (State(cfg, base.lanes, base.g, base.sis, {**base.car, cfg.carried[0]: Reading(cfg.carried[0], base.car[cfg.carried[0]].val + 1, "ctl", 0)}, base.adj, base.tower_readings, "ctl", 0)
           if cfg.carried else State(cfg, base.lanes, base.g, base.sis, base.car, Reading(A_ADJ, base.adj.val + 1, "ctl", 0), base.tower_readings, "ctl", 0))
    out["T03f(as coded)"] = fire(mut)
    # T03f on a coprime sister value (+1), the contract's r_a
    cs = [a for a in cfg.sisters if gcd(M, a) == 1]
    if cs:
        c = cs[0]; out[f"T03f(coprime sister {c} +1)"] = fire(State(cfg, base.lanes, base.g, {**base.sis, c: Reading(c, base.sis[c].val + 1, "ctl", 0)}, base.car, base.adj, base.tower_readings, "ctl", 0))
    if cfg.carried:
        out["T03f(carried +1)"] = fire(mut)
    return out

configs = {
 "Dresden: carried=(23,37), ext=(17,19)": Config(sisters=(260,365,584,819,242,11960,36,530), carried=(23,37), extension=(17,19)),
 "carried=() , ext=(17,19)             ": Config(sisters=(260,365,584,819,242,11960,36,530), carried=(), extension=(17,19)),
 "carried=() , ext=()                  ": Config(sisters=(260,365,584,819,242,11960,36,530), carried=(), extension=()),
}
for name, cfg in configs.items():
    print("== CONFIG", name.strip(), "==")
    try: r = K.run_controls(cfg); print("   run_controls reports:", {k: v for k, v in r.items() if k.startswith(("T0","O8"))})
    except ContractViolation as e: print("   run_controls RAISED:", e)
    for k, v in controls(cfg).items(): print(f"   {k:34s} -> {v}")
