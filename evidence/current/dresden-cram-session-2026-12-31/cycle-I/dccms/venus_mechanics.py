"""Candidate Venus phase transport. The 4:1 order is a model, not attested scribe intent."""
from math import gcd, lcm
P,T=584,260
LONG,SHORT=61,57
INTERVALS={LONG:35620,SHORT:33280}
def correction_interval(rounds,days):
    if type(rounds) is not int or type(days) is not int or rounds<=0 or days<0:
        raise ValueError("invalid interval")
    span=P*rounds-days
    if span<=0 or span%T:
        raise ValueError("violates Tzolkin closure")
    return span
def schedule():
    """Cumulative Venus round index, incremental correction days (signed)."""
    return ((61,-4),(122,-4),(183,-4),(244,-4),(301,-8))
def verify_schedule(s):
    previous=0
    intervals=[]
    for cumulative, delta in s:
        intervals.append(correction_interval(cumulative-previous,-delta))
        previous=cumulative
    return tuple(intervals)
def transport(readings,step):
    """Update every tray by the same step; admission/source binding belongs to CRAM."""
    if any(type(m) is not int or m<2 or not 0<=r<m for m,r in readings.items()):
        raise ValueError("bad observation")
    return {m:(r+step)%m for m,r in readings.items()}
