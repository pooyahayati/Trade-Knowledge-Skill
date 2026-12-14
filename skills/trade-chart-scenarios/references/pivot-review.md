# Reference candles, incoming legs and pivots

Use the [ordinary pivot input](../assets/pivot-example-input.json) and [pivot contract](pivot-review-contract.v1.json). Set `pivot_review.profile` to `source_linked_pivots_v1` with `level_analysis.profile` equal to `levels_targets_v1`. Every explicit pivot needs a level ID, evidence profile, timestamped context source and its own timeframe history. Keep auxiliary MACD phase and Fibonacci evidence separate.

## Review raw bars

Run `python -B scripts/analyze.py INPUT.json --references`. Read `reference_review.frames`. For each frame the scanner compares the uninterrupted directional run with the last strict opposite swing already confirmed at the master candle. The second method defaults to two neighbors on each side unless the structure request specifies its own windows. The methods are hypotheses and can share one origin.

For a proposed resistance, look for an upward approach and the first subsequent close below the master low. For support, reverse both tests. Equality and a wick-only passage fail strict cover. A late cover can still establish a historical level. Report the first cover close, availability of its entire prefix and the extreme from the selected start through that cover. A later candle cannot move a completed event.

- The three-standard-candle route counts directional standard bodies. Intervening bars require evidence. The measurement starts at the first qualifying standard candle.
- The alternative displacement route measures from the proposed start open to the master extreme using the master's prior ATR. The screening threshold is 3 ATR. The explicit evidence route can specify a different ATR bar and flags custom thresholds for review.
- Both routes use closed available bars. Inspect `counter_bar_ids`, newer reference candidates, split shadows, ties and intervening exceptions. A changed origin or extreme creates a different hypothesis and zone. Candidate IDs bind the feed, geometry, origin and evidence.
- A zero-width wick needs review. Pending cover has no confirmed zone. The scanner returns an explicit incomplete review when a span exceeds 500 intervals or the combined frame inventory exceeds 2,000 suggestions. Do not drop a nearby obstacle to fit a limit.

Use the scanner to propose candidates and flag potentially missing obstacles. To evaluate one, establish its actual timeframe, first availability and independent context. Supply an explicit level, master, extreme, selected leg and evidence, then rerun the analyzer with the **complete known inventory**. Neither suggestions nor exception screens auto-populate a decision or journal.

## Resolve counter-bars

The `three_standard_bars` route uses ordered unique `bar_ids`. The `atr_displacement` route uses `start_bar_id`, `end_bar_id`, `atr_bar_id` and `threshold_atr`. A later review can supply `wave_review.noise` entries with bar ID, classification, source reference and availability. A `no_pivot` assertion cannot hide a valid opposing close. A `settlement_bypassed` assertion needs a later in-leg closed bypass and its ID. Never invent these labels. Review [exception families](exception-review.md) and [source conflicts](source-resolution.md).
