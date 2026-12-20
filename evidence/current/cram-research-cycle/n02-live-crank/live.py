"""Issue signed corrected ordinary-crank observations and evaluate them within the same process."""
import argparse
import hashlib
import json
from dataclasses import dataclass, replace
from fractions import Fraction
from importlib.metadata import version
from math import isqrt
from pathlib import Path
import sys
from unittest.mock import patch

from flint import nmod_poly

D = 4267
LAST = isqrt(24 * D + 1)
WINDOW = 4 * LAST
BASIS = (2, 3, 5, 7, 11, 13)
CONTRACT = "ordinary crank parity - 2q; Euler square; 4 times coefficient at (m^2-1)/24"
SOURCES = (-1, 0, 30030)
LITERAL_CUTOFF = 26

def require(ok, message):
    if not ok:
        raise ValueError(message)

def euler_lane(modulus):
    """Truncated E product in this lane. Descending order uses each factor exactly once."""
    values = [1] + [0] * D
    for shift in range(1, D + 1):
        for n in range(D, shift - 1, -1):
            d = values[n] - values[n-shift]
            values[n] = d if d >= 0 else d + modulus
    return nmod_poly(values, modulus)

def signed_crank_lane(p):
    """The constant-one E(q²) is invertible even as a truncated series."""
    e = euler_lane(p)
    even = nmod_poly([int(e[n//2]) if n % 2 == 0 else 0 for n in range(D+1)], p)
    einv = even.inverse_series_trunc(D+1)
    odd = (e * einv).truncate(D+1)
    corrected = (e * (odd*odd).truncate(D+1)).truncate(D+1)
    weighted = ((e*e).truncate(D+1) * corrected).truncate(D+1)
    return corrected, weighted

@dataclass(frozen=True, eq=False)
class Packet:
    source: str
    cutoff: int
    lanes: tuple
    rows: tuple

@dataclass(frozen=True, eq=False, init=False)
class ObservationRun:
    """An issuance for one fixed coefficient source and an ordered list of translation events."""
    packet: Packet
    corrected_prefix: tuple
    phase_events: tuple

    def __init__(self, native, xs):
        weighted, corrected = [], []
        for p in BASIS:
            c, w = signed_crank_lane(p)
            corrected.append(tuple(int(c[n]) for n in range(LITERAL_CUTOFF+1)))
            weighted.append(w)
        def read(m):
            square = m*m
            return tuple(4*int(w[square//24]) % p if square%24 == 1 else 0
                         for p, w in zip(BASIS, weighted, strict=True))
        rows = tuple((m, read(m)) for m in range(LAST+1))
        object.__setattr__(self, 'packet', Packet(CONTRACT, D, BASIS, rows))
        object.__setattr__(self, 'corrected_prefix', tuple(corrected))
        events = tuple(native.ReferenceEvent(x, (native.STAR,)) for x in xs)
        object.__setattr__(self, 'phase_events', events)

    def admit(self, packet, phase_pairs, native):
        require(packet is not None, "missing coefficient packet")
        require((packet.source, packet.cutoff, packet.lanes) == (CONTRACT, D, BASIS),
                "wrong source, cutoff or lane layout")
        require(tuple(m for m,_ in packet.rows) == tuple(range(LAST+1)), "incomplete or reordered mode labels")
        require(packet is self.packet, "unbound coefficient issuance")
        decoded = []
        for _, residues in packet.rows:
            require(len(residues)==len(BASIS) and all(0<=a<p for a,p in zip(residues,BASIS)),
                    "noncanonical coefficient lanes")
            value = (native.CHART[residues] + WINDOW) % native.M - WINDOW
            require(-WINDOW <= value <= WINDOW, "signed value outside window")
            decoded.append(value)
        require(len(phase_pairs)==len(self.phase_events), "missing translation event")
        requests = [e.admit(primary, sisters) for e,(primary,sisters) in zip(self.phase_events,phase_pairs,strict=True)]
        return tuple(decoded), requests

def literal_baseline(N):
    """List every partition, compute the ordinary crank on its actual parts."""
    sums, totals = [0]*(N+1), [0]*(N+1)
    def visit(parts, total, limit):
        ones = parts.count(1)
        c = sum(v>ones for v in parts)-ones if ones else (parts[0] if parts else 0)
        sums[total] += 1 if c%2==0 else -1
        totals[total] += 1
        for j in range(1,min(limit,N-total)+1):
            visit(parts+(j,), total+j, j)
    visit((),0,N)
    return sums, totals

def refuse(why, run):
    try: run()
    except ValueError as exc:
        require(str(exc)==why, f"wrong refusal: {exc}")
    else: raise AssertionError("accepted "+why)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("repo",type=Path)
    args=p.parse_args()
    assert version("python-flint")=="0.8.0" and version("mpmath")=="1.3.0"
    sys.path.insert(0,str(args.repo.resolve()/"adapters/MockThetaAnalytic"))
    import check_order34_native as native
    import enclose_shadow_period as arbmod
    from check_shadow_reconstruction import signed_lattice
    from check_shadow_period import phase_exponent
    arb, i = arbmod.arb, arbmod.i
    require(native.LANES==BASIS and native.M==30030 and native.STAR==60061, "profile drift")
    require(2*WINDOW < native.M and (LAST,WINDOW)==(320,1280),"signed window")
    # This issuer accepts no coefficient/packet argument and reads no receipt.
    run=ObservationRun(native,SOURCES)
    pairs=[(e.primary,e.sisters) for e in run.phase_events]
    def consume(packet, phase_pairs):
        modes, requests=run.admit(packet,phase_pairs,native)
        phase_rows=native.lean_queries(requests)
        period,count=arbmod.period_from_weights((m,arb(value)/2) for m,value in enumerate(modes) if value)
        endpoint=native.endpoint_from_period([(p34,p10) for _,p34,p10 in phase_rows],period,count)
        return modes, phase_rows, period, endpoint

    # Either fixture fallback would raise during the live evaluation. Reference checks run later.
    with patch.object(native,"finite_period",side_effect=AssertionError("canned native period")), \
         patch.object(arbmod,"recovered_modes",side_effect=AssertionError("direct-f fallback")):
        decoded,phase_rows,live,report=consume(run.packet,pairs)

    baseline, counts=literal_baseline(LITERAL_CUTOFF)
    require(baseline[1]==-1,"ordinary singleton")
    raw_weighted_one = baseline[1] - 2*baseline[0]  # [q] E(q)^2 times the uncorrected series
    require((4*raw_weighted_one, decoded[5]) == (-12,-20),"singleton correction control")
    for p,lane in zip(BASIS,run.corrected_prefix,strict=True):
        require(all(lane[n]==(v-2*(n==1))%p for n,v in enumerate(baseline)),"literal crank prefix")
    expected=signed_lattice(24*D+1)
    require(decoded==tuple(expected.get(m*m,0) for m in range(LAST+1)), "independent signed lattice")
    direct,count=arbmod.finite_period() # separate literal-f parity reconstruction and analytic evaluation
    center=arbmod.acb(arb("-1.614746872691875"),arb("-2.023655325449928"))
    require(report["modes"]==count==107 and abs(direct-live)<arb(1)/10**65,"literal-f finite period")
    require(abs(live-center)<arb(1)/10**14 and abs(direct-center)<arb(1)/10**14,"finite enclosure")

    radius=Fraction(report["radius"])
    require(radius==Fraction(4,5)+3*Fraction(2,10**12)<1, "enclosure")
    scale=(1+i)*arb(6).sqrt()*arbmod.phase(-1,816)
    for x,(q,p34,p10),row in zip(SOURCES,phase_rows,report["sources"],strict=True):
        require((q,p34,p10)==((x//30030)%17,phase_exponent(x%2,x%17,17),x%10),"phase oracle")
        a,b=row["center_numerators"]
        approx=(arb(a)+i*arb(b))/report["center_denominator"]
        require(abs(arbmod.phase(x,34)*arbmod.terminating(34)/scale-approx)<arb(radius.numerator)/radius.denominator,
                "independent terminating endpoint")
        row.update(source=x,q17=q)

    controls=[]
    def fails(label, why, packet=run.packet, pp=pairs):
        with patch.object(native,"lean_queries",side_effect=AssertionError("refusal bypassed")):
            refuse(why,lambda:consume(packet,pp))
        controls.append(label)
    fails("absent packet","missing coefficient packet",None)
    fails("wrong normalization","wrong source, cutoff or lane layout",replace(run.packet,source="unsigned"))
    fails("swapped labels","incomplete or reordered mode labels",replace(run.packet,rows=run.packet.rows[::-1]))
    fails("missing zero slot","incomplete or reordered mode labels",replace(run.packet,rows=run.packet.rows[:-1]))
    altered=list(run.packet.rows)
    altered[5]=(5,tuple((-12)%p for p in BASIS))
    fails("foreign coefficients with correct public metadata","unbound coefficient issuance",
          replace(run.packet,rows=tuple(altered)))
    previous=ObservationRun(native,SOURCES)
    require(previous.packet.rows==run.packet.rows,"same-value epoch control")
    fails("stale same-value coefficient packet","unbound coefficient issuance",previous.packet)
    # Two sources share all six primary readings. Coprimality of STAR gives no overlap test.
    require(pairs[1][0].lanes==pairs[2][0].lanes and native.STAR%17==0,"wrong-source fixture")
    def substitute(sisters): return [pairs[0],(pairs[1][0],sisters),pairs[2]]
    fails("missing 60061 sister","missing sister 60061",pp=substitute({}))
    fails("foreign same-primary sister","unbound sister 60061",pp=substitute(pairs[2][1]))
    fails("same-value stale sister","unbound sister 60061",pp=substitute(previous.phase_events[1].sisters))
    fails("swapped entire translation event","primary belongs to another event",pp=[pairs[0],pairs[2],pairs[1]])
    shift=native.M*(native.M+1)
    require(shift%native.M==shift%(native.M+1)==0 and shift%34==4,"short anchor")
    spliced=native.lean_queries([[0,pairs[2][1][native.STAR].value]])[0]
    require(spliced[1]==8!=phase_rows[1][1],"unchecked foreign phase")
    # A semantically wrong factor of two moves this finite period beyond the published disk.
    require(abs(2*live-center)>1,"normalization mutation must change the observable")
    report.update(controls=controls, unchecked_splice_phase34=spliced[1], adjacent_only_alias=shift,
                  adjacent_alias_phase34=4, slots=len(decoded), lane_readings=len(decoded)*6, signed_window=[-WINDOW,WINDOW],
                  corrected_singleton=baseline[1]-2,ordinary_partitions_checked=sum(counts),
                  literal_prefix=LITERAL_CUTOFF, direct_f_gap_below="1e-65",finite_radius="1e-14",
                  finite_center=["-1.614746872691875","-2.023655325449928"],
                  lanes=BASIS, packet_sha256=hashlib.sha256(json.dumps(run.packet.rows,separators=(",",":")).encode()).hexdigest(),
                  wrong_double_weight_gap_above="1",raw_singleton_mode5=4*raw_weighted_one,
                  corrected_mode5=decoded[5],status="PASS")
    print(json.dumps(report,indent=2))

if __name__=="__main__":main()
