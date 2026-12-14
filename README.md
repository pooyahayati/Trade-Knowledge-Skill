# Trade Chart Scenarios 0.18.0

Review forex and crypto charts in English using a timestamped price-action workflow. The [skill](skills/trade-chart-scenarios/SKILL.md) contains the instructions, [trading glossary](skills/trade-chart-scenarios/references/terminology.md), Python helpers, selected examples and Pine v6, MQL4 and MQL5 source. Copy the complete `trade-chart-scenarios` directory to a supported skill location. The offline helpers require Python 3.10 or later and its standard library.

## Try a historical chart

```sh
python -B skills/trade-chart-scenarios/scripts/analyze.py skills/trade-chart-scenarios/assets/scenario-study-0.17/btc-geometric-confirmation/confirmation-input.json --compact
```

Look at `decision.state`, the observed and required values in `assessment.checks`, the structural roles and the frozen nearest obstacle. A geometric confirmation can still require waiting. The engine cannot place orders. Use [chart workflow](skills/trade-chart-scenarios/references/chart-workflow.md) for screenshots, [numeric input](skills/trade-chart-scenarios/references/numeric-input.md) for local bars or [watch replay](skills/trade-chart-scenarios/references/analysis-watch.md) for fixed scenarios.

## Verify the portable source tree

```sh
python -X utf8 -B tools/verify_public.py
python -X utf8 -B tools/run_tests.py
```

The [validation guide](skills/trade-chart-scenarios/references/validation.md) separates reproducible examples from historical private studies. The portable suite contains 347 checks. Full private data, original workbook content and instructor media are excluded. [Licensing](LICENSING.md) and the [historical data notice](skills/trade-chart-scenarios/references/DATA-LICENSE.md) identify the applicable scope. No native MetaTrader validation, profitability or live result is claimed.
