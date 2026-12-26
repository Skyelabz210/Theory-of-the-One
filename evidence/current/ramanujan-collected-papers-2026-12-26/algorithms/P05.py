"""P05  Squaring the circle (J. Indian Math. Soc. 5 (1913) 132; Collected Papers p. 22)

Construction (circle PQR, centre O, diameter PR = d): H bisects PO, T trisects OR nearer R, TQ perpendicular to PR,
chord RS = TQ, OM and TN parallel to RS (M, N on PS), chord PK = PM, tangent PL = MN, RC = RH, CD parallel to KL
(D on RL).  Then RD^2 = (355/113)(d/2)^2, so the square on RD is nearly the area of the circle.
Exact core: every squared length is an exact rational multiple of d^2 (Pythagoras and similar triangles), and
355/113 is compared with a certified Machin bracket for pi.  The 'about an inch' note is an exact interval
computation with integer square-root enclosures.  No floating point.
"""
import sys
import os
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _exact_tools_p01_p09 import *  # noqa: F401,F403


def construction(d=F(1)):
    r = d / 2
    OT = 2 * r / 3                      # T: trisection point of OR nearer R
    TQ2 = r * r - OT * OT               # Q on the circle above T
    RS2 = TQ2                           # chord RS = TQ
    PS2 = d * d - RS2                   # angle PSR is right (semicircle)
    PM2 = PS2 / 4                       # OM || RS, O midpoint of PR -> M midpoint of PS
    PT = r + OT
    PN2 = (PT / d) ** 2 * PS2           # TN || RS -> PN/PS = PT/PR
    MN2 = (PT / d - F(1, 2)) ** 2 * PS2
    PK2 = PM2                           # chord PK = PM
    PL2 = MN2                           # tangent PL = MN
    RK2 = d * d - PK2                   # angle PKR right
    RL2 = d * d + PL2                   # angle RPL right (tangent)
    RH = r + r / 2                      # H bisects PO
    RC2 = RH * RH
    RD2 = RC2 * RL2 / RK2               # CD || KL -> RD/RC = RL/RK
    return {"TQ^2": TQ2, "RS^2": RS2, "PS^2": PS2, "PM^2": PM2, "MN^2": MN2, "RK^2": RK2, "RL^2": RL2, "RC^2": RC2, "RD^2": RD2}


def r01():
    c = construction()
    ok = (c["RS^2"] == F(5, 36) and c["PS^2"] == F(31, 36) and c["PM^2"] == F(31, 144) and c["MN^2"] == F(31, 324)
          and c["RK^2"] == F(113, 144) and c["RL^2"] == F(355, 324) and c["RD^2"] == F(355, 113) / 4)
    return result(ok, "exact rational squared lengths with d = 1",
                  {k: frac_str(v) + " d^2" for k, v in c.items()} | {"RD^2 = (355/113) r^2": c["RD^2"] == F(355, 113) / 4})


def r02():
    PI = pi_interval(30)
    a = F(355, 113)
    ok = PI[1] < a and a - PI[0] < F(267, 10 ** 9) and a - PI[1] > F(266, 10 ** 9)
    return result(ok, "Machin bracket", {"355/113 - pi": interval_str((a - PI[1], a - PI[0]), 12),
                                         "355/113 exceeds pi by between 2.66e-7 and 2.67e-7": ok})


def r03():
    # area A = 140000 sq miles = pi r^2 ; true side s = sqrt(A); RD = r sqrt(355/113) = s sqrt(355/(113 pi))
    PI = pi_interval(40)
    A = F(140000)
    s = sqrt_interval(A, 160)
    ratio = sqrt_of_interval(i_div(i_pt(F(355, 113)), PI), 160)     # sqrt(355/(113 pi))
    excess_miles = i_mul(s, i_sub(ratio, i_pt(1)))
    inches = i_scale(63360, excess_miles)
    ok = F(95, 100) < inches[0] and inches[1] < F(106, 100)
    return result(ok, "certified interval (miles -> inches: 63360)",
                  {"RD - true side, inches": interval_str(inches, 6), "about an inch": ok})


def seq_355_113_convergents(n):
    """continued-fraction convergent numerators of 355/113 = [3; 7, 16] (exact)"""
    cf = [3, 7, 16]
    h0, h1 = 1, cf[0]
    out = [h1]
    for a in cf[1:]:
        h0, h1 = h1, a * h1 + h0
        out.append(h1)
    return out[n] if n < len(out) else out[-1]


CHECKS = {"P05-R01": r01, "P05-R02": r02, "P05-R03": r03}
SEQUENCES = {"P05-R01_squared_lengths_numerators_RS_PS_PM_MN_RK_RL_RD_over_d2":
             (lambda n: [5, 31, 31, 31, 113, 355, 355][n], 7),
             "P05-R01_squared_lengths_denominators":
             (lambda n: [36, 36, 144, 324, 144, 324, 452][n], 7)}


def run_all():
    out = []
    for rid, fn in CHECKS.items():
        try:
            r = fn()
        except Exception as ex:
            r = result(False, "exception", repr(ex))
        out.append({"id": rid, **r})
    return out


if __name__ == "__main__":
    for r in run_all():
        print(json.dumps(r, default=str))
