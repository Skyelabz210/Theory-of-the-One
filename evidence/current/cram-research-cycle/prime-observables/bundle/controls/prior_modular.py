"""Exact, demand-triggered 11-adic pressure repair on the three-plane pulse."""
from functools import lru_cache
import argparse
import csv
import hashlib
import json
from pathlib import Path

P = 11
BASE = 10000
SEED = ((1, 0), (-1, 0), (0, 0))


@lru_cache(maxsize=None)
def power(n):
    assert n >= 0
    return P ** n


def reduce_state(state, width):
    mod = power(width)
    return tuple(tuple(v % mod for v in site) for site in state)


def valuation(x, width):
    if x == 0:
        return width
    n = 0
    while x % P == 0:
        x //= P
        n += 1
    return n


def pressure(state, exponent, width, target, initial=False):
    """Return the two scaled nonlinear contrasts at the indicated lift.
    If target > width-loss, high digits are provisional until repaired.
    """
    if initial:
        assert all(j == 0 for _, j in state)
        return (0, 0), 0, 0
    ring = power(width)
    out = power(target)
    background = 0 if exponent >= width else BASE * power(exponent)
    rho = [(d + background) % ring for d, _ in state]
    r = [valuation(x, width) for x in rho]
    if width in r:
        raise ArithmeticError("density unit unresolved")
    s = [valuation(j, width) for _, j in state]
    beta = max([0] + [a - 2 * b for a, b in zip(r, s)])
    loss = max([0] + [2 * (a - b) - beta for a, b in zip(r, s)])
    g = []
    for (_, j), density, v, u in zip(state, rho, r, s):
        shift = beta + 2 * u - v
        if shift >= target or j == 0:
            g.append(0)
            continue
        unit_ring = power(target - shift)
        j_unit, jr = divmod(j, power(u))
        d_unit, dr = divmod(density, power(v))
        assert jr == dr == 0 and d_unit % P
        g.append(power(shift) * (j_unit * j_unit % unit_ring) *
                 pow(2 * d_unit, -1, unit_ring) % out)
    return ((g[0] - g[2]) % out, (g[1] - g[2]) % out), beta, loss


def stream(state, beta, contrasts, width):
    """Balanced three-plane linear part plus streamed flux modulo constants."""
    M = power(width)
    half = pow(2, -1, M)
    sixth = pow(6, -1, M)
    bump = power(beta)
    g = (*contrasts, 0)
    result = []
    for i, (d, j) in enumerate(state):
        left, right = (i - 1) % 3, (i + 1) % 3
        dl, jl = state[left]
        dr, jr = state[right]
        next_d = bump * (d + jl - jr) * half + g[left] + g[right] - 2 * g[i]
        next_j = bump * ((dl - dr) * sixth - j * half) + g[left] - g[right]
        result.append((next_d % M, next_j % M))
    assert all(sum(site[k] for site in result) % M == 0 for k in (0, 1))
    return tuple(result)


class ModularSource:
    def __init__(self, width):
        self.start_width = self.width = width
        self.state = reduce_state(SEED, width)
        self.t = self.exponent = 0
        self.replayed = 0
        self.refills = []

    def probe(self):
        return pressure(self.state, self.exponent, self.width, 0, self.t == 0)

    def advance(self, beta, loss):
        next_width = self.width - loss
        if next_width < 1:
            raise ArithmeticError("exhausted source digits")
        g, b1, l1 = pressure(self.state, self.exponent, self.width, next_width, self.t == 0)
        assert (beta, loss) == (b1, l1)
        self.state = stream(self.state, beta, g, next_width)
        self.exponent += beta
        self.width = next_width
        self.t += 1

    def refill(self):
        old_t, old_state, old_width, old_scale = self.t, self.state, self.width, self.exponent
        new = ModularSource(2 * self.start_width)
        for _ in range(old_t):
            _, beta, loss = new.probe()
            new.advance(beta, loss)
        assert new.exponent == old_scale and new.width > old_width
        assert reduce_state(new.state, old_width) == old_state
        self.replayed += old_t
        self.refills.append([old_t, self.start_width, new.start_width])
        self.start_width, self.state, self.width = new.start_width, new.state, new.width

    def ensure(self, target):
        while True:
            try:
                _, beta, loss = self.probe()
                if self.width - loss >= target:
                    return beta, loss
            except ArithmeticError:
                pass
            self.refill()


def run(target, horizon, folder):
    source = ModularSource(target + 2)
    state = reduce_state(SEED, target)
    exponent = 0
    missing = 0
    spent = 0
    events = []
    snapshots = []
    six = power(6)
    states_path = folder / f"states-{target}.jsonl"
    with states_path.open("w") as f:
        for t in range(horizon + 1):
            assert source.exponent == exponent and reduce_state(source.state, target) == state
            f.write(json.dumps([t, exponent, [str(v) for site in state for v in site]],separators=(",",":")) + "\n")
            if t in (256, 512, 1024, 2048):
                snapshots.append(dict(step=t, poles=len(events), precision_loss=spent, scale=exponent,
                                      needed_target_digits=target, source_start=source.start_width,
                                      retained=source.width, replayed_steps=source.replayed,
                                      changed_repairs=missing))
            if t == horizon:
                break
            beta, loss = source.ensure(target)
            # Only locally determined low digits are trusted before the packet arrives.
            base, b1, l1 = pressure(state, exponent, target, target, t == 0)
            assert (beta, loss) == (b1, l1)
            confirmed = max(0, target-loss)
            unit = power(confirmed)
            if loss:
                genuine, _, _ = pressure(source.state, exponent, source.width, target, t == 0)
                delta = [(y-x) % power(target) for x, y in zip(base, genuine)]
                payload = []
                for gap in delta:
                    value, remainder = divmod(gap, unit)
                    assert remainder == 0
                    payload.append(value)
                fixed = tuple((x+unit*v) % power(target) for x,v in zip(base,payload))
                assert fixed == genuine
                missing += int(any(payload))
            else:
                payload, fixed = [0, 0], base
            if t == 256 and target >= 6:
                assert fixed[0] % six == 258316
            if loss or beta:
                events.append([t,beta,loss,exponent,confirmed,*payload,*fixed])
            state = stream(state,beta,fixed,target)
            source.advance(beta, loss)
            exponent += beta
            spent += loss
    with (folder/f"poles-{target}.csv").open("w") as f:
        w=csv.writer(f)
        w.writerow(["input_step","scale_bump","width_loss","input_scale_exponent",
                    "known_low_digits","correction_0","correction_1","g0_minus_g2","g1_minus_g2"])
        w.writerows(events)
    return dict(target=target,horizon=horizon,refills=source.refills,snapshots=snapshots,
                max_local_loss=max(row[2] for row in events),
                scale_bumps=sum(row[1]>0 for row in events),
                states_sha256=hashlib.sha256(states_path.read_bytes()).hexdigest())


if __name__ == "__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--width",type=int,default=6)
    ap.add_argument("--horizon",type=int,default=1024)
    ap.add_argument("--out",type=Path,default=Path("results"))
    args=ap.parse_args()
    if args.width<1 or args.horizon<8:
        ap.error("need a positive width and at least eight steps")
    args.out.mkdir(parents=True,exist_ok=True)
    result=run(args.width,args.horizon,args.out)
    data=json.dumps(result,indent=2)
    (args.out/f"run-{args.width}.json").write_text(data+"\n")
    print(data)
