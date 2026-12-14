# Native indicator foundation

The [Pine v6](../assets/native/pine/TradeKnowledgeFoundation.pine), [MQL4](../assets/native/mql4/TradeKnowledgeFoundation.mq4) and [MQL5](../assets/native/mql5/TradeKnowledgeFoundation.mq5) sources implement the shared ATR and candle geometry profile. Keep the [calculation header](../assets/native/common/TradeKnowledgeCore.mqh) and [chart header](../assets/native/common/TradeKnowledgeChart.mqh) with their expected relative paths. They expose screening candidates. The Python structural analysis and journal remain separate.

## Verify the same closed data

```sh
python -B scripts/conformance.py reference --fixture assets/conformance/BTCUSDT-H1.json
python -B scripts/native_harness.py --fixture assets/conformance/BTCUSDT-H1.json --target pine_v6
python -B scripts/conformance.py compare --fixture assets/conformance/BTCUSDT-H1.json --export EXPORT.json
```

Select `pine_v6`, `mql4` or `mql5` when generating a harness. Compile and run it in the named runtime before claiming native parity. Compare exported rows on the same UTC intervals, price grid, history start, ATR seed, missing values, numeric tolerances and categorical flags. A Python reference exported twice tests the comparator alone. Check open-bar suppression, history reload, interval change, session gaps and matching source hashes. Never expose a current incomplete candle as a confirmed event.

Use the [fixture index](../assets/conformance/index.json), [wire contract](indicator-conformance-contract.v1.json), [comparison evidence](indicator-conformance-evidence.json), [native contract](native-indicators-contract.v1.json) and [implementation scope](native-indicators-evidence.json). The [historical runtime record](native-runtime-validation.json) covers the 0.12.0 foundation in TradingView across 35 fixtures, 1,468 rows and 22,020 checks. It reports no mismatches in that scope. MT4 and MT5 have local source and harness checks only. Version 0.18.0 adds no claim of a new live platform run.
