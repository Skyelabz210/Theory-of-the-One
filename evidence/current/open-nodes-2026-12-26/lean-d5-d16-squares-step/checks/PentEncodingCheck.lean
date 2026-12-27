import LaneLock

/-!
Evaluation check (Lean's interpreter, not a kernel proof): the truncated pentagonal series
`Op (pentTerms N) one` and the finite Euler product `mulProduct 1 1 N (-1) one` have the same
coefficients at every address `d ≤ N`. This guards the signs and exponents written in
`LaneLock.pentTerms`; it is not Euler's pentagonal number theorem.
-/

open KElimination.LaneLock KElimination.FifthOrderSeries

#eval (List.range 17).map (fun d => (mulProduct 1 1 16 (-1 : Int) one d, Op (pentTerms 16) one d))

#eval (List.range 17).all (fun d => mulProduct 1 1 16 (-1 : Int) one d == Op (pentTerms 16) one d)

#eval (List.range 11).all (fun d => mulProduct 1 1 10 (-1 : Int) one d == Op (pentTerms 10) one d)
