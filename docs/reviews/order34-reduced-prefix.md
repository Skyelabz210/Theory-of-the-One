# Shorter authentic prefixes for the order-34 endpoint

For tolerance 1, the translated endpoint for Ramanujan’s third-order $f$ can use the 146 coefficients in degrees 0 through 145. Its certified radius is 0.981000000006. A second cutoff uses 1,618 readings and retains the published radius of 0.800000000006. Both require authentic coefficient readings, an order-10 packet stabilized at five terms, an order-34 comparison stabilized at 17 terms and the same-source CRAM phase. The Rust replay uses the trusted local plaintext producer. [Baseline theorem and producer contract](order34-white-paper.md)

| Inclusive last degree | Coefficient readings | Online Gaussian moments | Modular coefficient updates | Certified radius |
|---:|---:|---:|---:|---:|
| 4,267 | 4,268 | 107 | 9,012,366 | 0.800000000006 |
| 1,617 | 1,618 | 66 | 1,286,266 | 0.800000000006 |
| 145 | 146 | 20 | 9,990 | 0.981000000006 |

## Why 146 readings suffice

Let $P_D$ be the recovered cusp period at degree $D$. For a fixed admissible source, the order-10 term cancels in the difference of the two translated endpoints, the order-34 rotation has norm one and the divisor has norm $\sqrt{12}$. Thus the endpoint distance between degrees 145 and 4,267 is exactly $|P_{4267}-P_{145}|/\sqrt{12}$ for **every** such source. The public Lean proof identifies $P_D$ with the mode sum through $M=\lfloor\sqrt{24D+1}\rfloor$ and bounds the degree-4,267 endpoint error by $4/5$. [Mode identity and baseline bound](../../adapters/MockThetaAnalytic/checks/Order34Kernel.lean) · [Signed native endpoint](../../adapters/MockThetaAnalytic/checks/Order34Native.lean)

The two last mode indices are 59 and 320. The independent transfer calculation sums the 87 nonzero Gaussian moments in slots 60 through 320 with weights $2m\,\mathrm{sign}_6(m)$. At 256-bit precision, Arb encloses the normalized norm at 0.18030729406337863342… and verifies the strict rational ceiling $181/1000$. The same ball rules out $180/1000$ as a transfer allowance. The triangle inequality gives a truncation error below $4/5+181/1000=981/1000$. Three rounding allowances of $2/10^{12}$ give the stated radius. This finite calculation is needed once per certificate. Each online estimate recovers its own 20 weights from the short prefix. The degree-145 certificate combines the existing Lean theorem with an external interval calculation. [Transfer replay and enclosure](../../evidence/current/order34/finite-transfer-145.json) · [Native receipt](../../evidence/current/order34/producer-to-consumer-145.json)

## How 1,618 readings retain the earlier radius

At degree 1,617, $M=197$. Put $a=\pi/12$, $d=5/408$ and $q_m=\mathrm{sign}_6(m)e^{-2\pi i m^2/576}$. Since $q_{m+144}=-q_m$, a complete block of 288 sums to zero. Directed rounding checks every prefix of the block beginning at 198 against $B=36/5$. Abel summation for the constant part of the cusp kernel and the published derivative estimate for its remainder bound the normalized tail by

$$
\frac{2B}{a\sqrt d\,(M+1)\sqrt{12}}
+\frac{1}{2a^2 d\sqrt d\,M^2\sqrt{12}}.
$$

Arb gives upper bounds of 0.724408 and 0.039999, respectively. Their sum fits the original $4/5$ truncation budget. As a control, degree 1,616 omits slot 197. The first 57 phases from that slot exceed $36/5$ in norm. This rejects that particular prefix bound. The minimum degree attaining either radius remains open. [Tail and adjacent-cutoff check](../../adapters/MockThetaAnalytic/check_order34_tail.py) · [Native receipt](../../evidence/current/order34/producer-to-consumer-1617.json)

The Lean theorem `MockThetaAnalytic.Order34Native.translated_tail_1617` bounds the exact truncation error by $4/5$ for every signed source satisfying `SameSource`, for $N_{34}\ge17$ and $N_{10}\ge5$. The proof first controls every complex phase prefix using exact 288-slot cancellation and an integer grid for the root coordinates. It then applies finite Abel summation, bounds the kernel remainder and takes the published period limit. Arb supplies the three rounding enclosures for the executable centers. The audit lists the standard dependencies `propext`, `Classical.choice` and `Quot.sound`. [Phase bound](../../adapters/MockThetaAnalytic/checks/Order34SharpPrefix.lean) · [Analytic tail](../../adapters/MockThetaAnalytic/checks/Order34Kernel.lean) · [Signed native theorem](../../adapters/MockThetaAnalytic/checks/Order34Native.lean) · [Named Lean audit](../../evidence/current/order34/native-axioms.txt)

## Reproduce the arithmetic and execution cost

From the Theory repository root, set `producer` to the built `order34_phase` example from the pinned NINE65 revision. Use Python with python-flint 0.8.0 and mpmath 1.3.0. The default producer command still uses degree 4,267. [Build the pinned producer](order34-execution.md)

```bash
set -e
python adapters/MockThetaAnalytic/check_order34_tail.py --degree 145 > /tmp/order34-transfer.json
cmp /tmp/order34-transfer.json evidence/current/order34/finite-transfer-145.json
for d in 145 1617 4267; do
  suffix="-$d"
  if [ "$d" = 4267 ]; then suffix=""; fi
  time -p python adapters/MockThetaAnalytic/check_order34_nine65.py "$producer" --degree "$d" > "/tmp/order34-$d.json"
  cmp "/tmp/order34-$d.json" "evidence/current/order34/producer-to-consumer$suffix.json" || exit 1
done
python adapters/MockThetaAnalytic/check_order34_tail.py --degree 1617
(cd adapters/MockThetaAnalytic && time -p python -c 'from check_order34_tail import transfer_to_145; transfer_to_145()')
```

The table below gives medians of seven executions per case, alternating case order after one warm-up each. Each online run starts Python, generates the requested coefficient fixture, calls the pinned Rust executable for the signed trajectory $-1,0,30030$ and the missing-source control, encloses the three endpoints and checks them against independent terminating sums. The offline transfer timing includes starting Python and evaluating its 87 moments. These timings were taken with CPython 3.12.14 on a shared Intel Xeon Platinum 8573C runner during a separate build.

| Run | Wall seconds | User + system CPU seconds |
|---|---:|---:|
| Degree 4,267 | 2.377 | 1.649 |
| Degree 1,617 | 0.684 | 0.406 |
| Degree 145 | 0.317 | 0.233 |
| One-time degree-145 transfer | 0.188 | 0.145 |

The modular update column counts the subtraction-and-reduction operations in the two binomial divisions per factor. For each $n\le\lfloor\sqrt D\rfloor$ and $1\le j\le n$, the count increases by $2\max(0,D-n^2+1-j)$. The elapsed measurements also include the remaining coefficient operations, mode recovery and endpoint checks. [Coefficient generator](../../adapters/MockThetaAnalytic/check_shadow_reconstruction.py)
