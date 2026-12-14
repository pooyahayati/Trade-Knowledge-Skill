# What the evidence supports

Run from the skill folder. These two examples are historical Binance spot snapshots. Preserve the input cutoff and source labels.

```sh
python -B scripts/analyze.py assets/scenario-study-0.17/btc-geometric-confirmation/confirmation-input.json --compact
python -B scripts/analyze.py assets/scenario-study-0.17/eth-geometric-rejection/confirmation-input.json --compact
```

- [BTC confirmation](../assets/scenario-study-0.17/btc-geometric-confirmation/confirmation-input.json) tests a confirmed breakout with blocked readiness. Identify the unresolved higher frames and the absence of an eligible target.
- [ETH rejection](../assets/scenario-study-0.17/eth-geometric-rejection/confirmation-input.json) tests a failed strict sequence. Identify the failed condition without extending the confirmation window.
- [Synthetic watch](analysis-watch.md) provides a positive activation control. Never count it as a market success.
- For raw data, use [reference screening](pivot-review.md). Trace the proposed leg and first cover to the original bars. Independent labels for incoming legs and exceptional pivots remain necessary.

## Evidence by scope

The historical foundation and native fixture checks constrain numerical parity. Later historical studies examined fresh candles, exception screens, receipt timing, positive and negative geometric examples and fixed scenario replays. The 0.18.0 checks distinguish geometry from readiness, preserve obstacle timing, compare reference candidates, test counterfactual delays and compare compact and full results. Engine agreement, selected historical examples and manual labels for a single feature do not establish end-to-end accuracy. Predeclared real positive activations, adverse cases and independently reviewed decisions remain important.

Use [provenance](provenance.json) to identify the packaged files. Older evidence timestamps and historical version flags describe their original experiments. The portable package contains only the historical series listed for redistribution in its [data ledger](DATA-PROVENANCE.json). See [data terms](DATA-LICENSE.md). Additional development material stays private.

An unresolved teacher definition stays unresolved until sufficient independent evidence exists. Keep the current numerical profile stable. Avoid inference about returns, fill quality, broker suitability or live implementation from these checks.

## Regression checks for 0.18.0

| Evidence | Observed result | Interpretation |
| --- | --- | --- |
| 41 archived forex and crypto sequences | 20 positive and 21 negative geometry outcomes reproduced at the expected times | Checks the strict template and timing |
| 60 fixed scenarios with 14 cutoffs per case | 840 paired results identical with and without lifecycle caching | Checks computational equivalence |
| 257 geometrically confirmed candidates across EURUSD, USDJPY, BTCUSDT and ETHUSDT | No direct path passed every gate | Does not estimate signal frequency, accuracy or profitability |
| 19 previously identified H1 reference candidates | All 19 were proposed for review | Candidate recovery on this selected set gives no false-positive rate |
| Two archived M5 series pairs with 864 intervals per pair | 790 ETH intervals differed in OHLC and 51 changed range class. BTC had no differences | Never silently combine histories |

The studies overlap. Keep their denominators separate. Repeated cutoffs from one scenario are correlated. Activation of the supplied synthetic positive control verifies the software path only. The private development archive is required for full cohort replication.
