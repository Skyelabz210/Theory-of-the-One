import OriginalCoefficientAudit

open KElimination.OriginalCoefficientAudit

def main : IO Unit := do
  for (name, series) in rows do
    for d in List.range 42 do
      IO.println s!"C,{name},{d},{(coefficient series d : Int)}"
    for n in List.range 11 do
      let degree := leading series n
      let before := if degree = 0 then 0 else (summand series n (degree-1) : Int)
      IO.println s!"S,{name},{n},{degree},{before},{(summand series n degree : Int)}"
