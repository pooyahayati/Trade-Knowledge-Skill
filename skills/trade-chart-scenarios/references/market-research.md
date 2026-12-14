# Instrument, feed and timing checks

Scope every comparison to a symbol, venue, contract type, settlement currency, session, timeframe, price basis, data and order grids, validity dates and source. [OANDA's candlestick definitions](https://developer.oanda.com/rest-live-v20/instrument-df/) distinguish quote components. [Binance public data](https://github.com/binance/binance-public-data#klines) describes exchange kline fields. Normalize timestamps and quote semantics before comparing prices.

## Compare two sources

```sh
python -B scripts/compare_feeds.py FIRST.json SECOND.json --as-of 2026-10-30T00:00:00Z
```

Use a raw `series` object per file. Match closed intervals with the same instrument, chart type, session, timeframe, timezone, price basis and ATR lookback. Inspect missing intervals before comparing candle classes. With unequal windows the tool withholds classification differences because seed histories can differ. Inspect wickless and flat bars, late arrivals and observed gaps. Agreement on an archive does not certify spread, liquidity or executable prices. Keep feed differences visible when interpreting pivots.

## Chart mode and research mode

```sh
python -B scripts/research.py assets/market-research-example.json --mode analysis
python -B scripts/research.py assets/market-research-example.json
```

Chart mode checks [instrument metadata](../scripts/market_profiles.py) and returns the chart analysis under `analysis`. Read its nested decision. Indicative and aggregate references may support chart review. They cannot supply execution prices to the research simulator.

The [research example](../assets/market-research-example.json) uses historical prices and declared costs. [research.py](../scripts/research.py) screens a fixed lookback channel on H1 or H4 with strict three-bar geometry and a reward multiple. It evaluates a separate engineering hypothesis. Keep the Trex pivot review and structural target independent. Retain coverage, skipped cases, ambiguous exits and fee, spread, slippage and carry assumptions.

- `strict_next_open` requires context available by the candidate open and confirmation available by the next modeled open. A coincident timestamp is an explicit assumption.
- `first_open_after_receipt` is an optional root field value for `timing_policy`. It permits context received during the candidate, then records the first opening strictly after confirmation receipt. Keep `receipt_observations` separate from simulations. Verify the intervening bars were available by that opening, with no gaps or barriers reached. A recorded chart open is never a proven fill.
- Keep the original timestamps. A delay experiment changes availability, never price. Report unique signals separately from repeated parameter runs.

Use the [research protocol](market-research-protocol.json) and [historical study scope](market-research-evidence.json). Predeclare each market-specific hypothesis, freeze thresholds on development data, reserve later independent windows and separately evaluate spreads and slippage under realistic adverse conditions. Do not select an instrument, timeframe or rule by the best retrospective outcome. Report insufficient evidence when data or costs are missing.
