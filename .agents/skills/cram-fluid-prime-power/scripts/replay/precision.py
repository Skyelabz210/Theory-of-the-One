"""A local prime-11 certificate for one pressure contrast at step 1000."""

from collections import Counter
from fractions import Fraction

from producer import Work, execute, quotient
from local_certificate import Problem, certify as certify_ball


P = 11
EXPONENT = 117
HORIZON = 1000
READ_MODULUS = P**5


def read_source(d0, d1):
    """Read C02 from two initial density-deviation residues modulo 11**118."""
    scale = P**EXPONENT
    if (d0-1) % scale or (d1+1) % scale:
        raise ValueError("initial densities are outside the certified neighborhood")
    digit = ((9*(d0-1) + d1+1) // scale) % P
    return (97_431 + P**4*digit) % READ_MODULUS


def certify():
    problem = Problem(P,HORIZON,EXPONENT,5,660,0,2)
    evidence = certify_ball(problem)["evidence"]
    assert (evidence["a"], evidence["beta"], evidence["reference_contrast"]) == (228,0,97_431)
    assert evidence["slope_residues"] == [9*P**4,P**4]
    return evidence


def verify():
    result = certify()
    width = 300
    # Positive rational source densities, with a common small real perturbation.
    offset = quotient(P**EXPONENT,1+P**(EXPONENT+4),P,width,Work())
    real_offset = Fraction(P**EXPONENT,1+P**(EXPONENT+4))
    counts = Counter()
    witnesses = []
    for u in range(P):
        for v in range(P):
            seed = (1+u*offset,-1+v*offset)
            d0, d1 = 1+u*real_offset, -1+v*real_offset
            h0 = (d1-d0)/3
            assert max(abs(x) for x in (h0,h0-d1,h0+d0)) <= 1
            expected = read_source(*seed)
            cold = execute("split",P,HORIZON,width,seed=seed)
            assert cold.ok and cold.detail == (result["a"],result["beta"],expected)
            counts[expected] += 1
            if (u,v) in ((0,0),(1,0),(0,1)):
                witnesses.append({"u":u,"v":v,"contrast":expected})
    assert sorted(counts.values()) == [P]*P
    return {**result, "rational_source_pairs_checked": sum(counts.values()),
            "classes": len(counts), "pairs_per_class": P, "examples": witnesses}
