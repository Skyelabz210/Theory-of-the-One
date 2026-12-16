"""Finite certificates for a pressure contrast on a balanced p-adic source ball."""

from dataclasses import asdict, dataclass
from fractions import Fraction
from hashlib import sha256
import json
from math import isqrt

from producer import Work, quotient, val


MODEL = "periodic-d1q3-three-b10000-center-1-minus1-0-j0-v1"
SCHEMA = "cram-fluid-local/v1"


class Refusal(ValueError):
    def __init__(self, step, reason):
        super().__init__(reason)
        self.step = step


@dataclass(frozen=True)
class Problem:
    prime: int
    steps: int
    prefix: int
    digits: int
    width: int
    left: int
    right: int

    def __post_init__(self):
        if any(type(value) is not int for value in asdict(self).values()):
            raise ValueError("certificate parameters must be integers")
        if self.prime < 5 or any(self.prime % q == 0 for q in range(2,isqrt(self.prime)+1)):
            raise ValueError("this physical-coordinate certificate requires a prime at least 5")
        if self.steps < 0 or min(self.prefix,self.digits,self.width) < 1:
            raise ValueError("use a nonnegative horizon and positive digit counts")
        if self.left not in range(3) or self.right not in range(3) or self.left == self.right:
            raise ValueError("choose two distinct planes from 0, 1, 2")


def stream(fields, pressures, bump, p, width, work):
    d, j = fields
    modulus = p**width
    dn, jn = [], []
    for i in range(3):
        before, after = (i-1) % 3, (i+1) % 3
        mass = bump*(d[i] + j[before] - j[after]) % modulus
        momentum = bump*(d[before] - d[after] - 3*j[i]) % modulus
        dn.append((quotient(mass,2,p,width,work) + pressures[before] + pressures[after]
                   - 2*pressures[i]) % modulus)
        jn.append((quotient(momentum,6,p,width,work) + pressures[before] - pressures[after]) % modulus)
    return dn, jn


