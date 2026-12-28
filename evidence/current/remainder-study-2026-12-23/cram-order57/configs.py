"""Configurations for this run. Every choice here is Claude's, his to correct.
- Coefficient sources: S6 intact; sisters 22*53 = 1166 (phase-locked to lanes 2 and 11, K mod 53) and 2730*17 = 46410
  (phase-locked to 2, 3, 5, 7, 13, K mod 17); extension lanes 17, 19; adjacent star anchor 30,031; signed window.
  Coverage {2,3,5,7,11,13}; lane 2 and lane 11 hooked by 1166.
- Index sources (N, n, n + t, read for the locus l | N): S6 intact; one sister 22*l per prime l needed by the family
  (phase-locked to 2 and 11, composite modulus, K mod l), plus 2730*17. Primes 3, 11, 13 are S6 lanes and read directly.
"""
from common import split_primes_G, isp, present, FAMS, DSH
import trays as T

SIS_COEF = (22 * 53, 2730 * 17)


def cfg_coef():
    return T.Cfg(SIS_COEF)


def locus_primes(fam):
    if fam == 'G':
        return split_primes_G(3, 400)
    den = max(DSH[x].denominator for x in FAMS[fam])
    return [p for p in range(7, 400) if isp(p) and den % p and not present(fam, p)]


def cfg_index(primes):
    sis = tuple(22 * l for l in primes if 30030 % l) + (2730 * 17,)
    return T.Cfg(sis)
