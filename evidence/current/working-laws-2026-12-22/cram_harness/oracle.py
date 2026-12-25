"""EXTERNAL TEST ORACLE (fixtures only; not part of the contract hot path).
Builds readings from a known X < M*A, which the contract's own code never does."""
from contract import *
CFG = Config(overlap_moduli=(3570, 2717), star_modulus=30031, small_moduli=(37, 73, 59),
             carried_primes=(), required_carried=(), hooks={"time": 1, "parity": 2, "shadow": 11}, splits=(),
             start_offset_source="SYNTHETIC FIXTURE: X supplied by test oracle (not a data start)")
def make_state(X, source="S1", tag="e0", cfg=CFG):
    mk = lambda mod: Reading(mod, X % mod, source, tag)
    return State(mk(M), tuple(mk(A) for A in cfg.overlap_moduli), mk(cfg.star_modulus),
                 tuple(mk(a) for a in cfg.small_moduli))
def bump(rd, delta, **kw):
    d = dict(modulus=rd.modulus, value=(rd.value + delta) % rd.modulus, source=rd.source, event_tag=rd.event_tag); d.update(kw)
    return Reading(**d)
