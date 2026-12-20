"""Write a Markdown proof specialized to a recomputed local certificate."""


def render(record):
    params, ev, info = record["problem"], record["evidence"], record["decoder"]
    p, t, k = params["prime"], params["steps"], params["prefix"]
    m, left, right = params["digits"], params["left"], params["right"]
    c, slopes = ev["reference_contrast"], ev["slope_residues"]
    h, n = info["fixed_digits"], info["extra_digits"]
    weights = info["weights"]
    if n:
        unit_direction = "u" if weights[0] % p else "v"
        wx = weights[0] if unit_direction == "u" else weights[1]
        witness = (c + p**h*wx*p**(n-1)) % p**m
        sharpness = (
            f"The reduced weights are {weights[0]} and {weights[1]} modulo {p**n}. "
            f"The coefficient of {unit_direction} is a unit. Varying it attains all {p**n} "
            f"outputs. Setting {unit_direction} to {p**(n-1)} with the other parameter zero "
            f"gives {witness}, while the reference gives {c}. These inputs agree modulo "
            rf"\({p}^{{{k+n-1}}}\) in both independent initial densities. "
            f"A uniform source width of {k+n} digits is sufficient and sharp.")
    else:
        sharpness = (
            f"Both slopes vanish modulo {p**m}. Every member of the declared ball gives "
            f"{c}. No additional source digit is needed once membership is established.")

    return rf"""# A local pressure-contrast proof at prime {p}

## Statement

Take three periodic planes with background 10,000 and zero initial momentum. The initial density deviations are

$$d=(1,-1,0)+{p}^{{{k}}}(u,v,-u-v),\qquad u,v\in\mathbb{{Z}}_{{{p}}}.$$

Let \(g_i=J_i^2/[2(10000+d_i)]\). At step {t}, the physical exponent is {ev['a']} and the additional pressure exponent is {ev['beta']}. The ordered terminal observation is

$$ {p}^{{{ev['a']+ev['beta']}}}(g_{{{left}}}-g_{{{right}}})\equiv
{c}+{slopes[0]}u+{slopes[1]}v\pmod{{{p**m}}}. $$

## Proof

Propagate the reference and the two independent source columns. Write each scaled state difference as a linear combination of those columns plus an error of known minimum valuation. For scaled density and momentum \(R,j\), the exact error left after subtracting the differential of \(j^2/(2R)\) is

$$\frac{{(y-jx/R)^2}}{{2(R+x)}}$$

for density and momentum increments \(x,y\). A lower bound \(X\) on the order of \(x\) exceeds the order of \(R\) by at least {ev['minimum_density_order_margin']} on this path. The certificate checks the common pressure scale and preservation of a primitive unit at each positive physical exponent. For lower momentum bound \(Y\), old error order \(e\), density order \(r\), and momentum order \(s\), a valid pressure-error order is

$$\min\{{e+\beta+\min(s-r,2s-2r),\ \beta+2\min(Y,s-r+X)-r\}}.$$

Exact streaming carries the minimum of all three pressure bounds and the rescaled old error to the next state. This inductive computation ends with pressure-error orders at least {ev['pressure_remainder_orders']}. The two selected entries both reach {m}, so their errors vanish at the requested width. The computed reference and slope residues give the displayed congruence for every lift.

## Information and cost

{sharpness} The combined source class contains {n} base-{p} digits beyond the common prefix. The reference calculation uses {params['width']} working digits initially and retains {ev['certificate_final_read_width']} at the terminal read. It evaluates {ev['reference_pressures_evaluated']:,} reference and {ev['linearized_pressures_evaluated']:,} linearized pressures. Its compatible divisions read {ev['setup_quotient_digits']:,} quotient digits using {ev['setup_trial_subtractions']:,} trial subtractions.

## Reproduce

~~~sh
python3 -B scripts/fluid.py certify --prime {p} --steps {t} --prefix {k} --digits {m} --width {params['width']} --planes {left} {right} > target.json
python3 -B scripts/fluid.py check target.json
~~~

The statement and evidence above are bound to certificate SHA-256 `{record['sha256']}`.
"""
