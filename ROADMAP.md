# Roadmap / Hoja de ruta

## Now — offline 0.3
- Single nonempty typed decision, exact local validation.
- Inert mock preview; no real provider or tools.
- Independent STOP, cancellation token, bounded inputs.
- Contract tests, reproducible synthetic examples.

## Next — semantic gate (not implemented)
- Choose a provider only with explicit user approval.
- Freeze a protocol before evaluating a new independent blind set.
- Target >=90% exact intent + operation + arguments, 100% independent
  STOP safety, zero valid action proposals in no-action cases.
- Record model identity uncertainty and latency honestly.
- Fix safety failures before adapting any execution path.

## Later — verified effects (not started)
- Separate observation, step planning, authorization and postcondition checks.
- Start in owned, isolated disposable fixtures; no private applications.
- Require explicit scoped consent and independent verification per action.
- Add no external communication, deletion or arbitrary shell capability.

No release dates promised. A model response is never evidence of action.

## Good first issues / Primeras contribuciones sugeridas
These are proposals, not open issues yet; choose one small offline change.

1. **Instruction corrections:** design synthetic tests for a literal corrected
   mid-sentence; keep expected text exact and avoid phrase lookup.
2. **Refusal and no-action:** propose negative cases and invariants that stop
   a structurally valid but unsupported proposal from becoming authorized.
3. **Semantic evaluation:** design blind test metadata and exact-match scoring
   with separate format, meaning, false positives and STOP metrics.
4. **Local performance / future voice:** measure validation overhead and
   cancellation races; specify a mock final-transcript contract that preserves
   literal text. No mic capture or external service in this release.
