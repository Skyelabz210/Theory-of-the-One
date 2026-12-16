import RootPacketAudit

open KElimination KElimination.OriginalCoefficientAudit KElimination.RootPacketAudit

def main : IO Unit := do
  let period34 := 30030 * CoupledAnchors.resolution 30030 [60061]
  let period68 := 30030 * CoupledAnchors.resolution 30030 extendedAnchors
  let smallPeriod := 6 * CoupledAnchors.resolution 6 [4, 4]
  for (name, s) in rows do
    for period in [smallPeriod, 34, 68, period34, period68] do
      let indices := if period ≤ 68 then List.range period else List.range 42 ++ [period-1]
      for r in indices do
        IO.println s!"{name},{period},{r},{(namedPacket s (2 : Int) 42 period r)}"
