"""Exact integer replay of the directed sister-tray schedules and the circle phase.

Run from the repository root with python3 -I tools/check_sister_schedule.py.
Stage periods are rebuilt here from their anchor lists. First covering stages
are predicted separately by modular search on single anchors, without the
joint period. Phases are exact rationals. No floating point is used.
"""

from fractions import Fraction
from math import gcd, lcm, prod

LANES = (2, 3, 5, 7, 11, 13)
P = prod(LANES)
WEIGHTS = (1, 2, 1, 6, 6, 3)


def inverse(a, m):
    """Extended Euclid: the inverse of a modulo m when gcd(a, m) = 1."""
    r0, r1, s0, s1 = a % m, m, 1, 0
    while r1:
        q = r0 // r1
        r0, r1, s0, s1 = r1, r0 - q * r1, s1, s0 - q * s1
    assert r0 == 1
    return s0 % m


def split(b, base=P):
    """Strip the part b shares with base, one gcd at a time (Lean: shared_split)."""
    g, c, steps = 1, b, 0
    while (d := gcd(c, base)) > 1:
        g, c, steps = g * d, c // d, steps + 1
    assert b == g * c and base ** steps % g == 0 and gcd(c, base) == 1
    return g, c, steps


def star_coefficient(h):
    """The c >= 1 with h | c*P + 1, for h > 1 coprime to P (Lean: star_coefficient)."""
    c = (-inverse(P, h)) % h
    assert 1 <= c < h and (c * P + 1) % h == 0
    return c


def refined_anchors(n):
    return [a for i in range(n) for a in
            [P ** (i + 1), *((c + 1) * P ** (i + 1) + 1 for c in range(n))]]


def fixed_anchors(n):
    return [(c + 1) * P + 1 for c in range(n)]


def locked_anchors(n, lock):
    return fixed_anchors(n) + [lock ** (i + 1) for i in range(n)]


def period(anchors):
    joint = lcm(1, *anchors)
    resolution = joint // gcd(P, joint)
    assert P * resolution == lcm(P, joint)
    return P * resolution


def first_refined_stage(b, cap=200):
    """First stage n with b | lcm(P, anchors of stage n), read locally:
    gcd(b, lcm(X)) = lcm(gcd(b, x)), so every number stays below b."""
    acc = gcd(b, P)
    if acc == b:
        return 0
    for n in range(1, cap):
        i = n - 1
        new = [pow(P, i + 1, b)] + [((c + 1) * pow(P, i + 1, b) + 1) % b for c in range(n)]
        new += [((n) * pow(P, j + 1, b) + 1) % b for j in range(n - 1)]
        for a in new:
            acc = lcm(acc, gcd(b, a))
        if acc == b:
            return n
    raise AssertionError(b)


def check_refined(limit=400, built=7):
    periods = [period(refined_anchors(n)) for n in range(built + 1)]
    assert periods[0] == P
    assert all(b % a == 0 for a, b in zip(periods, periods[1:]))
    assert 60061 == 17 * 3533 and 60061 in refined_anchors(2)
    assert periods[1] % 34 and periods[2] % 34 == 0

    first, latest = {}, 0
    for b in range(1, limit + 1):
        need = first_refined_stage(b)
        # The Lean proof: refinement readings carry the shared part g | P^steps,
        # one first-level star carries the coprime part.
        g, c, steps = split(b)
        bound = max(steps, star_coefficient(c) if c > 1 else 0)
        assert need <= bound
        first[b] = need
        latest = max(latest, need)
    compared = 0
    for b, need in first.items():
        for n, value in enumerate(periods):
            assert (value % b == 0) == (n >= need)
            compared += 1
    reached = sum(1 for need in first.values() if need <= built)
    worst = max(first, key=first.get)
    print(f"Refined stars over {P}: stages 0..{built} rebuilt, chain holds, "
          f"34 first read at stage {first[34]} through 60061 = 17*3533.")
    print(f"Targets 1..{limit}: each is read at some stage (latest {latest}, at b = {worst}); "
          f"{reached} are read by stage {built}; every first stage is within the Lean split bound; "
          f"{compared} joint-period readings agree with the local gcd/lcm reading.")
    return periods


