---
name: cram-fluid-prime-power
description: Analyze CRAM fluid receipts, replay exact prime-power experiments, certify pressure contrasts from an initial source or a finite field packet, and write proofs with reproducible evidence. Use for the balanced three-plane D1Q3 pulse, p-adic pressure reads, denominator budgets, Safe Basis tray digits, and rational predecessor tests.
---

# CRAM fluid prime-power proofs

Start by naming the physical observation and its producer. For example, “five base-11 digits of the scaled pressure on plane 0 minus plane 2 after 1,000 steps, on a given family of balanced initial densities.” Record the prime, time, ordered planes, scale, output width, source prefix, and whether the request covers one endpoint or every earlier state.

## Work from the supplied evidence

1. Hash new receipts and archives with the inventory command below. Compare byte-identical files, exact script versions, fixtures and recorded negative controls. Read unfamiliar scripts before running them. Use the user's newest evidence to decide which claims require a new run.
2. Match each claim to its assumptions and verifier. The bundled fixture uses background 10,000, three periodic planes, reference density deviations \((1,-1,0)\) and zero initial momentum. The certificate engine varies the prime, horizon, source prefix, target precision and ordered planes on this model. Use [the proof guide](references/proof-guide.md) to derive the required equations when the physical model changes.
3. Reproduce a reference output and a failure. An announced unit digit must survive a wider run. Include a one-digit-short refusal when reporting a minimum. For an information bound, exhibit equal available source readings that produce different target readings and prove the decoder covers every admitted lift.
4. Choose the smallest experiment that decides the open claim. Run the actual source-bound producer for a forward cost. Use the affine certificate for a conditional source-information result. A refusal in the nonlinear remainder can persist at higher setup precision. Check a second finite difference or refine the source neighborhood before proposing an affine law.
5. Deliver the equation, domain, result, proof, controls, resource account and replay command. Identify what has a finite certificate, an induction, an exact witness or a measured benchmark. [Evidence and writing guide](references/evidence.md)

## Run the skill

To use this skill in another Codex project, place the extracted directory under `.agents/skills/` and invoke `$cram-fluid-prime-power`. Run these commands from the skill directory with Python 3.10 or newer. Install the pinned dependency in the chosen Python environment. The inventory command and the earlier carrier replay use the standard library.

~~~sh
python3 -m pip install -r requirements.txt
python3 -B scripts/fluid.py inventory file1.txt file2.zip
python3 -B scripts/controls.py
python3 -B scripts/fluid.py replay --supplied
~~~

The seven-group replay covers the guard control, finite charts, strict budgets, forward benchmarks, local source digit, first budget increases and integer boundary. The optional flag also runs the original F–K mains. For the earlier step-17 history, ternary pulse sample and step-9 factor census, run `python3 -B scripts/earlier/verify.py`.

### Certify a new target

~~~sh
python3 -B scripts/fluid.py certify --prime 7 --steps 1 --prefix 3 --digits 4 --width 12 --planes 1 2 > local.json
python3 -B scripts/fluid.py check local.json
python3 -B scripts/fluid.py proof local.json > local-proof.md
python3 -B scripts/fluid.py read --certificate local.json --densities 344 -1 --known-digits 5
python3 -B scripts/fluid.py forward --prime 7 --steps 1 --digits 4 --width 12 --planes 1 2 --densities 344 -1
~~~

Both reads give 1,541 modulo 2,401. The source belongs to \(d=(1,-1,0)+7^3(u,v,-u-v)\) with \(u=1,v=0\). The certificate exposes the combined class \(28u+27v\bmod49\). Requesting five output digits on the same ball triggers a refusal. The quick controls give a nonzero second difference at that precision.

### Apply the step-1,000 certificate

~~~sh
python3 -B scripts/fluid.py read --densities 1 -1 --known-digits 118
python3 -B scripts/fluid.py read --export 9
python3 -B scripts/fluid.py check assets/prime11-step1000.json
python3 -B scripts/fluid.py forward --prime 11 --steps 1000 --width 240 --scheme split
~~~

The first and fourth calls give 97,431. The class 9 gives 68,149. The built-in certificate covers exactly the declared pulse neighborhood and zero initial momentum. For an imported certificate, run `check` once to derive its metadata, slopes, guards and counters again. Subsequent reads use the cached formula. A supplied class assumes the class was obtained from the two authenticated initial densities at the stated width.

### Read one pressure pair at a chart boundary

At the collision into output 2,063 the joint chart refuses. Its six-digit input fields at step 2,062 still determine seven digits of the plane-1 minus plane-2 pressure. The field order here is `d0 J0 d1 J1 d2 J2`, scaled by the incoming exponent. This command uses only Python's standard library.

~~~sh
python3 -B scripts/fluid.py packet --prime 11 --scale 502 --field-digits 6 \
  --digits 7 --planes 1 2 --fields 797412 649845 812635 1522068 161514 1371209
~~~

The result is 12,816,936 modulo 11⁷ with a one-power scale increase. On the same input, requesting six digits with `--planes 0 2` refuses on plane 0. Requesting five succeeds. Use a common source, input time and scale for the six readings. The decoder gives a sufficient unit-precision test for a selected pair. If it refuses, vary the admitted enclosure directions to establish whether another decoder could recover the digit. For this fixture the maximum widths are exactly 5 and 7, or 143 and 145 on the wider chart. [Two-profile receipt](assets/prime11-step2063.json)

In a checkout of Theory of the One, run `python3 -B replay_packet.py` in the repository's prime-observables directory to regenerate the polynomial comparison and all eleven witnesses in each profile. From the same directory, `python3 -B replay_sweeps.py --jobs 4` regenerates the multi-prime records. A trace labelled output `t+1` records pressures read on input `t`. [Repository replay directory](../../../evidence/current/cram-research-cycle/prime-observables/README.md)

### Write the proof

The `proof` command recomputes a certificate and writes a Markdown theorem, its all-lifts proof, an explicit sharpness witness where the target varies, the setup cost and a reproduction command. For a comprehensive paper, use the [worked white paper](references/white-paper.pdf) and its [editable LaTeX source](references/white-paper.tex). Replace the case-specific results with the new proof and controls. Check every table against the new receipts and keep the quantifiers attached to each theorem.

### Interpret the output

- `certify` accepts primes at least 5 because its physical streaming uses unit divisors 2 and 6. `forward` accepts odd primes. The dyadic and ternary all-time proofs are included in the named replay.
- The prefix \(k\) describes the input family. Setup width pays for deriving the certificate. The returned `extra_digits` counts base-\(p\) digits in one combined source class. An ordinary coordinate read needs \(k+\text{extra_digits}\) known digits to check membership and decode.
- Density inputs accept integers or exact fractions with unit denominators. They have zero initial momentum and a third deviation fixed by balance. For truncated input pass `--known-digits` to declare its precision. A precision guard returns exit code 2 and a reason on standard error. Save a newly generated JSON certificate only after the command succeeds.
- The producer and affine certificate use integer multiplication, compatible subtraction and exact cancellation. The independent physical checks may invert units. Record setup and acquisition costs separately from online export width.
