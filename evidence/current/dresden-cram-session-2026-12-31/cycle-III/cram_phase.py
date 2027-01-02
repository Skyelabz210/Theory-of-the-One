"""CRAM-side transposition. Only read individual admitted sisters.
No persistent X, K, rollover, mixed radix, or new primary lanes."""
from math import gcd,lcm
from inputs.latest_contract import M, S6, Config, State, ContractViolation, sister_for

T=260
SHELLS=(7,8,9,72,73)
SCALE=36
NEIGHBOUR=37
RUNG=SCALE*NEIGHBOUR
CUBIC_SHADOW=RUNG-1
LARGE=T*72*73
JOINT=LARGE*7

def quotient_observation(state, t, m):
    """floor(X/t) modulo m from two individually covered queries.
    Call only on an admitted same-source state. Exact known-factor division.
    No integer reconstruction or CRT join."""
    r=state.transduce(t)
    u=state.transduce(t*m)
    if (u-r)%t: raise ContractViolation("normalized observation not phase-locked")
    return (u-r)//t

def quotient_pair(state, t, shell):
    """Flank reads for the normalized quotient. Both are classes, not stored K."""
    g=quotient_observation(state,t,shell)
    u=quotient_observation(state,t,shell-1)
    v=quotient_observation(state,t,shell+1)
    return (u-g)%(shell-1),(g-v)%(shell+1)

def normalized_signature(state):
    return tuple(quotient_observation(state,T,m) for m in SHELLS)

def phase_signature(state):
    return (normalized_signature(state), tuple(state.lanes[p].val for p in S6),
            state.sheet11(),state.transduce(1331),state.transduce(1332),
            state.transduce(36),state.transduce(37))

def plan():
    """Minimal domain declarations for the tested observations, no carried rails."""
    targets=(T*72*73,1331,1332,1333,37,T*71)
    return Config(sisters=tuple(dict.fromkeys([1820,2080,2340,11]+[sister_for(t) for t in targets])))


def relative_cycle(state, modulus, step, public_origin):
    """Read operation count modulo a declared observation.
    Reference residue is a public calibration, not a stored counter."""
    if gcd(step,modulus)!=1:
        raise ContractViolation("relative cycle not invertible at requested resolution")
    return ((state.transduce(modulus)-public_origin%modulus)*pow(step,-1,modulus))%modulus