def check_fixed(limit=3000, stages=200):
    covered = blocked = 0
    stars = fixed_anchors(stages)
    assert all(gcd(a, P) == 1 for a in stars)
    for b in range(1, limit + 1):
        h = b // gcd(P, b)
        if gcd(h, P) == 1:
            c = star_coefficient(h) if h > 1 else 1
            assert period(fixed_anchors(c)) % b == 0
            covered += 1
        else:
            # Every star is coprime to the primary, so the resolution is too,
            # and the shared factor of h never divides it.
            d = gcd(h, P)
            assert d > 1 and h % d == 0
            blocked += 1
    assert period(fixed_anchors(2)) % 34 == 0 and period(fixed_anchors(1)) % 34
    for b in (4, 242):
        assert all(period(fixed_anchors(n)) % b for n in range(40))
    print(f"Stars at one precision: {covered} of 1..{limit} are read, {blocked} are not; "
          "the criterion gcd(h_b, P) = 1 decides each one.")
    print("34 is read at stage 2. 4 and 242 are read at no stage through 39: "
          "every star is coprime to the primary.")


def check_power(limit=3000):
    covered = 0
    for b in range(1, limit + 1):
        reads = pow(P, b, b) == 0
        assert reads == (split(b)[1] == 1)
        assert reads == any(P ** n % b == 0 for n in range(0, 13))
        covered += reads
    for n in range(1, 9):
        zero, lifted = 0, P ** n
        assert all((zero - lifted) % P ** j == 0 for j in range(n + 1))
        assert (zero - lifted) % 34
    print(f"Powers of the primary alone: {covered} of 1..{limit} are read "
          "(exactly those dividing a power of the primary).")
    print("For n = 1..8 the sources 0 and 30030^n agree at every stage through n and differ modulo 34.")


def locked_verdict(b, lock):
    """Read by stars plus lock sisters lock^(i+1) exactly when the required winding
    period, stripped of its part shared with the lock, is coprime to the primary."""
    h = b // gcd(P, b)
    u, w, steps = split(h, lock)
    d = gcd(w, P)
    if d == 1:
        # A lock sister shares the lock with the primary, so lock^(j+1) adds lock^j.
        anchors = [lock ** (steps + 1)] if steps else []
        if w > 1:
            anchors.append(star_coefficient(w) * P + 1)
        assert lcm(P, *anchors) % b == 0
        return True
    # Certificate: d is shared with the primary, coprime to the lock and to every
    # star, so it never divides the resolution, while it divides h.
    assert P % d == 0 and gcd(d, lock) == 1 and h % d == 0
    return False


