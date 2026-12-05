import Lean
import ShadowConvergence
import ShadowOperator
import ShadowProjection
import ShadowMode
import QuantumRadialLimit
import QuantumStrange
import ShadowGaussian
import ShadowBounds
import ShadowInfinite
import MockHolomorphic
import ShadowSectors
import MockCompletion
import BoundaryObservation34
import BoundaryValues34
import FKTYTheta
import QuantumTransport34
import Order34Source
import GaussianPairIntegrable
import FKTYCuspModes
import FKTYPeriodRegularity
import CoefficientEvaluation
import FifthSeventhHolomorphic
import FKTYCuspMoments
import ThirdOrderRows
import ThirdOrderTaylor
import PeriodicSmoothing
import EichlerProfile
import EichlerCuspLimit
import EichlerBoundaryValues
import FKTYThetaTransform
import EichlerPrimitive
import EichlerHorizontal
import EichlerTransportPath
import EichlerEndpointFTC
import EichlerPathLimits
import EichlerBridge
import Order34QuantumPackets
import FORRadialProducts
import FORCyclotomicBlock
import FORPhiRadial
import FineRank
import FORGaussFinite
import FORRadialIdentity
import FORPhiProduct
import FORRankProduct
import FORGaussLimit
import FOROrder34
import ShadowReadings
import ShadowParity
import FranklinRows
import ShadowPentagonal
import ShadowHecke
import ShadowReconstruction
import ShadowPeriod
import GaussianEndpoint
import ShadowEndpoint
import ShadowEndpointValue24
import FORPsiRadial
import FOROrder24
import FORWatsonTerms
import FKTYReflection
import FORFiniteTransform
import FORWatsonBoundary
import FORWatsonQuotient
import FOREvenRoot
import FORWatsonCongruence
import FORWatsonMultiplicity

open Lean Elab Command

-- Collect the transitive axiom union using one visited set for the whole library.
-- The named audit separately checks individual axiom sets for the focal declarations.
run_cmd do
  let env ← getEnv
  let allowed := #[``propext, ``Classical.choice, ``Quot.sound]
  let modules := #[`ShadowConvergence, `ShadowOperator, `ShadowProjection, `ShadowMode,
      `QuantumRadialLimit, `QuantumStrange, `ShadowGaussian, `ShadowBounds, `ShadowInfinite,
      `MockHolomorphic, `ShadowSectors, `MockCompletion, `BoundaryObservation34,
      `BoundaryValues34, `FKTYTheta, `QuantumTransport34, `Order34Source,
      `GaussianPairIntegrable, `FKTYCuspModes, `FKTYPeriodRegularity,
      `CoefficientEvaluation, `FifthSeventhHolomorphic, `FKTYCuspMoments,
      `ThirdOrderRows, `ThirdOrderTaylor,
      `PeriodicSmoothing, `EichlerProfile, `EichlerCuspLimit, `EichlerBoundaryValues,
      `FKTYThetaTransform, `EichlerPrimitive, `EichlerHorizontal, `EichlerTransportPath,
      `EichlerEndpointFTC, `EichlerPathLimits, `EichlerBridge, `Order34QuantumPackets,
      `FORRadialProducts, `FORCyclotomicBlock, `FORPhiRadial, `FineRank, `FORGaussFinite,
      `FORRadialIdentity, `FORPhiProduct, `FORRankProduct, `FORGaussLimit, `FOROrder34,
      `ShadowReadings, `ShadowParity, `FranklinRows, `ShadowPentagonal, `ShadowHecke,
      `ShadowReconstruction, `ShadowPeriod, `GaussianEndpoint, `ShadowEndpoint,
      `ShadowEndpointValue24, `FORPsiRadial, `FOROrder24, `FORWatsonTerms, `FKTYReflection,
      `FORFiniteTransform, `FORWatsonBoundary, `FORWatsonQuotient, `FOREvenRoot, `FORWatsonCongruence,
      `FORWatsonMultiplicity]

  let mut state : CollectAxioms.State := {}
  let mut total := 0
  let mut theorems := 0
  for mod in modules do
    let some idx := env.getModuleIdx? mod | throwError "missing module {mod}"
    let decls := env.header.moduleData[idx]!.constants
    for decl in decls do
      if decl.isUnsafe || decl.isPartial then throwError "unchecked declaration {decl.name}"
      let (_, after) := ((CollectAxioms.collect decl.name).run env).run state
      state := after
      if let .thmInfo _ := decl then theorems := theorems + 1
    total := total + decls.size
  if state.axioms.any (!allowed.contains ·) then
    throwError "unexpected axioms {state.axioms}"
  logInfo m!"PASS union: {modules.size} modules, {total} declarations, {theorems} theorems, {state.axioms}"
