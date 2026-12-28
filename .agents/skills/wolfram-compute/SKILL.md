---
name: wolfram-compute
description: >
  Route exact computation, symbolic math, proof checks and curated-data lookups to
  Wolfram through the hosted Wolfram Cloud MCP (Wolfram's "Option A": no local install,
  three tools WolframLanguageEvaluator, WolframAlpha, WolframContext). Use this skill
  whenever a result has to be computed rather than reasoned out: checking a proof step
  or identity, exact integer/rational arithmetic, p-adic valuations, harmonic numbers,
  q-series and mock theta coefficients, modular/residue arithmetic, solving or
  simplifying equations, series, limits, cellular automata or other ruliology runs,
  unit conversion, or real-world data. Also use it whenever the user mentions Wolfram,
  Mathematica, Wolfram Language, Wolfram|Alpha, or wants a result Stephen Wolfram could
  rerun, even if they don't name the tool. Prefer it over hand calculation for anything
  multistep.
---

# Wolfram compute (Option A: hosted Wolfram Cloud MCP)

Wolfram is a computational coprocessor: when an answer depends on math, data or a
result someone else must be able to rerun, compute it in Wolfram instead of reasoning
it out from memory. Language models drift on multistep arithmetic, symbolic algebra,
units and current data; Wolfram computes them exactly and the code is inspectable.

## Connection

Option A is the hosted service. Nothing to install.

- Server URL: `https://agenttools.wolfram.com/mcp`
- Tools it exposes: `WolframLanguageEvaluator`, `WolframAlpha`, `WolframContext`
  (in this environment they appear as `mcp__Wolfram__...`; they may be deferred,
  so load them with ToolSearch `select:mcp__Wolfram__WolframLanguageEvaluator,mcp__Wolfram__WolframContext,mcp__Wolfram__WolframAlpha`).
- If none of the three tools can be found, say so in one line and give the server URL
  above so the user can add it as a custom connector in their client; Wolfram's client
  setup notes are at `https://www.wolfram.com/artificial-intelligence/mcp-service/wolfram-mcp-cloud.md`.
  Then do the work in Python with exact integers/`fractions.Fraction` and say it was
  not run in Wolfram.

## Routing rule

1. **`WolframLanguageEvaluator` is the default for all computation.** Write Wolfram
   Language code and send it.
2. **`WolframContext`** first when unsure of a function name or syntax: describe the goal
   in plain sentences (it is semantic search, up to ~250 words), then write the code.
3. **`WolframAlpha`** only for direct factual lookups that need no code (a constant,
   a date, a country statistic).
4. Don't use Wolfram for opinions, writing, or where a rough answer is enough.

## Writing the code

- **The kernel is stateless.** Every call stands alone: put all definitions in the same
  call, joined with `;` or wrapped in `Module`/`With`. Return a list or an `Association`
  so several checks come back from one call.
- **Batch.** Run every intermediate check for a question in one call (or a few), not one
  step per turn. Return the final answer plus the checks that support it.
- **Natural language inside code** goes through `\[FreeformPrompt]["..."]` (e.g. to get an
  `Entity`, `Quantity` or `DateObject`).
- **Long runs**: pass `timeConstraint` (seconds) when a computation may exceed 60.
- **Assert, don't eyeball.** When verifying, end the code with explicit comparisons
  (`a === b`, `AllTrue[...]`, `Table[... == ..., {n, 1, 200}]`) so the output itself says
  True/False.

## Exactness rules for this user's research (QMNF / CRAM)

These are the user's own stated axioms; keep them in every Wolfram call that touches
their work.

- **A1, exact only.** No floating point. Don't use `N[...]`, decimal literals like `0.5`,
  `$MachinePrecision` reals, or `NSolve`/`NIntegrate` unless the user explicitly asks for
  a numerical approximation. Use integers, `Rational`, exact algebraic numbers, `Mod`,
  `PowerMod`, `IntegerExponent`, `Numerator`/`Denominator`. If a function only returns
  reals, say so instead of quietly approximating.
- **A2, no Garner or mixed-radix in CRAM residue space.** Inside residue-space work don't
  call `ChineseRemainder`, mixed-radix digit expansions or any Garner-style rebuild.
  Reading the integer on the number line is fine; the system is CRAM (not RNS/RRNS) and
  K is derived where it is read (K-Elimination plus a modular subtraction), not carried.
- **Safe Basis** `{2, 3, 5, 7, 11, 13}` stays whole in any design or test; 17 and 19 may
  ride on top. Never drop or swap one of the six.
- No sequential stepping where the user's harness is lanewise: compute lanes with
  listable operations (`Mod[x, {2,3,5,7,11,13}]`, `Map`, `Table`) rather than a loop that
  walks one lane after another.

When the request is general (not their research), the A1/A2 rules still make good
defaults for proof checks, but ordinary numeric work may use `N` if asked.

## Reporting

- Show the exact output Wolfram returned, verbatim, in a code block, along with the code
  that produced it, so the result can be rerun. If the tool returns a formatted markdown
  link, include it.
- Then state in a sentence what the output establishes and at what scope (which n,
  which range, which primes). A finite check is a finite check: say "holds for n ≤ 2000",
  not "proved", unless Wolfram returned a symbolic identity (`FullSimplify[...] === True`
  or `Reduce` over all n).
- If a call fails or returns `$Failed`/unevaluated: rephrase more literally, split the
  computation into smaller pieces, check syntax with `WolframContext`, then retry. Report
  what was tried if it still fails.

## Examples

**Proof-step check (exact):**
```wolfram
Table[{n, IntegerExponent[Denominator[HarmonicNumber[n]], 2] == Floor[Log2[n]]}, {n, 2, 64}] // AllTrue[#, Last] &
```

**Residue lanes on the Safe Basis, no reconstruction:**
```wolfram
With[{basis = {2, 3, 5, 7, 11, 13}, x = 2^100}, <|"lanes" -> Mod[x, basis], "M" -> Times @@ basis|>]
```

**Syntax lookup first:** `WolframContext` with "I need the coefficients of a q-series
up to q^500 as exact integers, like Ramanujan's third-order mock theta f(q)". It points to
`QPochhammer` and `ResourceFunction["MockTheta"]`; then evaluate exactly:
```wolfram
CoefficientList[Normal@Series[Sum[q^(n^2)/QPochhammer[-q, q, n]^2, {n, 0, 5}], {q, 0, 20}], q]
```
(returns `{1, 1, -2, 3, -3, 3, -5, 7, -6, 6, -10, ...}`; the sum must run to n with
n² above the cutoff, so raise the bound with the order).

Use lowercase names for local symbols: the service flags names like `N0` as undefined
globals and prints a harmless warning.

**Fact lookup:** `WolframAlpha` with "distance from Earth to Mars today".
