# Market structure across timeframes

Use the ordered ladder MN1, W1, D1, H4, H1, M15, M5, M1. Pick three adjacent rungs. For H1 structure use M15 pattern and M5 trigger. Missing rungs remain missing. Never round M16, H16 or M4 into this profile. Weekly and monthly intervals need session and calendar definitions.

Read [structure input](../assets/structure-example-input.json) and [the structure contract](structure-mtf-contract.v1.json). Set the structure timeframe, left and right confirmation windows, maximum pivot age, per-role close lag budgets and alignment source. These choices are engineering assumptions. Each series shares the same quote identity. An unavailable trigger or a misaligned higher-timeframe aggregation prevents a clear conclusion.

A strict swing needs both neighboring windows. Distinguish the extreme's occurrence time from the first close that makes it observable. Evaluate alternating highs and lows and identify the preceding opposite swing driving the latest trend extreme. A newer counter-swing becomes protected only after a qualifying extension. Inspect range candidates, ties, dual extrema, stale pivots and unresolved order before naming a trend.

An opposing lower-timeframe move can be a pullback. A close through the higher-timeframe protected swing ends the old interpretation. Require a separate opposite sequence before calling a reversal. Report structure, pattern and trigger direction separately. Their alignment can coexist with a blocked target.

Use only the closed prefix available by the trigger decision. Inspect the origin clock separately. Do not shift a late higher-timeframe close backward. The engine compares OHLC for complete overlapping intervals and retains incomplete coverage. A freshness budget does not certify price accuracy.
