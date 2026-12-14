# Decision-first response

Use a short opening statement with the current state, the dominant cause and the next check. Name the instrument, feed, price basis, timeframe and cutoff. Distinguish observed facts from interpretations. Quote only prices and times available at that cutoff. Mention material feed limitations before interpreting wicks.

| Engine state | Report and next action |
| --- | --- |
| `insufficient_evidence` | Name the missing inputs or bad fields. Give useful observations within the visible evidence. |
| `unsupported` | State the unsupported model or timeframe. Require a supported assessment. |
| `rejected` | Identify the failed test. Retire this candidate. |
| `wait` | State whether the breakout is pending or geometrically confirmed. Identify the blocking evidence and next closed-bar check. |
| `retrospective_only` | Show the historical event and when the evidence became available. A new scenario needs a new origin. |
| `reassess` | The path changed or the target was already reached. Specify gap, overlap or range contact. |
| `invalidated` | Give the closing threshold, time of the invalidating close and its availability. Preserve prior events. |
| `ready` | Explain the conditional path, reviewed target, invalidation and remaining uncertainty. Activation requires a separate observation. |

Read failed check IDs as unmet requirements. Quote the observed value, comparison and threshold from `assessment.checks`. A missing check has no inferred result. Use `decision.primary_reason`, `decision.unmet_gates` and the detailed target and level records. Report an aligned structure as aligned even when level evidence fails. If the compact view omits relevant obstacles or pivot detail, obtain the full report before describing them. Do not copy a stale price from an illustration.

## Worked case with real historical quotes

At 14:35 UTC on 3 September 2026 the [Binance BTCUSDT example](../assets/scenario-study-0.17/btc-geometric-confirmation/confirmation-input.json) had a confirmed M5 bullish breakout. The decision was **wait**. M5 was trending up, while M15 and H1 were in transition. The inventory frozen at 14:20 UTC provided no known opposing target. An M5 close below 79016.58 would invalidate the candidate. Seek fresh alignment and independently documented levels. Do not invent a target from an ATR or reward multiple.

## Other common questions

- “Did a gap fill the target?” Report the skipped level and the observed candle range. Keep exact time and fill unknown.
- “The setup is confirmed. Can I enter?” Read the readiness checks. State what remains unresolved. There is no order or position-size field to populate.
- “Can I use a farther target for a better reward-to-risk ratio?” Keep the nearest obstacle visible and require a new scenario if the original objective is spent.
- “The chart is cropped.” Describe the visible swing sequence. Ask only for the missing identity, scale, timeframe or closed OHLC needed for the requested precision.
