"""Finite shadow period enclosure. Requires python-flint==0.8.0 and mpmath==1.3.0."""
from flint import acb, arb, ctx
from check_shadow_period import INPUT_DEGREE, recovered_modes, require

ctx.prec = 256
i = acb(0, 1)
pi = arb.pi()


def phase(num, den):
    return (2 * i * pi * (num % den) / den).exp()


def period_from_weights(weights):
    distance = arb(5) / 408
    # c = -distance. Along t > 0 the principal root approaches +i sqrt(distance).
    endpoint_root = i * distance.sqrt()
    total = acb(0)
    for m, coefficient in weights.items():
        rate = pi * m**2 / 12
        root = (1 - i) * (rate / 2).sqrt()  # principal sqrt(-i rate)
        moment = (pi.sqrt() / root * (i * rate * distance).exp()
                  * (root * endpoint_root).erfc())
        total += coefficient * phase(-m*m, 576) * moment
    return total, len(weights)


def finite_period(degree=INPUT_DEGREE):
    # Generate the authentic fixture only through the requested inclusive degree.
    return period_from_weights(recovered_modes((degree,))[degree])


def terminating(b):
    # FKTY strange sum at -1/b. The factor with index b/2 vanishes exactly.
    product = acb(1)
    total = acb(0)
    for n in range(b // 2):
        total += (-1)**(n+1) * product
        product *= 1 + phase(-n-1, b)
    return -4 * (1+i) * arb(6).sqrt() * phase(-1, 24*b) * total


def certify_disk(value, re, im):
    # Arb encloses the exact decimal center conversion and the Euclidean norm.
    center = acb(arb(re), arb(im))
    require(abs(value - center) < arb(1)/10**14, "decimal disk failed")
    print(f"center ({re}, {im}), absolute radius 1e-14")


if __name__ == "__main__":
    require(INPUT_DEGREE == 4267, "unexpected degree")
    finite, count = finite_period()
    defect = terminating(34) - (arb(17)/5).sqrt()*terminating(10)
    print(f"{count} retained modes")
    certify_disk(finite, "-1.614746872691875", "-2.023655325449928")
    certify_disk(defect, "-2.511339573271210", "-2.938708096882487")
    gap = abs(finite - defect)
    allowance = 4*144 / ((pi/12)*320*(arb(5)/408).sqrt())
    require(gap < allowance, "period comparison failed")
    print("absolute discrepancy", gap)
    print("analytic truncation allowance", allowance)
