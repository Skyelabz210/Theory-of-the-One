import checks.Order34Readout

/-! Line protocol for the local reference reader. Raw integers on standard input are
already admitted at a common observation event by the caller. No source integer is accepted. -/
open KElimination.Order34Readout

private def answer (fields : List Int) : Except String (List Int) := do
  let r :: s :: extra := fields | throw "expected shell and sister 60061"
  unless 0 ≤ r && r < 30030 && 0 ≤ s && s < 60061 do throw "noncanonical reading"
  let phases := [q17 r s, phase34 r s, phase10 r]
  match extra with
  | [] => return phases
  | [s4] =>
    unless 0 ≤ s4 && s4 < 4 && s4 % 2 == r % 2 do throw "incompatible sister 4"
    return phases ++ mixed r s s4
  | _ => throw "expected at most one additional mod-4 reading"

def main : IO Unit := do
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let some fields := (line.trimAscii.toString.splitOn " ").mapM String.toInt?
      | throw (IO.userError "expected decimal integers")
    match answer fields with
    | .ok output => IO.println (toString output)
    | .error message => throw (IO.userError message)