def divide(numerator, denominator, order, old_modulus, p, width, work, step):
    factor = p**order
    residue = numerator % old_modulus
    if residue % factor or denominator % factor:
        raise Refusal(step, "the current scale does not give an integral quotient")
    unit = (denominator//factor) % (p**width)
    if unit % p == 0:
        raise Refusal(step, "the predicted denominator order is unresolved")
    return quotient(residue//factor,unit,p,width,work)


def decoder(p, digits, slopes):
    order = min(digits, *(val(x,p,digits) for x in slopes))
    extra = digits-order
    return {"fixed_digits":order, "extra_digits":extra, "classes":p**extra,
            "weights":[x//p**order for x in slopes]}


def bind(record):
    payload = {key:value for key,value in record.items() if key != "sha256"}
    encoded = json.dumps(payload,sort_keys=True,separators=(",",":")).encode("utf-8")
    return sha256(encoded).hexdigest()


def certify(problem):
    p = problem.prime
    width = problem.width
    modulus = p**width
    radius = width
    initial = p**problem.prefix
    reference = ([1,-1,0],[0,0,0])
    columns = [([initial,0,-initial],[0,0,0]), ([0,initial,-initial],[0,0,0])]
    a = 0
    min_radius = min_gap = min_state = width
    work = Work()
    for t in range(problem.steps+1):
        d, j = reference
        rho = [(10_000*p**a + di) % modulus for di in d]
        r = [val(x,p,width) for x in rho]
        s = [val(x % modulus,p,width) for x in j]
        if max(r) >= width:
            raise Refusal(t, "density order is unresolved at the working width")
        if a and not any(x % p for x in d+j):
            raise Refusal(t, "streaming did not certify the reference scale as primitive")
        beta = max(0, *(ri-2*si for ri,si in zip(r,s)))
        x_order, y_order = [
            [min(radius, *(val(col[group][i] % modulus,p,width) for col in columns))
             for i in range(3)] for group in (0,1)]
        gap = min(x-ri for x,ri in zip(x_order,r))
        if gap <= 0 or min(x_order+y_order) < 1:
            raise Refusal(t, "source ball does not certify the density orders and primitive scale")
        if any(ri-2*min(si,y) > beta for ri,si,y in zip(r,s,y_order)):
            raise Refusal(t, "a lift could require a larger pressure scale")
        if beta and not any(ri-2*si == beta and y > si for ri,si,y in zip(r,s,y_order)):
            raise Refusal(t, "the maximizing pressure order can vary on this ball")
        min_gap, min_state = min(min_gap,gap), min(min_state,*x_order,*y_order)
        next_width = width - 2*max(r)
        if next_width < problem.digits:
            raise Refusal(t, "working precision is exhausted before the requested read")
        bump = p**beta
        pressures = [divide(bump*ji*ji,2*rr,ri,modulus,p,next_width,work,t)
                     for ji,rr,ri in zip(j,rho,r)]
        derivatives = [
            [divide(bump*ji*(2*rr*y-ji*x),2*rr*rr,2*ri,modulus,p,next_width,work,t)
             for ji,rr,ri,x,y in zip(j,rho,r,*col)] for col in columns]
        errors = [min(radius+beta+min(si-ri,2*(si-ri)), beta+2*min(y,si-ri+x)-ri)
                  for si,ri,x,y in zip(s,r,x_order,y_order)]
        if t == problem.steps:
            left, right = problem.left, problem.right
            if min(errors[left],errors[right]) < problem.digits:
                raise Refusal(t, "terminal nonlinear remainder can affect the requested digits")
            read_modulus = p**problem.digits
            slopes = [(g[left]-g[right]) % read_modulus for g in derivatives]
            evidence = {
                "prime":p, "step":t, "neighborhood_exponent":problem.prefix, "a":a, "beta":beta,
                "reference_contrast":(pressures[left]-pressures[right]) % read_modulus,
                "slope_residues":slopes, "pressure_remainder_orders":errors,
                "minimum_density_order_margin":min_gap, "minimum_state_difference_order":min_state,
                "minimum_nonlinear_remainder_order":min_radius, "certificate_initial_width":problem.width,
                "certificate_final_read_width":next_width, "reference_pressures_evaluated":3*(t+1),
                "linearized_pressures_evaluated":6*(t+1), "setup_quotient_digits":work.quotient_digits,
                "setup_trial_subtractions":work.trial_subtractions}
            record = {"schema":SCHEMA, "model":MODEL, "problem":asdict(problem),
                      "evidence":evidence, "decoder":decoder(p,problem.digits,slopes)}
            record["sha256"] = bind(record)
            return record
        reference = stream(reference,pressures,bump,p,next_width,work)
        columns = [stream(col,g,bump,p,next_width,work) for col,g in zip(columns,derivatives)]
        radius = min(radius+beta,*errors)
        min_radius = min(min_radius,radius)
        a += beta
        width, modulus = next_width, p**next_width


def validate(record):
    if record["schema"] != SCHEMA or record["model"] != MODEL:
        raise ValueError("unrecognized certificate schema or physical model")
    if record["sha256"] != bind(record):
        raise ValueError("the certificate parameters or result differ from their stored digest")
    problem = Problem(**record["problem"])
    evidence = record["evidence"]
    p, digits = problem.prime, problem.digits
    slopes = evidence["slope_residues"]
    canonical = lambda x: type(x) is int and 0 <= x < p**digits
    if len(slopes) != 2 or not all(canonical(x) for x in [*slopes,evidence["reference_contrast"]]):
        raise ValueError("invalid terminal residues")
    if (evidence["prime"],evidence["step"],evidence["neighborhood_exponent"],
        evidence["certificate_initial_width"]) != (p,problem.steps,problem.prefix,problem.width):
        raise ValueError("parameter and evidence mismatch")
    if record["decoder"] != decoder(p,digits,slopes):
        raise ValueError("decoder does not agree with the certified slopes")
    return problem


def residue(value, prime, digits, work=None):
    value = Fraction(value)
    if value.denominator % prime == 0:
        raise ValueError("the source coordinate has a nonunit denominator at this prime")
    modulus = prime**digits
    if value.denominator == 1:
        return value.numerator % modulus
    if work is None:
        work = Work()
    return quotient(value.numerator % modulus,value.denominator % modulus,prime,digits,work)


def read(record, densities=None, exported=None, known_digits=None):
    problem = validate(record)
    info, p = record["decoder"], problem.prime
    source_work = Work()
    if (densities is None) == (exported is None):
        raise ValueError("select either two source densities or one exported class")
    if densities is not None:
        width = problem.prefix + info["extra_digits"]
        if known_digits is not None and known_digits < width:
            raise Refusal(0, f"the source read requires {width} digits including its common prefix")
        d0, d1 = (residue(x,p,width,source_work) for x in densities)
        scale = p**problem.prefix
        if (d0-1) % scale or (d1+1) % scale:
            raise Refusal(0, "source densities lie outside the certified ball")
        w0, w1 = info["weights"]
        exported = ((w0*(d0-1)+w1*(d1+1))//scale) % info["classes"]
    if not 0 <= exported < info["classes"]:
        raise ValueError("exported class is outside its canonical range")
    evidence = record["evidence"]
    value = (evidence["reference_contrast"] + p**info["fixed_digits"]*exported) % p**problem.digits
    return {"prime":p, "steps":problem.steps, "planes":[problem.left,problem.right],
            "a":evidence["a"], "beta":evidence["beta"], "export":exported, "contrast":value,
            "modulus":p**problem.digits,
            "source_quotient_digits":source_work.quotient_digits,
            "source_trial_subtractions":source_work.trial_subtractions}
