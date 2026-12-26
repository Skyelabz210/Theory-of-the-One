import SafeBasisCRT
import ResidueReadout
import ResidueParameters
import SafeBasisPhase
import WindingEngine
import Lean.Util.CollectAxioms
import Lean.Elab.Command

open Lean Elab Command KElimination.WindingEngine

#check star_inverse
#check star_winding
#check transduction_lane_iff
#check transduction_signature_iff
#check transduction_from_sister
#check scaled_sister_resolution
#check selected_target_accessible
#check phase_lock_updates_iff

/- Inspect transitive dependencies of every declaration in the ten local
modules. The individual module audits also expose types for selected results. -/
run_cmd do
  let env ← getEnv
  let allowed := #[``propext, ``Classical.choice, ``Quot.sound]
  for mod in #[`WindingEngine, `SafeBasisCRT, `ResidueTopology, `ResidueCharacters,
      `ResidueParameters, `ResidueReadout, `SisterSchedule, `ScheduleTower,
      `ScheduleCharacters, `SafeBasisPhase] do
    let some idx := env.getModuleIdx? mod | throwError "missing module {mod}"
    let decls := env.header.moduleData[idx]!.constants
    let mut proofs := 0
    for decl in decls do
      let axioms ← collectAxioms decl.name
      if decl.isUnsafe || decl.isPartial || axioms.any (!allowed.contains ·) then
        throwError "unverified declaration {decl.name}, axioms {axioms}"
      if let .thmInfo _ := decl then
        proofs := proofs + 1
    if proofs == 0 then throwError "empty proof inventory for {mod}"
    logInfo m!"PASS {mod}: {proofs} theorems, {decls.size} kernel declarations"