def check_locked(limit=3000):
    lock = 22
    periods = [period(locked_anchors(n, lock)) for n in range(40)]
    assert all(b % a == 0 for a, b in zip(periods, periods[1:]))
    assert all(periods[2] % b == 0 for b in (4, 242, 484, 34))
    assert all(periods[1] % b for b in (4, 242, 484, 34))
    assert all(p % b for p in periods for b in (9, 25, 49, 169))
    read = sum(locked_verdict(b, lock) for b in range(1, limit + 1))
    late = 0
    for b in range(1, 401):
        verdict = locked_verdict(b, lock)
        direct = any(p % b == 0 for p in periods)
        if verdict and not direct:
            w = split(b // gcd(P, b), lock)[1]
            assert w > 1 and star_coefficient(w) >= 40
            late += 1
        else:
            assert verdict == direct
    # Mutants: each half of the lock alone.
    assert locked_verdict(4, 2) and not locked_verdict(242, 2) and not locked_verdict(484, 2)
    assert locked_verdict(242, 11) and not locked_verdict(4, 11) and not locked_verdict(484, 11)
    # Locked to every lane, every target is read.
    assert all(locked_verdict(b, P) for b in range(1, limit + 1))
    print(f"Stars with sisters locked at 22 (lanes 2 and 11): 4, 242, 484 and 34 first read at stage 2; "
          f"9, 25, 49 and 169 read at no stage through 39; {read} of 1..{limit} are read, "
          f"each verdict with an exact certificate; for 1..400 the verdicts match stages 0..39 "
          f"directly ({late} read targets need a star beyond stage 39).")
    print("Lock at 2 alone reads 4 and misses 242; lock at 11 alone reads 242 and misses 4; "
          "484 needs both. Locked to every lane, all of 1..3000 are read.")


def check_phase():
    for p, w in zip(LANES, WEIGHTS):
        assert (w * (P // p)) % p == 1
    assert sum(Fraction(w, p) for p, w in zip(LANES, WEIGHTS)) == 3 + Fraction(1, P)
    phases = []
    for x in range(P):
        lane_sum = sum(Fraction(w * (x % p), p) for p, w in zip(LANES, WEIGHTS))
        assert (lane_sum - Fraction(x, P)).denominator == 1
        for p in LANES:
            assert ((P // p) * Fraction(x, P) - Fraction(x % p, p)).denominator == 1
        phases.append(lane_sum % 1)
    assert sorted(phases) == [Fraction(x, P) for x in range(P)]
    print(f"Lane phases with weights {WEIGHTS}: {P} addresses, each sum equals x/{P} modulo 1, "
          f"all distinct, spacing exactly 1/{P}.")

    for x in (-P * P - 7, -P - 1, -1, 0, 1, P - 1, P, 17 * P + 4242, 5 ** 19):
        winding, shell = divmod(x, P)
        ratio = Fraction(x, P)
        assert winding == ratio.numerator // ratio.denominator
        assert ratio - winding == Fraction(shell, P) and 0 <= shell < P
        assert (ratio - Fraction(shell, P)).denominator == 1
    print("Nine signed sources: winding is the integer part, shell the fractional part; "
          "the phase keeps the shell.")

    tested = 0
    for n in (P, 34, 2 * P, 60061):
        half = Fraction(1, 2 * n)
        for x in (-3 * n - 1, -1, 0, 1, n - 1, n, 7 * n + 5):
            for offset in (-half + Fraction(1, 10 ** 12), -half / 3, 0, half / 2,
                           half - Fraction(1, 10 ** 12)):
                y = Fraction(x, n) + offset
                assert abs(n * y - x) < Fraction(1, 2)
                nearest = [k for k in range(x - 2, x + 3) if abs(n * y - k) < Fraction(1, 2)]
                assert nearest == [x]
                tested += 1
            mid = Fraction(2 * x + 1, 2 * n)
            assert abs(mid - Fraction(x, n)) == half == abs(mid - Fraction(x + 1, n))
    print(f"Readback: {tested} readings inside half a grid step return the signed source. "
          "At the midpoint two sources are equally near.")
    assert Fraction(1, 2 * P) == Fraction(1, 60060)


def check_roots(periods):
    checked = 0
    for n, stage in enumerate(periods[:4]):
        for k in (1, 2, 3, 12, 17, 60061 // 17 if n >= 2 else 5):
            order = 2 * k
            if stage % order:
                continue
            cofactor = stage // order
            # The stage root to the cofactor has exact order 2k.
            assert stage // gcd(stage, cofactor) == order
            for r in (0, 1, order - 1, stage - 1):
                assert (Fraction(cofactor * r, stage) - Fraction(r % order, order)).denominator == 1
            checked += 1
    assert periods[2] // gcd(periods[2], periods[2] // 34) == 34
    assert all(P ** n % 34 for n in range(0, 9))
    print(f"Stage roots: {checked} covered even orders have an exact primitive root "
          "among the powers of the stage root.")
    print("Order 34 is among them at refined stage 2 and at no power of the primary.")


def main():
    periods = check_refined()
    check_fixed()
    check_power()
    check_locked()
    check_phase()
    check_roots(periods)
    print("PASS sister-schedule controls")


if __name__ == "__main__":
    main()
