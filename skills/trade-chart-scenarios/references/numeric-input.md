# Numeric input and reproducible analysis

Run from the skill folder using Python 3.10 or later and its standard library.

```sh
python -B scripts/analyze.py assets/example-input.json --compact
python -B scripts/analyze.py assets/analysis-watch-synthetic-input.json
python -B scripts/analyze.py assets/pivot-example-input.json --references
```

The [small input](../assets/example-input.json) illustrates geometry. Its short lookback is a fixture choice. The [complete synthetic input](../assets/analysis-watch-synthetic-input.json) shows all three timeframes, evidence, an assessment and a target request. Use a file or `-` for stdin. Run `--compact` and `--references` separately. The compact view retains the observed values and criteria under `assessment.checks`. A row in `failed_conditions` names a test that failed. Maximum input is 8 MiB, 10,000 bars per series and 2,000 combined levels. Reject an oversized inventory explicitly. Removing obstacles to fit the limit changes the path.

## Wire format

Use UTF-8 JSON with `schema_version` equal to 1, an offset-aware `as_of` and `series`. Use decimal strings for prices and units, integers for counts and JSON booleans. Reject duplicate keys, unknown fields, invalid OHLC, nonpositive units and values off the stated price grid.

- Series identity requires `symbol`, `market` (forex or crypto), `feed_id`, `price_basis`, `timeframe`, `chart_type` equal to `standard_ohlc`, `tick_size`, `session_definition`, `source_timezone` and `bars`. Optional fields include `atr_period`, `pip_size`, `availability_basis`, `price_grid_basis` and `declared_session_gaps`.
- Each ordered bar needs a unique `id`, `open_time`, `close_time`, `available_at`, `is_closed` and four prices. Use actual receipt time when available. `simulated_bar_close` is an archive assumption. An unavailable middle bar blocks the tail. Declare a session gap only for a documented scheduled closure using `from_close`, `to_open`, `reason` and `source_ref`.
- Optional fields at the root are `levels`, `level_analysis`, `pivot_review`, `assessment`, `structure_analysis` and `target_hierarchy`. Follow the examples verbatim for field names and profile IDs. Instrument and cost metadata belong in the [research interface](market-research.md).

## Measurement

TR requires a previous close. Skip the first bar, seed ATR from the first N valid TRs, then use ((N minus 1) times previous ATR plus current TR) divided by N. Measure the candle against the prior ATR. Fixed periods are H1 24, H4 30, D1 30, W1 54 and MN1 12. Other supported intervals need an explicit period. Record the seed start, history and data hash. An unavailable or zero baseline cannot support a volatility ratio.

A flat bar with positive ATR has ratio zero. For positive ranges the strict classes are short below 0.8, standard from 0.8 through 1.2, long above 1.2 through 2.5 and very long above 2.5. Retain the raw ratio. The comparison tolerance is 1e-9 around named boundaries. A standard candle with a body or one wick occupying at least 80% is a geometric candidate. Verify roles and exceptions separately.

Read [rule definitions](rule-contract.v1.json) and [acceptance examples](contract-cases.json) for boundary cases. The compact view contains an SHA-256 digest of sorted compact UTF-8 JSON for the full result, with Unicode preserved. Use `DECISIONS.digest(result)` on the parsed object. Keep the original input and regenerate with identical flags except `--compact`. Omitted data cannot be recovered from a digest alone.
