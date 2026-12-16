import Stirling
open KElimination.Stirling
-- Each line evaluates the named objects on small inputs; all four columns must agree.
#eval (List.range 8).map fun r => (S (r + 4) 4, h r 4, hp r 4, sel r 4)
#eval (List.range 8).map fun n => ((fact 3 : Int) * (S n 3 : Int), D n 3)
#eval selections 3 3
#eval (List.range 6).map fun r => (hMod 13 r 6, S (r + 6) 6 % 13)
